from pathlib import Path
import hashlib
import json
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT=Path(__file__).resolve().parent
ASSET_VERSION=hashlib.sha256(b''.join(p.read_bytes() for p in sorted((ROOT/'static').rglob('*')) if p.is_file())).hexdigest()[:12]
_env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=select_autoescape(['html']))

def json_script(value):
    return json.dumps(value,ensure_ascii=False,default=str).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026').replace('\u2028','\\u2028').replace('\u2029','\\u2029')

def render_webapp(config,data=None,preview=False,fullscreen=False):
    from .schema import ICON_PATHS
    return _env.get_template('webapp.html').render(bootstrap=json_script({'config':config,'data':data or {},'preview':preview,'icons':ICON_PATHS,'version':ASSET_VERSION,'fullscreen':fullscreen}),version=ASSET_VERSION,title=config['brand']['title'])

def preview_data():
    return {'user':{'id':0,'username':'preview','name':'Предпросмотр','balance':241,'spent':547,'referrals':1,'referral_earned':30},'keys':[
        {'id':1,'name':'PREMIUM #1','expires':'21 ноября','days_left':10,'devices':'2 / 5','traffic':'33,5 КБ / ∞','is_active':True,'url':'','host':'PREMIUM'},
        {'id':2,'name':'Бесплатный VPN #2','expires':'23 февраля','days_left':3390,'devices':'1 / 5','traffic':'0 Б / ∞','is_active':True,'url':'','host':'Бесплатный VPN'},
        {'id':3,'name':'PREMIUM #3','expires':'10 ноября','days_left':0,'devices':'1 / 2','traffic':'0 Б / ∞','is_active':False,'url':'','host':'PREMIUM'}],
        'hosts':[{'name':'PREMIUM','description':'[25 Гбит/с]\nЛучший обход белых списков и глушилок\nОдин ключ сразу на 5 устройств\nHysteria2 и VLESS · REALITY','plans':[{'id':1,'name':'На 30 дней','days':30,'price':242},{'id':2,'name':'На 90 дней','days':90,'price':690}]}],
        'servers':[],'authenticated':True,'min_price':242,'referral_url':'','support_url':'','offers_preview':True}
