"""Versioned, validated design documents; no executable user CSS or JavaScript."""

from copy import deepcopy
from pathlib import Path
import json
import math
import re
from urllib.parse import urlsplit

PRESETS = [
    ("onyx", "Onyx", "dark", "#8060ff", "#22d3ee", "#09090b", "#19191c"),
    ("neon", "Неон", "dark", "#ec399e", "#10d6ed", "#110616", "#211025"),
    ("matrix", "Матрица", "dark", "#21db82", "#acff3c", "#06110b", "#112319"),
    ("depth", "Глубина", "dark", "#3987ff", "#19c9df", "#070e1b", "#121e30"),
    ("sunset", "Закат", "dark", "#ff753e", "#ff408e", "#14090e", "#29131c"),
    ("gold", "Золото", "dark", "#f5bd45", "#ff8c38", "#151008", "#282116"),
    ("graphite", "Графит", "dark", "#e5e7eb", "#9ca3af", "#0a0a0b", "#1b1b1f"),
    ("ruby", "Рубин", "dark", "#ff423e", "#ff6e17", "#150909", "#291414"),
    ("paper", "Бумага", "light", "#ff6339", "#ffb21a", "#f5f0e8", "#fffdf8"),
    ("arctic", "Арктика", "light", "#2572ed", "#09b2c8", "#eef5fc", "#ffffff"),
    ("sakura", "Сакура", "light", "#e7438d", "#ad4ee7", "#fceaf3", "#fff8fc"),
    ("mint", "Мята", "light", "#10aa88", "#13b6ac", "#e8f7f0", "#fcfffd"),
    ("lavender", "Лаванда", "light", "#8855ff", "#eb42a4", "#f2edfc", "#ffffff"),
    ("minimal", "Минимал", "light", "#171717", "#555555", "#f5f5f5", "#ffffff"),
]
ICON_PATHS = {
    "home": "M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z",
    "key": "M14 3a7 7 0 0 0-6.7 9L2 17v5h5v-3h3l3-3a7 7 0 1 0 1-13Zm3 5h.01",
    "card": "M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1ZM3 8v3h18V8ZM6 15h5v2H6Z",
    "chat": "M21 11a9 9 0 0 1-9 9H4l-3 2 2-6a9 9 0 1 1 18-5ZM7 11h.01M12 11h.01M17 11h.01",
    "profile": "M20 21v-2a6 6 0 0 0-6-6h-4a6 6 0 0 0-6 6v2M16 6a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
    "rocket": "M14 3c4-2 7-1 7-1s1 4-2 8l-7 7-5-5ZM7 12l-4 1-1-4 6-3M12 17l-1 5 5-2 2-7M5 17l-3 5 5-3M15 7h.01",
    "refresh": "M20 7v5h-5M4 17v-5h5M5 7a8 8 0 0 1 13-2l2 2M4 17l2 2a8 8 0 0 0 13-2",
    "devices": "M2 4h15v12H2ZM7 20h5M9 16v4M19 9h4v12h-7v-4",
    "headphones": "M3 14v-3a9 9 0 0 1 18 0v8l-4 2M3 12h4v8H3ZM17 12h4v8h-4Z",
    "shield": "M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6ZM8 12l3 3 5-6",
    "wallet": "M3 5h16v15H3ZM3 5V3h14v2M15 10h7v6h-7ZM18 13h.01",
    "gift": "M3 9h18v12H3ZM2 5h20v4H2ZM12 5v16M12 5C3 6 5-3 9 1ZM12 5c9 1 7-8 3-4Z",
    "link": "m10 13 4-4M8 16l-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0M16 8l2-2a4 4 0 0 1 6 6l-5 5a4 4 0 0 1-6 0",
    "send": "m22 2-7 20-4-9-9-4ZM22 2 11 13",
    "image": "M3 3h18v18H3ZM3 16l6-6 6 6 3-3 3 3M17 7h.01",
    "server": "M3 3h18v7H3ZM3 14h18v7H3ZM6 6h.01M6 17h.01M10 6h8M10 17h8",
    "flame": "M12 2c3 5-2 6 2 10 2-1 3-3 3-3 8 9 2 14-5 14S0 15 7 8c0 4 2 4 2 4-1-5 3-10 3-10Z",
    "bolt": "m14 1-11 13h8l-1 9 11-14h-8Z",
    "wheel": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 2v7M22 12h-7M12 22v-7M2 12h7M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z",
    "settings": "M4 7h16M4 17h16M8 3v8M16 13v8M12 3v18",
    "grid": "M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z",
    "layers": "m12 2 11 6-11 6L1 8ZM2 13l10 6 10-6M2 18l10 6 10-6",
    "text": "M3 4h18M12 4v17M7 21h10",
    "moon": "M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z",
    "sun": "M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 1v2M12 21v2M1 12h2M21 12h2M4 4l2 2M18 18l2 2M4 20l2-2M18 6l2-2",
    "arrow": "m9 5 7 7-7 7",
    "plus": "M12 4v16M4 12h16",
    "check": "m5 12 4 4L19 6",
    "close": "m5 5 14 14M19 5 5 19",
    "copy": "M9 9h12v12H9ZM5 15H2V2h13v3",
    "download": "M12 2v13m-5-5 5 5 5-5M3 17v5h18v-5",
    "edit": "m3 16 13-13 5 5L8 21H3ZM13 6l5 5",
    "logout": "M9 3H3v18h6M9 12h13m-5-5 5 5-5 5",
    "clock": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 5v7l4 2",
    "info": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 11v6M12 7h.01",
}
TEXTS = {
    "greeting": "ПРИВЕТ,", "balance": "Баланс", "spent": "Потрачено", "topup": "Пополнить",
    "keys": "Ключи", "key_unit": "ключа", "active": "активны", "expired": "истекли", "ended": "закончился",
    "connect": "Подключить устройство", "connect_description": "Установите приложение и добавьте подписку — пара нажатий",
    "buy": "Купить ключ", "renew": "Продлить", "devices": "Устройства", "devices_description": "Подключённые устройства",
    "support": "Поддержка", "support_description": "Ответим в чате", "server_status": "Статус серверов",
    "security": "Шифрование трафика и обход блокировок", "wheel": "Колесо", "home": "Главная", "plans": "Тарифы",
    "help": "Помощь", "profile": "Профиль", "new_key": "Новый ключ",
    "new_key_description": "Отдельный ключ со своим сроком и устройствами. Продлить существующий можно на его экране.",
    "no_keys": "Ключей пока нет", "no_keys_description": "Выберите тариф, чтобы подключить первое устройство.",
    "no_plans": "Тарифы скоро появятся", "no_plans_description": "Мы готовим предложения. Загляните чуть позже.",
    "choose_term": "Выбрать срок", "get_key": "Получить ключ", "from": "от", "per_month": "₽/мес", "days": "дней",
    "support_intro": "Опишите проблему — ответим здесь же, а бот пришлёт уведомление.", "new_ticket": "Новое обращение",
    "no_tickets": "Обращений пока нет", "no_tickets_description": "Если что-то не работает — напишите, поможем подключиться.",
    "invite": "Приглашайте друзей", "invite_description": "Делитесь своей ссылкой и получайте бонусы по условиям сервиса.",
    "referral_earned": "Реферальный доход", "referral_count": "Приглашено друзей", "share": "Telegram", "copy_link": "Ссылка",
    "subscriptions": "Управление подписками", "subscriptions_description": "Срок действия и продление",
    "tickets_description": "Тикеты прямо в приложении", "servers_description": "Доступность и состояние",
    "wallpapers": "Живые обои", "wallpapers_off": "Выключены", "wallpapers_on": "Включены",
    "connection": "Подключение", "install": "Установить", "import": "Добавить подписку", "copy_subscription": "Скопировать ссылку",
    "traffic": "Трафик", "remaining": "Осталось", "unlimited": "Безлимит", "payment": "Способ оплаты",
    "pay": "Оплатить", "payment_check": "Проверить оплату", "promo": "Промокод", "apply": "Применить",
    "login_title": "Добро пожаловать", "login_description": "Управляйте VPN, подписками и устройствами в одном месте.",
    "login_telegram": "Войти через Telegram", "login_email": "Войти по почте", "register": "Создать аккаунт",
    "logout": "Выйти", "cancel": "Отмена", "save": "Сохранить", "send_message": "Отправить",
    "message_placeholder": "Ваше сообщение…", "error": "Не удалось выполнить запрос. Попробуйте ещё раз.",
    "copied": "Ссылка скопирована", "loading": "Загрузка…", "refresh": "Обновить", "empty_devices": "Устройств пока нет",
}
TEXTS.update({'server_count': 'серверов', 'server_details': 'Посмотреть доступные локации', 'until': 'до', 'device_short': 'устр.', 'external_support': 'Написать в Telegram', 'terms': 'Условия', 'privacy': 'Конфиденциальность', 'close': 'Закрыть', 'recommended': 'Рекомендуем', 'no_apps': 'Для этой платформы приложения пока не добавлены.', 'rename': 'Название ключа', 'unpin': 'Открепить', 'pin': 'Закрепить', 'base_tier': 'Базовый лимит', 'no_payments': 'Способы оплаты пока не настроены. Обратитесь в поддержку.', 'payment_success': 'Оплата подтверждена', 'invoice_created': 'Счёт создан. Завершите оплату и вернитесь сюда.', 'delete': 'Удалить', 'ticket_open': 'Открытое обращение', 'close_ticket': 'Закрыть обращение', 'email_label': 'Email', 'password': 'Пароль', 'forgot_password': 'Забыли пароль?', 'no_link': 'Ссылка пока недоступна', 'telegram_confirm': 'Подтвердите вход в Telegram-боте, затем вернитесь в приложение.', 'open_telegram': 'Открыть Telegram', 'auth_timeout': 'Время ожидания истекло. Повторите вход.', 'preview_action': 'Предпросмотр: действие доступно в опубликованном WebApp', 'renew_unavailable': 'Тариф для продления пока недоступен. Обратитесь в поддержку.', 'promo_applied': 'Промокод применён', 'payment_pending': 'Оплата ещё не поступила', 'ticket_subject': 'Тема обращения', 'server_available': 'Локация в списке подключений', 'servers_empty': 'Локации пока не добавлены', 'servers_empty_description': 'Список появится после настройки серверов.', 'topup_bot_description': 'Пополните баланс через меню Telegram-бота. Средства появятся здесь после подтверждения платежа.', 'reset_password': 'Восстановление пароля', 'request_code': 'Получить код', 'reset_instructions': 'Введите полученный код и новый пароль.', 'confirmation_code': 'Код подтверждения', 'new_password': 'Новый пароль', 'password_updated': 'Пароль обновлён. Теперь можно войти.', 'day_short': 'д.'})

