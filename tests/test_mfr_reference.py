"""Independent frame and evidence checks for the opt-in parallel diagnostic."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
BUILD = 'a' * 32
PAYLOAD = bytes(range(256)) * 3
REQUEST = '1797189446742-1-424077447969'
PID, BIRTH = 4321, 1797189407146858


def load_verifier():
    spec = importlib.util.spec_from_file_location(
        'mfr_reference_verifier', ROOT / 'experiments/addressed_agent/mfr.py')
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    return verifier


def independent_pixels(build, frame, payload):
    identity = build.encode('ascii') + bytes([frame])
    seed = int.from_bytes(hashlib.sha256(identity + payload).digest()[:3], 'big')
    pixels = bytearray()
    for y in range(48):
        for x in range(64):
            mask = hashlib.sha256(identity + bytes([x, y]) + payload).digest()
            pixels += bytes((
                ((17 * x + 3 * y + seed) & 255) ^ mask[0],
                ((5 * x + 29 * y + (seed >> 8)) & 255) ^ mask[1],
                (((x ^ (7 * y)) + (seed >> 16)) & 255) ^ mask[2],
                255,
            ))
    return seed, bytes(pixels)


def as_png(pixels, channels=3):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    if channels == 3:
        pixels = bytes(value for index, value in enumerate(pixels) if index % 4 != 3)
    stride = 64 * channels
    scanlines = b''.join(b'\0' + pixels[start:start + stride] for start in range(0, len(pixels), stride))
    header = struct.pack('>IIBBBBB', 64, 48, 8, 2 if channels == 3 else 6, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b'')


class MFRReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mfr = load_verifier()
        cls.fixture = {frame: independent_pixels(BUILD, frame, PAYLOAD) for frame in range(1, 24)}
        cls.images = {frame: as_png(pixels) for frame, (_, pixels) in cls.fixture.items()}

    def records(self):
        records = []
        for frame, (seed, _) in self.fixture.items():
            start = 100 * frame
            timing = (start, start + 10, start + 80, start + 90)
            if frame == 2:
                timing = (130, 140, 160, 170)
            fields = ('render_start', 'read_start', 'read_end', 'render_end')
            records.append(dict(build=BUILD, request=REQUEST, pid=PID, birth=BIRTH, frame=frame,
                                thread=200 + frame, seed=seed, **dict(zip(fields, timing))))
        return records

    def verify(self, records, images=None):
        return self.mfr.verify_frames(BUILD, REQUEST, PID, BIRTH, PAYLOAD, records,
                                      self.images if images is None else images)

    def test_frame_depends_on_actual_payload_bytes_frame_and_build(self):
        for build, frame, payload in (
            (BUILD, 1, PAYLOAD),
            (BUILD, 23, PAYLOAD),
            ('b' * 32, 1, PAYLOAD),
            (BUILD, 1, PAYLOAD[:-1] + b'\0'),
        ):
            with self.subTest(build=build, frame=frame, final_byte=payload[-1:]):
                actual = self.mfr.expected_frame(build, frame, payload)
                self.assertEqual(actual, independent_pixels(build, frame, payload)[1])

    def test_accepts_two_different_frames_and_threads_with_strict_overlap(self):
        evidence = self.verify(list(reversed(self.records())))
        self.assertEqual(evidence['frame_count'], 23)
        self.assertEqual(evidence['pixel_status'], 'PASS')
        self.assertCountEqual(evidence['render_overlap'], (1, 2))
        self.assertCountEqual(evidence['read_overlap'], (1, 2))
        self.assertEqual(len(set(self.images.values())), 23)

    def test_accepts_shared_clock_tick_at_either_nested_boundary(self):
        records = self.records()
        records[0]['read_start'] = records[0]['render_start']
        records[1]['read_end'] = records[1]['render_end']
        evidence = self.verify(records)
        self.assertCountEqual(evidence['render_overlap'], (1, 2))
        self.assertCountEqual(evidence['read_overlap'], (1, 2))

    def test_rejects_touching_or_sequential_intervals_and_same_thread(self):
        for fields in (
            dict(thread=201),
            dict(render_start=190, read_start=195, read_end=205, render_end=210),
            dict(read_start=180, read_end=185, render_end=192),
            dict(read_start=125),
            dict(read_end=140),
            dict(render_end=159),
        ):
            with self.subTest(fields=fields):
                records = self.records()
                records[1].update(fields)
                with self.assertRaises(ValueError):
                    self.verify(records)

    def test_rejects_foreign_stale_or_invalid_evidence(self):
        for fields in (
            dict(build='b' * 32),
            dict(request='1797189446742-1-424077447968'),
            dict(pid=PID + 1),
            dict(birth=BIRTH - 1),
            dict(frame=0),
            dict(frame=1),
            dict(seed=self.fixture[1][0]),
            dict(thread=0),
            dict(read_end=True),
        ):
            with self.subTest(fields=fields):
                records = self.records()
                records[1].update(fields)
                with self.assertRaises(ValueError):
                    self.verify(records)
        records = self.records()
        records[0].pop('render_end')
        with self.assertRaises(ValueError):
            self.verify(records)
        with self.assertRaises(ValueError):
            self.verify(self.records()[:-1])

    def test_rejects_missing_corrupt_transparent_or_replayed_png(self):
        pixels = bytearray(self.fixture[2][1]); pixels[3] = 0
        for replacement in (b'', self.images[1], self.images[2][:-1], as_png(pixels, channels=4)):
            with self.subTest(replacement_length=len(replacement)):
                images = dict(self.images)
                images[2] = replacement
                with self.assertRaises(ValueError):
                    self.verify(self.records(), images)
        incomplete = dict(self.images)
        incomplete.pop(2)
        with self.assertRaises(ValueError):
            self.verify(self.records(), incomplete)
        unexpected = dict(self.images)
        unexpected[0] = self.images[1]
        with self.assertRaises(ValueError):
            self.verify(self.records(), unexpected)

    def cancelled(self):
        return dict(status='CANCELLED', build=BUILD, request=REQUEST, pid=PID, birth=BIRTH,
                    attempt=1, key=796, revision=32, installed=801, registrations=1,
                    registration_ns=10, layer_id=72, seed=self.fixture[1][0],
                    copy_status=-2, active_during=1, active_after=0, owners_before=2, owners_after=2,
                    read_start=20, failure_ns=30, released_ns=40, expired=True, unbound=True,
                    output_cleared=True)

    def test_recovery_requires_exact_cancelled_first_attempt(self):
        receipt = self.cancelled()
        self.mfr.verify_cancelled(receipt, BUILD, REQUEST, PID, BIRTH, PAYLOAD)
        for fields in (
            dict(status='REFUSED'), dict(status='DONE'), dict(attempt=2), dict(copy_status=-1),
            dict(copy_status=-3), dict(active_during=0), dict(active_after=1), dict(active_after=False),
            dict(owners_before=1), dict(owners_after=3), dict(expired=False), dict(unbound=False),
            dict(output_cleared=False), dict(read_start=31), dict(failure_ns=41), dict(released_ns=29),
            dict(registration_ns=21), dict(pid=PID+1), dict(birth=BIRTH+1), dict(seed=1),
            dict(build='b'*32), dict(request=REQUEST[:-1]+'8'), dict(partial='unexpected'),
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.mfr.verify_cancelled(dict(receipt, **fields), BUILD, REQUEST, PID, BIRTH, PAYLOAD)
        missing = dict(receipt)
        missing.pop('unbound')
        with self.assertRaises(ValueError):
            self.mfr.verify_cancelled(missing, BUILD, REQUEST, PID, BIRTH, PAYLOAD)

    def test_recovery_requires_distinct_second_attempt_after_proved_release(self):
        receipt = self.cancelled()
        render = dict(status='DONE', key=796, revision=32, installed_before=801, installed_after=801,
                      registrations_before=1, registrations_after=1, registration_ns=10,
                      queue_start=99, queue_end=2500, records=self.records(),
                      recovery=dict(attempt=2, layer_id=72, revision_before=32, released_ns=40))
        self.mfr.verify_recovery(receipt, render)
        for fields in (dict(key=797), dict(installed_before=800), dict(installed_after=800),
                       dict(registrations_before=2), dict(registrations_after=2),
                       dict(registration_ns=11), dict(queue_start=40)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.mfr.verify_recovery(receipt, dict(render, **fields))
        for fields in (dict(attempt=1), dict(layer_id=73), dict(revision_before=33),
                       dict(released_ns=41), dict(extra=1)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.mfr.verify_recovery(receipt, dict(render, recovery=dict(render['recovery'], **fields)))

    def test_reader_lease_binds_exact_mapped_inode_across_both_operations(self):
        initial_lease = dict(device=17, inode=119, acquired_ns=12, checked_ns=50)
        stop = dict(self.cancelled(), reader_lease=initial_lease)
        last_lease = dict(initial_lease, resumed_ns=60, checked_ns=2501, closed_ns=2502, close_status=0)
        done = dict(queue_start=99, queue_end=2500, reader_lease=last_lease)
        self.mfr.verify_cancelled(stop, BUILD, REQUEST, PID, BIRTH, PAYLOAD, reader_lease=True)
        self.mfr.verify_reader_lease(stop, 17, 119)
        self.mfr.verify_reader_lease(stop, 17, 119, done)
        for device, inode in ((18, 119), (17, 120)):
            with self.subTest(device=device, inode=inode), self.assertRaises(ValueError):
                self.mfr.verify_reader_lease(stop, device, inode, done)
        for fields in (dict(acquired_ns=10), dict(acquired_ns=20), dict(checked_ns=40),
                       dict(inode=True), dict(extra=1)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.mfr.verify_reader_lease(dict(stop, reader_lease=dict(initial_lease, **fields)), 17, 119, done)
        for fields in (dict(device=18), dict(inode=120), dict(acquired_ns=13), dict(resumed_ns=50),
                       dict(resumed_ns=99), dict(checked_ns=2500), dict(closed_ns=2501), dict(close_status=1),
                       dict(close_status=False), dict(extra=1)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.mfr.verify_reader_lease(stop, 17, 119, dict(done, reader_lease=dict(last_lease, **fields)))

    def test_reader_mapping_requires_exact_host_device_inode_and_pinned_bytes(self):
        from addressed_agent_fds import load_launcher

        launcher = load_launcher()
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-reader-mapping-') as directory:
            root = Path(directory).resolve()
            bundle = 'reader.plugin'
            path = root / bundle / 'Contents/MacOS/AEHLMFR'
            path.parent.mkdir(parents=True)
            contents = b'example reader for mocked lsof'
            path.write_bytes(contents)
            original = path.stat()
            spec = {'files': {'kit/AEHLMFR.plugin/Contents/MacOS/AEHLMFR': hashlib.sha256(contents).hexdigest()}}
            pid_field = f'p{PID}\0\n'.encode()
            device_field = f'D{hex(original.st_dev)}\0'.encode()
            inode_field = f'i{original.st_ino}\0'.encode()
            name_field = f'n{path}\0\n'.encode()
            record = pid_field + b'ftxt\0' + device_field + inode_field + name_field
            results = (
                (0, record, b'', True),
                (1, record, b'', False),
                (0, record, b'warning', False),
                (0, record.replace(pid_field, b'p3\0\n'), b'', False),
                (0, record.replace(device_field, b'D0x2\0'), b'', False),
                (0, record.replace(inode_field, b'i1\0'), b'', False),
                (0, record.replace(name_field, b'n/foreign\0\n'), b'', False),
                (0, record.replace(b'ftxt\0', b'f9\0'), b'', False),
                (0, record + record, b'', False),
            )
            with patch.multiple(launcher.ops, MEDIA=root, MFR_BUNDLE=bundle, create=True):
                for code, stdout, stderr, accepted in results:
                    reply = subprocess.CompletedProcess([], code, stdout, stderr)
                    with self.subTest(stdout=stdout, code=code, stderr=stderr), \
                         patch.object(launcher.subprocess, 'run', return_value=reply):
                        if accepted:
                            actual = launcher.loaded_reader(PID, spec)
                            self.assertEqual((actual.st_dev, actual.st_ino), (original.st_dev, original.st_ino))
                        else:
                            with self.assertRaises(ValueError):
                                launcher.loaded_reader(PID, spec)

                def changed_mapping(*args, **kwargs):
                    saved = path.with_suffix('.previous')
                    path.rename(saved)
                    path.write_bytes(contents)
                    return subprocess.CompletedProcess([], 0, record, b'')

                with patch.object(launcher.subprocess, 'run', side_effect=changed_mapping):
                    with self.assertRaises(ValueError):
                        launcher.loaded_reader(PID, spec)
                path.write_bytes(contents + b' changed')
                with patch.object(launcher.subprocess, 'run', return_value=reply):
                    with self.assertRaises(ValueError):
                        launcher.loaded_reader(PID, spec)

    def test_launcher_requires_fresh_permit_receipt_and_queue_intervals(self):
        from addressed_agent_fds import load_launcher

        for mode in ('valid', 'stale', 'timeout', 'refused', 'foreign', 'outside-queue',
                     'registration-during-queue'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix='aehl-mfr-launch-') as directory:
                launcher = load_launcher()
                root = Path(directory).resolve()
                control = root / 'run'
                control.mkdir(mode=0o700)
                for name in ('ready.json', 'owner.txt', 'completed.txt'):
                    (control / name).touch()
                if mode == 'foreign':
                    (control / 'mfr.go').touch()
                reading = dict(files=[], marker_mapping='NOT_OBSERVED')
                report = dict(selected_observations={'before_ready': reading}, selected_observed_ns={})
                owner = f'{PID}:{BIRTH}:session\n'
                child = Mock(pid=PID)
                child.poll.return_value = None
                check = Mock()
                marker = root / 'synthetic-marker'
                payload = b'x' * 58913
                marker.write_bytes(payload)
                expected = self.records()

                def publish(src, dst):
                    src.rename(dst)
                    self.assertEqual(dst.read_text(), REQUEST + '|' + owner)
                    if mode in ('stale', 'timeout'):
                        return
                    if mode == 'refused':
                        record = dict(status='REFUSED', stage='queue', reason='deadline')
                    else:
                        record = dict(status='DONE', key=17, revision=7, registrations_before=1,
                                      registrations_after=1, installed_before=100, installed_after=100,
                                      registration_ns=99 if mode == 'registration-during-queue' else 90,
                                      queue_start=100 if mode == 'outside-queue' else 99, queue_end=2500,
                                      records=expected)
                        for frame, data in self.images.items():
                            (root / 'frames' / f'control{frame:05d}.png').write_bytes(data)
                    (control / 'mfr.json').write_text(json.dumps(record))

                clock = (0, 150) if mode in ('stale', 'timeout') else (0, 1)
                if mode == 'stale':
                    def publish_stale(src, dst):
                        publish(src, dst)
                        (control / 'mfr.json').write_text('{}')
                    write_receipt = publish_stale
                else:
                    write_receipt = publish
                with patch.multiple(launcher.ops, OUT=root, BUILD=BUILD, MFR_BUNDLE='reader.plugin',
                                    create=True), \
                     patch.object(launcher.ops, 'rename_exclusive', side_effect=write_receipt), \
                     patch.object(launcher.time, 'monotonic', side_effect=clock), \
                     patch.object(launcher, 'loaded'), \
                     patch.object(launcher, 'sample_selected', return_value=reading), \
                     patch.object(launcher, 'selected_files', return_value={marker: {}}), \
                     patch.object(self.mfr, 'verify_frames', return_value={'frame_count': 23}):
                    # Pixel verification is independently exercised above. Here only
                    # assert the launcher's ownership, timing and post-render gates.
                    with patch.dict('sys.modules', mfr=self.mfr):
                        args = (report, {}, control, child, {}, owner, REQUEST, check)
                        if mode == 'valid':
                            launcher.run_mfr(*args)
                            self.assertEqual(report['mfr']['frame_count'], 23)
                            self.assertEqual(check.call_count, 3)
                        else:
                            with self.assertRaises(ValueError):
                                launcher.run_mfr(*args)
                            self.assertNotIn('mfr', report)

    def test_launcher_authorizes_second_attempt_only_after_known_clean_cancellation(self):
        from addressed_agent_fds import load_launcher

        for mode in ('valid', 'missing-a', 'wrong-cause', 'active-reader', 'stale-a', 'changed-a',
                     'changed-fd', 'partial-a', 'early-b', 'wrong-b'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix='aehl-mfr-recovery-') as directory:
                launcher = load_launcher()
                root = Path(directory).resolve()
                control = root / 'run'
                control.mkdir(mode=0o700)
                for name in ('ready.json', 'owner.txt', 'completed.txt'):
                    (control / name).touch()
                marker = root / 'synthetic-marker'
                payload = b'x' * 58913
                marker.write_bytes(payload)
                reading = dict(files=[{'fd': 9}], marker_mapping='NOT_OBSERVED')
                report = dict(selected_observations={'before_ready': reading}, selected_observed_ns={})
                owner = f'{PID}:{BIRTH}:session\n'
                (control / 'completed.txt').write_text(REQUEST + '|' + owner)
                child = Mock(pid=PID)
                child.poll.return_value = None
                receipt = self.cancelled()
                receipt['seed'] = int.from_bytes(
                    hashlib.sha256(BUILD.encode() + b'\x01' + payload).digest()[:3], 'big')
                if mode == 'wrong-cause':
                    receipt['copy_status'] = -3
                if mode == 'active-reader':
                    receipt['active_after'] = 1
                if mode == 'stale-a':
                    receipt['request'] = REQUEST[:-1] + '8'
                raw_a = json.dumps(receipt, separators=(',', ':')) + '\n'
                first, followup = control / 'mfr.go', control / 'mfr-b.go'
                a_path, b_path = control / 'mfr-a.json', control / 'mfr.json'
                publications = []

                def publish(src, dst):
                    src.rename(dst)
                    publications.append(dst)
                    if dst == first:
                        self.assertEqual(dst.read_text(), REQUEST + '|' + owner)
                        if mode != 'missing-a':
                            a_path.write_text(raw_a)
                        if mode == 'partial-a':
                            (root / 'frames/control00001.png').write_bytes(self.images[1])
                        if mode == 'early-b':
                            b_path.write_text('{}')
                        return
                    self.assertEqual(dst, followup)
                    self.assertEqual(dst.read_text(), REQUEST + '|B|' + owner[:-1] + '|' + raw_a)
                    result = dict(status='DONE', key=796, revision=32, installed_before=801,
                                  installed_after=801, registrations_before=1, registrations_after=1,
                                  registration_ns=10, queue_start=99, queue_end=2500, records=self.records(),
                                  recovery=dict(attempt=1 if mode == 'wrong-b' else 2, layer_id=72,
                                                revision_before=32, released_ns=40))
                    b_path.write_text(json.dumps(result))
                    for frame, data in self.images.items():
                        (root / 'frames' / f'control{frame:05d}.png').write_bytes(data)

                def sample(*args):
                    if mode == 'changed-a':
                        a_path.write_text(' ' + raw_a)
                    return dict(reading, files=[]) if mode == 'changed-fd' else reading

                ticks = iter((0, 151)) if mode == 'missing-a' else None
                with patch.multiple(launcher.ops, OUT=root, BUILD=BUILD, MFR_BUNDLE='reader.plugin', create=True), \
                     patch.object(launcher.ops, 'rename_exclusive', side_effect=publish), \
                     patch.object(launcher.time, 'monotonic', side_effect=lambda: next(ticks, 500) if ticks else 0), \
                     patch.object(launcher, 'loaded'), \
                     patch.object(launcher, 'sample_selected', side_effect=sample), \
                     patch.object(launcher, 'selected_files', return_value={marker: {}}), \
                     patch.object(self.mfr, 'verify_frames', return_value={'frame_count': 23}), \
                     patch.dict('sys.modules', mfr=self.mfr):
                    args = (report, {'mfr_recovery': True}, control, child, {}, owner, REQUEST, Mock())
                    if mode == 'valid':
                        launcher.run_mfr(*args)
                        self.assertEqual(report['mfr']['frame_count'], 23)
                        self.assertEqual(report['selected_observations']['after_cancel'], reading)
                    else:
                        with self.assertRaises(ValueError):
                            launcher.run_mfr(*args)
                        self.assertNotIn('mfr', report)
                    self.assertEqual(publications, [first, followup] if mode in ('valid', 'wrong-b') else [first])
                    child.kill.assert_not_called()
                    child.terminate.assert_not_called()
