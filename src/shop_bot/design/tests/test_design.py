import base64
from contextlib import closing
from copy import deepcopy
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from shop_bot.design.schema import default_config, validate_config
from shop_bot.design import store
from shop_bot.design.rendering import render_webapp

class DesignTests(unittest.TestCase):
    def test_topography_and_new_labels_are_configurable(self):
        old=default_config()
        del old['texts']['receipt_title']
        old['background']['type']='topo'
        updated=validate_config(old)
        self.assertEqual(updated['background']['type'],'topo')
        self.assertEqual(updated['texts']['receipt_title'],'Квитанция об операции')
        updated['texts']['receipt_title']='Моя квитанция'
        self.assertEqual(validate_config(updated)['texts']['receipt_title'],'Моя квитанция')
    def setUp(self):
        root=Path(__file__).resolve().parents[2]/'.dev'
        root.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=root)
        self.path=Path(self.temp.name)/'old.db'
        from shop_bot.data_manager import database
        self.patch=patch.object(database,'DB_FILE',self.path);self.patch.start()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('CREATE TABLE webapp_settings(id INTEGER PRIMARY KEY,webapp_title TEXT,webapp_theme TEXT,webapp_logo TEXT,webapp_icon TEXT)')
            db.execute("INSERT INTO webapp_settings VALUES(1,'Existing VPN','fire','','')")
            db.execute('CREATE TABLE preserved_payments(id INTEGER PRIMARY KEY, amount REAL)')
            db.execute('INSERT INTO preserved_payments VALUES(7,1500)')

    def tearDown(self): self.patch.stop();self.temp.cleanup()

    def test_additive_migration_preserves_data_and_runs_twice(self):
        first=store.get_document();second=store.get_document()
        self.assertEqual(first,second)
        self.assertEqual(first['published']['brand']['title'],'Existing VPN')
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(db.execute('SELECT amount FROM preserved_payments WHERE id=7').fetchone()[0],1500)
            self.assertEqual(db.execute('SELECT webapp_theme FROM webapp_settings').fetchone()[0],'onyx')

    def test_default_brand_and_additional_fonts(self):
        self.assertEqual(default_config()['brand']['title'],'Remnawave Control')
        for font in ['manrope','montserrat','rubik','nunito','raleway','oswald','roboto','opensans','sourceserif','robotomono']:
            c=default_config();c['style']['font']=font
            self.assertEqual(validate_config(c)['style']['font'],font)

    def test_brand_upgrade_uses_latest_legacy_title_once(self):
        doc=store.get_document()
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("DELETE FROM visual_design_meta WHERE key='unified-brand-v1'")
            db.execute("UPDATE webapp_settings SET webapp_title='Latest Client'")
        upgraded=store.get_document()
        self.assertEqual(upgraded['published']['brand']['title'],'Latest Client')
        self.assertEqual(upgraded['draft']['brand']['logo_text'],'')
        self.assertFalse(next(b['enabled'] for b in upgraded['published']['blocks'] if b['id']=='servers'))
        self.assertEqual(upgraded,store.get_document())

    def test_draft_is_invisible_until_publish(self):
        doc=store.get_document();config=deepcopy(doc['draft']);config['brand']['title']='New identity'
        draft=store.save_document(config,doc['revision'])
        self.assertEqual(store.get_published()['brand']['title'],'Existing VPN')
        published=store.save_document(config,draft['revision'],publish=True)
        self.assertEqual(store.get_published()['brand']['title'],'New identity')
        self.assertEqual(len(published['history']),2)

    def test_published_cache_hits_and_is_refreshed_after_publish(self):
        doc=store.get_document()
        calls=[]
        real_connection=store.connection
        def counted_connection(*args,**kwargs):
            calls.append(1)
            return real_connection(*args,**kwargs)
        with patch.object(store,'connection',side_effect=counted_connection):
            cached=store.get_published()
            self.assertEqual(cached,doc['published'])
            reads=len(calls)
            cached['brand']['title']='Mutated by caller'
            self.assertEqual(store.get_published(),doc['published'])
            self.assertEqual(len(calls),reads)
        config=deepcopy(doc['draft']);config['brand']['title']='Cached identity'
        store.save_document(config,doc['revision'],publish=True)
        self.assertEqual(store.get_published()['brand']['title'],'Cached identity')

    def test_stale_tab_cannot_overwrite(self):
        doc=store.get_document();store.save_document(doc['draft'],doc['revision'])
        with self.assertRaises(store.ConflictError): store.save_document(doc['draft'],doc['revision'],publish=True)

    def test_cache_detects_publication_from_another_process(self):
        doc=store.get_document();store.get_published()
        config=deepcopy(doc['published']);config['brand']['title']='External process'
        original_stamp=self.path.stat()
        # Simulate the separate Flask process writing while FastAPI keeps its cache.
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("UPDATE visual_design SET published=?,revision=revision+1 WHERE scope='webapp'",(store.encode(config),))
        # Simulate filesystems that coalesce mtime updates between quick commits.
        import os
        os.utime(self.path,ns=(original_stamp.st_atime_ns,original_stamp.st_mtime_ns))
        self.assertEqual(store.get_published()['brand']['title'],'External process')

    def test_runtime_draft_is_preserved_without_publishing(self):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute('ALTER TABLE webapp_settings ADD COLUMN webapp_enable INTEGER DEFAULT 1')
            db.execute('ALTER TABLE webapp_settings ADD COLUMN webapp_domen TEXT DEFAULT ""')
            db.execute('ALTER TABLE webapp_settings ADD COLUMN tg_fullscreen INTEGER DEFAULT 0')
        doc=store.get_document();live=doc['published_runtime']
        runtime={'enabled':False,'domain':'future.example.com','fullscreen':True}
        doc=store.save_document(doc['draft'],doc['revision'],runtime=runtime)
        self.assertEqual(store.get_document()['runtime'],runtime)
        self.assertEqual(doc['published_runtime'],live)
        doc=store.save_document(doc['draft'],doc['revision'],publish=True,runtime=runtime)
        self.assertEqual(doc['published_runtime'],runtime)

    def test_restore_loads_draft_without_changing_live(self):
        doc=store.get_document();old=doc['history'][0]['id'];config=doc['draft'];config['brand']['title']='Live'
        doc=store.save_document(config,doc['revision'],True)
        restored=store.restore_revision(old,doc['revision'])
        self.assertEqual(restored['draft']['brand']['title'],'Existing VPN')
        self.assertEqual(store.get_published()['brand']['title'],'Live')

    def test_rejects_code_urls_unknown_fields_and_invalid_ranges(self):
        for path,value in [('brand.logo','javascript:alert(1)'),('style.radius',999),('motion.speed',float('nan')),('colors.text','red')]:
            c=default_config();a,b=path.split('.');c[a][b]=value
            with self.subTest(path=path), self.assertRaises(ValueError): validate_config(c)
        with self.assertRaises(ValueError): validate_config({'script':'alert(1)'})
        c=default_config();c['blocks'][0]['id']='unknown'
        with self.assertRaises(ValueError): validate_config(c)

    def test_custom_icon_is_path_only(self):
        c=default_config();c['custom_icons']=[{'id':'custom_x','label':'Safe','path':'M2 2 22 22'}];c['icons']['home']['name']='custom_x'
        self.assertEqual(validate_config(c)['icons']['home']['name'],'custom_x')
        c['custom_icons'][0]['path']='"><script>alert(1)</script>'
        with self.assertRaises(ValueError): validate_config(c)

    def test_import_scheme_requires_one_explicit_url_placeholder(self):
        c=default_config()
        c['apps'][0]['scheme']='happ://add/{encoded_url}'
        validate_config(c)
        c['apps'][0]['scheme']='happ://add/{url}/{encoded_url}'
        with self.assertRaises(ValueError): validate_config(c)

    def test_image_roundtrip_and_import_is_atomic(self):
        from PIL import Image
        buf=io.BytesIO();Image.new('RGB',(2,2),'red').save(buf,format='PNG')
        url=store.save_asset(buf.getvalue());doc=store.get_document();c=doc['draft'];c['brand']['logo']=url
        bundle=store.export_bundle(c)
        self.assertEqual(len(bundle['assets']),1)
        imported=store.import_bundle(bundle,doc['revision'])
        self.assertEqual(imported['draft']['brand']['logo'],url)
        self.assertEqual(store.get_asset(url.rsplit('/',1)[1])[1],buf.getvalue())
        bad=deepcopy(bundle);bad['assets'][0]['id']='0'*32
        with self.assertRaises(ValueError): store.import_bundle(bad,imported['revision'])
        self.assertEqual(store.get_document()['revision'],imported['revision'])

    def test_script_json_cannot_break_out(self):
        c=default_config();c['brand']['title']='</script><script>alert(1)</script>'
        html=render_webapp(c)
        self.assertNotIn('</script><script>alert(1)',html)
        self.assertIn('\\u003c/script',html)

if __name__=='__main__': unittest.main()
