"""Read-only macOS inventory. No launch, installation, project or preference access."""
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import subprocess
from xml.parsers.expat import ExpatError

HOST = Path('/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/MacOS/After Effects')
HOST_SHA = '464ad678ca19ba78478e2989c42f42bea3fd95e51c9180c1556c53c973457df6'
MEDIA = Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore'
PANELS = Path.home() / 'Library/Preferences/Adobe/After Effects/25.6/Scripts/ScriptUI Panels'


def process_state(name):
    try:
        result = subprocess.run(['/usr/bin/pgrep', '-x', name], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return 'UNKNOWN'
    if not result.stderr:
        if result.returncode == 1 and not result.stdout:
            return 'ABSENT'
        if result.returncode == 0 and re.fullmatch(r'[1-9][0-9]*(?:\n[1-9][0-9]*)*\n?', result.stdout):
            return 'PRESENT'
    return 'UNKNOWN'


def directory(path):
    # Inspect direct names only. No plug-in, project or preference contents.
    info = dict(path=str(path), accessible=False, count=None, conflicts=[])
    try:
        if path.resolve(strict=True) != path or not path.is_dir() or path.stat().st_uid != os.geteuid():
            return info
        names = [p.name for p in path.iterdir() if p.name != '.DS_Store']
        info['count'] = len(names)
        for name in sorted(names):
            key = re.sub('[-_ ]', '', name.casefold())
            if key.startswith(('aehl', 'aehotloader')) or key == 'panel.jsx':
                info['conflicts'].append(name)
        info['accessible'] = os.access(path, os.R_OK | os.W_OK | os.X_OK)
    except (OSError, RuntimeError):
        pass
    return info


def evaluate():
    blockers = []
    if platform.system() != 'Darwin' or platform.machine() != 'arm64':
        blockers.append('requires macOS arm64')
    host = dict(path=str(HOST), version=None, sha256=None)
    try:
        plist = HOST.parents[1] / 'Info.plist'
        if HOST.resolve(strict=True) != HOST or not HOST.is_file() or plist.is_symlink():
            raise ValueError('unexpected path')
        metadata = plistlib.loads(plist.read_bytes())
        if not isinstance(metadata, dict):
            raise ValueError('invalid host metadata')
        host['version'] = str(metadata.get('CFBundleVersion'))
        digest = hashlib.sha256()
        with HOST.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        host['sha256'] = digest.hexdigest()
        if (metadata.get('CFBundleIdentifier') != 'com.adobe.AfterEffects.application' or
                host['version'] != '25.6.0.101' or host['sha256'] != HOST_SHA):
            blockers.append('AE identity mismatch')
    except (OSError, RuntimeError, ValueError, ExpatError, plistlib.InvalidFileException):
        blockers.append('AE identity unavailable')
    folders = {'MediaCore': directory(MEDIA), 'ScriptUI Panels': directory(PANELS)}
    for name, folder in folders.items():
        if not folder['accessible']:
            blockers.append(name + ' unavailable for owned read/write access')
        if folder['conflicts']:
            blockers.append(name + ' contains a possible Hot Loader or probe conflict')
    processes = {name: process_state(name) for name in ('After Effects', 'aerender')}
    for name, state in processes.items():
        if state != 'ABSENT':
            blockers.append(name + ' ' + state)
    return dict(status='BLOCKED' if blockers else 'CLEAR', blockers=blockers, host=host, folders=folders,
                processes=processes, installation_allowed=False, launch_allowed=False,
                scope='Read-only snapshot. A separate test session without user work is still required.')


if __name__ == '__main__':
    report = evaluate()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(2 if report['blockers'] else 0)
