#!/usr/bin/env python3
"""Install the published package over a running upstream bind-mounted installation.

Run on the Docker host, with Python >=3.8. No pip packages are required.
The upstream checkout, database, configuration and other containers are retained.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile

VERSION = '2.1.0'
REPOSITORY = 'G0d0v/remnawave-shopbot'
RELEASE = 'https://github.com/' + REPOSITORY + '/releases/download/v' + VERSION
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_EXPANDED = 96 * 1024 * 1024


def run(args, **kwargs):
    return subprocess.check_output(args, text=True, stderr=subprocess.PIPE, **kwargs).strip()


def inside(path, parent):
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def fetch(url, target, limit):
    if not url.startswith('https://'):
        raise ValueError('HTTPS is required')
    request = urllib.request.Request(url, headers={'User-Agent': 'shopbot-godovwwq-updater/' + VERSION})
    with urllib.request.urlopen(request, timeout=60) as response:
        if not response.geturl().startswith('https://'):
            raise ValueError('Insecure download redirect')
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError('Download exceeds size limit')
    target.write_bytes(data)


def unpack(archive, directory, expected_hash):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected_hash:
        raise ValueError('Archive SHA256 mismatch')
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) > 2048 or sum(e.file_size for e in entries) > MAX_EXPANDED:
            raise ValueError('Archive exceeds limits')
        seen = set()
        for item in entries:
            name = item.orig_filename
            parts = PurePosixPath(name).parts
            mode = item.external_attr >> 16
            if ('\\' in name or any(p in ('.', '..', '') for p in name.rstrip('/').split('/')) or not parts or parts[0] != 'shop_bot' or
                    any(p in ('.', '..', '.dev', '.git', '__pycache__') for p in parts) or
                    name.startswith('/') or ':' in name or stat.S_ISLNK(mode) or
                    any(p.startswith('.env') for p in parts) or
                    Path(name).suffix in ('.db', '.sqlite', '.sqlite3', '.pyc', '.log') or
                    name.casefold() in seen):
                raise ValueError('Unsafe archive entry: ' + name)
            if not inside(directory / name, directory):
                raise ValueError('Archive path escapes destination')
            seen.add(name.casefold())
        z.extractall(directory)
    package = directory / 'shop_bot'
    for marker in ['__init__.py', '__main__.py', 'webapp/handlers.py', 'design/__init__.py']:
        if not (package / marker).is_file():
            raise ValueError('Incomplete release: ' + marker)
    info = json.loads((package / 'webhook_server/modules/os.json').read_text(encoding='utf-8'))
    if info['project']['version'] != VERSION or info['project'].get('edition') != 'godovwwq':
        raise ValueError('Unexpected release version or edition')
    return package


def inspect_container(name):
    state = json.loads(run(['docker', 'inspect', name]))[0]
    if not state['State']['Running']:
        raise ValueError('The shopbot container must be running before updating')
    return state


def host_path(path, mounts):
    path = PurePosixPath(path)
    matches = []
    for mount in mounts:
        if mount['Type'] != 'bind' or not mount.get('RW', False):
            continue
        try:
            relative = path.relative_to(PurePosixPath(mount['Destination']))
        except ValueError:
            continue
        matches.append((len(PurePosixPath(mount['Destination']).parts), Path(mount['Source']) / str(relative)))
    if not matches:
        raise ValueError('Source/database is not in a writable host bind mount; image-only installs require manual migration')
    return max(matches, key=lambda pair: pair[0])[1]


def discover(name):
    state = inspect_container(name)
    # Only fixed, non-secret fields are returned from the container.
    code = '''import json,sys,pathlib,socket,shop_bot
from shop_bot.data_manager.database import DB_FILE
data={"package":str(pathlib.Path(shop_bot.__file__).resolve().parent),
      "database":str(pathlib.Path(DB_FILE).resolve()),"python":sys.executable,
      "version":list(sys.version_info[:2]),"webapp_running":False}
try:
    with socket.create_connection(("127.0.0.1",8000),timeout=1):data["webapp_running"]=True
except OSError:pass
print(json.dumps(data))'''
    info = json.loads(run(['docker', 'exec', name, 'python', '-B', '-c', code]).splitlines()[-1])
    if info['version'] < [3, 11]:
        raise ValueError('Python 3.11+ is required in the existing container')
    package = host_path(info['package'], state['Mounts'])
    database = host_path(info['database'], state['Mounts'])
    if package.name != 'shop_bot' or package.is_symlink() or package.resolve() != package.absolute():
        raise ValueError('Unexpected or symlinked source path')
    if not (package / 'webapp/handlers.py').is_file() or not database.is_file() or database.is_symlink():
        raise ValueError('Expected shop_bot source and SQLite database were not found')
    project = package.parent.parent
    if not (project / 'pyproject.toml').is_file():
        raise ValueError('Package is not located in an upstream src/shop_bot checkout')
    check_source_compatibility(package)
    return state, info, package, database, project


def check_source_compatibility(package):
    """Never replace a newer upstream with this fork's older backend baseline."""
    metadata = package / 'webhook_server/modules/os.json'
    if not metadata.is_file():
        return  # Historical upstream installations did not all include metadata.
    project = json.loads(metadata.read_text(encoding='utf-8-sig')).get('project', {})
    match = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', str(project.get('version', '')))
    if not match:
        raise ValueError('Unrecognized installed version; source was not changed')
    version = tuple(map(int, match.groups()))
    if project.get('edition') == 'godovwwq':
        supported = version <= (2, 1, 0)
    else:
        supported = version <= (2, 0, 6)
    if not supported:
        raise ValueError('This update is based on upstream 2.0.6. Newer upstream/edition source must be reconciled first; nothing was changed.')


