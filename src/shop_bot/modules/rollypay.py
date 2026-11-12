"""RollyPay: fixed HTTPS origin, signed callbacks and durable order fulfillment.

Protocol: https://docs.rollypay.io/api/payments/ and /api/callbacks/.
Provider metadata is never used to select a customer, price or subscription.
"""
import asyncio
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import json
import logging
import re
import sqlite3
import time
import uuid
from urllib.parse import urlsplit

import aiohttp

logger=logging.getLogger(__name__)
BASE_URL='https://rollypay.io'

def setting(key):
    from shop_bot.data_manager.database import get_setting
    return (get_setting(key) or '').strip()

def configured():
    return setting('rollypay_enabled')=='true' and credentials_ready()

def credentials_ready():
    return bool(setting('rollypay_api_key') and setting('rollypay_signing_secret'))

def amount_text(value):
    try: amount=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError): raise ValueError('Неверная сумма')
    if not amount.is_finite() or amount<=0 or amount>Decimal('100000000') or amount!=amount.quantize(Decimal('.01')):
        raise ValueError('Неверная сумма')
    return f'{amount:.2f}'

def migrate(cursor):
    cursor.execute('''CREATE TABLE IF NOT EXISTS rollypay_orders (
        order_id TEXT PRIMARY KEY, provider_id TEXT UNIQUE, user_id INTEGER NOT NULL,
        amount TEXT NOT NULL, metadata TEXT NOT NULL, sandbox INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'created', fulfillment TEXT NOT NULL DEFAULT 'pending',
        event_at INTEGER NOT NULL DEFAULT 0, updated_at INTEGER NOT NULL, note TEXT NOT NULL DEFAULT '')''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS rollypay_events (
        digest TEXT PRIMARY KEY, order_id TEXT NOT NULL, status TEXT NOT NULL,
        received_at INTEGER NOT NULL, event_at INTEGER NOT NULL)''')
    cursor.execute('CREATE INDEX IF NOT EXISTS rollypay_queue ON rollypay_orders(fulfillment,status)')

@contextmanager
def connection(write=False):
    from shop_bot.data_manager import database
    db=sqlite3.connect(database.DB_FILE,timeout=10)
    db.row_factory=sqlite3.Row
    try:
        with db:
            if write: db.execute('BEGIN IMMEDIATE')
            migrate(db.cursor())
            yield db
    finally: db.close()

def order_for(order_id,user_id=None):
    with connection() as db:
        row=db.execute('SELECT * FROM rollypay_orders WHERE order_id=?',(order_id,)).fetchone()
    if not row or (user_id is not None and row['user_id']!=user_id): return None
    return dict(row)

def recent_orders():
    with connection() as db:
        return [dict(r) for r in db.execute('SELECT order_id,provider_id,user_id,amount,sandbox,status,fulfillment,updated_at,note FROM rollypay_orders ORDER BY updated_at DESC LIMIT 30')]

class RollyPayError(Exception): pass

async def api_request(method,path,payload=None):
    api_key=setting('rollypay_api_key')
    if not api_key: raise RollyPayError('RollyPay не настроен')
    headers={'X-API-Key':api_key,'X-Nonce':str(uuid.uuid4()),'Accept':'application/json'}
    timeout=aiohttp.ClientTimeout(total=12,connect=5)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.request(method,BASE_URL+'/api/v1/'+path,headers=headers,json=payload,allow_redirects=False) as response:
                if response.status not in {200,201}: raise RollyPayError('RollyPay временно недоступен')
                result=await response.json(content_type=None)
                if not isinstance(result,dict): raise RollyPayError('Некорректный ответ RollyPay')
                return result
    except (aiohttp.ClientError,asyncio.TimeoutError,ValueError) as exc:
        logger.warning('RollyPay request failed (%s)',type(exc).__name__)
        raise RollyPayError('RollyPay временно недоступен') from None

