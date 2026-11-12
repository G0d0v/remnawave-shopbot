"""RollyPay webhook acknowledges durable receipt before subscription issuance."""
import asyncio
import json
import logging
import threading
import time
from flask import jsonify,request
from . import rollypay

logger=logging.getLogger(__name__)

def register_rollypay_routes(app,csrf,login_required,controller):
    started=False
    start_lock=threading.Lock()

    def worker():
        while True:
            try:
                if rollypay.credentials_ready():
                    loop=app.config.get('EVENT_LOOP')
                    bot=controller.get_bot_instance()
                    if loop and loop.is_running():
                        asyncio.run_coroutine_threadsafe(rollypay.drain_queue(bot),loop).result(timeout=180)
                    else: asyncio.run(rollypay.drain_queue())
            except Exception:
                logger.exception('RollyPay queue worker error')
            time.sleep(3)

    def start_worker():
        nonlocal started
        if app.testing or not rollypay.credentials_ready():return
        with start_lock:
            if started:return
            started=True
            threading.Thread(target=worker,name='rollypay-fulfillment',daemon=True).start()

    @app.before_request
    def resume_rollypay_queue():
        # Healthcheck/login also resumes persisted events after a container restart.
        if not started:start_worker()

    @app.post('/rollypay-webhook')
    @csrf.exempt
    def rollypay_webhook():
        if request.content_length and request.content_length>65536:return jsonify(ok=False),413
        body=request.get_data(cache=False,parse_form_data=False)
        if len(body)>65536:return jsonify(ok=False),413
        timestamp=request.headers.get('X-Timestamp','')
        if not rollypay.verify_signature(body,timestamp,request.headers.get('X-Signature',''),rollypay.setting('rollypay_signing_secret')):
            return jsonify(ok=False),403
        try:
            event=json.loads(body)
            if isinstance(event,dict) and 'X-Test-Mode' in request.headers:
                if (request.headers['X-Test-Mode'].lower()=='true')!=event.get('test',False):raise ValueError('Тестовый режим не совпадает')
            result=rollypay.record_event(event,int(timestamp))
        except (ValueError,TypeError):return jsonify(ok=False,error='Некорректное событие'),400
        start_worker()
        return jsonify(ok=True,receipt=result)

    @app.get('/api/settings/rollypay-orders')
    @login_required
    def rollypay_orders():
        return jsonify(ok=True,orders=rollypay.recent_orders())
