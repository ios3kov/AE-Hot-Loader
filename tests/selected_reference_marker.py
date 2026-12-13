"""Exact-build integration. Set AEHL_REFERENCE_MARKER_KIT to the preserved kit."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_agent_requests import rust_compiler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'experiments/ordinary_discovery'))
from selected_module import header, inspect_marker

RUN = '7666fbbb5bc649d4bf87db9f53b8a738'
MANIFEST_SHA = '74fb2117983fbcaeace2e4aa72444656347139eef8d6fd0bf36f94ab7098dbd7'


class SelectedReferenceMarkerTests(unittest.TestCase):
    def setUp(self):
        self.kit = Path(os.environ['AEHL_REFERENCE_MARKER_KIT']).resolve(strict=True)
        original = self.kit / 'manifest.json'
        self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(), MANIFEST_SHA)
        self.record = json.loads(original.read_bytes())
        self.marker = self.record['bundles'][0]
        work = tempfile.TemporaryDirectory(dir='/private/tmp', prefix='aehl-selected-reference-')
        self.addCleanup(work.cleanup)
        self.base = Path(work.name)
        self.manifest = self.base / ('startup-calibration-' + RUN) / 'manifest.json'
        self.manifest.parent.mkdir(mode=0o700)
        shutil.copy2(original, self.manifest)
        stage = self.base / 'selected'
        stage.mkdir(mode=0o700)
        self.bundle = stage / self.marker['bundle']
        shutil.copytree(self.kit / 'pair' / self.marker['bundle'], self.bundle)

    def check(self, *, digest=MANIFEST_SHA, selected=None, match=None, bundle_version='1', effect_version=0x8001):
        return inspect_marker(self.manifest, self.base, digest,
                              self.bundle if selected is None else selected,
                              self.record['match_name'] if match is None else match,
                              bundle_version, effect_version)

    def test_unchanged_signed_marker_matches_reference_frames_and_native_gate(self):
        receipt = self.check()
        self.assertEqual(receipt['build_id'], RUN)
        self.assertEqual(receipt['files'], self.marker['files'])
        self.assertFalse(receipt['operation_allowed'])
        self.assertEqual(receipt['effect_version'], 0x8001)
        subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(self.bundle)], check=True)
        control = self.kit / 'control'
        checked = json.loads((control / 'checked.json').read_bytes())
        sys.path.insert(0, str(ROOT / 'experiments/startup_calibration'))
        try:
            from reference import evidence
            self.assertEqual(evidence(self.record, control, checked['owned_process']), checked)
        finally:
            sys.path.pop(0)

        includes = [flag for flag in self.marker['command'] if flag.startswith('-I') and
                    (flag.endswith('/Headers') or flag.endswith('/Headers/SP'))]
        self.assertEqual(len(includes), 2)
        headers = Path(next(flag[2:] for flag in includes if flag.endswith('/Headers')))
        for path, digest in self.record['sdk_files'].items():
            self.assertEqual(hashlib.sha256((headers.parent / path).read_bytes()).hexdigest(), digest)
        command = [sys.executable, '-B',
            str(ROOT / 'experiments/ordinary_discovery/selected_module.py'), str(self.manifest),
            '--owned-base', str(self.base), '--sha256', MANIFEST_SHA, '--selected', str(self.bundle),
            '--match', self.record['match_name'], '--bundle-version', '1', '--effect-version', '0x8001',
            '--reference-marker']
        cli = subprocess.check_output([*command, '--header'], text=True, timeout=15)
        self.assertEqual(cli.rstrip('\n'), header(receipt).rstrip('\n'))
        snapshot = json.loads(subprocess.check_output([*command, '--snapshot'], timeout=30))
        self.assertFalse(snapshot['operation_allowed'])
        self.assertEqual(snapshot['snapshot'], {
            'status': 'LOCAL_SNAPSHOT_READY',
            'file_count': 4,
            'byte_count': 58913,
            'binary_sha256': self.marker['binary_sha256'],
            'resource_sha256': next(digest for name, digest in self.marker['files'].items()
                                    if name.endswith('.rsrc')),
            'registration': 'NOT_RUN',
        })
        (self.base / 'SelectedReferenceConfig.hpp').write_text(cli)
        binary = self.base / 'selected-reference-test'
        sanitizer = os.environ.get('AEHL_SELECTED_SANITIZER', 'address,undefined')
        self.assertIn(sanitizer, ('address,undefined', 'thread'))
        subprocess.run(['clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0',
                        '-Wall', '-Wextra', '-Werror', '-fsanitize=' + sanitizer,
                        '-I' + str(self.base), '-I' + str(ROOT / 'experiments/ordinary_discovery'),
                        *includes, str(ROOT / 'tests/selected_reference_marker.cpp'), '-o', str(binary)],
                       check=True, timeout=45)
        subprocess.run([str(binary)], check=True, timeout=15)

    def test_wrong_selection_version_and_incomplete_inventory_are_refused(self):
        for args in ({'selected': self.kit / 'pair' / self.bundle.name},
                     {'selected': self.kit / self.bundle.name}, {'match': 'AEHL.M.foreign'},
                     {'bundle_version': '2'}, {'effect_version': 0x8002}, {'digest': '0' * 64}):
            with self.subTest(args=args), self.assertRaises((OSError, ValueError)):
                self.check(**args)
        resource = next((self.bundle / 'Contents/Resources').iterdir())
        original = resource.read_bytes()
        resource.unlink()
        with self.assertRaises((OSError, ValueError)):
            self.check()
        resource.write_bytes(original)
        (self.bundle.parent / 'unselected').mkdir()
        with self.assertRaises((OSError, ValueError)):
            self.check()

    def test_admission_observes_only_exact_owned_snapshot_and_current_sdk(self):
        (self.base / 'SelectedReferenceConfig.hpp').write_text(header(self.check()))
        binary = self.base / 'selected-admission-test'
        includes = [flag for flag in self.marker['command'] if flag.startswith('-I') and
                    (flag.endswith('/Headers') or flag.endswith('/Headers/SP'))]
        self.assertEqual(len(includes), 2)
        sanitizer = os.environ.get('AEHL_SELECTED_SANITIZER', 'address,undefined')
        self.assertIn(sanitizer, ('address,undefined', 'thread'))
        subprocess.run(['clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0',
                        '-Wall', '-Wextra', '-Werror', '-fsanitize=' + sanitizer, '-I' + str(self.base),
                        '-I' + str(ROOT / 'experiments/ordinary_discovery'),
                        *includes, str(ROOT / 'tests/selected_admission_native.cpp'), '-o', str(binary)],
                       check=True, timeout=45)
        subprocess.run([str(binary)], check=True, timeout=15)

    def test_admission_bridge_preserves_owner_deadline_and_one_shot_refusal(self):
        binary, control = self.base / 'admission-bridge', self.base / 'control'
        sys.path.insert(0, str(ROOT / 'tools'))
        try:
            from agent_build_identity import SELECTED_REFERENCE
        finally:
            sys.path.pop(0)
        subprocess.run([rust_compiler(), '--edition=2024', '-D', 'warnings',
                        str(ROOT / 'tests/selected_admission_state.rs'), '-o', str(binary)],
                       env={**os.environ, 'AEHL_SELECTED_CONTROL': str(control),
                            'AEHL_EXPECTED_REFERENCE': SELECTED_REFERENCE}, check=True, timeout=60)
        for mode in ('valid', 'rendering', 'stale', 'before-birth', 'repeated-panel', 'injected-id',
                     'foreign-owner', 'foreign-evidence', 'foreign-reference', 'old-receipt', 'partial-receipt',
                     'old-completion', 'unknown-sdk', 'lost-during', 'bad-count', 'expired-during'):
            with self.subTest(mode=mode):
                control.mkdir(mode=0o700)
                try:
                    subprocess.run([str(binary), mode], check=True, timeout=8)
                finally:
                    shutil.rmtree(control)

    def test_exact_signed_executable_can_drain_readers_without_any_registration(self):
        record = self.check()
        (self.base / 'SelectedReferenceConfig.hpp').write_text(header(record))
        subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(self.bundle)], check=True)
        original = self.kit / 'pair' / self.bundle.name
        pins = self.marker['files']
        source = {name: hashlib.sha256((original / name).read_bytes()).hexdigest() for name in pins}
        self.assertEqual(source, pins)
        self.assertEqual({name: hashlib.sha256((self.bundle / name).read_bytes()).hexdigest()
                          for name in pins}, pins)
        binary = self.base / 'selected-executable-test'
        includes = [flag for flag in self.marker['command'] if flag.startswith('-I') and
                    (flag.endswith('/Headers') or flag.endswith('/Headers/SP'))]
        self.assertEqual(len(includes), 2)
        sanitizer = os.environ.get('AEHL_SELECTED_SANITIZER', 'address,undefined')
        self.assertIn(sanitizer, ('address,undefined', 'thread'))
        subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0',
                        '-Wall', '-Wextra', '-Werror', '-fsanitize=' + sanitizer, '-I' + str(self.base),
                        '-I' + str(ROOT / 'experiments/ordinary_discovery'), *includes,
                        str(ROOT / 'tests/selected_executable_native.cpp'), '-o', str(binary)],
                       check=True, timeout=45)
        for mode in ('readers', 'unloaded', 'expired', 'cancelled-before-acquire', 'tampered', 'stale-image'):
            with self.subTest(mode=mode):
                subprocess.run([str(binary), mode], check=True, timeout=15)
        self.assertEqual({name: hashlib.sha256((original / name).read_bytes()).hexdigest()
                          for name in pins}, source)

    def test_executable_cli_reports_only_local_lifetime_for_the_exact_reference(self):
        command = [sys.executable, '-B', str(ROOT / 'experiments/ordinary_discovery/selected_module.py'),
                   str(self.manifest), '--owned-base', str(self.base), '--sha256', MANIFEST_SHA,
                   '--selected', str(self.bundle), '--match', self.record['match_name'],
                   '--bundle-version', '1', '--effect-version', '0x8001', '--reference-marker', '--executable']
        initial = {path: (path.stat().st_ino, hashlib.sha256(path.read_bytes()).hexdigest())
                   for name in self.marker['files'] for path in (self.bundle / name,)}
        report = json.loads(subprocess.check_output(command, timeout=35))
        self.assertIs(report['operation_allowed'], False)
        resource = next(digest for name, digest in self.marker['files'].items() if name.endswith('.rsrc'))
        self.assertEqual(report['executable'], dict(status='LOCAL_EXECUTABLE_RELEASED', registration='NOT_RUN',
                                                   file_count=4, byte_count=58913, readers=2,
                                                   binary_sha256=self.marker['binary_sha256'],
                                                   resource_sha256=resource))
        for flags in (['--executable'], ['--snapshot'], ['--reference-marker', '--snapshot', '--executable']):
            with self.subTest(flags=flags):
                refused = subprocess.run([*command[:-2], *flags], capture_output=True, timeout=15)
                self.assertEqual(refused.returncode, 2)
                self.assertEqual(refused.stdout, b'')
        self.assertEqual({path: (path.stat().st_ino, hashlib.sha256(path.read_bytes()).hexdigest())
                          for path in initial}, initial)

    def test_tampered_bytes_and_recomputed_manifest_are_refused(self):
        resource = next((self.bundle / 'Contents/Resources').iterdir())
        data = resource.read_bytes()
        resource.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        with self.assertRaises((OSError, ValueError)):
            self.check()
        self.marker['files'][resource.relative_to(self.bundle).as_posix()] = hashlib.sha256(resource.read_bytes()).hexdigest()
        raw = json.dumps(self.record).encode()
        self.manifest.write_bytes(raw)
        with self.assertRaises((OSError, ValueError)):
            self.check(digest=hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    unittest.main()
