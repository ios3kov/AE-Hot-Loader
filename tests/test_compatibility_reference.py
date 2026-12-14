"""Independent receipts and image fixtures for compatibility checks."""

import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

import test_queue_control as marker_fixture
from test_simplest_reference import INVENTORY, KEY, REFERENCE, TEMPLATE, png_chunk, receipt


RSMB = {
    'module': str(Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore/'
                  'RSMB6AE/RSMB64.plugin/Contents/MacOS/RSMB64'),
    'sha256': '2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2',
    'version': '6.4.1',
    'match': 'Smart Motion Blur 3.x',
}
RSMB_STATES = ('OFF_A', 'OFF_B', 'A', 'B')
RSMB_OBJECTS = dict(comp_id=101, target_id=102, source_id=103, square_id=104, background_id=105)
WIDTH, HEIGHT = 128, 96


def rgba(rows, *, alpha=255):
    pixels = bytearray()
    for row in rows:
        for value in row:
            pixels.extend((value, value, value, alpha))
    return bytes(pixels)


def png(pixels, *, color_type=6):
    if color_type == 2:
        pixels = bytes(value for index, value in enumerate(pixels) if index % 4 != 3)
    stride = WIDTH * (4 if color_type == 6 else 3)
    rows = b''.join(b'\0' + pixels[i:i + stride] for i in range(0, len(pixels), stride))
    header = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, color_type, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR', header) +
            png_chunk(b'IDAT', zlib.compress(rows)) + png_chunk(b'IEND', b''))


def square(left, shifts=(0,)):
    """Average a moving opaque square over a short horizontal shutter."""
    rows = [[0] * WIDTH for _ in range(HEIGHT)]
    for y in range(32, 64):
        for x in range(WIDTH):
            rows[y][x] = 255 * sum(left + shift <= x < left + shift + 32
                                   for shift in shifts) // len(shifts)
    return rows


def write_receipt(control, name, raw):
    path = control / name
    path.write_bytes(raw)
    path.chmod(0o600)


def write_completed_run(control, record, owner, key, *, stage, project_revision, names_revision):
    build = record['build_id']
    birth = str(owner['start']).replace('.', '')
    name_hex = record['config']['calibration_name'].encode().hex()
    match_hex = record['match_name'].encode().hex()
    raw = {
        'result': receipt('AEHL-CAL-RESULT-2', dict(
            build=build, key=key, status='LISTED_APPLIED_QUEUE_EXPORTED', stage=stage,
            cleanup='PASS', cleanup_safe='YES', render='QUEUE_PIXEL_CHECK_PENDING')),
        'cleanup-safe': (f'AEHL-CAL-CLEANUP-1\nbuild={build}\npid={owner["pid"]}\nbirth={birth}\n'
                         f'AEHL-CAL-OWNED-1\n{project_revision}\n').encode(),
        'begin': (build + '\n').encode(),
        'consumed': (build + '\n').encode(),
        'color-engine': b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n',
        'color-adjusted': b'AEHL-CAL-COLOR-1\n',
        'marker-startup': receipt('AEHL-CAL-MARKER-STARTUP-1', dict(
            build=build, binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
            metadata_entry_present=1, context_ready=1, last_callback_result=0, registration_started=1,
            registration_completed=1, global_setup_calls=1, parameter_setup_calls=1,
            registration_name_hex=name_hex, registration_match_hex=match_hex)),
    }
    for index in range(3):
        raw[f'names-{index}'] = receipt('AEHL-CAL-NAMES-1', dict(
            build=build, sample=index, count=2, traversed=2, terminal='EXPLICIT_NONE', exact=1,
            revision=names_revision, complete='YES', stage='name-observation-complete', own_observations=1,
            own_0_key=key, own_0_name_hex=name_hex, own_0_match_hex=match_hex))
    for name, data in raw.items():
        write_receipt(control, name, data)


def write_frames(control, run, frames, times):
    for state, (meta, queue, image) in frames.items():
        folder = 'queue-' + state
        (control / folder).mkdir(mode=0o700)
        write_receipt(control, f'{folder}/control{times[state]:05}.png', image)
        write_receipt(control, f'started-{state}', (run + '-' + state + '\n').encode())
        write_receipt(control, f'metadata-{state}', meta)
        write_receipt(control, f'response-{state}', queue)


