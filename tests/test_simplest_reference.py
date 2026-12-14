"""Offline checks for the native Simplest alpha reference."""

import hashlib
import importlib.util
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PATH = ROOT / 'experiments/startup_calibration/reference.py'
SPEC = importlib.util.spec_from_file_location('simplest_reference', REFERENCE_PATH)
REFERENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REFERENCE)

KEY = 796
WIDTH, HEIGHT = 64, 48
TEMPLATE = '_HIDDEN%20X-Factor%208'
INVENTORY = ('png:PNG%20Sequence:RGB;'
             '_HIDDEN%20X-Factor%208:PNG%20Sequence:RGB%20%2B%20Alpha;'
             '_HIDDEN%20X-Factor%208%20Premul:PNG%20Sequence:RGB%20%2B%20Alpha;'
             '_HIDDEN%20X-Factor%2016:PNG%20Sequence:RGB%20%2B%20Alpha;')


def receipt(header, fields):
    return (header + '\n' + ''.join(f'{key}={value}\n' for key, value in fields.items())).encode('ascii')


def png_chunk(kind, data):
    payload = kind + data
    return struct.pack('>I', len(data)) + payload + struct.pack('>I', zlib.crc32(payload))


def png(row, color_type=6):
    header = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, color_type, 0, 0, 0)
    scanlines = (b'\0' + row) * HEIGHT
    return (b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR', header) +
            png_chunk(b'IDAT', zlib.compress(scanlines)) + png_chunk(b'IEND', b''))


def rgba_row(alpha, transparent_left=0):
    return bytes(4 * transparent_left) + bytes((0, 0, 0, alpha)) * (WIDTH - transparent_left)


