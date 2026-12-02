"""New WebApp adapter. Reuses the existing purchase and support services."""

import asyncio
from copy import deepcopy
import time
import mimetypes
from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from .rendering import ROOT, render_webapp
from . import store

SESSION_COOKIE='shopbot_session'
_stats={}
_stats_tasks={}

class DesignStaticFiles(StaticFiles):
    async def get_response(self,path,scope):
        request=Request(scope)
        candidate=(ROOT/'static'/(path+'.gz')).resolve()
        encodings=request.headers.get('accept-encoding','').lower().replace(' ','').split(',')
        accepts_gzip=any(e=='gzip' or (e.startswith('gzip;q=') and e[7:] not in {'0','0.0','0.00','0.000'}) for e in encodings)
        compressed=accepts_gzip and candidate.is_relative_to((ROOT/'static').resolve()) and candidate.is_file()
        response=await super().get_response(path+'.gz' if compressed else path,scope)
        if compressed:
            response.headers['Content-Encoding']='gzip'
            response.headers['Content-Type']=mimetypes.guess_type(path)[0] or 'application/octet-stream'
        response.headers['Vary']='Accept-Encoding'
        from .rendering import ASSET_VERSION
        response.headers['Cache-Control']='public, max-age=31536000, immutable' if request.query_params.get('v')==ASSET_VERSION else 'public, max-age=3600'
        return response

def session_token(request):
    return request.headers.get('X-WebApp-Token') or request.cookies.get(SESSION_COOKIE,'')

def set_session(response,request,token):
    response.set_cookie(SESSION_COOKIE,token,max_age=30*24*3600,httponly=True,
                        secure=request.url.hostname not in {'127.0.0.1','localhost','testserver'},samesite='lax',path='/')
    return response

def schedule_stats(user_id,keys):
    """Never hold up authentication or the first screen on a remote VPN API."""
    fingerprint=tuple((k.get('key_id'),k.get('expiry_date'),k.get('host_name'),k.get('remnawave_user_uuid')) for k in keys)
    cached=_stats.get(user_id)
    if cached and cached['fingerprint']==fingerprint:
        values=cached['keys']
        for key in keys:
            key.update(values.get(key.get('key_id'),{}))
    if not keys or user_id in _stats_tasks or (cached and cached['fingerprint']==fingerprint and time.monotonic()-cached['at']<45): return
    if len(_stats_tasks)>=16: return
    async def load():
        from shop_bot.webapp.handlers import _apply_live_key_stats
        from shop_bot.data_manager import remnawave_repository as db
        try:
            fresh=deepcopy(keys)
            await asyncio.wait_for(_apply_live_key_stats(fresh,db.get_msk_time().replace(tzinfo=None)),timeout=5)
            fields={'used_bytes','limit_bytes','limit_ips','used_ips','email','key_email','traffic_used','used_traffic','devices_count'}
            _stats[user_id]={'at':time.monotonic(),'fingerprint':fingerprint,'keys':{k['key_id']:{f:k[f] for f in fields if f in k} for k in fresh}}
            if len(_stats)>512: _stats.pop(next(iter(_stats)))
        except (Exception,asyncio.CancelledError): pass
        finally: _stats_tasks.pop(user_id,None)
    _stats_tasks[user_id]=asyncio.create_task(load())

def enabled():
    from shop_bot.data_manager import database as db
    return db.get_webapp_settings().get('webapp_theme')=='onyx'

def available():
    from shop_bot.data_manager import database as db
    return bool(db.get_webapp_settings().get('webapp_enable'))

def login_response():
    if not available(): return HTMLResponse('WebApp отключён',status_code=403,headers={'Cache-Control':'no-store'})
    from shop_bot.data_manager import database
    return HTMLResponse(render_webapp(store.get_published(),{'authenticated':False},fullscreen=bool(database.get_webapp_settings().get('tg_fullscreen'))),headers={'Cache-Control':'no-store'})