TEXTS.update(json.loads(Path(__file__).with_name('ui_texts.json').read_text(encoding='utf-8')))

BLOCKS = [
    ("brand", "Логотип и приветствие"), ("balance", "Баланс"), ("keys", "Сводка ключей"),
    ("connect", "Подключение устройства"), ("offer", "Промопредложение"), ("servers", "Статус серверов"),
    ("actions", "Быстрые действия"), ("security", "Подпись безопасности"),
]
ICON_SLOTS = {"home":"home", "keys":"key", "plans":"card", "help":"chat", "profile":"profile", "buy":"rocket", "renew":"refresh", "devices":"devices", "support":"headphones", "servers":"shield", "balance":"wallet", "invite":"gift", "wallpapers":"image", "connect":"bolt", "wheel":"wheel"}

def default_config(legacy=None):
    legacy = legacy or {}
    return {
        "schema_version": 1, "preset": "graphite", "mode": "dark",
        "brand": {"title": legacy.get("webapp_title") or "Remnawave Control", "logo": legacy.get("webapp_logo") or "", "icon": legacy.get("webapp_icon") or "", "subtitle": "ЗАЩИЩЁННОЕ ПОДКЛЮЧЕНИЕ", "logo_text": ""},
        "colors": {"accent":"#e5e7eb", "secondary":"#9ca3af", "background":"#0a0a0b", "surface":"#1b1b1f", "text":"#f3f2fa", "muted":"#92929d", "border":"#343437", "success":"#39d68a", "danger":"#ff6877", "offer_start":"#f62f87", "offer_end":"#ce42d9"},
        "style": {"radius":22, "font_size":14, "font":"inter", "card_opacity":72, "border_opacity":72, "nav_opacity":85, "max_width":440, "spacing":12, "blur":16},
        "background": {"type":"spheres", "color":"#0a0a0b", "image":"", "image_opacity":30, "grid":True, "grid_size":44, "grid_opacity":5, "spheres":True, "sphere_opacity":24, "particles":False},
        "motion": {"enabled":True, "speed":1.0, "intensity":1.0, "ambient":True, "icon_trigger":"always", "page_transition":"slide"},
        "texts": deepcopy(TEXTS),
        "blocks": [{"id":key,"enabled":key!="offer"} for key,_ in BLOCKS],
        "navigation": [{"id":key,"enabled":True,"label":TEXTS[key]} for key in ["home","keys","plans","help","profile"]],
        "icons": {slot:{"name":name,"color":"", "effect":"spin" if slot in {"renew","wheel"} else "float", "speed":2.4, "stroke":2.2, "size":23, "background":True, "fill":slot in {"home","keys","plans","help"}} for slot,name in ICON_SLOTS.items()},
        "custom_icons": [],
        "apps": [
            {"id":"happ","name":"Happ","platforms":["ios","android","windows","macos"],"enabled":True,"recommended":True,"url":"https://www.happ.su/main","scheme":"happ://add/{url}","description":"Импорт подписки одним нажатием","icon":"bolt"},
            {"id":"hiddify","name":"Hiddify","platforms":["ios","android","windows","macos"],"enabled":True,"recommended":False,"url":"https://hiddify.com/","scheme":"hiddify://import/{url}","description":"Открытый клиент для всех устройств","icon":"shield"},
        ],
        "headings": {"connection_title":"Подключение", "connection_description":"Выберите устройство и удобное приложение.", "key_title":"Ваша подписка", "profile_title":"Профиль", "help_title":"Поддержка", "plans_title":"Новый ключ", "servers_title":"Статус серверов"},
        "offer": {"title":"Специальное предложение", "description":"Выберите подходящий тариф", "badge":"ГОРЯЧЕЕ ПРЕДЛОЖЕНИЕ", "button":"Посмотреть", "plan_id":0, "ends_at":"", "price":"", "old_price":"", "discount":""},
        "links": {"support":"", "terms":"", "privacy":"", "wheel":""},
    }