class SimplestReferenceTests(unittest.TestCase):
    def setUp(self):
        run = 'b12c34' + 'a' * 26
        self.record = {'build_id': 'f' * 40 + ':' + run, 'run_id': run,
                       'simplest': 'native', 'seed': int(run[:6], 16)}
        self.rows = {'A': rgba_row(51), 'B': rgba_row(153, 16), 'OFF': rgba_row(255, 16)}
        self.frames = {}
        jobs = (('A', 1, 'ON', 20, 'FULL', 11, 12),
                ('B', 2, 'ON', 60, 'SHIFT16', 12, 15),
                ('OFF', 2, 'OFF', 60, 'SHIFT16', 15, 16))
        for state, time, enabled, opacity, scene, before, after in jobs:
            meta = dict(build=self.record['build_id'], key=KEY, state=state, request=f'{run}-{state}',
                        working_space='NONE', counter_before='NA', counter_after='NA',
                        revision_before=before, revision=after, opacity=opacity, scene=scene)
            queue = dict(status='DONE', stage='after-render', state=state, effect=enabled,
                         format='PNG Sequence', channels='RGB + Alpha', width=WIDTH, height=HEIGHT,
                         time=f'{time}/24', duration='1/24', revision=after, opacity=opacity, scene=scene,
                         inventory_complete='YES', templates=INVENTORY, selected_template=TEMPLATE)
            self.frames[state] = (receipt('AEHL-REFERENCE-1', meta), receipt('AEHL-CAL-QUEUE-1', queue),
                                  png(self.rows[state]))

    def verify(self, frames=None, record=None):
        return REFERENCE.verify_simplest_frames(self.record if record is None else record, KEY,
                                                self.frames if frames is None else frames)

    def test_alpha_and_disabled_control_match_every_pixel(self):
        report = self.verify()
        self.assertEqual(report['pixel_status'], 'PASS')
        self.assertEqual(set(report['jobs']), set(self.frames))
        for state, row in self.rows.items():
            with self.subTest(state=state):
                job = report['jobs'][state]
                self.assertEqual(job['source_channels'], 4)
                self.assertEqual(job['rgba_sha256'], hashlib.sha256(row * HEIGHT).hexdigest())

    def test_rejects_rgb_export_wrong_alpha_and_wrong_transparent_edge(self):
        metadata, queue, _ = self.frames['B']
        wrong_rgb = bytearray(self.rows['B'])
        wrong_rgb[16 * 4] = 1
        cases = {
            'implicit opaque alpha': png(bytes(WIDTH * 3), color_type=2),
            'wrong effect alpha': png(rgba_row(152, 16)),
            'mistaken disabled control': self.frames['OFF'][2],
            'geometry shifted one pixel': png(rgba_row(153, 15)),
            'unexpected nonzero rgb': png(wrong_rgb),
        }
        for case, image in cases.items():
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.verify(dict(self.frames, B=(metadata, queue, image)))
        with self.assertRaises(ValueError):
            self.verify(dict(self.frames, OFF=(*self.frames['OFF'][:2], self.frames['B'][2])))

    def test_rejects_wrong_queue_settings_and_stale_provenance(self):
        metadata, queue, image = self.frames['B']
        changes = (
            (0, b'opacity=60\n', b'opacity=20\n'),
            (0, b'scene=SHIFT16\n', b'scene=FULL\n'),
            (0, b'counter_after=NA\n', b'counter_after=1\n'),
            (0, b'revision_before=12\n', b'revision_before=11\n'),
            (1, b'scene=SHIFT16\n', b'scene=FULL\n'),
            (1, b'time=2/24\n', b'time=1/24\n'),
            (1, b'channels=RGB + Alpha\n', b'channels=RGB\n'),
            (1, b'selected_template=_HIDDEN%20X-Factor%208\n',
             b'selected_template=_HIDDEN%20X-Factor%208%20Premul\n'),
            (1, b'selected_template=_HIDDEN%20X-Factor%208\n', b'selected_template=_HIDDEN%20X-Factor%2016\n'),
        )
        for part, old, new in changes:
            with self.subTest(part=part, old=old, new=new), self.assertRaises(ValueError):
                frame = [metadata, queue, image]
                self.assertIn(old, frame[part])
                frame[part] = frame[part].replace(old, new)
                self.verify(dict(self.frames, B=tuple(frame)))

    def test_rejects_mixed_modes_and_incomplete_queue(self):
        for fields in ({'simplest': 'bridge'}, {'simplest': None}, {'skeleton': 'native'},
                       {'skeleton': 'bridge'}, {'bridge_marker': {'bundle': 'foreign'}}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.verify(record=dict(self.record, **fields))
        with self.assertRaises(ValueError):
            self.verify({key: self.frames[key] for key in ('A', 'B')})
        for checker, record in ((REFERENCE.verify_frames, self.record),
                                (REFERENCE.verify_gain_frames, dict(self.record, skeleton='native'))):
            with self.subTest(checker=checker.__name__), patch.object(REFERENCE, '_verify_frames') as verify:
                with self.assertRaises(ValueError):
                    checker(record, KEY, self.frames)
                verify.assert_not_called()

    def test_native_registry_requires_pinned_guest_and_live_image_receipt(self):
        package = REFERENCE.live.simplest_package()
        guest = {'bundle': 'Simplest.plugin', 'files': dict(package.FILES)}
        sha = '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b'
        record = dict(self.record, marker_version=524288, match_name='ADBE Simplest',
                      simplest_guest=guest, config={'calibration_guest_sha256': sha})
        observed = {'pid': 123, 'start': '456.000789'}
        names = {'installed_key': KEY, 'count': 804, 'terminal': 'EXPLICIT_NONE'}
        common = dict(build=record['build_id'], mode='native', key=KEY, pid=123, birth=456000789,
                      count=804, traversed=804, terminal='EXPLICIT_NONE', registry_sha256='a' * 64,
                      target_matches=1, guest_matches=1, guest_sha256=sha)
        before = receipt('AEHL-SIMPLEST-1', dict(common, phase='BEFORE', guest_image='NOT_REQUIRED'))
        after = receipt('AEHL-SIMPLEST-1', dict(common, phase='AFTER', guest_image='EXACT_OWN_RESIDENT_IMAGE'))

        def verify(**changes):
            values = dict(record=record, key=KEY, observed=observed, names=names, before=before, after=after)
            return REFERENCE.verify_simplest_registry(**dict(values, **changes))

        self.assertEqual(verify()['status'], 'PASS')
        cases = {
            'foreign process': {'observed': dict(observed, pid=124)},
            'wrong plugin version': {'record': dict(record, marker_version=524289)},
            'wrong package digest': {'record': dict(record, config={'calibration_guest_sha256': 'b' * 64})},
            'different bundle files': {'record': dict(record, simplest_guest=dict(guest, files={}))},
            'ambiguous registry': {'names': dict(names, terminal='UNKNOWN')},
            'different image': {'after': after.replace(b'EXACT_OWN_RESIDENT_IMAGE', b'NOT_REQUIRED')},
            'registry drift': {'after': after.replace(b'a' * 64, b'b' * 64)},
            'duplicate match': {'after': after.replace(b'guest_matches=1', b'guest_matches=2')},
        }
        for case, changes in cases.items():
            with self.subTest(case=case), self.assertRaises(ValueError):
                verify(**changes)

    def test_queue_generator_rejects_mixed_scopes(self):
        source = r'''
#include "QueueControl.hpp"

int main() {
    const auto generate = [](const char* match, int step, bool sequence, bool gain,
                             const char* saved, bool simplest) {
        return startup_queue::Script("own fixture", match, "/owned", 4000000000ULL, 11,
                                     step, sequence, gain, saved, simplest);
    };
    const auto rejects = [&](const char* match, int step, bool sequence, bool gain,
                             const char* saved, bool simplest) {
        try {
            generate(match, step, sequence, gain, saved, simplest);
            return false;
        } catch (const std::invalid_argument&) {
            return true;
        }
    };
    for (int step : {1, 2, 3}) {
        if (generate("ADBE Simplest", step, false, false, "", true).empty()) return 1;
    }
    if (generate("own.match", 1, false, false, "", false).empty()) return 2;
    if (!rejects("own.match", 1, false, false, "", true)) return 3;
    if (!rejects("ADBE Simplest", 1, false, false, "", false)) return 4;
    if (!rejects("ADBE Simplest", 1, true, false, "", true)) return 5;
    if (!rejects("ADBE Simplest", 1, false, true, "", true)) return 6;
    if (!rejects("ADBE Simplest", 3, false, false, "/owned/Gain.aep", true)) return 7;
    if (!rejects("ADBE Simplest", 4, false, false, "", true)) return 8;
}
'''
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-modes-') as directory:
            binary = Path(directory) / 'queue_modes'
            include = ROOT / 'experiments/startup_calibration'
            subprocess.run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-I', str(include),
                            '-x', 'c++', '-', '-o', str(binary)], input=source, text=True, check=True, timeout=30)
            subprocess.run([str(binary)], check=True, timeout=5)

    def test_launcher_rejects_mixed_scope_even_with_matching_manifest_hash(self):
        import json

        spec = importlib.util.spec_from_file_location('simplest_launcher', REFERENCE_PATH.with_name('reference_launch.py'))
        launcher = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launcher)
        valid = dict(self.record, reference_queue=True, marker_version=524288)
        cases = ({'simplest': 'bridge'}, {'skeleton': 'native'}, {'bridge_marker': {}},
                 {'marker_version': 557057}, {'resource_only_marker': True})
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-manifest-') as directory:
            folder = Path(directory).resolve()
            manifest = folder / 'manifest.json'

            def load(record):
                raw = json.dumps(record).encode('ascii')
                manifest.write_bytes(raw)
                manifest.chmod(0o600)
                with patch.object(launcher.ops, 'OUT', folder), \
                        patch.object(launcher.ops, 'MANIFEST_SHA', hashlib.sha256(raw).hexdigest()):
                    return launcher.manifest()

            self.assertEqual(load(valid), valid)
            for fields in cases:
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    load(dict(valid, **fields))

    def test_build_selector_refuses_unreviewed_modes_before_build(self):
        builder = REFERENCE_PATH.with_name('build.py')
        kit = str(REFERENCE.live.simplest_package().KIT)
        native = ['--simplest', 'native', '--simplest-kit', kit]
        reference = ['--reference-queue', *native]
        command = [sys.executable, '-IBS', str(builder), '--sdk', '/unused-sdk', '--expected-commit', 'f' * 40]
        cases = (
            (['--reference-queue', '--simplest', 'native'], 'without another guest'),
            (native, 'without another guest'),
            ([*reference, '--skeleton', 'native'], 'without another guest'),
            ([*reference, '--bridge-marker', '/unused-bridge'], 'without another guest'),
            ([*reference, '--simplest-kit', '/unreviewed-kit'], 'reviewed Simplest kit directory'),
            ([*reference, '--trace-identity'], 'cannot mix alternate instrumentation'),
        )
        for args, message in cases:
            with self.subTest(args=args):
                result = subprocess.run([*command, *args], text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(message, result.stderr)

    def test_bundle_gate_rejects_changed_bytes_before_signature_check(self):
        package = REFERENCE.live.simplest_package()
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-bundle-') as directory:
            base = Path(directory).resolve()
            bundle = base / package.BUNDLE
            for rel in sorted(package.DIRS):
                (bundle / rel).mkdir(mode=0o700)
            contents = {rel: rel.encode('ascii') for rel in package.FILES}
            hashes = {rel: hashlib.sha256(data).hexdigest() for rel, data in contents.items()}
            for rel, data in contents.items():
                path = bundle / rel
                path.write_bytes(data)
                path.chmod(0o500 if rel == package.BINARY else 0o400)
            with patch.object(package, 'FILES', hashes), \
                    patch.object(package.subprocess, 'check_output', return_value=b''), \
                    patch.object(package.subprocess, 'run') as signature:
                self.assertEqual(package.verify_bundle(bundle), contents)
                signature.assert_called_once()
                signature.reset_mock()
                binary = bundle / package.BINARY
                binary.chmod(0o700)
                binary.write_bytes(contents[package.BINARY] + b' changed')
                binary.chmod(0o500)
                with self.assertRaises(ValueError):
                    package.verify_bundle(bundle)
                signature.assert_not_called()


if __name__ == '__main__':
    unittest.main()