async def state_for(user_id):
    from shop_bot.data_manager import remnawave_repository as db
    from shop_bot.webapp.handlers import _get_subscription_data, calculate_webapp_price
    user=db.get_user(user_id)
    if not user or user.get('is_banned'): return None
    keys=db.get_user_keys(user_id) or []
    schedule_stats(user_id,keys)
    subscriptions=_get_subscription_data(keys)
    hosts=[];prices=[]
    for host in db.get_all_hosts(visible_only=True):
        plans=[]
        for plan in db.get_plans_for_host(host['host_name']):
            if not plan.get('is_active'): continue
            price=calculate_webapp_price(float(plan.get('price') or 0),user_id)
            days=int(plan.get('duration_days') or 0) or int(plan.get('months') or 1)*30
            plans.append({'id':plan['plan_id'],'name':plan.get('plan_name') or plan.get('name') or f'{days} дней','days':days,'price':price})
            prices.append(price)
        if plans: hosts.append({'name':host['host_name'],'description':host.get('description') or '', 'plans':plans,'device_mode':host.get('device_mode') or 'fixed'})
    bot=db.get_setting('telegram_bot_username') or ''
    support=db.get_setting('support_user') or db.get_setting('support_bot_username') or ''
    if support and not support.startswith('https://'): support='https://t.me/'+support.lstrip('@')
    servers=[]
    return {'authenticated':True,'user':{'id':user_id,'name':user.get('first_name') or user.get('username') or '', 'username':user.get('username') or '', 'balance':float(user.get('balance') or 0),'spent':float(user.get('total_spent') or 0),'referrals':db.get_referral_count(user_id),'referral_earned':float(user.get('referral_balance_all') or 0)},'keys':subscriptions,'hosts':hosts,'servers':servers, 'min_price':min(prices) if prices else 0,'referral_url':f'https://t.me/{bot}?start=ref_{user_id}' if bot else '', 'support_url':support,'bot_url':f'https://t.me/{bot}' if bot else '','terms_url':db.get_setting('terms_url') or '', 'privacy_url':db.get_setting('privacy_url') or ''}

async def main_response(user_id):
    if not available(): return HTMLResponse('WebApp отключён',status_code=403,headers={'Cache-Control':'no-store'})
    state=await state_for(user_id)
    if not state: return login_response()
    from shop_bot.data_manager import database
    return HTMLResponse(render_webapp(store.get_published(),state,fullscreen=bool(database.get_webapp_settings().get('tg_fullscreen'))),headers={'Cache-Control':'no-store'})