def _merge(base, value, path=""):
    if isinstance(base, dict):
        if not isinstance(value, dict): raise ValueError(f"{path}: ожидается объект")
        unknown=set(value)-set(base)
        if unknown: raise ValueError(f"{path}: неизвестные настройки: {', '.join(sorted(unknown))}")
        return {k:_merge(v,value[k],f"{path}.{k}") if k in value else deepcopy(v) for k,v in base.items()}
    if isinstance(base, bool):
        if type(value) is not bool: raise ValueError(f"{path}: ожидается переключатель")
    elif isinstance(base, (int,float)):
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value): raise ValueError(f"{path}: ожидается число")
    elif isinstance(base,str):
        if not isinstance(value,str) or len(value)>4000: raise ValueError(f"{path}: слишком длинный или неверный текст")
        if '\x00' in value: raise ValueError(f"{path}: недопустимый символ")
    elif isinstance(base,list):
        if not isinstance(value,list) or len(value)>60: raise ValueError(f"{path}: неверный список")
    return deepcopy(value)

def _url(value, path, schemes=("https",), asset=False, template=False):
    if not isinstance(value,str): raise ValueError(f"{path}: ожидается ссылка")
    if not value: return
    if asset and re.fullmatch(r"/design-assets/[a-f0-9]{32}",value): return
    parsed=urlsplit(value)
    if parsed.scheme not in schemes or (parsed.scheme in {"http","https"} and not parsed.hostname) or parsed.username or parsed.password or any(c in value for c in ['\n','\r','<','>','"']):
        raise ValueError(f"{path}: недопустимая ссылка")
    if template and value.count('{url}')+value.count('{encoded_url}')!=1: raise ValueError(f"{path}: используйте {{url}} или {{encoded_url}} ровно один раз")