def source_files(package):
    for directory, dirs, files in os.walk(package):
        dirs[:] = [d for d in dirs if d not in ('.dev', '.git', '__pycache__')]
        for child in dirs + files:
            if (Path(directory) / child).is_symlink():
                raise ValueError('Symlinks in shop_bot must be reviewed before updating')
        for filename in files:
            yield Path(directory) / filename


def backup_source(package, archive):
    with tarfile.open(archive, 'w:gz') as tar:
        for source in source_files(package):
            tar.add(source, arcname=str(Path('shop_bot') / source.relative_to(package)), recursive=False)
    archive.chmod(0o600)


def snapshot_database(database, destination):
    source = sqlite3.connect(str(database), timeout=30)
    target = sqlite3.connect(str(destination))
    try:
        source.backup(target)
        if target.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Database integrity check failed')
    finally:
        target.close()
        source.close()
    destination.chmod(0o600)


def restore_source(package, archive, installed_paths):
    # Only remove files introduced by this release. Existing DB/uploads are retained.
    with tarfile.open(archive, 'r:gz') as tar:
        members = tar.getmembers()
        previous = {m.name for m in members}
        for relative in installed_paths:
            target = package / relative
            if str(PurePosixPath('shop_bot') / relative.as_posix()) not in previous and target.is_file():
                target.unlink()
        for member in members:
            relative = PurePosixPath(member.name).relative_to('shop_bot')
            target = package / str(relative)
            if not member.isfile() or not inside(target, package) or target.is_symlink():
                raise ValueError('Unsafe backup entry')
            target.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(member) as stream, target.open('wb') as output:
                shutil.copyfileobj(stream, output)


def wait_ready(name, python, require_version=True, webapp_running=False):
    code = ('import urllib.request; '
            'assert urllib.request.urlopen("http://127.0.0.1:1488/login",timeout=3).status==200; ')
    if require_version:
        code += ('from shop_bot.design import VERSION; assert VERSION=="' + VERSION + '"; '
                 'assert urllib.request.urlopen("http://127.0.0.1:1488/design-static/webapp.js",timeout=3).status==200; '
                 'assert urllib.request.urlopen("http://127.0.0.1:1488/design-static/ui/shop-ui.js",timeout=3).status==200; '
                 'assert urllib.request.urlopen("http://127.0.0.1:1488/design-static/ui/shop-ui.css",timeout=3).status==200; ')
        if webapp_running:
            code += 'assert urllib.request.urlopen("http://127.0.0.1:8000/design-static/webapp.js",timeout=3).status==200'
    deadline = time.monotonic() + 100
    while time.monotonic() < deadline:
        try:
            run(['docker', 'exec', name, python, '-B', '-c', code], timeout=10)
            state = inspect_container(name)
            health = state['State'].get('Health', {}).get('Status')
            if health in (None, 'healthy'):
                return
        except (subprocess.SubprocessError, ValueError):
            pass
        time.sleep(2)
    raise RuntimeError('Application did not become ready within 100 seconds')


