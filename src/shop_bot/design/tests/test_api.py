"""Integration checks against the real Flask/FastAPI route registrations."""
from contextlib import closing
import io
import sqlite3
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from shop_bot.data_manager import database as db
        cls.tmp=tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]/'.dev')
        cls.path=Path(cls.tmp.name)/'api.db'
        cls.dbpatch=patch.object(db,'DB_FILE',cls.path);cls.dbpatch.start()
        db.initialize_db()
        from shop_bot.data_manager import remnawave_repository as repo
        cls.repopatch=patch.object(repo,'DB_FILE',cls.path);cls.repopatch.start()
        db.update_webapp_settings(webapp_enable=1,webapp_theme='onyx')
        db.update_setting('panel_password','local-test-password')
        with closing(sqlite3.connect(cls.path)) as c,c:
            c.execute("INSERT INTO users(telegram_id,username,balance,auth_token) VALUES(424242,'integration_user',241,'local-user-session')")
        class Controller:
            def get_status(self): return {'is_running':False}
            def get_bot_instance(self): return None
        from shop_bot.webhook_server.app import create_webhook_app
        cls.flask=create_webhook_app(Controller())
        cls.flask.config.update(TESTING=True,WTF_CSRF_ENABLED=False)
        cls.admin=cls.flask.test_client()
        with cls.admin.session_transaction() as s:s['logged_in']=True
        from shop_bot.webapp.handlers import app
        from fastapi.testclient import TestClient
        cls.web=TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.web.close();cls.repopatch.stop();cls.dbpatch.stop()
        # Legacy repository helpers use sqlite context managers without explicit
        # close. Collect them before Windows removes this test-only database.
        import gc
        gc.collect();cls.tmp.cleanup()

    def test_brand_title_updates_admin_and_webapp(self):
        from shop_bot.data_manager import database
        original=database.get_setting('panel_brand_title') or 'Remnawave SHOP'
        try:
            response=self.admin.post('/brand-title',data={'title':'Client Service'})
            self.assertEqual(response.status_code,200)
            dashboard=self.admin.get('/dashboard')
            self.assertIn('Client Service',dashboard.text)
            self.assertNotIn('Remnawave SHOP</strong>',dashboard.text)
            login=self.flask.test_client().get('/login')
            self.assertIn('Client Service',login.text)
            self.assertEqual(database.get_webapp_settings()['webapp_title'],'Client Service')
        finally:
            self.admin.post('/brand-title',data={'title':original})

    def test_editor_requires_login(self):
        r=self.flask.test_client().get('/webapp-design/document')
        self.assertEqual(r.status_code,302)
        self.assertIn('/login',r.location)

    def test_day_plan_create_edit_sort_and_webapp(self):
        from shop_bot.data_manager import database as db
        from shop_bot.modules.plan_duration import plan_days
        import asyncio
        from shop_bot.design.public import state_for
        host='Period-test-host'
        db.create_host(host,'https://panel.invalid','test','',1)
        headers={'Accept':'application/json'}
        base={'host_name':host,'plan_name':'Неделя','price':'70','duration_value':'7','duration_unit':'days'}
        response=self.admin.post('/add-plan',data=base,headers=headers)
        self.assertEqual(response.status_code,200)
        self.assertTrue(response.json['ok'])
        plan=response.json['plan'];pid=plan['plan_id']
        try:
            self.assertEqual((plan['months'],plan['duration_days']),(0,7))
            self.assertEqual(plan_days(db.get_plan_by_id(pid)),7)
            state=asyncio.run(state_for(424242))
            self.assertEqual(next(p for h in state['hosts'] for p in h['plans'] if p['id']==pid)['days'],7)
            response=self.admin.post(f'/update-plan/{pid}',data=dict(base,duration_value='1',duration_unit='months'),headers=headers)
            self.assertEqual((response.json['plan']['months'],response.json['plan']['duration_days']),(1,None))
            response=self.admin.post(f'/update-plan/{pid}',data=dict(base,duration_value='14'),headers=headers)
            self.assertEqual(response.json['plan']['duration_days'],14)
            self.assertEqual(self.admin.get(f'/admin/hosts/{host}/plans').json['items'][0]['duration_days'],14)
            # Invalid values must not destroy the saved period.
            for value in ('0','-1','1.5','text'):
                self.assertEqual(self.admin.post(f'/update-plan/{pid}',data=dict(base,duration_value=value),headers=headers).status_code,400)
            self.assertEqual(db.get_plan_by_id(pid)['duration_days'],14)
            monthly=db.create_plan(host,'Месяц',1,200)
            short=db.create_plan(host,'День',0,10,duration_days=1)
            try:
                self.assertEqual([p['plan_id'] for p in db.get_plans_for_host(host)],[short,pid,monthly])
                self.assertEqual(plan_days(db.get_plan_by_id(monthly)),30)
            finally: db.delete_plan(short);db.delete_plan(monthly)
        finally:
            db.delete_plan(pid)
            with closing(sqlite3.connect(self.path)) as conn,conn:
                conn.execute('DELETE FROM xui_hosts WHERE host_name=?',(host,))

    def test_receipt_is_only_for_the_paid_transaction_owner(self):
        from shop_bot.data_manager import database as db
        headers={'X-WebApp-Token':'local-user-session'}
        with patch('shop_bot.modules.rollypay.order_for',return_value=None):
            db.log_transaction('integration_user',None,'receipt-owner-test',424242,'paid',125,None,None,'Test','{}')
            result=self.web.post('/api/check-payment',json={'payment_id':'receipt-owner-test'},headers=headers)
            self.assertTrue(result.json()['paid'])
            self.assertEqual(result.json()['amount'],125)
            db.log_transaction('another',None,'receipt-other-test',999999,'paid',200,None,None,'Test','{}')
            self.assertEqual(self.web.post('/api/check-payment',json={'payment_id':'receipt-other-test'},headers=headers).status_code,403)
            db.log_transaction('integration_user',None,'receipt-refunded-test',424242,'refunded',125,None,None,'Test','{}')
            self.assertFalse(self.web.post('/api/check-payment',json={'payment_id':'receipt-refunded-test'},headers=headers).json()['paid'])
            self.assertFalse(self.web.post('/api/check-payment',json={'payment_id':'receipt-missing-test'},headers=headers).json()['paid'])

    def test_tool_navigation_has_exact_active_item_and_hides_remnawave(self):
        from html.parser import HTMLParser
        class Navigation(HTMLParser):
            def __init__(self):super().__init__();self.current=[];self.hrefs=[]
            def handle_starttag(self,tag,attrs):
                attrs=dict(attrs)
                if tag=='a':
                    self.hrefs.append(attrs.get('href'))
                    if attrs.get('aria-current')=='page':self.current.append(attrs.get('href'))
        for path in ['/other?tab=promo','/other?tab=logs','/other?tab=broadcast','/monitor']:
            parsed=Navigation();parsed.feed(self.admin.get(path).text)
            self.assertIn(path,parsed.current)
            self.assertNotIn('/premna',parsed.hrefs)

    def test_existing_admin_pages_still_render(self):
        for path in ['/dashboard','/users','/settings','/tariffs','/admin/keys','/monitor','/support','/node','/premna','/notification','/other','/button-constructor','/webapp-design']:
            r=self.admin.get(path)
            if path in ['/notification','/button-constructor'] and r.status_code==404: continue
            with self.subTest(path=path):self.assertEqual(r.status_code,200)

    def test_publish_and_reject_invalid_document(self):
        d=self.admin.get('/webapp-design/document').json['document']
        c=d['draft'];c['colors']['accent']='#ccbbaa'
        r=self.admin.post('/webapp-design/document',json={'action':'publish','config':c,'revision':d['revision']})
        self.assertEqual(r.status_code,200)
        stale=self.admin.post('/webapp-design/document',json={'action':'draft','config':c,'revision':d['revision']})
        self.assertEqual(stale.status_code,409)
        c['colors']['accent']='bad'
        r=self.admin.post('/webapp-design/document',json={'action':'publish','config':c,'revision':r.json['document']['revision']})
        self.assertEqual(r.status_code,422)

    def test_invalid_import_does_not_500(self):
        self.assertEqual(self.admin.post('/webapp-design/import',json=[1]).status_code,400)
        self.assertEqual(self.admin.post('/webapp-design/export',json=[1]).status_code,422)
        self.assertEqual(self.admin.post('/webapp-design/assets',data={'file':(io.BytesIO(b'<script>x</script>'),'bad.png')},content_type='multipart/form-data').status_code,422)

    def test_preview_and_static_are_available(self):
        self.assertEqual(self.admin.get('/webapp-design/preview').status_code,200)
        with self.admin.get('/design-static/webapp.js') as response:
            self.assertEqual(response.status_code,200)
        self.assertEqual(self.web.get('/design-static/webapp.js').status_code,200)

    def test_built_ui_imports_are_present_and_do_not_reload_the_entry(self):
        import re
        from shop_bot.design.rendering import ROOT
        folder=ROOT/'static/ui'
        self.assertTrue((folder/'shop-ui.js').is_file())
        self.assertTrue((folder/'shop-ui.css').is_file())
        for source in folder.rglob('*.js'):
            value=source.read_text(encoding='utf-8')
            for name in re.findall(r'(?:from|import)\s*\(?[\"\'](\.[^\"\']+)[\"\']',value):
                target=(source.parent/name).resolve()
                self.assertTrue(target.is_relative_to(folder.resolve()),name)
                self.assertTrue(target.is_file(),name)
                # The entry has a version query in templates. Importing it back
                # without that query used to instantiate a second React runtime.
                self.assertNotEqual(target,folder.resolve()/'shop-ui.js')

    def test_static_gzip_matches_current_source(self):
        import gzip
        from shop_bot.design.rendering import ROOT,ASSET_VERSION
        expected=(ROOT/'static/webapp.js').read_bytes()
        url='/design-static/webapp.js?v='+ASSET_VERSION
        response=self.admin.get(url,headers={'Accept-Encoding':'gzip'})
        self.assertEqual(response.headers.get('Content-Encoding'),'gzip')
        self.assertEqual(gzip.decompress(response.data),expected)
        response=self.web.get(url,headers={'Accept-Encoding':'gzip'})
        self.assertEqual(response.headers.get('Content-Encoding'),'gzip')
        self.assertEqual(response.content,expected)
        self.assertIn('immutable',response.headers['Cache-Control'])
        self.assertNotIn('Content-Encoding',self.web.get(url,headers={'Accept-Encoding':'gzip;q=0,identity'}).headers)

    def test_public_state_requires_token(self):
        self.assertEqual(self.web.get('/design-api/state').status_code,401)
        r=self.web.get('/design-api/state',headers={'X-WebApp-Token':'local-user-session'})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()['data']['user']['id'],424242)

    def test_identity_cannot_be_forged(self):
        self.assertEqual(self.web.post('/api/support/status',json={'user_id':424243},headers={'X-WebApp-Token':'local-user-session'}).status_code,403)
        self.assertEqual(self.web.post('/api/auth/telegram-direct',json={'user_id':424242}).status_code,401)
        r=self.web.get('/?user_id=424242')
        self.assertEqual(r.status_code,200)
        self.assertNotIn('integration_user',r.text)

    def test_existing_json_body_survives_auth_middleware(self):
        r=self.web.post('/api/support/status',json={'user_id':424242},headers={'X-WebApp-Token':'local-user-session'})
        self.assertEqual(r.status_code,200)
        self.assertTrue(r.json()['ok'])
        r=self.web.post('/api/payment-methods',json={'user_id':424242},headers={'X-WebApp-Token':'local-user-session'})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()['balance'],241)

    def test_verified_miniapp_can_register_first_open(self):
        from shop_bot.data_manager import database
        database.update_setting('telegram_bot_token','test-server-token')
        try:
            with patch('shop_bot.webapp.handlers.validate_telegram_data',return_value={'id':424244,'username':'first_open','first_name':'First'}):
                r=self.web.post('/api/auth/token',json={'init_data':'verified-by-mock'})
            self.assertTrue(r.json()['ok'])
            user=database.get_user_by_auth_token(r.json()['token'])
            self.assertEqual(user['telegram_id'],424244)
        finally: database.update_setting('telegram_bot_token','')

    def test_foreign_key_is_rejected_before_service_call(self):
        r=self.web.post('/api/device-tiers',json={'host_name':'Example','key_id':999999},headers={'X-WebApp-Token':'local-user-session'})
        self.assertEqual(r.status_code,403)

    def test_session_survives_refresh_and_rejects_cross_origin(self):
        self.web.cookies.clear()
        r=self.web.post('/design-api/session',json={'token':'local-user-session'})
        self.assertEqual(r.status_code,200)
        self.assertIn('HttpOnly',r.headers['set-cookie'])
        self.assertIn('SameSite=lax',r.headers['set-cookie'])
        self.assertEqual(r.json()['data']['user']['id'],424242)
        # No localStorage or query token: the document and session restore via cookie.
        self.assertIn('integration_user',self.web.get('/').text)
        self.assertEqual(self.web.get('/design-api/session').json()['token'],'local-user-session')
        self.assertEqual(self.web.post('/design-api/session',json={'token':'local-user-session'},headers={'Origin':'https://attacker.invalid'}).status_code,403)
        self.assertEqual(self.web.delete('/design-api/session').status_code,200)
        self.assertEqual(self.web.get('/design-api/session').status_code,401)
        self.web.cookies.clear()

    def test_verified_telegram_signin_establishes_cookie_in_one_request(self):
        from shop_bot.data_manager import database
        database.update_setting('telegram_bot_token','test-server-token')
        try:
            with patch('shop_bot.webapp.handlers.validate_telegram_data',return_value={'id':424245,'username':'miniapp_user'}):
                r=self.web.post('/design-api/session',json={'init_data':'verified-by-mock'})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()['data']['user']['id'],424245)
            self.assertIn('shopbot_session',r.cookies)
        finally:
            database.update_setting('telegram_bot_token','');self.web.cookies.clear()

    def test_state_does_not_wait_for_vpn_network(self):
        import asyncio
        from shop_bot.design import public
        async def check():
            key={'key_id':123,'expiry_date':'2099-01-01 00:00:00','created_at':'2026-01-01 00:00:00','host_name':'offline-host'}
            started=asyncio.Event();release=asyncio.Event()
            async def delayed(*args):
                started.set();await release.wait()
            with patch('shop_bot.data_manager.remnawave_repository.get_user_keys',return_value=[key]),patch('shop_bot.webapp.handlers._apply_live_key_stats',side_effect=delayed):
                state=await asyncio.wait_for(public.state_for(424242),timeout=.5)
                self.assertTrue(state['authenticated'])
                await asyncio.wait_for(started.wait(),timeout=.5)
                self.assertFalse(release.is_set())
                task=public._stats_tasks[424242];release.set();await task
            public._stats.pop(424242,None)
        asyncio.run(check())

    def test_legacy_title_and_unified_settings_share_publication(self):
        r=self.admin.post('/other/webapp/save',data={'title':'Luna VPN','domen':'app.example.com','enable':'true','theme':'onyx','logo':'','icon':''})
        self.assertEqual(r.status_code,200)
        d=self.admin.get('/webapp-design/document').json['document']
        self.assertEqual(d['published']['brand']['title'],'Luna VPN')
        self.assertEqual(d['draft']['brand']['title'],'Luna VPN')
        runtime={'enabled':True,'domain':'new.example.com','fullscreen':True}
        d['draft']['brand']['title']='Custom client'
        r=self.admin.post('/webapp-design/document',json={'action':'publish','config':d['draft'],'runtime':runtime,'revision':d['revision']})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json['document']['runtime'],runtime)
        from shop_bot.data_manager import database
        self.assertEqual(database.get_webapp_settings()['webapp_title'],'Custom client')
        self.assertEqual(self.admin.get('/other?tab=webapp').status_code,302)

    def test_real_signed_telegram_data_logs_in_and_reloads(self):
        import hashlib,hmac,json,time
        from urllib.parse import urlencode
        from shop_bot.data_manager import database
        secret='isolated-telegram-signing-test'
        database.update_setting('telegram_bot_token',secret)
        values={'auth_date':str(int(time.time())),'query_id':'isolated-test','user':json.dumps({'id':424248,'username':'signed_user','first_name':'Signed'},separators=(',',':'))}
        check='\n'.join(f'{k}={v}' for k,v in sorted(values.items()))
        key=hmac.new(b'WebAppData',secret.encode(),hashlib.sha256).digest()
        values['hash']=hmac.new(key,check.encode(),hashlib.sha256).hexdigest()
        try:
            self.web.cookies.clear()
            r=self.web.post('/design-api/session',json={'init_data':urlencode(values)})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()['data']['user']['id'],424248)
            self.assertIn('signed_user',self.web.get('/').text)
            values['user']=json.dumps({'id':424249})
            self.assertEqual(self.web.post('/design-api/session',json={'init_data':urlencode(values)}).status_code,401)
            self.assertEqual(self.web.post('/design-api/session',json={'init_data':[1]}).status_code,400)
        finally: database.update_setting('telegram_bot_token','');self.web.cookies.clear()

    def test_disabled_webapp_cannot_open_or_authenticate(self):
        from shop_bot.data_manager import database
        database.update_webapp_settings(webapp_enable=0)
        try:
            self.assertEqual(self.web.get('/').status_code,403)
            self.assertEqual(self.web.post('/design-api/session',json={'token':'local-user-session'}).status_code,403)
        finally: database.update_webapp_settings(webapp_enable=1)

if __name__=='__main__':unittest.main()
