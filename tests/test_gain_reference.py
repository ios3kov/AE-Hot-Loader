"""Offline reference, bridge and project reopen receipt checks."""
import copy
import hashlib
import importlib.util
import struct
import subprocess
import tempfile
import unittest
import zlib

from test_queue_control import ROOT, chunk
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    'gain_reference', ROOT / 'experiments/startup_calibration/reference.py')
REFERENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REFERENCE)


def receipt(schema, fields):
    return (schema + '\n' + ''.join(f'{key}={value}\n' for key, value in fields.items())).encode()


def png(level):
    header = struct.pack('>IIBBBBB', 64, 48, 8, 2, 0, 0, 0)
    rows = (b'\0' + bytes([level]) * (64 * 3)) * 48
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')


class GainReferenceTests(unittest.TestCase):
    key = 796
    process = dict(pid=123, start='123.000001')

    def frame_case(self, mode):
        run = '714622' + 'b' * 26
        record = dict(build_id='a' * 40 + ':' + run, run_id=run, seed=int(run[:6], 16),
                      skeleton=mode)
        frames = {}
        cases = [('A', 1, 20, 51, 0, 1, 3, 4), ('B', 2, 60, 153, 1, 2, 4, 5)]
        if mode == 'bridge':
            cases += [('REOPEN', 3, 60, 153, 2, 3, 7, 8), ('OFF', 2, 60, 0, 3, 3, 8, 9)]
        else:
            cases += [('OFF', 2, 60, 0, 0, 0, 5, 6)]
        for state, time, gain, level, before, after, revision_before, revision in cases:
            meta = dict(build=record['build_id'], key=self.key, state=state, request=run + '-' + state,
                        counter_before=before if mode == 'bridge' else 'NA',
                        counter_after=after if mode == 'bridge' else 'NA', working_space='NONE',
                        revision_before=revision_before, revision=revision, gain=gain)
            queue = dict(status='DONE', stage='after-render', state=state,
                         effect='OFF' if state == 'OFF' else 'ON', format='PNG Sequence',
                         channels='RGB', width=64, height=48, time=f'{time}/24', duration='1/24',
                         revision=revision, inventory_complete='YES',
                         templates='Frame:PNG%20Sequence:RGB;', selected_template='Frame', gain=gain)
            frames[state] = receipt('AEHL-REFERENCE-1', meta), receipt('AEHL-CAL-QUEUE-1', queue), png(level)
        return record, frames

    def test_profiles_verify_distinct_values_and_equal_images(self):
        for mode in ('native', 'bridge'):
            record, frames = self.frame_case(mode)
            report = REFERENCE.verify_gain_frames(record, self.key, frames)
            self.assertEqual(report['pixel_status'], 'PASS')
            for state, level in dict(A=51, B=153, OFF=0, REOPEN=153).items():
                if state in frames:
                    packed = bytes((level, level, level, 255)) * (64 * 48)
                    self.assertEqual(report['jobs'][state]['rgba_sha256'], hashlib.sha256(packed).hexdigest())

    def test_refuses_wrong_gain_wrong_pixels_and_replayed_counter(self):
        for mode in ('native', 'bridge'):
            record, frames = self.frame_case(mode)
            meta, queue, image = frames['B']
            cases = [
                (meta.replace(b'gain=60', b'gain=20'), queue, image),
                (meta, queue.replace(b'gain=60', b'gain=20'), image),
                (meta, queue, frames['A'][2]),
                (meta.replace(b'counter_before=1', b'counter_before=0') if mode == 'bridge'
                 else meta.replace(b'counter_before=NA', b'counter_before=0'), queue, image),
            ]
            for index, corrupt in enumerate(cases):
                with self.subTest(mode=mode, index=index), self.assertRaises(ValueError):
                    REFERENCE.verify_gain_frames(record, self.key, dict(frames, B=corrupt))

    def test_saved_project_is_bound_to_reopened_gain_and_fresh_frame(self):
        record, frames = self.frame_case('bridge')
        meta, queue, image = frames['REOPEN']
        for replay in [(meta, queue.replace(b'time=3/24', b'time=2/24'), image),
                       (meta.replace(b'counter_after=3', b'counter_after=2'), queue, image)]:
            with self.assertRaises(ValueError):
                REFERENCE.verify_gain_frames(record, self.key, dict(frames, REOPEN=replay))
        project = b'RIFX\x00\x00\x00\x08Egg!aepx'
        jobs = REFERENCE.verify_gain_frames(record, self.key, frames)['jobs']
        fields = dict(build=record['build_id'], pid=123, birth=123000001, key=self.key,
                      project_sha256=hashlib.sha256(project).hexdigest(), blank='YES',
                      revision_before=5, revision_after=7, gain=60)

        def verify(values, blob=project):
            return REFERENCE.verify_reopen(
                record, self.key, self.process, jobs, receipt('AEHL-GAIN-REOPEN-1', values), blob)

        self.assertEqual(verify(fields)['gain'], '60')
        for field, value in [('blank', 'NO'), ('gain', 20), ('revision_before', 4),
                             ('revision_after', 8), ('birth', 123000002), ('key', 797)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(dict(fields, **{field: value}))
        with self.assertRaises(ValueError):
            verify(fields, project + b'changed')
        with self.assertRaises(ValueError):
            REFERENCE.verify_gain_frames(record, self.key,
                                         {state: row for state, row in frames.items() if state != 'REOPEN'})

    def test_pair_rejects_invalid_scope_and_reopened_pixels(self):
        spec = importlib.util.spec_from_file_location(
            'gain_pair', ROOT / 'experiments/marker_bridge/pair.py')
        pair = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pair)
        checked = {}
        for mode, scope in [('native', 'NATIVE'), ('bridge', 'BRIDGE_ONLY')]:
            record, frames = self.frame_case(mode)
            checked[mode] = dict(registration_scope=scope,
                                 frames=REFERENCE.verify_gain_frames(record, self.key, frames))
        native, bridge = checked['native'], checked['bridge']
        result = pair.compare(native, bridge)
        self.assertEqual(result['B'], result['REOPEN'])
        for field, value in [('registration_scope', 'NATIVE'), ('pixel_status', 'UNKNOWN'),
                             ('gain', '20'), ('rgba_sha256', result['A'])]:
            damaged = copy.deepcopy(bridge)
            if field == 'registration_scope':
                damaged[field] = value
            elif field == 'pixel_status':
                damaged['frames'][field] = value
            elif field == 'gain':
                damaged['frames']['jobs']['REOPEN']['metadata'][field] = value
            else:
                damaged['frames']['jobs']['REOPEN'][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                pair.compare(native, damaged)

    def test_same_gain_snapshot_script_refuses_unknown_project_and_ids(self):
        with tempfile.TemporaryDirectory(prefix='aehl-gain-snapshot-') as tmp:
            folder = Path(tmp)
            emitter = folder / 'emit'
            subprocess.run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-Werror',
                            str(ROOT / 'tests/gain_snapshot_source.cpp'), '-o', str(emitter)],
                           check=True, capture_output=True, timeout=30)
            scripts = []
            for stage in ('unsaved', 'saved'):
                script = folder / (stage + '.js')
                script.write_bytes(subprocess.check_output([emitter, stage], timeout=5))
                scripts.append(str(script))
            for step in ('1', '2', '4', '3'):
                script = folder / (step + '.js')
                script.write_bytes(subprocess.check_output([emitter, 'queue', step], timeout=5))
                scripts.append(str(script))
            result = subprocess.run(['node', str(ROOT / 'tests/startup_gain_snapshot.mjs'), *scripts],
                                    check=True, capture_output=True, timeout=10)
            self.assertEqual(result.stdout, b'GAIN_SNAPSHOT_CASES=20 GAIN_QUEUE_CASES=4 PASS; model-only; Adobe_calls=0\n')

            command = [emitter, 'parse', '123/456/789']
            prefix = b'AEHL-CAL-OWNED-1\n'
            parsed = subprocess.run(command, input=prefix + b'36\n123/456/789\n',
                                    check=True, capture_output=True, timeout=5)
            self.assertEqual(parsed.stdout, b'36\n123/456/789\n')
            for invalid in (b'36\n123/456/999\n', b'36\n123/0/789\n',
                            b'36\n123/456/789\nextra\n', b'9007199254740992\n123/456/789\n'):
                with self.subTest(invalid=invalid):
                    parsed = subprocess.run(command, input=prefix + invalid,
                                            capture_output=True, timeout=5)
                    self.assertEqual((parsed.returncode, parsed.stdout), (2, b''))
