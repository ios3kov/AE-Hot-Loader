"""Offline checks for the native and bridged Simplest alpha receipts."""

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
        self.frames = self.make_frames(self.record)

    def make_frames(self, record):
        frames = {}
        bridge = record['simplest'] in ('bridge', 'hot')
        jobs = [('A', 1, 'ON', 20, 'FULL', 11, 12, 0, 1), ('B', 2, 'ON', 60, 'SHIFT16', 12, 15, 1, 2)]
        if bridge:
            jobs.extend([('REOPEN', 3, 'ON', 60, 'SHIFT16', 44, 45, 2, 3),
                         ('OFF', 2, 'OFF', 60, 'SHIFT16', 45, 46, 3, 3)])
        else:
            jobs.append(('OFF', 2, 'OFF', 60, 'SHIFT16', 15, 16, 'NA', 'NA'))
        for state, time, enabled, opacity, scene, before, after, count_before, count_after in jobs:
            if not bridge:
                count_before = count_after = 'NA'
            meta = dict(build=record['build_id'], key=KEY, state=state, request=record['run_id'] + '-' + state,
                        working_space='NONE', counter_before=count_before, counter_after=count_after,
                        revision_before=before, revision=after, opacity=opacity, scene=scene)
            queue = dict(status='DONE', stage='after-render', state=state, effect=enabled,
                         format='PNG Sequence', channels='RGB + Alpha', width=WIDTH, height=HEIGHT,
                         time=f'{time}/24', duration='1/24', revision=after, opacity=opacity, scene=scene,
                         inventory_complete='YES', templates=INVENTORY, selected_template=TEMPLATE)
            frames[state] = (receipt('AEHL-REFERENCE-1', meta), receipt('AEHL-CAL-QUEUE-1', queue),
                             png(self.rows['B' if state == 'REOPEN' else state]))
        return frames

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

    def test_bridge_matches_pinned_native_and_requires_fresh_reopen_render(self):
        record = dict(self.record, simplest='bridge')
        frames = self.make_frames(record)
        report = self.verify(frames, record)
        self.assertEqual(report['pixel_status'], 'PASS')
        self.assertEqual(report['native_run_id'], '4507d71b5eb24082862f7bf74c408e19')
        self.assertEqual(report['jobs']['REOPEN']['rgba_sha256'], report['jobs']['B']['rgba_sha256'])
        changes = (
            ('A', 0, b'counter_before=0', b'counter_before=1'),
            ('REOPEN', 0, b'counter_before=2', b'counter_before=1'),
            ('REOPEN', 0, b'counter_after=3', b'counter_after=2'),
            ('REOPEN', 1, b'time=3/24', b'time=2/24'),
            ('REOPEN', 1, b'revision=45', b'revision=15'),
            ('OFF', 0, b'counter_after=3', b'counter_after=4'),
            ('OFF', 0, b'revision_before=45', b'revision_before=44'),
        )
        for state, part, original, changed in changes:
            with self.subTest(state=state, changed=changed), self.assertRaises(ValueError):
                row = list(frames[state])
                self.assertIn(original, row[part])
                row[part] = row[part].replace(original, changed)
                self.verify(dict(frames, **{state: tuple(row)}), record)
        native_run = report['native_run_id']
        replay = dict(record, run_id=native_run, build_id='f' * 40 + ':' + native_run, seed=int(native_run[:6], 16))
        with self.assertRaisesRegex(ValueError, 'native reference cannot double as a bridge run'):
            self.verify(self.make_frames(replay), replay)

    def test_bridge_reopen_is_tied_to_owned_process_and_saved_bytes(self):
        record = dict(self.record, simplest='bridge')
        jobs = self.verify(self.make_frames(record), record)['jobs']
        observed = {'pid': 123, 'start': '456.000789'}
        aep = b'RIFX\0\0\0\x08Egg!aepx'
        common = dict(build=record['build_id'], key=KEY, pid=123, birth=456000789,
                      project_sha256=hashlib.sha256(aep).hexdigest(), blank='YES', opacity=60,
                      scene='SHIFT16', revision_before=15, revision_after=44)

        def verify(fields, project=aep):
            return REFERENCE.verify_reopen(record, KEY, observed, jobs, receipt('AEHL-SIMPLEST-REOPEN-1', fields),
                                           project)

        self.assertEqual(verify(common)['project_sha256'], common['project_sha256'])
        for field, value in (('pid', 124), ('birth', 456000790), ('blank', 'NO'), ('opacity', 20),
                             ('scene', 'FULL'), ('revision_before', 12), ('revision_after', 15)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(dict(common, **{field: value}))
        with self.assertRaises(ValueError):
            verify(common, aep + b'changed')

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

    def test_bridge_registry_requires_absence_and_no_public_guest_match(self):
        package = REFERENCE.live.simplest_package()
        sha = package.FILES[package.BINARY]
        record = dict(self.record, simplest='bridge', marker_version=0x8001,
                      match_name='AEHL.O.' + self.record['run_id'][:24],
                      simplest_guest=dict(bundle=package.BUNDLE, files=package.FILES),
                      config=dict(calibration_guest_sha256=sha))
        observed = {'pid': 123, 'start': '456.000789'}
        names = {'installed_key': KEY, 'count': 804, 'terminal': 'EXPLICIT_NONE'}
        common = dict(build=record['build_id'], mode='bridge', key=KEY, pid=123, birth=456000789,
                      count=804, traversed=804, terminal='EXPLICIT_NONE', registry_sha256='a' * 64,
                      target_matches=1, guest_matches=0, guest_sha256=sha)
        before = receipt('AEHL-SIMPLEST-1', dict(common, phase='BEFORE', guest_image='ABSENT'))
        after = receipt('AEHL-SIMPLEST-1', dict(common, phase='AFTER', guest_image='EXACT_OWN_RESIDENT_IMAGE'))

        def verify(prior=before, final=after, manifest=record):
            return REFERENCE.verify_simplest_registry(manifest, KEY, observed, names, prior, final)

        self.assertEqual(verify()['status'], 'PASS')
        for old, new in ((b'guest_matches=0', b'guest_matches=1'), (b'target_matches=1', b'target_matches=2'),
                         (b'mode=bridge', b'mode=native'), (b'a' * 64, b'b' * 64)):
            with self.subTest(new=new), self.assertRaises(ValueError):
                verify(final=after.replace(old, new))
        with self.assertRaises(ValueError):
            verify(prior=before.replace(b'guest_image=ABSENT', b'guest_image=EXACT_OWN_RESIDENT_IMAGE'))
        with self.assertRaises(ValueError):
            verify(manifest=dict(record, match_name='ADBE Simplest'))

    def test_startup_absence_binds_file_memory_and_registry_to_the_same_process(self):
        package = REFERENCE.live.simplest_package()
        sha = package.FILES[package.BINARY]
        module = '/owned test/private/Simplest.plugin/Contents/MacOS/Simplest'
        record = dict(self.record, simplest='absence', marker_version=0x8001,
                      match_name='AEHL.O.' + self.record['run_id'][:24],
                      reference_queue=True, explicit_terminal=True,
                      simplest_guest=dict(bundle=package.BUNDLE, files=package.FILES),
                      simplest_directory=dict(dev=16777231, ino=241514630),
                      config=dict(calibration_guest_sha256=sha, calibration_guest_module=module,
                                  calibration_name='Test Bridge'))
        observed = {'pid': 123, 'start': '456.000789'}
        names = {'installed_key': KEY, 'count': 801, 'terminal': 'EXPLICIT_NONE'}
        fields = dict(build=record['build_id'], mode='absence', key=KEY, pid=123, birth=456000789,
                      count=801, traversed=801, terminal='EXPLICIT_NONE', registry_sha256='a' * 64,
                      target_matches=1, guest_matches=0, guest_sha256=sha, phase='BEFORE',
                      guest_image='ABSENT', guest_file='ABSENT', guest_module_hex=module.encode().hex(),
                      guest_uuid='46ab184e7186320db225129c79dcdc5e',
                      directory_dev=16777231, directory_ino=241514630)

        def verify(raw=None, manifest=record, process=observed, registry=names):
            if raw is None:
                raw = receipt('AEHL-SIMPLEST-1', fields)
            return REFERENCE.verify_absence(manifest, KEY, process, registry, raw)

        self.assertEqual(verify(), dict(status='PASS', before={key: str(value) for key, value in fields.items()}))
        mutations = dict(build='foreign', mode='bridge', key=KEY + 1, pid=124, birth=456000790,
                         count=802, traversed=800, terminal='UNKNOWN', registry_sha256='unknown',
                         target_matches=2, guest_matches=1, guest_sha256='b' * 64, phase='AFTER',
                         guest_image='EXACT_OWN_RESIDENT_IMAGE', guest_file='PRESENT',
                         guest_uuid='46ab184e7186320db225129c79dcdc5f',
                         guest_module_hex=(module + '.next').encode().hex(),
                         directory_dev=16777232, directory_ino=241514631, counter_after=1)
        for name, value in mutations.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify(receipt('AEHL-SIMPLEST-1', dict(fields, **{name: value})))
        for name in ('guest_file', 'guest_image', 'guest_uuid', 'directory_ino'):
            missing = {field: value for field, value in fields.items() if field != name}
            with self.subTest(missing=name), self.assertRaises(ValueError):
                verify(receipt('AEHL-SIMPLEST-1', missing))
        with self.assertRaises(ValueError):
            verify(receipt('AEHL-SIMPLEST-1', fields) + b'guest_file=ABSENT\n')
        with self.assertRaises(ValueError):
            verify(process=dict(observed, start='456.000790'))
        with self.assertRaises(ValueError):
            verify(registry=dict(names, installed_key=KEY + 1))
        with self.assertRaises(ValueError):
            verify(manifest=dict(record, simplest='bridge'))

        with tempfile.TemporaryDirectory(prefix='aehl-absence-receipts-') as directory:
            control = Path(directory).resolve()

            def write(name, raw):
                path = control / name
                path.write_bytes(raw)
                path.chmod(0o600)

            build = record['build_id']
            result = dict(build=build, key=KEY, status='LISTED_OBSERVED', stage='registry-observation',
                          apply='NOT_RUN', render='NOT_RUN', cleanup='PASS', cleanup_safe='YES')
            write('result', receipt('AEHL-CAL-RESULT-2', result))
            write('cleanup-safe', f'AEHL-CAL-CLEANUP-1\nbuild={build}\npid=123\nbirth=456000789\n'
                                  f'AEHL-CAL-OWNED-1\n17\n'.encode('ascii'))
            bridge_name = record['config']['calibration_name'].encode().hex()
            bridge_match = record['match_name'].encode().hex()
            write('marker-startup', receipt('AEHL-CAL-MARKER-STARTUP-1', dict(
                build=build, binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
                metadata_entry_present=1, context_ready=1, last_callback_result=0, registration_started=1,
                registration_completed=1, global_setup_calls=0, parameter_setup_calls=0,
                registration_name_hex=bridge_name, registration_match_hex=bridge_match)))
            for index in range(3):
                write(f'names-{index}', receipt('AEHL-CAL-NAMES-1', dict(
                    build=build, sample=index, count=801, traversed=801, terminal='EXPLICIT_NONE', exact=1,
                    revision=17, complete='YES', stage='name-observation-complete', own_observations=1,
                    own_0_key=KEY, own_0_name_hex=bridge_name, own_0_match_hex=bridge_match)))
            write('simplest-before', receipt('AEHL-SIMPLEST-1', fields))
            report = REFERENCE.evidence(record, control, observed)
            self.assertEqual(report['registration_scope'], 'BRIDGE_ONLY')
            self.assertEqual((report['application'], report['render']), ('NOT_RUN', 'NOT_RUN'))
            self.assertEqual(report['enumeration']['revision'], 17)
            self.assertEqual(REFERENCE.job_states(record), ())
            for name in ('begin', 'consumed', 'Simplest.aep', 'queue-A', 'simplest-after'):
                path = control / name
                path.touch()
                with self.subTest(path=name), self.assertRaisesRegex(ValueError, 'project or queue activity'):
                    REFERENCE.evidence(record, control, observed)
                path.unlink()
            for name in ('apply', 'render'):
                write('result', receipt('AEHL-CAL-RESULT-2', dict(result, **{name: 'PASS'})))
                with self.subTest(operation=name), self.assertRaisesRegex(ValueError, 'read-only observation'):
                    REFERENCE.evidence(record, control, observed)

            hot = dict(record, simplest='hot')
            (control / 'result').unlink()
            (control / 'cleanup-safe').unlink()
            (control / 'marker-startup').rename(control / 'marker-absent')
            (control / 'simplest-before').rename(control / 'simplest-absent')
            phase = dict(build=build, pid=123, birth=456000789, key=KEY, revision=1)
            for index in range(3):
                name = f'names-{index}'
                write(name, (control / name).read_bytes().replace(b'revision=17\n', b'revision=1\n'))
            write('hot-ready', receipt('AEHL-SIMPLEST-HOT-1', dict(phase, phase='READY')))
            for name in REFERENCE.job_states(hot):
                (control / f'queue-{name}').mkdir(mode=0o700)
            baseline = REFERENCE.hot_ready(hot, control, observed)
            self.assertEqual(baseline['simplest_absence'], verify())
            premature = control / 'queue-A/control00001.png'
            premature.touch()
            with self.assertRaisesRegex(ValueError, 'empty'):
                REFERENCE.hot_ready(hot, control, observed)
            premature.unlink()

            def write_phase(name, value):
                write(name, receipt('AEHL-SIMPLEST-HOT-1', dict(phase, phase=value)))

            write('hot-selected', receipt('AEHL-SIMPLEST-HOT-1', dict(phase, phase='SELECTED', revision=18)))
            with self.assertRaisesRegex(ValueError, 'phase SELECTED'):
                REFERENCE.hot_phase(hot, control, baseline, 'SELECTED')
            write_phase('hot-selected', 'SELECTED')
            self.assertEqual(REFERENCE.hot_phase(hot, control, baseline, 'SELECTED')['revision'], '1')
            write_phase('hot-accepted', 'ACCEPTED')
            with self.assertRaisesRegex(ValueError, 'premature Simplest activity'):
                REFERENCE.hot_phase(hot, control, baseline, 'SELECTED')
            write_phase('hot-repeat', 'REPEAT_REFUSED')

            write('result', receipt('AEHL-CAL-RESULT-2', dict(build=build, key=KEY,
                status='LISTED_APPLIED_QUEUE_EXPORTED', stage='queue-control', render='QUEUE_PIXEL_CHECK_PENDING',
                cleanup='PASS', cleanup_safe='YES')))
            write('cleanup-safe', f'AEHL-CAL-CLEANUP-1\nbuild={build}\npid=123\nbirth=456000789\n'
                                  'AEHL-CAL-OWNED-1\n46\n'.encode('ascii'))
            start = (control / 'marker-absent').read_bytes().replace(b'_setup_calls=0', b'_setup_calls=1')
            write('marker-startup', start)
            write('begin', (build + '\n').encode('ascii'))
            write('color-engine', b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n')
            write('color-adjusted', b'AEHL-CAL-COLOR-1\n')
            ready_registry = {name: value for name, value in fields.items()
                              if name not in ('guest_uuid', 'guest_file', 'guest_module_hex',
                                              'directory_dev', 'directory_ino')}

            def write_registry(digest='a' * 64):
                write('simplest-before', receipt('AEHL-SIMPLEST-1', dict(
                    ready_registry, mode='bridge', registry_sha256=digest)))
                write('simplest-after', receipt('AEHL-SIMPLEST-1', dict(
                    ready_registry, mode='bridge', registry_sha256=digest, phase='AFTER',
                    guest_image='EXACT_OWN_RESIDENT_IMAGE')))

            write_registry()
            project = b'owned synthetic project bytes'
            write('Simplest.aep', project)
            write('simplest-objects', receipt('AEHL-SIMPLEST-OBJECTS-1', dict(
                before='19/10/3', after='19/10/3', key=KEY, path_hex=str(control / 'Simplest.aep').encode().hex())))
            write('simplest-reopen', receipt('AEHL-SIMPLEST-REOPEN-1', dict(
                build=build, key=KEY, pid=123, birth=456000789, project_sha256=hashlib.sha256(project).hexdigest(),
                blank='YES', revision_before=15, revision_after=44, opacity=60, scene='SHIFT16')))
            for name, (meta, queue, image) in self.make_frames(hot).items():
                write(f'metadata-{name}', meta)
                write(f'response-{name}', queue)
                write(f'started-{name}', (hot['run_id'] + f'-{name}\n').encode('ascii'))
                frame = 1 if name == 'A' else 3 if name == 'REOPEN' else 2
                write(f'queue-{name}/control{frame:05d}.png', image)
            report = REFERENCE.evidence(hot, control, observed, baseline)
            self.assertEqual(report['frames']['pixel_status'], 'PASS')
            self.assertEqual(report['hot']['repeat']['phase'], 'REPEAT_REFUSED')
            write_phase('hot-repeat', 'ACCEPTED')
            with self.assertRaisesRegex(ValueError, 'phase REPEAT_REFUSED'):
                REFERENCE.evidence(hot, control, observed, baseline)
            write_phase('hot-repeat', 'REPEAT_REFUSED')
            write_registry('b' * 64)
            with self.assertRaisesRegex(ValueError, 'Simplest registry'):
                REFERENCE.evidence(hot, control, observed, baseline)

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

    def test_bridge_queue_and_snapshot_hold_the_shift_after_reopen(self):
        source = r'''
#include "GainSnapshot.hpp"
#include <iostream>

int main(int argc, char** argv) {
    constexpr auto match = "AEHL.O.0123456789abcdef01234567";
    if (argc != 2) return 1;
    const std::string_view state = argv[1];
    if (state == "snapshot") {
        std::cout << gain_snapshot::Script("own fixture", match, "/owned/Simplest.aep");
        return 0;
    }
    const int step = state == "A" ? 1 : state == "B" ? 2 : state == "OFF" ? 3 : state == "REOPEN" ? 4 : 0;
    if (!step) return 2;
    const auto path = "/owned/queue-" + std::string(state);
    const auto generate = [&](const char* name, const char* saved) {
        return startup_queue::Script("own fixture", name, path, 4000000000ULL, 36,
                                     step, false, false, saved, true);
    };
    const auto rejects = [&](const char* name, const char* saved) {
        try { generate(name, saved); } catch (const std::invalid_argument&) { return true; }
        return false;
    };
    if (!rejects("ADBE Simplest", "") || !rejects("AEHL.O.0123456789abcdef0123456Z", "") ||
        !rejects(match, "/foreign/Simplest.aep") || !rejects(match, "/owned/Gain.aep") ||
        !rejects(match, step >= 3 ? "" : "/owned/Simplest.aep")) return 3;
    std::cout << gain_snapshot::QueueScript(generate(match, step >= 3 ? "/owned/Simplest.aep" : ""));
}
'''
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-reopen-') as directory:
            folder = Path(directory)
            binary = folder / 'emit'
            include = ROOT / 'experiments/startup_calibration'
            subprocess.run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-I', str(include),
                            '-DAEHL_SIMPLEST_BRIDGE=1', '-x', 'c++', '-', '-o', str(binary)],
                           input=source, text=True, check=True, timeout=30)
            scripts = []
            for state in ('snapshot', 'A', 'B', 'REOPEN', 'OFF'):
                script = folder / (state + '.js')
                script.write_bytes(subprocess.check_output([binary, state], timeout=5))
                scripts.append(script)
            subprocess.run(['node', ROOT / 'tests/startup_simplest_bridge.mjs', *scripts], check=True, timeout=10)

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
            bridge = dict(valid, simplest='bridge', marker_version=0x8001)
            self.assertEqual(load(bridge), bridge)
            for fields in ({'simplest': 'native'}, {'skeleton': 'bridge'}, {'bridge_marker': {}},
                           {'marker_version': 524288}, {'guarded_idle': True}):
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    load(dict(bridge, **fields))
            for fields in cases:
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    load(dict(valid, **fields))

    def test_simplest_render_refusal_keeps_only_owned_bounded_diagnostics(self):
        spec = importlib.util.spec_from_file_location('simplest_failure_launcher',
                                                      REFERENCE_PATH.with_name('reference_launch.py'))
        launcher = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launcher)
        record = dict(self.record, simplest='bridge')
        refusal = dict(status='REFUSED', stage='render', reason='script-exception', inventory_complete='YES',
                       templates=INVENTORY, selected_template=TEMPLATE)
        base_message = 'REFUSED A stage=render reason=script-exception'
        diagnostic = dict(build=record['build_id'], key=KEY, state='A', stage='InputType', error=516, detail=0,
                          calls=1, completed=0, params=2, input_type=1, slider_type=10, input_flags=0,
                          output_flags=2, scratch_flags=0, left=0, top=0, right=64, bottom=48)
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-refusal-') as directory:
            folder = Path(directory).resolve()

            def write(name, data):
                path = folder / name
                path.write_bytes(data)
                path.chmod(0o600)

            write('started-A', (record['run_id'] + '-A\n').encode('ascii'))

            def message(fields, manifest=record):
                write('response-A', receipt('AEHL-CAL-QUEUE-1', fields))
                return launcher.refusal_message(manifest, folder)

            self.assertEqual(message(refusal), base_message)
            valid = dict(refusal, script_error=516, script_line='UNAVAILABLE')
            self.assertEqual(message(valid), base_message + ' script_error=516 script_line=UNAVAILABLE')
            for fields in (dict(refusal, script_error=516), dict(valid, script_error=2147483648),
                           dict(valid, script_line='path'), dict(valid, reason='not-done')):
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    message(fields)
            with self.assertRaises(ValueError):
                message(valid, self.record)

            def read_diagnostic(fields):
                write('diagnostic-A', receipt('AEHL-SIMPLEST-RENDER-1', fields))
                return launcher.render_diagnostic(record, folder, str(KEY))

            self.assertEqual(launcher.render_diagnostic(record, folder, str(KEY)), '')
            self.assertIn(' last_render=A render_stage=InputType error=516', read_diagnostic(diagnostic))
            for field, value in (('build', 'foreign'), ('key', KEY + 1), ('state', 'B'),
                                 ('stage', 'Unchecked'), ('error', 2147483648)):
                with self.subTest(field=field):
                    self.assertEqual(read_diagnostic(dict(diagnostic, **{field: value})), '')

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