def validate_config(value):
    if not isinstance(value,dict) or len(json.dumps(value,ensure_ascii=False).encode())>160000: raise ValueError("Настройки слишком большие или имеют неверный формат")
    result=_merge(default_config(),value)
    if result['schema_version']!=1: raise ValueError('Эта версия оформления не поддерживается')
    if result['preset'] not in {p[0] for p in PRESETS} or result['mode'] not in {'dark','light'}: raise ValueError('Неизвестная тема')
    for key,color in result['colors'].items():
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',color): raise ValueError(f'colors.{key}: используйте цвет #RRGGBB')
    bg=result['background']
    if bg['type'] not in {'solid','spheres','gradient','image','topo'}: raise ValueError('Неизвестный тип фона')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}',bg['color']): raise ValueError('Неверный цвет фона')
    _url(bg['image'],'Фон',asset=True)
    for key in ['logo','icon']: _url(result['brand'][key],key,asset=True)
    for key,value in result['links'].items(): _url(value,key,schemes=('https','tg'))
    limits={'radius':(0,40),'font_size':(12,20),'card_opacity':(10,100),'border_opacity':(0,100),'nav_opacity':(20,100),'max_width':(320,800),'spacing':(6,28),'blur':(0,24)}
    for key,(low,high) in limits.items():
        if not low<=result['style'][key]<=high: raise ValueError(f'style.{key}: диапазон {low}–{high}')
    if result['style']['font'] not in {'system','inter','rounded','serif','mono','manrope','montserrat','rubik','nunito','raleway','oswald','roboto','opensans','sourceserif','robotomono'}: raise ValueError('Неизвестный шрифт')
    for key in ['image_opacity','grid_opacity','sphere_opacity']:
        if not 0<=bg[key]<=100: raise ValueError(f'background.{key}: диапазон 0–100')
    if not 16<=bg['grid_size']<=120: raise ValueError('Размер сетки: 16–120')
    motion=result['motion']
    if not .25<=motion['speed']<=3 or not 0<=motion['intensity']<=2: raise ValueError('Неверные параметры анимации')
    if motion['icon_trigger'] not in {'hover','always','off'} or motion['page_transition'] not in {'slide','fade','none'}: raise ValueError('Неизвестный режим анимации')
    for name,allowed in [('blocks',{b[0] for b in BLOCKS}),('navigation',{'home','keys','plans','help','profile'})]:
        rows=result[name]; ids=[]
        for row in rows:
            shape={'id':'','enabled':True,**({'label':''} if name=='navigation' else {})}
            normalized=_merge(shape,row,name)
            if normalized['id'] not in allowed: raise ValueError(f'{name}: неизвестный блок')
            ids.append(normalized['id'])
        if len(ids)!=len(set(ids)) or set(ids)!=allowed: raise ValueError(f'{name}: состав блоков должен сохраняться')
    if not next(n for n in result['navigation'] if n['id']=='home')['enabled']: raise ValueError('Главную страницу нельзя скрыть')
    custom_names=set()
    for item in result['custom_icons']:
        if not isinstance(item,dict) or set(item)!={'id','label','path'}: raise ValueError('Неверный формат своей иконки')
        if not isinstance(item['id'],str) or not re.fullmatch(r'custom_[a-z0-9_]{1,32}',item['id']) or item['id'] in custom_names: raise ValueError('Неверный идентификатор иконки')
        if not isinstance(item['label'],str) or len(item['label'])>80: raise ValueError('Слишком длинное имя иконки')
        if not isinstance(item['path'],str) or len(item['path'])>6000 or not re.fullmatch(r'[MmLlHhVvCcSsQqTtAaZz0-9., +eE\-]+',item['path']): raise ValueError('Иконка должна содержать только безопасные SVG path-команды')
        custom_names.add(item['id'])
    names=set(ICON_PATHS)|custom_names
    effects={'none','float','spin','pulse','draw','shake','bounce'}
    for slot,item in result['icons'].items():
        if item['name'] not in names or item['effect'] not in effects: raise ValueError(f'Неизвестная иконка или эффект: {slot}')
        if item['color'] and not re.fullmatch(r'#[0-9a-fA-F]{6}',item['color']): raise ValueError(f'Неверный цвет иконки: {slot}')
        if not .4<=item['speed']<=12 or not 1<=item['stroke']<=4 or not 16<=item['size']<=40: raise ValueError(f'Неверные размеры или скорость иконки: {slot}')
    app_ids=set()
    for app in result['apps']:
        if not isinstance(app,dict) or set(app)!={'id','name','platforms','enabled','recommended','url','scheme','description','icon'}: raise ValueError('Неверные поля приложения')
        if not re.fullmatch(r'[a-z0-9_-]{1,36}',str(app['id'])) or app['id'] in app_ids: raise ValueError('Идентификаторы приложений должны быть уникальными')
        app_ids.add(app['id'])
        if not isinstance(app['name'],str) or not 1<=len(app['name'])<=80 or not isinstance(app['description'],str) or len(app['description'])>400: raise ValueError('Неверное название или описание приложения')
        if type(app['enabled']) is not bool or type(app['recommended']) is not bool or not isinstance(app['platforms'],list) or not app['platforms'] or any(not isinstance(p,str) for p in app['platforms']) or not set(app['platforms'])<={'ios','android','windows','macos'}: raise ValueError('Неверные платформы приложения')
        _url(app['url'],'Установка приложения')
        _url(app['scheme'],'Импорт подписки',schemes=('happ','hiddify','v2rayng','v2raytun','streisand','sing-box','clash','clash-verge','shadowrocket'),template=True)
        if app['icon'] not in names: raise ValueError('Неизвестная иконка приложения')
    offer=result['offer']
    if type(offer['plan_id']) is not int or offer['plan_id']<0: raise ValueError('Неверный тариф предложения')
    if offer['ends_at']:
        from datetime import datetime
        try: datetime.fromisoformat(offer['ends_at'].replace('Z','+00:00'))
        except ValueError: raise ValueError('Неверная дата окончания предложения') from None
    return result