def install(name, local_archive=None, local_manifest=None):
    import fcntl  # Linux host only; kept out of module imports for cross-platform unit tests.
    state, info, live, database, project = discover(name)
    root = project / '.shopbot-updates'
    root.mkdir(mode=0o700, exist_ok=True)
    if root.is_symlink() or not inside(root, project):
        raise ValueError('Unsafe backup directory')
    root.chmod(0o700)
    with (root / 'update.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        stamp = time.strftime('%Y%m%d-%H%M%S') + '-' + str(os.getpid())
        work = root / ('v' + VERSION + '-' + stamp)
        work.mkdir(mode=0o700)
        archive = work / ('shop_bot-update-' + VERSION + '.zip')
        manifest = work / 'manifest.json'
        if local_archive:
            shutil.copyfile(local_archive, archive)
            shutil.copyfile(local_manifest, manifest)
        else:
            fetch(RELEASE + '/manifest.json', manifest, 256 * 1024)
            fetch(RELEASE + '/' + archive.name, archive, MAX_ARCHIVE)
        metadata = json.loads(manifest.read_text(encoding='utf-8'))
        if metadata.get('version') != VERSION or not re.fullmatch('[a-f0-9]{64}', metadata.get('sha256', '')):
            raise ValueError('Invalid release manifest')
        if archive.stat().st_size > MAX_ARCHIVE:
            raise ValueError('Archive exceeds size limit')
        candidate = unpack(archive, work / 'candidate', metadata['sha256'])
        paths = [p.relative_to(candidate) for p in source_files(candidate)]
        for relative in paths:
            target = live / relative
            if not inside(target, live) or target.is_symlink():
                raise ValueError('Unsafe destination path')
        # Validate dependencies and migrations using the installed image, isolated from the network.
        (candidate / '.dev').mkdir()
        runtime = work / 'candidate/.runtime'
        runtime.mkdir()
        print('Checking release in the existing image (network disabled)...', flush=True)
        try:
            result = run(['docker', 'run', '--rm', '--network', 'none', '-v', str(work / 'candidate') + ':/validation',
                          '-e', 'PYTHONPATH=/validation', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-w', '/validation/.runtime',
                          '--entrypoint', info['python'], state['Image'], '-B', '-W', 'ignore::ResourceWarning',
                          '-W', 'ignore::DeprecationWarning', '-m', 'unittest', 'discover',
                          '-s', '/validation/shop_bot/design/tests', '-t', '/validation', '-q'], timeout=180)
            (work / 'preflight.log').write_text(result, encoding='utf-8')
        except subprocess.CalledProcessError as exc:
            (work / 'preflight.log').write_text((exc.stdout or '') + (exc.stderr or ''), encoding='utf-8')
            raise RuntimeError('Preflight tests failed; source was not changed. See ' + str(work / 'preflight.log')) from exc
        # Backup before changing anything, and stop only this one container.
        print('Stopping ' + name + '; backups: ' + str(work), flush=True)
        changed = False
        try:
            run(['docker', 'stop', '--time', '30', name], timeout=60)
            snapshot_database(database, work / 'users-before.db')
            backup_source(live, work / 'source-before.tar.gz')
            changed = True
            for relative in paths:
                target = live / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(candidate / relative, target)
            run(['docker', 'start', name], timeout=60)
            wait_ready(name, info['python'], webapp_running=info.get('webapp_running', False))
        except BaseException:
            print('Update failed. Restoring previous source; the live database is retained.', flush=True)
            run(['docker', 'stop', '--time', '30', name], timeout=60)
            if changed:
                restore_source(live, work / 'source-before.tar.gz', paths)
            run(['docker', 'start', name], timeout=60)
            wait_ready(name, info['python'], require_version=False)
            raise
        record = {'version': VERSION, 'edition': 'godovwwq', 'container': name, 'package': str(live),
                  'database': str(database), 'sha256': metadata['sha256'], 'status': 'healthy'}
        (work / 'installed.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        print('Installed ' + VERSION + ' (godovwwq). Backup: ' + str(work), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container', default='remnawave-shopbot', help='Existing running container name')
    parser.add_argument('--archive', type=Path, help='Use a previously downloaded release ZIP')
    parser.add_argument('--manifest', type=Path, help='Matching manifest.json (required with --archive)')
    parser.add_argument('--check', action='store_true', help='Inspect installation without changing anything')
    args = parser.parse_args()
    if bool(args.archive) != bool(args.manifest):
        parser.error('--archive and --manifest must be provided together')
    if args.check:
        _, _, package, _, _ = discover(args.container)
        print('Compatible bind-mounted installation: ' + str(package))
    else:
        install(args.container, args.archive, args.manifest)


if __name__ == '__main__':
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        # Subprocess stderr can contain deployment secrets; report only the failure category.
        if isinstance(exc, subprocess.CalledProcessError):
            print('Updater failed: Docker command returned status ' + str(exc.returncode), file=sys.stderr)
        else:
            print('Updater failed: ' + str(exc), file=sys.stderr)
        sys.exit(1)
