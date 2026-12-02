"""Portable update safety: archive validation, preservation and source rollback."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import types
import unittest
from unittest.mock import patch
import zipfile

from shop_bot.updater import update as updater


class UpdateTests(unittest.TestCase):
    def test_newer_upstream_is_not_silently_overwritten(self):
        metadata=self.root/'webhook_server/modules/os.json'
        metadata.parent.mkdir(parents=True)
        for project,allowed in [({'version':'2.0.6'},True),({'version':'2.0.7'},False),({'version':'2.1.0','edition':'godovwwq'},True),({'version':'2.2.0','edition':'godovwwq'},False)]:
            metadata.write_text(json.dumps({'project':project}),encoding='utf-8')
            if allowed:updater.check_source_compatibility(self.root)
            else:
                with self.assertRaises(ValueError):updater.check_source_compatibility(self.root)
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / '.dev')
        self.root = Path(self.temp.name).resolve()
        self.addCleanup(self.temp.cleanup)

    def archive(self, extras=None):
        archive = self.root / 'release.zip'
        data = {'shop_bot/__init__.py': '', 'shop_bot/__main__.py': '# new main',
                'shop_bot/webapp/handlers.py': '# new handlers', 'shop_bot/design/__init__.py': 'VERSION="2.1.0"',
                'shop_bot/webhook_server/modules/os.json': json.dumps({'project': {'version': '2.1.0', 'edition': 'godovwwq'}})}
        data.update(extras or {})
        with zipfile.ZipFile(archive, 'w') as z:
            for key, value in data.items():
                entry = zipfile.ZipInfo(key)
                entry.filename = key  # Preserve hostile backslashes even on Windows.
                z.writestr(entry, value)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        manifest = self.root / 'manifest.json'
        manifest.write_text(json.dumps({'version': '2.1.0', 'sha256': digest}), encoding='utf-8')
        return archive, manifest, digest

    def test_archive_rejects_traversal_and_private_files(self):
        for path in ['shop_bot/../outside', '/shop_bot/file', 'shop_bot/./__main__.py',
                     'shop_bot//__main__.py', 'shop_bot/.dev/private', 'shop_bot/.env',
                     'shop_bot/users.db', 'shop_bot\\outside', 'other/file']:
            with self.subTest(path=path):
                archive, _, digest = self.archive({path: 'private'})
                with self.assertRaises(ValueError):
                    updater.unpack(archive, self.root / 'bad', digest)
        self.assertFalse((self.root / 'outside').exists())

    def test_archive_rejects_symlink_and_hash_mismatch(self):
        archive, _, digest = self.archive()
        with self.assertRaises(ValueError):
            updater.unpack(archive, self.root / 'bad', '0' * 64)
        with zipfile.ZipFile(archive, 'a') as z:
            entry = zipfile.ZipInfo('shop_bot/link'); entry.create_system = 3
            entry.external_attr = 0o120777 << 16
            z.writestr(entry, '/etc/passwd')
        with self.assertRaises(ValueError):
            updater.unpack(archive, self.root / 'bad', hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_archive_rejects_duplicate_and_incomplete_release(self):
        archive, _, _ = self.archive({'shop_bot/__MAIN__.py': 'duplicate'})
        with self.assertRaises(ValueError):
            updater.unpack(archive, self.root / 'bad', hashlib.sha256(archive.read_bytes()).hexdigest())
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('shop_bot/__init__.py', '')
        with self.assertRaises(ValueError):
            updater.unpack(archive, self.root / 'bad', hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_archive_accepts_complete_release(self):
        archive, _, digest = self.archive()
        result = updater.unpack(archive, self.root / 'good', digest)
        self.assertEqual((result / '__main__.py').read_text(), '# new main')

    def test_bind_mount_uses_most_specific_mapping(self):
        mounts = [{'Type': 'bind', 'Source': str(self.root / 'project'), 'Destination': '/app/project', 'RW': True},
                  {'Type': 'bind', 'Source': str(self.root / 'data'), 'Destination': '/app/project/data', 'RW': True}]
        self.assertEqual(updater.host_path('/app/project/data/users.db', mounts), self.root / 'data/users.db')
        with self.assertRaises(ValueError):
            updater.host_path('/etc/other', mounts)
        mounts[1]['RW'] = False
        self.assertEqual(updater.host_path('/app/project/data/users.db', mounts), self.root / 'project/data/users.db')

    def test_backup_and_restore_preserve_existing_files(self):
        package = self.root / 'shop_bot'; package.mkdir()
        (package / '__init__.py').write_text('old')
        (package / '.dev').mkdir(); (package / '.dev/private').write_text('not shipped')
        backup = self.root / 'before.tar.gz'
        updater.backup_source(package, backup)
        (package / '__init__.py').write_text('new'); (package / 'introduced.py').write_text('new')
        updater.restore_source(package, backup, [Path('__init__.py'), Path('introduced.py')])
        self.assertEqual((package / '__init__.py').read_text(), 'old')
        self.assertFalse((package / 'introduced.py').exists())
        self.assertTrue((package / '.dev/private').exists())

    def test_sqlite_backup_includes_committed_wal(self):
        source = self.root / 'users.db'
        with closing(sqlite3.connect(source)) as c:
            c.execute('PRAGMA journal_mode=WAL'); c.execute('CREATE TABLE users(balance REAL)')
            c.execute('INSERT INTO users VALUES(241.5)'); c.commit()
            updater.snapshot_database(source, self.root / 'backup.db')
        with closing(sqlite3.connect(self.root / 'backup.db')) as c:
            self.assertEqual(c.execute('SELECT balance FROM users').fetchone()[0], 241.5)

    def test_readiness_does_not_require_webapp_when_bot_was_stopped(self):
        with patch.object(updater, 'run', return_value='ok') as run, \
                patch.object(updater, 'inspect_container', return_value={'State': {}}):
            updater.wait_ready('fixture', 'python', webapp_running=False)
            self.assertNotIn(':8000', run.call_args.args[0][-1])
            self.assertIn(':1488', run.call_args.args[0][-1])

    def test_readiness_checks_webapp_when_it_was_running(self):
        with patch.object(updater, 'run', return_value='ok') as run, \
                patch.object(updater, 'inspect_container', return_value={'State': {}}):
            updater.wait_ready('fixture', 'python', webapp_running=True)
            self.assertIn(':8000', run.call_args.args[0][-1])

    def installation(self, fail_health=False):
        project = self.root / 'project'; package = project / 'src/shop_bot'; package.mkdir(parents=True)
        (package / '__init__.py').write_text('# existing')
        (package / '__main__.py').write_text('# existing main')
        (project / '.env').write_text('SECRET=preserve')
        database = project / 'users.db'
        with closing(sqlite3.connect(database)) as c, c:
            c.execute('CREATE TABLE users(balance REAL)'); c.execute('INSERT INTO users VALUES(99.5)')
        archive, manifest, _ = self.archive()
        state = {'Image': 'installed-image'}; info = {'python': '/app/.venv/bin/python'}
        fcntl = types.SimpleNamespace(LOCK_EX=1, LOCK_NB=2, flock=lambda *args: None)
        health = [RuntimeError('health failure'), None] if fail_health else [None]
        with patch.dict('sys.modules', {'fcntl': fcntl}), patch.object(updater, 'discover', return_value=(state, info, package, database, project)), \
                patch.object(updater, 'run', return_value='ok') as docker, patch.object(updater, 'wait_ready', side_effect=health):
            if fail_health:
                with self.assertRaisesRegex(RuntimeError, 'health failure'):
                    updater.install('only-this-bot', archive, manifest)
            else:
                updater.install('only-this-bot', archive, manifest)
            for call in docker.call_args_list:
                if call.args[0][1] in ('stop', 'start'):
                    self.assertEqual(call.args[0][-1], 'only-this-bot')
        self.assertEqual((project / '.env').read_text(), 'SECRET=preserve')
        with closing(sqlite3.connect(database)) as c:
            self.assertEqual(c.execute('SELECT balance FROM users').fetchone()[0], 99.5)
        self.assertEqual(len(list((project / '.shopbot-updates').glob('*/users-before.db'))), 1)
        return package

    def test_install_changes_only_package_and_preserves_data(self):
        package = self.installation()
        self.assertEqual((package / '__main__.py').read_text(), '# new main')

    def test_failed_health_rolls_source_back_and_restarts_old_code(self):
        package = self.installation(fail_health=True)
        self.assertEqual((package / '__main__.py').read_text(), '# existing main')
        self.assertFalse((package / 'design/__init__.py').exists())


if __name__ == '__main__':
    unittest.main()
