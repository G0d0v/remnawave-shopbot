"""Additive SQLite migration and transactional design publishing."""

import base64
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import io
import json
import logging
from pathlib import Path
import re
import sqlite3
from threading import RLock

from .schema import default_config, validate_config

class ConflictError(Exception):
    """A newer revision was saved by another browser."""

_connection_lock=RLock()
_ready_paths=set()
_published_cache=None
_published_cache_key=None
_published_lock=RLock()

def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))

def migrate(cursor):
    cursor.execute('''CREATE TABLE IF NOT EXISTS visual_design (
        scope TEXT PRIMARY KEY, draft TEXT NOT NULL, published TEXT NOT NULL,
        revision INTEGER NOT NULL DEFAULT 1, updated_at TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS visual_design_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT NOT NULL,
        config TEXT NOT NULL, created_at TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS visual_design_assets (
        id TEXT PRIMARY KEY, mime TEXT NOT NULL, content BLOB NOT NULL, created_at TEXT NOT NULL)''')
    cursor.execute('CREATE TABLE IF NOT EXISTS visual_design_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    if not cursor.execute("SELECT 1 FROM visual_design WHERE scope='webapp'").fetchone():
        columns={r[1] for r in cursor.execute('PRAGMA table_info(webapp_settings)')}
        legacy={}
        if columns:
            row=cursor.execute('SELECT * FROM webapp_settings WHERE id=1').fetchone()
            if row:
                names=[d[0] for d in cursor.description]
                legacy=dict(zip(names,row))
        design=default_config(legacy)
        for name,column in [('logo','webapp_logo'),('icon','webapp_icon')]:
            original=legacy.get(column) or ''
            if original and not original.startswith('https://'):
                # Old versions also stored local filesystem/relative image URLs.
                # Import only files under this package, never arbitrary paths.
                from .rendering import ROOT
                from urllib.parse import urlsplit,unquote
                path=unquote(urlsplit(original).path)
                package=ROOT.parent
                candidates=[]
                if path.startswith('/static/'):
                    candidates.append(package/'webhook_server/static'/path[len('/static/'):])
                candidates.append(package/path.lstrip('/'))
                design['brand'][name]=''
                for candidate in candidates:
                    candidate=candidate.resolve()
                    if not candidate.is_relative_to(package.resolve()) or not candidate.is_file(): continue
                    content=candidate.read_bytes()
                    try: mime=validate_image(content)
                    except ValueError: continue
                    identity=hashlib.sha256(content).hexdigest()[:32]
                    cursor.execute('INSERT OR IGNORE INTO visual_design_assets VALUES (?,?,?,?)',(identity,mime,content,_now()))
                    design['brand'][name]='/design-assets/'+identity
                    break
                if not design['brand'][name]:
                    logging.warning('Visual design: legacy %s image could not be imported; original setting is preserved',name)
        config=encode(validate_config(design))
        cursor.execute('INSERT INTO visual_design VALUES (?,?,?,?,?)',('webapp',config,config,1,_now()))
        cursor.execute('INSERT INTO visual_design_history(scope,config,created_at) VALUES (?,?,?)',('webapp',config,_now()))
        if 'webapp_theme' in columns:
            cursor.execute("UPDATE webapp_settings SET webapp_theme='onyx' WHERE id=1")
    if not cursor.execute("SELECT 1 FROM visual_design_meta WHERE key='unified-brand-v1'").fetchone():
        row=cursor.execute("SELECT draft,published FROM visual_design WHERE scope='webapp'").fetchone()
        legacy=cursor.execute('SELECT webapp_title FROM webapp_settings WHERE id=1').fetchone()
        title=(legacy[0] if legacy else '') or 'Remnawave Control'
        if title in {'ONYX VPN','ONYX VPN PANEL'}: title='Remnawave Control'
        configs=[]
        for raw in row:
            config=json.loads(raw)
            config['brand']['title']=title
            config['brand']['logo_text']=''
            for block in config['blocks']:
                if block['id']=='servers': block['enabled']=False
            configs.append(encode(validate_config(config)))
        cursor.execute("UPDATE visual_design SET draft=?,published=?,revision=revision+1,updated_at=? WHERE scope='webapp'",(*configs,_now()))
        cursor.execute('UPDATE webapp_settings SET webapp_title=? WHERE id=1',(title,))
        cursor.execute("INSERT INTO visual_design_meta VALUES('unified-brand-v1','1')")
    _invalidate_published_cache()

def _now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

@contextmanager
def connection(write=False):
    from shop_bot.data_manager import database
    path=str(database.DB_FILE)
    with _connection_lock:
        needs_migration=path not in _ready_paths
    if not needs_migration:
        db=sqlite3.connect(database.DB_FILE,timeout=30)
        try:
            with db:
                db.row_factory=sqlite3.Row
                try:
                    migrated=db.execute("SELECT 1 FROM visual_design_meta WHERE key='unified-brand-v1'").fetchone()
                except sqlite3.OperationalError:
                    migrated=None
                if not migrated:
                    migrate(db.cursor())
                if write and not db.in_transaction: db.execute('BEGIN IMMEDIATE')
                yield db
        finally:
            db.close()
        return
    # The first connection on this database file installs the additive schema.
    db=sqlite3.connect(database.DB_FILE,timeout=30)
    try:
        with db:
            db.row_factory=sqlite3.Row
            migrate(db.cursor())
    except Exception:
        db.close()
        raise
    with _connection_lock:
        _ready_paths.add(path)
    db.close()
    with connection(write=write) as db:
        yield db

def _invalidate_published_cache():
    global _published_cache, _published_cache_key
    with _published_lock:
        _published_cache=None
        _published_cache_key=None

def _database_stamp():
    # Flask and the WebApp may run in separate processes. In-memory invalidation
    # alone would leave a newly published name/style stale in the other process.
    from shop_bot.data_manager import database
    path=Path(database.DB_FILE).resolve()
    stamps=[]
    for candidate in [path,Path(str(path)+'-wal')]:
        try:
            info=candidate.stat()
            # NTFS may coalesce rapid mtime changes while SQLite rewrites pages
            # without changing file size. The database commit counter and WAL
            # generation salts in these headers still change on those writes.
            with candidate.open('rb') as source:
                header=source.read(32)
            stamps.append((info.st_mtime_ns,info.st_size,info.st_ino,header))
        except FileNotFoundError: stamps.append(None)
    return (str(path),*stamps)

def get_document():
    with connection() as db:
        row=dict(db.execute("SELECT * FROM visual_design WHERE scope='webapp'").fetchone())
        history=[dict(r) for r in db.execute("SELECT id,created_at FROM visual_design_history WHERE scope='webapp' ORDER BY id DESC LIMIT 20")]
        settings=db.execute('SELECT * FROM webapp_settings WHERE id=1').fetchone()
        settings=dict(settings) if settings else {}
        runtime_draft=db.execute("SELECT value FROM visual_design_meta WHERE key='runtime-draft'").fetchone()
    runtime={'enabled':bool(settings.get('webapp_enable',1)),'domain':settings.get('webapp_domen') or '', 'fullscreen':bool(settings.get('tg_fullscreen',0))}
    draft_runtime=json.loads(runtime_draft[0]) if runtime_draft else runtime
    return {'draft':validate_config(json.loads(row['draft'])),'published':validate_config(json.loads(row['published'])), 'revision':row['revision'],'updated_at':row['updated_at'],'history':history,'runtime':draft_runtime,'published_runtime':runtime}

def get_published():
    global _published_cache, _published_cache_key
    with _published_lock:
        stamp=_database_stamp()
        if _published_cache is not None and _published_cache_key==stamp:
            return deepcopy(_published_cache)
        with connection() as db:
            raw=db.execute("SELECT published FROM visual_design WHERE scope='webapp'").fetchone()[0]
        _published_cache=deepcopy(validate_config(json.loads(raw)))
        _published_cache_key=stamp
        return deepcopy(_published_cache)

def save_document(config, revision, publish=False, runtime=None):
    config=validate_config(config)
    config['brand']['title']=config['brand']['title'].strip() or 'Remnawave Control'
    config['brand']['logo_text']=''
    if runtime is not None:
        if not isinstance(runtime,dict) or set(runtime)!={'enabled','domain','fullscreen'}: raise ValueError('Неверные параметры подключения')
        if type(runtime['enabled']) is not bool or type(runtime['fullscreen']) is not bool: raise ValueError('Неверные переключатели')
        if not isinstance(runtime['domain'],str) or (runtime['domain'] and not re.fullmatch(r'(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}',runtime['domain'])): raise ValueError('Укажите домен без https:// и пути')
    with connection(write=True) as db:
        current=db.execute("SELECT revision FROM visual_design WHERE scope='webapp'").fetchone()[0]
        if type(revision) is not int or current!=revision: raise ConflictError('Настройки изменены в другой вкладке. Обновите страницу перед сохранением.')
        raw=encode(config)
        if runtime is not None:
            db.execute("INSERT OR REPLACE INTO visual_design_meta VALUES('runtime-draft',?)",(encode(runtime),))
        if publish:
            db.execute("UPDATE visual_design SET draft=?,published=?,revision=revision+1,updated_at=? WHERE scope='webapp'",(raw,raw,_now()))
            db.execute('INSERT INTO visual_design_history(scope,config,created_at) VALUES (?,?,?)',('webapp',raw,_now()))
            db.execute("DELETE FROM visual_design_history WHERE scope='webapp' AND id NOT IN (SELECT id FROM visual_design_history WHERE scope='webapp' ORDER BY id DESC LIMIT 20)")
            # Keep the existing settings form and existing bot links compatible.
            columns={r[1] for r in db.execute('PRAGMA table_info(webapp_settings)')}
            for column,value in [('webapp_title',config['brand']['title']),('webapp_logo',config['brand']['logo']),('webapp_icon',config['brand']['icon']),('webapp_theme','onyx')]:
                if column in columns: db.execute(f'UPDATE webapp_settings SET {column}=? WHERE id=1',(value,))
            if runtime is not None:
                for column,value in [('webapp_enable',int(runtime['enabled'])),('webapp_domen',runtime['domain']),('tg_fullscreen',int(runtime['fullscreen']))]:
                    if column in columns: db.execute(f'UPDATE webapp_settings SET {column}=? WHERE id=1',(value,))
        else:
            db.execute("UPDATE visual_design SET draft=?,revision=revision+1,updated_at=? WHERE scope='webapp'",(raw,_now()))
    _invalidate_published_cache()
    return get_document()


def sync_legacy_brand(title, logo='', icon='', runtime=None):
    """Keep older settings clients compatible without overwriting other design edits."""
    with connection(write=True) as db:
        row=db.execute("SELECT draft,published FROM visual_design WHERE scope='webapp'").fetchone()
        configs=[]
        for raw in row:
            config=json.loads(raw)
            config['brand'].update(title=title.strip() or 'Remnawave Control',logo=logo,icon=icon,logo_text='')
            configs.append(encode(validate_config(config)))
        db.execute("UPDATE visual_design SET draft=?,published=?,revision=revision+1,updated_at=? WHERE scope='webapp'",(*configs,_now()))
        if runtime is not None:
            db.execute("INSERT OR REPLACE INTO visual_design_meta VALUES('runtime-draft',?)",(encode(runtime),))
    _invalidate_published_cache()

def restore_revision(history_id,revision):
    with connection() as db:
        row=db.execute("SELECT config FROM visual_design_history WHERE scope='webapp' AND id=?",(history_id,)).fetchone()
    if not row: raise ValueError('Версия не найдена')
    return save_document(json.loads(row[0]),revision)

def validate_image(content):
    from PIL import Image
    if len(content)>5*1024*1024: raise ValueError('Изображение должно быть меньше 5 МБ')
    try:
        with Image.open(io.BytesIO(content)) as im:
            if im.width*im.height>16_000_000: raise ValueError('Изображение слишком большое: максимум 16 мегапикселей')
            mime={'PNG':'image/png','JPEG':'image/jpeg','WEBP':'image/webp','GIF':'image/gif'}.get(im.format)
            if not mime: raise ValueError('Поддерживаются PNG, JPEG, WebP и GIF')
            im.verify()
    except (OSError,Image.DecompressionBombError) as exc:
        raise ValueError('Не удалось прочитать изображение') from exc
    return mime

def save_asset(content):
    mime=validate_image(content); identity=hashlib.sha256(content).hexdigest()[:32]
    with connection(write=True) as db:
        if db.execute('SELECT COALESCE(SUM(length(content)),0) FROM visual_design_assets').fetchone()[0]+len(content)>64*1024*1024:
            raise ValueError('Хранилище оформления заполнено: максимум 64 МБ')
        db.execute('INSERT OR IGNORE INTO visual_design_assets VALUES (?,?,?,?)',(identity,mime,content,_now()))
    return '/design-assets/'+identity

def get_asset(identity):
    with connection() as db:
        row=db.execute('SELECT mime,content FROM visual_design_assets WHERE id=?',(identity,)).fetchone()
    return (row['mime'],bytes(row['content'])) if row else None

def export_bundle(config=None):
    config=validate_config(config or get_document()['draft'])
    serialized=encode(config)
    with connection() as db:
        assets=[{'id':r['id'],'mime':r['mime'],'data':base64.b64encode(r['content']).decode()} for r in db.execute('SELECT * FROM visual_design_assets') if '/design-assets/'+r['id'] in serialized]
    return {'format':'shopbot-design','version':1,'config':config,'assets':assets}

def import_bundle(bundle,revision):
    if not isinstance(bundle,dict) or bundle.get('format')!='shopbot-design' or bundle.get('version')!=1: raise ValueError('Это не файл оформления ShopBot')
    config=validate_config(bundle.get('config'))
    assets=bundle.get('assets',[])
    if not isinstance(assets,list) or len(assets)>30: raise ValueError('Слишком много изображений')
    checked=[]
    for row in assets:
        try: content=base64.b64decode(row['data'],validate=True)
        except (KeyError,TypeError,ValueError) as exc: raise ValueError('Неверное изображение в файле оформления') from exc
        identity=hashlib.sha256(content).hexdigest()[:32]
        if identity!=row.get('id'): raise ValueError('Контрольная сумма изображения не совпадает')
        checked.append((identity,validate_image(content),content,_now()))
    with connection(write=True) as db:
        current=db.execute("SELECT revision FROM visual_design WHERE scope='webapp'").fetchone()[0]
        if type(revision) is not int or current!=revision: raise ConflictError('Настройки изменены в другой вкладке')
        total=db.execute('SELECT COALESCE(SUM(length(content)),0) FROM visual_design_assets').fetchone()[0]
        if total+sum(len(a[2]) for a in checked)>64*1024*1024: raise ValueError('Хранилище оформления заполнено')
        db.executemany('INSERT OR IGNORE INTO visual_design_assets VALUES (?,?,?,?)',checked)
        db.execute("UPDATE visual_design SET draft=?,revision=revision+1,updated_at=? WHERE scope='webapp'",(encode(config),_now()))
    _invalidate_published_cache()
    return get_document()