def install(app):
    app.mount('/design-static',DesignStaticFiles(directory=ROOT/'static'),name='design-static')

    @app.api_route('/design-api/session',methods=['GET','POST','DELETE'])
    async def design_session(request:Request):
        from shop_bot.data_manager import database as db
        token=session_token(request)
        if request.method in {'POST','DELETE'}:
            # A cookie never authorizes a cross-origin mutation.
            origin=request.headers.get('origin')
            from urllib.parse import urlsplit
            if origin and (urlsplit(origin).netloc!=request.headers.get('host') or urlsplit(origin).scheme not in {'https','http'}):
                return JSONResponse({'ok':False,'error':'Нет доступа'},status_code=403)
        if request.method=='DELETE':
            response=JSONResponse({'ok':True},headers={'Cache-Control':'no-store'})
            response.delete_cookie(SESSION_COOKIE,path='/')
            return response
        if request.method=='POST':
            try: payload=await request.json()
            except ValueError: return JSONResponse({'ok':False,'error':'Неверный запрос'},status_code=400)
            if not isinstance(payload,dict): return JSONResponse({'ok':False,'error':'Неверный запрос'},status_code=400)
            if payload.get('init_data'):
                if not isinstance(payload['init_data'],str) or len(payload['init_data'])>16384:
                    return JSONResponse({'ok':False,'error':'Неверные данные Telegram'},status_code=400)
                from shop_bot.webapp.handlers import api_create_token, TokenRequest
                result=await api_create_token(TokenRequest(init_data=payload['init_data']))
                if not result.get('ok'): return JSONResponse(result,status_code=401)
                token=result['token']
            else: token=payload.get('token','')
        user=db.get_user_by_auth_token(token) if isinstance(token,str) and 0<len(token)<=128 else None
        if not user or user.get('is_banned'): return JSONResponse({'ok':False,'error':'Требуется вход'},status_code=401)
        response=JSONResponse({'ok':True,'token':token,'data':await state_for(user['telegram_id']),'config':store.get_published()},headers={'Cache-Control':'no-store'})
        return set_session(response,request,token)

    @app.get('/design-api/stats')
    async def design_stats(request:Request):
        user=request.state.design_user
        task=_stats_tasks.get(user['telegram_id'])
        if task:
            try: await asyncio.wait_for(asyncio.shield(task),timeout=5.2)
            except (Exception,asyncio.CancelledError): pass
        state=await state_for(user['telegram_id'])
        return JSONResponse({'ok':True,'keys':state['keys'] if state else []},headers={'Cache-Control':'no-store'})

    @app.get('/design-assets/{identity}')
    async def public_asset(identity:str):
        asset=store.get_asset(identity)
        if not asset: return Response(status_code=404)
        return Response(asset[1],media_type=asset[0],headers={'Cache-Control':'public, max-age=31536000, immutable','X-Content-Type-Options':'nosniff'})

    @app.get('/design-api/state')
    async def design_state(request:Request):
        user=getattr(request.state,'design_user',None)
        if not user: return JSONResponse({'ok':False,'error':'Требуется вход'},status_code=401)
        return JSONResponse({'ok':True,'data':await state_for(user['telegram_id']),'config':store.get_published()},headers={'Cache-Control':'no-store'})

    public_auth={'/api/auth/token','/api/auth/subscription','/api/auth/request-token','/api/auth/email/register','/api/auth/email/login','/api/auth/email/reset/request','/api/auth/email/reset/check','/api/auth/email/reset/verify'}
    @app.middleware('http')
    async def design_auth(request,call_next):
        path=request.url.path
        if path.startswith(('/api/','/design-api/')) and enabled() and not available():
            return JSONResponse({'ok':False,'error':'WebApp отключён'},status_code=403)
        if path=='/design-api/session': return await call_next(request)
        if not path.startswith(('/api/','/design-api/')) or not enabled(): return await call_next(request)
        if path in public_auth or path.startswith('/api/auth/check-token/'): return await call_next(request)
        from shop_bot.data_manager import database as db
        token=request.headers.get('X-WebApp-Token','')
        user=db.get_user_by_auth_token(token) if token and len(token)<=128 else None
        if not user or user.get('is_banned'): return JSONResponse({'ok':False,'error':'Сессия истекла. Войдите снова.'},status_code=401)
        request.state.design_user=user
        if request.method=='POST':
            try: body=await request.json()
            except (ValueError,UnicodeDecodeError): return JSONResponse({'ok':False,'error':'Неверный запрос'},status_code=400)
            if isinstance(body,dict):
                if 'user_id' in body and body['user_id']!=user['telegram_id']: return JSONResponse({'ok':False,'error':'Нет доступа'},status_code=403)
                if body.get('key_id') is not None:
                    key=db.get_key_by_id(body['key_id'])
                    if not key or key.get('user_id')!=user['telegram_id']: return JSONResponse({'ok':False,'error':'Ключ не найден'},status_code=403)
        if request.query_params.get('user_id') and str(user['telegram_id'])!=request.query_params['user_id']: return JSONResponse({'ok':False,'error':'Нет доступа'},status_code=403)
        return await call_next(request)
