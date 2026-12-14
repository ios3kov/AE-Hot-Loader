"""Independent image and queue fixtures for native motion and cache restoration."""

import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_compatibility_reference import png, rgba, square, write_completed_run, write_frames, write_receipt
from test_simplest_reference import INVENTORY, KEY, REFERENCE, TEMPLATE, receipt


PRO = {
    'version': '6.4.1',
    'match': 'RS Motion Blur Pro A 3.x',
    'sha256': '946cc787b1b91ff533097d124b20ceb667df39ea6d92ee50e61b4097700b0100',
}
OBJECTS = dict(comp_id=101, target_id=102, source_id=103, square_id=104, background_id=105)
STATES = ('OFF_A', 'OFF_B', 'A', 'B', 'CHANGE', 'RESTORE')


class NativeMotionReferenceTests(unittest.TestCase):
    def setUp(self):
        run = 'ec5612' + '1' * 26
        self.record = dict(compatibility='native-motion', run_id=run,
                           build_id='a' * 40 + ':' + run, seed=int(run[:6], 16))
        self.frames = {}
        self.rgba = {}
        for step, state in enumerate(STATES, 1):
            active = not state.startswith('OFF_')
            time = 4 if state.endswith('A') else 12
            span = 4 if state == 'CHANGE' else 2 if active else 0
            pixels = rgba(square(8 + 4 * time, range(-span, span + 1)))
            self.rgba[state] = pixels
            metadata = receipt('AEHL-REFERENCE-1', dict(
                build=self.record['build_id'], key=KEY, state=state, request=f'{run}-{state}',
                working_space='NONE', counter_before='NA', counter_after='NA',
                revision_before=step, revision=step + 1))
            queue = receipt('AEHL-CAL-QUEUE-1', dict(
                status='DONE', stage='after-render', state=state, format='PNG Sequence',
                channels='RGB + Alpha', width=128, height=96, time=f'{time}/24',
                duration='1/24', revision=step + 1, inventory_complete='YES',
                templates=INVENTORY, selected_template=TEMPLATE,
                scene='SQUARE8' if state == 'CHANGE' else 'SQUARE4',
                effect='ON' if active else 'NONE', parameters=18 if active else 0,
                version=PRO['version'], sha256=PRO['sha256'], **OBJECTS))
            self.frames[state] = metadata, queue, png(pixels)

    def verify(self, frames=None, record=None, params=None):
        return REFERENCE._motion_frames(
            self.record if record is None else record, KEY,
            self.frames if frames is None else frames, PRO, params)

    def alter(self, state, *, metadata=None, queue=None, image=None):
        header, report, raw = self.frames[state]
        if metadata is not None:
            previous, new = metadata
            self.assertIn(previous, header)
            header = header.replace(previous, new)
        if queue is not None:
            previous, new = queue
            self.assertIn(previous, report)
            report = report.replace(previous, new)
        return dict(self.frames, **{state: (header, report, raw if image is None else image)})

    def test_six_frames_prove_reversible_change_at_same_sampling_time(self):
        result = self.verify()
        self.assertEqual(result['pixel_status'], 'PASS')
        self.assertEqual(set(result['jobs']), set(STATES))
        for state, frame in result['jobs'].items():
            self.assertEqual(frame['rgba_sha256'], hashlib.sha256(self.rgba[state]).hexdigest())
        self.assertEqual(result['jobs']['RESTORE']['rgba_sha256'], result['jobs']['B']['rgba_sha256'])
        self.assertNotEqual(result['jobs']['CHANGE']['rgba_sha256'], result['jobs']['B']['rgba_sha256'])

    def test_controls_reject_stale_change_and_unrestored_pixels(self):
        for state, replacement in (('CHANGE', 'B'), ('RESTORE', 'CHANGE'), ('RESTORE', 'A')):
            with self.subTest(state=state, replacement=replacement), self.assertRaises(ValueError):
                self.verify(self.alter(state, image=self.frames[replacement][2]))

    def test_change_requires_the_same_time_and_the_adjusted_scene(self):
        for state, old, new in (
            ('CHANGE', b'time=12/24', b'time=13/24'),
            ('CHANGE', b'scene=SQUARE8', b'scene=SQUARE4'),
            ('RESTORE', b'time=12/24', b'time=11/24'),
            ('RESTORE', b'scene=SQUARE4', b'scene=SQUARE8'),
        ):
            with self.subTest(state=state, field=old), self.assertRaises(ValueError):
                self.verify(self.alter(state, queue=(old, new)))

    def test_observed_native_property_count_cannot_change_between_frames(self):
        for sample, old, new in (
            ('OFF_A', b'parameters=0', b'parameters=18'),
            ('CHANGE', b'parameters=18', b'parameters=19'),
            ('RESTORE', b'parameters=18', b'parameters=0'),
        ):
            with self.subTest(state=sample), self.assertRaises(ValueError):
                self.verify(self.alter(sample, queue=(old, new)))
        with self.assertRaises(ValueError):
            self.verify(params=14)

    def test_bridged_change_requires_fresh_render_but_restore_can_use_cache(self):
        profile = dict(self.record, generic='universal')
        del profile['compatibility']
        counters = ((0, 0), (0, 0), (0, 1), (1, 2), (2, 3), (3, 3))
        frames = {}
        for state, (before, after) in zip(STATES, counters, strict=True):
            metadata, queue, image = self.frames[state]
            metadata = metadata.replace(b'counter_before=NA', f'counter_before={before}'.encode())
            metadata = metadata.replace(b'counter_after=NA', f'counter_after={after}'.encode())
            frames[state] = metadata, queue, image
        self.assertEqual(self.verify(frames, profile, 18)['pixel_status'], 'PASS')
        meta, queue, image = frames['CHANGE']
        invalid = dict(frames, CHANGE=(meta.replace(b'counter_after=3', b'counter_after=2'), queue, image))
        meta, queue, image = invalid['RESTORE']
        invalid['RESTORE'] = (meta.replace(b'counter_before=3', b'counter_before=2')
                                 .replace(b'counter_after=3', b'counter_after=2'), queue, image)
        with self.assertRaises(ValueError):
            self.verify(invalid, profile, 18)

    def test_native_evidence_binds_exact_guest_registry_saved_file_and_request(self):
        marker = 797
        owner = dict(pid=27, start='178.000119', executable='/owned/After Effects')
        run, build = self.record['run_id'], self.record['build_id']
        record = dict(self.record, motion_guest=PRO, reference_queue=True, explicit_terminal=True,
                      match_name='AEHL.M.' + run[:24], token='c' * 32,
                      config=dict(calibration_name='AEHL Native Motion'),
                      bundles=[{}, {'binary_sha256': 'd' * 64}])
        base = dict(build=build, pid=27, birth=178000119, key=KEY)
        resident = dict(base, count=2, traversed=2, terminal='EXPLICIT_NONE', registry_sha256='e' * 64,
                        match_hex=PRO['match'].encode().hex(), sha256=PRO['sha256'], version=PRO['version'],
                        image='EXACT_RESIDENT_IMAGE')
        project = b'Owned synthetic motion project'
        with tempfile.TemporaryDirectory() as temp:
            control = Path(temp).resolve()
            write_completed_run(control, record, owner, marker, stage='rsmb-motion',
                                project_revision=8, names_revision=1)
            write_frames(control, run, self.frames, {state: 4 if state.endswith('A') else 12 for state in STATES})
            request = (f'AEHL-CAL-REQUEST-2 {record["token"]} 27 178000119 1000 OWNED-NATIVE-MOTION '
                       + 'd' * 64 + '\n').encode('ascii')
            write_receipt(control, 'request', request)
            write_receipt(control, 'rsmb-before', receipt('AEHL-RSMB-1', dict(resident, image='ABSENT')))
            write_receipt(control, 'rsmb-after', receipt('AEHL-RSMB-1', resident))
            write_receipt(control, 'Motion.aep', project)
            write_receipt(control, 'rsmb-saved', receipt('AEHL-RSMB-SAVED-1', dict(
                base, revision_before=7, revision=8, project_sha256=hashlib.sha256(project).hexdigest())))
            with patch.object(REFERENCE.live, 'verify_native_motion') as verify:
                result = REFERENCE.evidence(record, control, owner)
                verify.assert_called_once_with(record, control.parent)
                self.assertEqual(result['registration_scope'], 'NATIVE')
                self.assertEqual(result['installed_key'], KEY)
                self.assertEqual(result['frames']['jobs']['RESTORE']['rgba_sha256'],
                                 result['frames']['jobs']['B']['rgba_sha256'])
                for name, original, changed in (
                    ('request', b'OWNED-NATIVE-MOTION', b'OWNED-GENERIC-UNIVERSAL'),
                    ('rsmb-after', b'key=796', b'key=797'),
                    ('rsmb-after', b'image=EXACT_RESIDENT_IMAGE', b'image=ABSENT'),
                    ('Motion.aep', project, b'Another project'),
                ):
                    raw = (control / name).read_bytes()
                    self.assertIn(original, raw)
                    write_receipt(control, name, raw.replace(original, changed))
                    with self.subTest(name=name, changed=changed), self.assertRaises(ValueError):
                        REFERENCE.evidence(record, control, owner)
                    write_receipt(control, name, raw)
