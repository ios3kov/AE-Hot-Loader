"""Check result verification with temporary files. Never load the fixture bundle."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUILD = 'a' * 32
OWNER = f'{BUILD}:1234:1710000000000001:' + 'c' * 32
CHALLENGE = OWNER + ':' + 'd' * 32
ARTIFACTS = (
    'Panel.jsx', 'ProbeConfig.hpp', 'AEHLBinding.plugin/Contents/MacOS/AEHLBinding',
    'AEHLBinding.plugin/Contents/Info.plist', 'AEHLBinding.plugin/Contents/Resources/AEHLBinding.rsrc',
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(out):
    control = out / 'control'
    control.mkdir(mode=0o700)
    for name in ARTIFACTS:
        file = out / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(name + '\n', encoding='ascii')
    manifest = out / 'manifest.json'
    manifest.write_text(json.dumps({'build_id': BUILD, 'files': {name: sha(out / name) for name in ARTIFACTS}}))
    now = int(time.time())
    for index, (name, data) in enumerate((
        ('owner.txt', OWNER), ('panel.claim', CHALLENGE), ('ready.txt', BUILD + '\n'),
        ('terminal.txt', f'VISIBLE\n{CHALLENGE}\n'),
    )):
        file = control / name
        file.write_text(data, encoding='ascii')
        file.chmod(0o600)
        os.utime(file, (now - 4 + index,) * 2)
    return control, manifest


def verify(out, manifest, owner=OWNER, manifest_sha=None):
    return subprocess.run([
        sys.executable, '-B', str(ROOT / 'experiments/binding_probe/verify.py'),
        '--out', str(out), '--manifest-sha256', manifest_sha or sha(manifest), '--owner', owner,
    ], cwd=ROOT, capture_output=True, text=True, timeout=15)


def replace_record(control, name, data):
    file = control / name
    previous = file.stat()
    file.write_text(data, encoding='ascii')
    os.utime(file, ns=(previous.st_atime_ns, previous.st_mtime_ns))


class BindingProbeVerifierTests(unittest.TestCase):
    def test_one_fresh_consistent_receipt_is_visible(self):
        with tempfile.TemporaryDirectory(prefix='aehl-binding-verify-') as folder:
            out = Path(folder)
            _, manifest = prepare(out)
            result = verify(out, manifest)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'VISIBLE')

    def test_conflicting_stale_or_mismatched_receipt_is_refused(self):
        foreign_owner = OWNER.replace(':1234:', ':4321:')
        for name, change in (
            ('late conflict', lambda control: (control / 'conflict.txt').write_text('REFUSED\n')),
            ('wrong owner', lambda control: replace_record(control, 'owner.txt', foreign_owner)),
            ('wrong ready build', lambda control: replace_record(control, 'ready.txt', 'e' * 32 + '\n')),
            ('foreign terminal', lambda control: replace_record(control, 'terminal.txt',
                'VISIBLE\n' + foreign_owner + ':' + 'd' * 32 + '\n')),
            ('stale nonce', lambda control: replace_record(control, 'terminal.txt',
                'VISIBLE\n' + OWNER + ':' + 'e' * 32 + '\n')),
            ('refused terminal', lambda control: replace_record(control, 'terminal.txt', 'REFUSED\n')),
            ('missing terminal', lambda control: (control / 'terminal.txt').unlink()),
            ('stale ready', lambda control: os.utime(control / 'ready.txt', (time.time() - 120,) * 2)),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix='aehl-binding-verify-') as folder:
                out = Path(folder)
                control, manifest = prepare(out)
                change(control)
                result = verify(out, manifest)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotEqual(result.stdout.strip(), 'VISIBLE')

    def test_wrong_external_identity_or_old_complete_receipt_is_refused(self):
        for name in ('wrong manifest digest', 'wrong build in manifest', 'wrong expected owner',
                     'changed artifact', 'old complete receipt'):
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix='aehl-binding-verify-') as folder:
                out = Path(folder)
                control, manifest = prepare(out)
                manifest_sha = sha(manifest)
                owner = OWNER
                if name == 'wrong manifest digest':
                    manifest_sha = 'f' * 64
                elif name == 'wrong build in manifest':
                    data = json.loads(manifest.read_text())
                    data['build_id'] = 'e' * 32
                    manifest.write_text(json.dumps(data))
                    manifest_sha = sha(manifest)
                elif name == 'wrong expected owner':
                    owner = OWNER.replace(':1234:', ':4321:')
                elif name == 'changed artifact':
                    (out / 'Panel.jsx').write_text('changed')
                else:
                    old = int(time.time()) - 200
                    for index, file in enumerate(('owner.txt', 'panel.claim', 'ready.txt', 'terminal.txt')):
                        os.utime(control / file, (old + index,) * 2)
                result = verify(out, manifest, owner, manifest_sha)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotEqual(result.stdout.strip(), 'VISIBLE')