async def create_payment(order_id,user_id,amount,metadata):
    if not configured(): raise RollyPayError('RollyPay отключён или не настроен')
    value=amount_text(amount)
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',order_id): raise ValueError('Неверный номер заказа')
    sandbox=setting('rollypay_test_mode')=='true'
    stored=dict(metadata,user_id=int(user_id),price=float(value),payment_id=order_id,payment_method='RollyPay')
    with connection(write=True) as db:
        db.execute('INSERT INTO rollypay_orders(order_id,user_id,amount,metadata,sandbox,updated_at) VALUES(?,?,?,?,?,?)',
                   (order_id,int(user_id),value,json.dumps(stored,ensure_ascii=False),int(sandbox),int(time.time())))
        if sandbox: db.execute("UPDATE pending_transactions SET status='test',updated_at=CURRENT_TIMESTAMP WHERE payment_id=?",(order_id,))
    payload={'order_id':order_id,'amount':value,'payment_currency':'RUB','customer_id':str(user_id),
             'description':'Пополнение баланса' if stored.get('action')=='top_up' else 'VPN-подписка','test':sandbox}
    method=setting('rollypay_payment_method')
    if method in {'sbp','card','intl_card','crypto'}: payload['payment_method']=method
    username=setting('telegram_bot_username').lstrip('@')
    if re.fullmatch(r'[A-Za-z0-9_]+',username):
        payload.update(success_redirect_url='https://t.me/'+username,fail_redirect_url='https://t.me/'+username)
    result=await api_request('POST','payments',payload)
    provider=result.get('payment_id','');url=result.get('pay_url','')
    parsed=urlsplit(url) if isinstance(url,str) else None
    if not isinstance(provider,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',provider) or not parsed or parsed.scheme!='https' or parsed.hostname not in {'pay.rollypay.io','rollypay.io'} or parsed.username or parsed.password:
        raise RollyPayError('Некорректный ответ RollyPay')
    with connection(write=True) as db:
        current=db.execute('SELECT provider_id FROM rollypay_orders WHERE order_id=?',(order_id,)).fetchone()[0]
        if current and current!=provider: raise RollyPayError('Идентификатор платежа не совпадает')
        db.execute('UPDATE rollypay_orders SET provider_id=?,updated_at=? WHERE order_id=?',(provider,int(time.time()),order_id))
    return url

def verify_signature(body,timestamp,signature,secret,now=None):
    if not secret or not re.fullmatch(r'\d{10,12}',timestamp or '') or not re.fullmatch(r'[0-9a-fA-F]{64}',signature or ''): return False
    now=time.time() if now is None else now
    if abs(now-int(timestamp))>600: return False
    expected=hmac.new(secret.encode(),timestamp.encode()+b'.'+body,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,signature.lower())

def record_event(event,event_at):
    if not isinstance(event,dict): raise ValueError('Некорректное событие')
    order_id=event.get('order_id');provider=event.get('payment_id');status=event.get('status')
    if not isinstance(order_id,str) or not isinstance(provider,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',provider): raise ValueError('Неверный идентификатор')
    allowed={'created','processing','paid','expired','canceled','refunded','chargeback'}
    if status not in allowed: return 'ignored'
    event_type=event.get('event_type')
    if event_type not in {'payment.'+status,*(('refund_request.completed',) if status=='refunded' else ())}: raise ValueError('Статус события не совпадает')
    with connection(write=True) as db:
        row=db.execute('SELECT * FROM rollypay_orders WHERE order_id=?',(order_id,)).fetchone()
        if not row: return 'unknown'
        sandbox=event.get('test',False)
        if type(sandbox) is not bool or sandbox!=bool(row['sandbox']): raise ValueError('Тестовый режим не совпадает')
        if amount_text(event.get('amount'))!=row['amount'] or event.get('currency',event.get('payment_currency'))!='RUB': raise ValueError('Сумма или валюта не совпадает')
        if row['provider_id'] and row['provider_id']!=provider: raise ValueError('Платёж не совпадает')
        digest=hashlib.sha256(json.dumps(event,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        inserted=db.execute('INSERT OR IGNORE INTO rollypay_events VALUES(?,?,?,?,?)',(digest,order_id,status,int(time.time()),event_at)).rowcount
        if not inserted or event_at<row['event_at']: return 'duplicate'
        if row['status'] in {'paid','refunded','chargeback'} and status in {'created','processing','expired','canceled'}:
            return 'stale'
        fulfillment=row['fulfillment'];note=''
        if status=='paid' and fulfillment=='pending': fulfillment='test' if sandbox else 'queued'
        elif status in {'refunded','chargeback'} and fulfillment in {'completed','processing','review'}:
            fulfillment='review';note='Возврат/чарджбек: требуется сверка выданной услуги'
        # A newer paid callback cannot issue a refunded order for a second time.
        if status=='paid' and row['status'] in {'refunded','chargeback'}: fulfillment='review';note='Оплата после возврата: требуется сверка'
        db.execute('UPDATE rollypay_orders SET provider_id=?,status=?,fulfillment=?,event_at=?,updated_at=?,note=? WHERE order_id=?',
                   (provider,status,fulfillment,event_at,int(time.time()),note,order_id))
        if status in {'refunded','chargeback'}:
            db.execute('UPDATE transactions SET status=? WHERE payment_id=? AND payment_method=?',(status,order_id,'RollyPay'))
    return fulfillment

async def drain_queue(bot=None,processor=None):
    from shop_bot.data_manager import database
    if processor is None:
        from shop_bot.bot.handlers import process_successful_payment
        processor=process_successful_payment
    with connection(write=True) as db:
        # An interrupted issuance may already have changed a remote VPN key.
        # Do not repeat an ambiguous operation after a crash.
        db.execute("UPDATE rollypay_orders SET fulfillment='review',note='Обработка прервана: проверьте выдачу',updated_at=? WHERE fulfillment='processing' AND updated_at<?",(int(time.time()),int(time.time())-300))
        orders=[r['order_id'] for r in db.execute("SELECT order_id FROM rollypay_orders WHERE status='paid' AND fulfillment='queued' AND sandbox=0 LIMIT 10")]
    for order_id in orders:
        with connection(write=True) as db:
            claimed=db.execute("UPDATE rollypay_orders SET fulfillment='processing',updated_at=? WHERE order_id=? AND fulfillment='queued' AND status='paid'",(int(time.time()),order_id)).rowcount
        if not claimed: continue
        order=order_for(order_id);metadata=json.loads(order['metadata'])
        try:
            success=database.check_transaction_exists(order_id) or await processor(bot,metadata)
            if not success: success=database.check_transaction_exists(order_id)
        except Exception:
            logger.exception('RollyPay fulfillment failed for order %s',order_id)
            success=database.check_transaction_exists(order_id)
        with connection(write=True) as db:
            current_status=db.execute('SELECT status FROM rollypay_orders WHERE order_id=?',(order_id,)).fetchone()[0]
            if current_status in {'refunded','chargeback'}:
                db.execute("UPDATE rollypay_orders SET fulfillment='review',note='Возврат во время выдачи: требуется сверка',updated_at=? WHERE order_id=?",(int(time.time()),order_id))
                db.execute('UPDATE transactions SET status=? WHERE payment_id=? AND payment_method=?',(current_status,order_id,'RollyPay'))
                db.execute('UPDATE pending_transactions SET status=?,updated_at=CURRENT_TIMESTAMP WHERE payment_id=?',(current_status,order_id))
                continue
            db.execute("UPDATE rollypay_orders SET fulfillment=?,note=?,updated_at=? WHERE order_id=? AND fulfillment='processing'",
                       ('completed' if success else 'review','' if success else 'Выдача не подтверждена: требуется проверка',int(time.time()),order_id))
            if success:
                db.execute("UPDATE pending_transactions SET status='paid',updated_at=CURRENT_TIMESTAMP WHERE payment_id=?",(order_id,))

async def check_payment(order_id,user_id):
    order=order_for(order_id,user_id)
    if not order:return None
    if order['provider_id'] and order['fulfillment'] not in {'completed','test'}:
        result=await api_request('GET','payments/'+order['provider_id'])
        event=dict(result,currency=result.get('payment_currency'),event_type='payment.'+str(result.get('status')))
        # A polling result has the same checks as a signed callback.
        event.setdefault('order_id',order_id);event.setdefault('test',bool(order['sandbox']))
        record_event(event,int(time.time()))
    # The durable Flask worker fulfills queued orders. A status request must not
    # wait for remote VPN issuance or drain other customers' purchases.
    order=order_for(order_id,user_id)
    return {'ok':True,'paid':order['fulfillment']=='completed' and order['status']=='paid','status':order['status'],
            'test':bool(order['sandbox']),'review_required':order['fulfillment']=='review'}