class RsmbCompatibilityTests(unittest.TestCase):
    def setUp(self):
        run = 'a12345' + 'b' * 26
        self.record = dict(compatibility='rsmb', run_id=run, build_id='c' * 40 + ':' + run,
                           seed=int(run[:6], 16), rsmb_guest=RSMB,
                           config={f'calibration_guest_{key}': value for key, value in RSMB.items()})
        self.frames = {}
        self.pixels = {}
        for step, state in enumerate(RSMB_STATES, 1):
            frame = 4 if state.endswith('A') else 12
            active = state in ('A', 'B')
            metadata = receipt('AEHL-REFERENCE-1', dict(
                build=self.record['build_id'], key=KEY, state=state, request=f'{run}-{state}',
                working_space='NONE', counter_before='NA', counter_after='NA',
                revision_before=step, revision=step + 1))
            queue = receipt('AEHL-CAL-QUEUE-1', dict(
                status='DONE', stage='after-render', state=state, format='PNG Sequence',
                channels='RGB + Alpha', width=WIDTH, height=HEIGHT, time=f'{frame}/24',
                duration='1/24', revision=step + 1, inventory_complete='YES',
                templates=INVENTORY, selected_template=TEMPLATE, scene='SQUARE4',
                effect='ON' if active else 'NONE', parameters=14 if active else 0,
                version=RSMB['version'], sha256=RSMB['sha256'], **RSMB_OBJECTS))
            shifts = (-2, -1, 0, 1, 2) if active else (0,)
            self.pixels[state] = rgba(square(8 + 4 * frame, shifts))
            self.frames[state] = metadata, queue, png(self.pixels[state])

    def verify(self, frames=None, record=None):
        return REFERENCE.verify_rsmb_frames(
            self.record if record is None else record, KEY, self.frames if frames is None else frames)

    def change_frame(self, state, image):
        metadata, queue, _ = self.frames[state]
        return dict(self.frames, **{state: (metadata, queue, image)})

    def test_two_positions_and_two_motion_edges_pass(self):
        report = self.verify()
        self.assertEqual(report['pixel_status'], 'PASS')
        self.assertEqual(report['objects'], {key: str(value) for key, value in RSMB_OBJECTS.items()})
        for state, job in report['jobs'].items():
            self.assertEqual(job['rgba_sha256'], hashlib.sha256(self.pixels[state]).hexdigest())

    def test_refuses_control_render_at_wrong_position_or_without_real_alpha(self):
        checks = (png(rgba(square(25))), png(self.pixels['OFF_B']),
                  png(self.pixels['OFF_A'], color_type=2))
        for image in checks:
            with self.subTest(sha=hashlib.sha256(image).hexdigest()), self.assertRaises(ValueError):
                self.verify(self.change_frame('OFF_A', image))

    def test_refuses_identical_effect_frames_and_unmodified_controls(self):
        for state, source in (('A', 'OFF_A'), ('B', 'OFF_B'), ('A', 'B'), ('B', 'A')):
            with self.subTest(state=state, source=source), self.assertRaises(ValueError):
                self.verify(self.change_frame(state, self.frames[source][2]))

    def test_refuses_single_pixel_noise_flat_darkening_or_one_edge_only(self):
        noisy = square(24)
        noisy[40][24] = 127
        dimmed = [[v // 2 for v in row] for row in square(24)]
        left_edge = square(24)
        for y in range(32, 64):
            left_edge[y][23:25] = [64, 192]
        for rows in (noisy, dimmed, left_edge):
            with self.assertRaises(ValueError):
                self.verify(self.change_frame('A', png(rgba(rows))))

    def test_refuses_transparent_motion_frame(self):
        translucent = png(rgba(square(24, (-2, -1, 0, 1, 2)), alpha=254))
        with self.assertRaises(ValueError):
            self.verify(self.change_frame('A', translucent))

    def test_refuses_changed_receipts_and_extra_jobs(self):
        metadata, queue, image = self.frames['B']
        for original, replacement in (
            (b'comp_id=101', b'comp_id=111'), (b'background_id=105', b'background_id=104'),
            (b'parameters=14', b'parameters=13'), (b'effect=ON', b'effect=NONE'),
            (b'time=12/24', b'time=11/24'), (b'version=6.4.1', b'version=6.4.2'),
            (RSMB['sha256'].encode(), b'0' * 64),
        ):
            self.assertIn(original, queue)
            frames = dict(self.frames, B=(metadata, queue.replace(original, replacement), image))
            with self.subTest(original=original), self.assertRaises(ValueError):
                self.verify(frames)
        with self.assertRaises(ValueError):
            self.verify(dict(self.frames, EXTRA=self.frames['B']))


    def test_full_evidence_rejects_changed_image_project_or_process(self):
        owner = dict(pid=41, start='177.000123', executable='/owned/After Effects')
        run = self.record['run_id']
        marker = 797
        build = self.record['build_id']
        name = 'AEHL motion control'
        match = 'AEHL.M.' + run[:24]
        record = dict(self.record, explicit_terminal=True, reference_queue=True, match_name=match,
                      config=dict(self.record['config'], calibration_name=name))
        registry = dict(build=build, pid=41, birth=177000123, key=KEY, count=2, traversed=2,
                        terminal='EXPLICIT_NONE', registry_sha256='a' * 64,
                        match_hex=RSMB['match'].encode().hex(),
                        sha256=RSMB['sha256'], version=RSMB['version'])
        project = b'Synthetic saved AE project for fixture'
        with tempfile.TemporaryDirectory() as temp:
            control = Path(temp).resolve()

            write_completed_run(control, record, owner, marker, stage='rsmb-motion',
                                project_revision=6, names_revision=1)
            write_receipt(control, 'rsmb-before', receipt('AEHL-RSMB-1', dict(registry, image='ABSENT')))
            write_receipt(control, 'rsmb-after', receipt('AEHL-RSMB-1', dict(registry, image='EXACT_RESIDENT_IMAGE')))
            write_receipt(control, 'Motion.aep', project)
            write_receipt(control, 'rsmb-saved', receipt('AEHL-RSMB-SAVED-1', dict(
                build=build, pid=41, birth=177000123, key=KEY, revision_before=5, revision=6,
                project_sha256=hashlib.sha256(project).hexdigest())))
            write_frames(control, run, self.frames,
                         {state: 4 if state.endswith('A') else 12 for state in RSMB_STATES})

            result = REFERENCE.evidence(record, control, owner)
            self.assertEqual((result['registration'], result['registration_scope'], result['application']),
                             ('PASS', 'NATIVE', 'PASS'))
            self.assertEqual(result['installed_key'], KEY)
            self.assertEqual(result['license'], 'UNKNOWN')
            for name, original, altered in (
                ('rsmb-after', b'image=EXACT_RESIDENT_IMAGE', b'image=ABSENT'),
                ('rsmb-after', b'pid=41', b'pid=42'),
                ('rsmb-after', b'key=796', b'key=797'),
                ('rsmb-saved', b'revision_before=5', b'revision_before=4'),
                ('Motion.aep', project, b'Other project'),
            ):
                saved = (control / name).read_bytes()
                self.assertIn(original, saved)
                write_receipt(control, name, saved.replace(original, altered))
                with self.subTest(name=name, altered=altered), self.assertRaises(ValueError):
                    REFERENCE.evidence(record, control, owner)
                write_receipt(control, name, saved)



class PiplCompatibilityTests(unittest.TestCase):
    def setUp(self):
        _, record, self.key, self.frames = marker_fixture.QueueControlTests().reference_frames()
        run = record['run_id']
        guest_run = '9abcde' + '1' * 26
        self.guest_seed = int(guest_run[:6], 16)
        self.guest_build = record['build_id'].split(':')[0] + ':' + guest_run
        self.guest_match = 'AEHL.M.' + guest_run[:24]
        self.guest_sha = 'f' * 64
        self.record = dict(record, compatibility='pipl', bridge_marker={}, seed=self.guest_seed,
                           match_name='AEHL.B.' + run[:24], config=dict(
                               calibration_guest_build=self.guest_build,
                               calibration_guest_match=self.guest_match,
                               calibration_guest_sha256=self.guest_sha))
        self.owner = dict(pid=445, start='145.000321')
        self.names = dict(installed_key=self.key, count=2, terminal='EXPLICIT_NONE')
        registry = ('-1=third.party\0' + f'{self.key}={self.record["match_name"]}\0').encode()
        baseline = dict(build=self.record['build_id'], key=self.key, pid=self.owner['pid'], birth=145000321,
                        count=2, traversed=2, terminal='EXPLICIT_NONE',
                        registry_sha256=hashlib.sha256(registry).hexdigest(), bridge_matches=1, guest_matches=0,
                        guest_build=self.guest_build, guest_match_hex=self.guest_match.encode().hex(),
                        guest_sha256=self.guest_sha)
        self.before = dict(baseline, connected='NO', guest_image='ABSENT')
        self.after = dict(baseline, connected='YES', guest_image='EXACT_OWN_RESIDENT_IMAGE',
                          registration_started=0, registration_completed=0, callback_address=0,
                          context_ready=0, global_setup_calls=1, parameter_setup_calls=1,
                          metadata_entry_present=0)

    def verify_bridge(self, *, after=None, record=None):
        return REFERENCE.verify_bridge(
            self.record if record is None else record, self.key, self.owner, self.names,
            receipt('AEHL-BRIDGE-1', self.before),
            receipt('AEHL-BRIDGE-1', self.after if after is None else after))

    def test_pipl_receipts_bind_only_the_bridge_and_the_nonregistering_guest(self):
        result = self.verify_bridge()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['before']['guest_image'], 'ABSENT')
        self.assertEqual(result['after']['guest_image'], 'EXACT_OWN_RESIDENT_IMAGE')
        self.assertEqual(result['after']['metadata_entry_present'], '0')

    def test_pipl_refuses_dynamic_exports_other_guest_and_registry_changes(self):
        for key, value in (('metadata_entry_present', 1), ('guest_sha256', 'a' * 64),
                           ('guest_build', self.record['build_id']), ('birth', 145000322),
                           ('registration_completed', 1), ('callback_address', 42),
                           ('guest_matches', 1), ('registry_sha256', 'b' * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify_bridge(after=dict(self.after, **{key: value}))

    def test_pipl_frames_use_the_new_guest_seed(self):
        def marker_frames(seed):
            return {state: (meta, queue, marker_fixture.image(channels=3, seed=seed, state=state))
                    for state, (meta, queue, _) in self.frames.items()}

        expected = marker_frames(self.guest_seed)
        self.assertEqual(REFERENCE.verify_frames(self.record, self.key, expected)['pixel_status'], 'PASS')
        with self.assertRaises(ValueError):
            REFERENCE.verify_frames(self.record, self.key, marker_frames(0x7666FB))
        with self.assertRaises(ValueError):
            REFERENCE.verify_frames(dict(self.record, seed=0x7666FB), self.key, expected)


    def test_full_pipl_evidence_requires_the_new_guest_to_be_the_render_source(self):
        record = dict(self.record, reference_queue=True, explicit_terminal=True, marker_version=0x8001,
                      config=dict(self.record['config'], calibration_name='AEHL PiPL bridge'))
        frames = {state: (meta, queue, marker_fixture.image(channels=3, seed=self.guest_seed, state=state))
                  for state, (meta, queue, _) in self.frames.items()}
        with tempfile.TemporaryDirectory() as temp:
            control = Path(temp).resolve()
            write_completed_run(control, record, self.owner, self.key, stage='queue-control',
                                project_revision=19, names_revision=1)
            write_frames(control, record['run_id'], frames, {'A': 1, 'B': 2, 'OFF': 2})
            write_receipt(control, 'bridge-before', receipt('AEHL-BRIDGE-1', self.before))
            write_receipt(control, 'bridge-after', receipt('AEHL-BRIDGE-1', self.after))
            write_receipt(control, 'effect-version', b'32769\n')
            body = dict(build=self.guest_build, seed=self.guest_seed, render_calls=0)
            write_receipt(control, 'marker-identity', receipt('AEHL-MARKER-IDENTITY-1', body))
            result = REFERENCE.evidence(record, control, self.owner)
            self.assertEqual(result['registration_scope'], 'BRIDGE_ONLY')
            self.assertEqual(result['marker']['build'], self.guest_build)
            self.assertEqual(result['frames']['pixel_status'], 'PASS')
            wrong = dict(body, build=REFERENCE.live.GUEST_BUILD)
            write_receipt(control, 'marker-identity', receipt('AEHL-MARKER-IDENTITY-1', wrong))
            with self.assertRaises(ValueError):
                REFERENCE.evidence(record, control, self.owner)
