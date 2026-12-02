"""No real gateway requests or financial transactions: isolated SQLite + API mocks."""
import asyncio
from contextlib import closing
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import tempfile
import time
import unittest
from unittest.mock import AsyncMock,patch

from shop_bot.modules import rollypay

class RollyPayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from shop_bot.data_manager import database as db
        cls.temp=tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]/'.dev')
        cls.path=Path(cls.temp.name)/'rollypay.db'
        cls.dbpatch=patch.object(db,'DB_FILE',cls.path);cls.dbpatch.start();db.initialize_db()
        from shop_bot.data_manager import remnawave_repository as repo
        cls.repopatch=patch.object(repo,'DB_FILE',cls.path);cls.repopatch.start()
        db.register_user_if_not_exists(123456,'rolly_test',None)
        db.register_user_if_not_exists(123457,'other_test',None)
        db.update_user_auth_token(123456,'rolly-local-token');db.update_user_auth_token(123457,'other-local-token')
        db.update_webapp_settings(webapp_enable=1,webapp_theme='onyx')
        class Controller:
            def get_status(self):return {'is_running':False}
            def get_bot_instance(self):return None
        from shop_bot.webhook_server.app import create_webhook_app
        cls.app=create_webhook_app(Controller());cls.app.config.update(TESTING=True,WTF_CSRF_ENABLED=False)
        cls.admin=cls.app.test_client()
        with cls.admin.session_transaction() as session:session['logged_in']=True
        from shop_bot.webapp.handlers import app
        from fastapi.testclient import TestClient
        cls.web=TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.web.close();cls.repopatch.stop();cls.dbpatch.stop()
        import gc
        gc.collect();cls.temp.cleanup()

    def setUp(self):
        from shop_bot.data_manager import database as db
        for key,value in {'rollypay_enabled':'true','rollypay_api_key':'local-api-key','rollypay_signing_secret':'local-signing-secret','rollypay_test_mode':'false','rollypay_payment_method':'sbp'}.items():db.update_setting(key,value)
        with closing(sqlite3.connect(self.path)) as conn,conn:
            for table in ['rollypay_orders','rollypay_events','pending_transactions','transactions']:conn.execute('DELETE FROM '+table)
            conn.execute('UPDATE users SET balance=0')

    def create_order(self,order='order_local',sandbox=False):
        from shop_bot.data_manager import database as db
        db.update_setting('rollypay_test_mode','true' if sandbox else 'false')
        metadata={'action':'top_up','payment_method':'RollyPay','payment_id':order,'user_id':123456,'price':125.50}
        db.create_payload_pending(order,123456,125.50,metadata)
        response={'payment_id':'pay_'+order,'pay_url':'https://pay.rollypay.io/pay/local-token'}
        with patch.object(rollypay,'api_request',new=AsyncMock(return_value=response)) as api:
            url=asyncio.run(rollypay.create_payment(order,123456,'125.50',metadata))
        self.assertEqual(url,response['pay_url']);return api

    def event(self,order='order_local',status='paid',sandbox=False):
        return {'order_id':order,'payment_id':'pay_'+order,'amount':'125.50','currency':'RUB','status':status,'event_type':'payment.'+status,'test':sandbox}

    def webhook(self,event,signature=True,timestamp=None,csrf_client=None):
        timestamp=str(timestamp or int(time.time()));body=json.dumps(event,separators=(',',':')).encode()
        sign=hmac.new(b'local-signing-secret',timestamp.encode()+b'.'+body,hashlib.sha256).hexdigest()
        return (csrf_client or self.app.test_client()).post('/rollypay-webhook',data=body,content_type='application/json',headers={'X-Timestamp':timestamp,'X-Signature':sign if signature else '0'*64})

    def test_provider_request_matches_official_format(self):
        api=self.create_order()
        payload=api.call_args.args[2]
        self.assertEqual(payload['amount'],'125.50');self.assertEqual(payload['payment_currency'],'RUB')
        self.assertEqual(payload['order_id'],'order_local');self.assertEqual(payload['payment_method'],'sbp')
        self.assertNotIn('signing_secret',payload)

    def test_transport_uses_unique_nonce_and_disallows_redirects(self):
        from unittest.mock import MagicMock
        response=MagicMock();response.status=200;response.json=AsyncMock(return_value={'ok':True})
        context=MagicMock();context.__aenter__=AsyncMock(return_value=response);context.__aexit__=AsyncMock(return_value=False)
        session=MagicMock();session.request.return_value=context
        factory=MagicMock();factory.__aenter__=AsyncMock(return_value=session);factory.__aexit__=AsyncMock(return_value=False)
        with patch('shop_bot.modules.rollypay.aiohttp.ClientSession',return_value=factory):
            asyncio.run(rollypay.api_request('GET','payments/pay_local'))
            asyncio.run(rollypay.api_request('GET','payments/pay_local'))
        calls=session.request.call_args_list
        self.assertNotEqual(calls[0].kwargs['headers']['X-Nonce'],calls[1].kwargs['headers']['X-Nonce'])
        self.assertFalse(calls[0].kwargs['allow_redirects'])
        self.assertEqual(calls[0].args[1],'https://rollypay.io/api/v1/payments/pay_local')

    def test_webapp_purchase_creates_private_order_with_server_price(self):
        plan={'plan_id':7,'price':125.50,'months':1,'duration_days':30}
        async def response(method,path,payload):return {'payment_id':'pay_webapp','pay_url':'https://pay.rollypay.io/pay/webapp'}
        with patch('shop_bot.webapp.handlers.get_plan_by_id',return_value=plan),patch('shop_bot.webapp.handlers.calculate_webapp_price',return_value=125.50),patch.object(rollypay,'api_request',side_effect=response):
            result=self.web.post('/api/create-payment',json={'user_id':123456,'plan_id':7,'payment_method':'pay_rollypay','action':'new','host_name':'Local'},headers={'X-WebApp-Token':'rolly-local-token'})
        self.assertTrue(result.json()['ok'],result.json())
        order=rollypay.order_for(result.json()['payment_id'],123456)
        self.assertEqual(order['amount'],'125.50')
        self.assertEqual(json.loads(order['metadata'])['plan_id'],7)

    def test_browser_cannot_choose_device_surcharge_or_foreign_plan_host(self):
        plan={'plan_id':7,'host_name':'Local','price':100,'months':1,'duration_days':30}
        async def response(method,path,payload):return {'payment_id':'pay_tier','pay_url':'https://pay.rollypay.io/pay/tier'}
        headers={'X-WebApp-Token':'rolly-local-token'}
        payload={'user_id':123456,'plan_id':7,'payment_method':'pay_rollypay','action':'new','host_name':'Local','tier_device_count':5,'tier_price':.01}
        with patch('shop_bot.webapp.handlers.get_plan_by_id',return_value=plan),patch('shop_bot.webapp.handlers.calculate_webapp_price',return_value=100),patch('shop_bot.webapp.handlers.get_device_tiers',return_value=[{'device_count':5,'price':10}]),patch.object(rollypay,'api_request',side_effect=response):
            result=self.web.post('/api/create-payment',json=payload,headers=headers).json()
            self.assertTrue(result['ok'],result)
            self.assertEqual(rollypay.order_for(result['payment_id'])['amount'],'140.00')
            result=self.web.post('/api/create-payment',json=dict(payload,host_name='Other'),headers=headers).json()
            self.assertFalse(result['ok'])

    def test_week_plan_prorates_addons_and_keeps_paid_days(self):
        plan={'plan_id':7,'host_name':'Local','price':70,'months':0,'duration_days':7}
        headers={'X-WebApp-Token':'rolly-local-token'}
        with patch('shop_bot.webapp.handlers.get_plan_by_id',return_value=plan),patch('shop_bot.webapp.handlers.calculate_webapp_price',return_value=70),patch('shop_bot.webapp.handlers.get_device_tiers',return_value=[{'device_count':2,'price':30}]),patch.object(rollypay,'api_request',new=AsyncMock(return_value={'payment_id':'pay_week','pay_url':'https://pay.rollypay.io/pay/week'})):
            result=self.web.post('/api/create-payment',json={'user_id':123456,'plan_id':7,'payment_method':'pay_rollypay','action':'new','host_name':'Local','tier_device_count':2},headers=headers).json()
        self.assertTrue(result['ok'],result)
        order=rollypay.order_for(result['payment_id'])
        self.assertEqual(order['amount'],'77.00')
        self.assertEqual(json.loads(order['metadata'])['duration_days'],7)

    def test_invalid_unsigned_expired_and_changed_amount_events_rejected(self):
        self.create_order()
        self.assertEqual(self.webhook(self.event(),False).status_code,403)
        self.assertEqual(self.webhook(self.event(),timestamp=int(time.time())-1000).status_code,403)
        for change in [{'amount':'1.00'},{'currency':'USD'},{'payment_id':'pay_other'},{'test':True},{'status':'paid','event_type':'payment.canceled'}]:
            with self.subTest(change=change):self.assertEqual(self.webhook(dict(self.event(),**change)).status_code,400)
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'pending')

    def test_duplicate_callback_and_concurrent_workers_credit_once(self):
        from shop_bot.data_manager import database as db
        self.create_order();self.assertEqual(self.webhook(self.event()).status_code,200)
        self.assertEqual(self.webhook(self.event()).status_code,200)
        async def run():await asyncio.gather(rollypay.drain_queue(),rollypay.drain_queue())
        asyncio.run(run())
        self.assertEqual(db.get_user(123456)['balance'],125.50)
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'completed')
        self.webhook(self.event());asyncio.run(rollypay.drain_queue())
        self.assertEqual(db.get_user(123456)['balance'],125.50)

    def test_sandbox_never_issues_subscription_or_balance(self):
        self.create_order(sandbox=True);self.assertEqual(self.webhook(self.event(sandbox=True)).status_code,200)
        processor=AsyncMock(return_value=True)
        asyncio.run(rollypay.drain_queue(processor=processor));processor.assert_not_awaited()
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'test')

    def test_late_payment_after_expiry_and_refund_review(self):
        self.create_order();now=int(time.time())
        rollypay.record_event(self.event(status='expired'),now-3)
        rollypay.record_event(self.event(),now-2)
        asyncio.run(rollypay.drain_queue())
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'completed')
        rollypay.record_event(self.event(status='created'),now-1)
        self.assertEqual(rollypay.order_for('order_local')['status'],'paid')
        rollypay.record_event(self.event(status='refunded'),now)
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'review')
        with closing(sqlite3.connect(self.path)) as db:self.assertEqual(db.execute('SELECT status FROM transactions WHERE payment_id=?',('order_local',)).fetchone()[0],'refunded')

    def test_ambiguous_failed_issuance_never_retries_automatically(self):
        self.create_order();rollypay.record_event(self.event(),int(time.time()))
        processor=AsyncMock(return_value=False)
        asyncio.run(rollypay.drain_queue(processor=processor));asyncio.run(rollypay.drain_queue(processor=processor))
        self.assertEqual(processor.await_count,1)
        self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'review')

    def test_refund_racing_with_issuance_keeps_review_status(self):
        self.create_order();rollypay.record_event(self.event(),int(time.time()))
        async def processor(bot,metadata):
            rollypay.record_event(self.event(status='refunded'),int(time.time())+1)
            from shop_bot.data_manager import database as db
            db.log_transaction('test',None,'order_local',123456,'paid',125.50,None,None,'RollyPay','{}')
            return True
        asyncio.run(rollypay.drain_queue(processor=processor))
        order=rollypay.order_for('order_local')
        self.assertEqual(order['status'],'refunded');self.assertEqual(order['fulfillment'],'review')
        with closing(sqlite3.connect(self.path)) as db:self.assertEqual(db.execute('SELECT status FROM transactions WHERE payment_id=?',('order_local',)).fetchone()[0],'refunded')

    def test_custom_payment_button_and_hidden_unconfigured_gateway(self):
        from shop_bot.data_manager import database as db
        from shop_bot.modules.payment_methods import get_available_payment_methods
        db.update_setting('payment_button_rollypay_text','Оплатить через мой банк')
        response=self.web.post('/api/payment-methods',json={'user_id':123456},headers={'X-WebApp-Token':'rolly-local-token'})
        self.assertIn('Оплатить через мой банк',[m['name'] for m in response.json()['methods']])
        from shop_bot.bot.handlers import get_payment_keyboard
        self.assertIsNotNone(get_payment_keyboard('RollyPay','https://pay.rollypay.io/pay/local'))
        db.update_setting('rollypay_signing_secret','')
        self.assertNotIn('rollypay',[m['method'] for m in get_available_payment_methods()])

    def test_ownership_and_webhook_csrf_exemption(self):
        self.create_order()
        response=self.web.post('/api/check-payment',json={'payment_id':'order_local'},headers={'X-WebApp-Token':'other-local-token'})
        self.assertEqual(response.status_code,403)
        self.app.config['WTF_CSRF_ENABLED']=True
        try:self.assertEqual(self.webhook(self.event()).status_code,200)
        finally:self.app.config['WTF_CSRF_ENABLED']=False
        self.assertEqual(self.app.test_client().get('/api/settings/rollypay-orders').status_code,302)

    def test_poll_queues_payment_without_waiting_for_vpn_issuance(self):
        self.create_order()
        with patch.object(rollypay,'api_request',new=AsyncMock(return_value=dict(self.event(),payment_currency='RUB'))),patch.object(rollypay,'drain_queue',new=AsyncMock()) as drain:
            result=asyncio.run(rollypay.check_payment('order_local',123456))
        drain.assert_not_awaited()
        self.assertFalse(result['paid']);self.assertEqual(rollypay.order_for('order_local')['fulfillment'],'queued')

    def test_blank_credentials_preserve_saved_secrets_and_are_not_rendered(self):
        response=self.admin.post('/settings',data={'rollypay_api_key':'','rollypay_signing_secret':'','payment_button_rollypay_text':'Моя касса'},headers={'X-Requested-With':'XMLHttpRequest'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(rollypay.setting('rollypay_api_key'),'local-api-key')
        self.assertEqual(rollypay.setting('payment_button_rollypay_text'),'Моя касса')
        html=self.admin.get('/settings').text
        self.assertNotIn('value="local-api-key"',html)
        self.assertIn('name="payment_button_rollypay_text"',html)

if __name__=='__main__':unittest.main()
