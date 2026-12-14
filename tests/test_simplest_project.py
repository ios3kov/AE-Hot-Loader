"""Independent fixtures for the two-process Simplest project check."""

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_simplest_reference import INVENTORY, KEY, TEMPLATE, png, receipt


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'experiments/startup_calibration'


def load(name):
    spec = importlib.util.spec_from_file_location('simplest_project_test_' + name, SOURCE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REFERENCE = load('reference')
LAUNCHER = load('reference_launch')
JOBS = {
    'BEFORE': (1, 'NONE', 'NA', 'NA', 'NA', 0),
    'AFTER': (2, 'NONE', 'NA', 0, 0, 0),
    'A': (3, 'ON', 20, 0, 1, 204),
    'OFF': (4, 'OFF', 20, 1, 1, 0),
    'B': (5, 'ON', 60, 1, 2, 102),
    'RESTART': (6, 'ON', 60, 0, 1, 102),
}


class SimplestProjectTests(unittest.TestCase):
    def setUp(self):
        run = 'a12345' + 'b' * 26
        self.observer_sha = 'c' * 64
        self.guest_sha = REFERENCE.live.SIMPLEST_SHA
        self.marker_sha = 'a' * 64
        package = REFERENCE.live.simplest_package()
        self.record = dict(simplest='project', run_id=run, build_id='d' * 40 + ':' + run,
                           seed=int(run[:6], 16), token='d' * 32,
                           reference_queue=True, explicit_terminal=True, marker_version=0x8001,
                           match_name='AEHL.O.' + run[:24],
                           simplest_guest=dict(bundle=package.BUNDLE, files=package.FILES),
                           bundles=[{}, {'binary_sha256': self.observer_sha}],
                           simplest_source={'Contents/MacOS/Simplest': dict(dev=16777231, ino=241514630)},
                           config=dict(calibration_guest_sha256=self.guest_sha, calibration_name='Project Bridge',
                                       calibration_marker_sha256=self.marker_sha))
        self.first = {'pid': 203, 'start': '456.000789', 'executable': '/owned/After Effects'}
        self.second = {'pid': 247, 'start': '458.000021', 'executable': '/owned/After Effects'}
        self.objects = {'comp_id': 71, 'target_id': 52, 'background_id': 53}

    def frames(self, states):
        result = {}
        contexts = {'BEFORE': (8, 9), 'AFTER': (9, 10), 'A': (10, 15),
                    'OFF': (15, 19), 'B': (19, 25), 'RESTART': (5, 6)}
        for state in states:
            time, effect, opacity, before, after, red = JOBS[state]
            revision_before, revision = contexts[state]
            settings = dict(opacity=opacity, scene='SHIFT16_RED')
            meta = dict(build=self.record['build_id'], key=KEY, state=state, working_space='NONE',
                        request=self.record['run_id'] + '-' + state, counter_before=before, counter_after=after,
                        revision_before=revision_before, revision=revision, **settings)
            queue = dict(status='DONE', stage='after-render', state=state, effect=effect,
                         format='PNG Sequence', channels='RGB + Alpha', width=64, height=48,
                         time=f'{time}/24', duration='1/24', revision=revision, inventory_complete='YES',
                         templates=INVENTORY, selected_template=TEMPLATE, **settings, **self.objects)
            result[state] = receipt('AEHL-REFERENCE-1', meta), receipt('AEHL-CAL-QUEUE-1', queue), png(self.row(red))
        return result

    @staticmethod
    def row(red):
        return bytes((255, 0, 0, 255)) * 16 + bytes((red, 0, 0, 255)) * 48

    def prior(self):
        return dict(owned_process=self.first, project_sha256=hashlib.sha256(b'owned project').hexdigest(),
                    objects={name: str(value) for name, value in self.objects.items()},
                    frames={'jobs': {'B': {'rgba_sha256': hashlib.sha256(self.row(102) * 48).hexdigest()}}})

    def request(self, process, birth, deadline, mode, previous=None):
        project_sha = previous['project_sha256'] if previous else '0' * 64
        return (f'AEHL-CAL-REQUEST-2 {self.record["token"]} {process["pid"]} {birth} {deadline} '
                f'OWNED-SIMPLEST-{mode} {self.observer_sha} 16777231 241514630 '
                f'{self.guest_sha} {project_sha}\n').encode('ascii')

    def test_request_carries_exact_binary_inode_and_saved_project_only_on_restart(self):
        deadline = 1000000
        prior = self.prior()
        for process, birth, previous, mode in ((self.first, 456000789, None, 'PROJECT'),
                                                (self.second, 458000021, prior, 'RESTART')):
            with self.subTest(mode=mode):
                self.assertEqual(LAUNCHER.project_request(self.record, process, deadline, previous),
                                 self.request(process, birth, deadline, mode, previous))

    def test_first_project_frames_and_restart_match_an_independent_pixel_oracle(self):
        first_states = ('BEFORE', 'AFTER', 'A', 'OFF', 'B')
        self.assertEqual(REFERENCE.project_states(None), first_states)
        self.assertEqual(REFERENCE.project_states(self.prior()), ('RESTART',))
        first = REFERENCE.verify_project_frames(self.record, KEY, self.frames(first_states))
        second = REFERENCE.verify_project_frames(self.record, KEY, self.frames(('RESTART',)), self.prior())
        self.assertEqual(first['pixel_status'], second['pixel_status'])
        self.assertEqual(first['pixel_status'], 'PASS')
        self.assertEqual(first['objects'], second['objects'])
        self.assertEqual(first['jobs']['BEFORE']['rgba_sha256'], first['jobs']['AFTER']['rgba_sha256'])
        self.assertEqual(first['jobs']['B']['rgba_sha256'], second['jobs']['RESTART']['rgba_sha256'])
        for state, job in (first['jobs'] | second['jobs']).items():
            with self.subTest(state=state):
                self.assertEqual(job['differing_channels'], 0)
                self.assertEqual(job['source_channels'], 4)
                self.assertEqual(job['rgba_sha256'], hashlib.sha256(self.row(JOBS[state][-1]) * 48).hexdigest())

    def test_project_frames_refuse_early_connection_mutation_and_stale_samples(self):
        frames = self.frames(('BEFORE', 'AFTER', 'A', 'OFF', 'B'))
        mutations = (
            ('BEFORE', 0, b'counter_before=NA', b'counter_before=0'),
            ('AFTER', 0, b'counter_after=0', b'counter_after=1'),
            ('AFTER', 1, b'effect=NONE', b'effect=ON'),
            ('A', 0, b'revision_before=10', b'revision_before=11'),
            ('A', 0, b'opacity=20', b'opacity=60'),
            ('OFF', 0, b'counter_after=1', b'counter_after=2'),
            ('OFF', 1, b'background_id=53', b'background_id=52'),
            ('B', 1, b'comp_id=71', b'comp_id=72'),
            ('B', 1, b'time=5/24', b'time=3/24'),
            ('B', 1, b'status=DONE', b'status=USER_STOPPED'),
        )
        for name, part, old, new in mutations:
            with self.subTest(name=name, old=old):
                job = list(frames[name])
                self.assertIn(old, job[part])
                job[part] = job[part].replace(old, new, 1)
                with self.assertRaises(ValueError):
                    REFERENCE.verify_project_frames(self.record, KEY, dict(frames, **{name: tuple(job)}))
        for row in (self.row(203), bytes((254, 0, 0, 255)) * 16 + bytes((204, 0, 0, 255)) * 48):
            bad_a = (*frames['A'][:2], png(row))
            with self.assertRaisesRegex(ValueError, 'project pixels'):
                REFERENCE.verify_project_frames(self.record, KEY, dict(frames, A=bad_a))
        with self.assertRaisesRegex(ValueError, 'job inventory'):
            REFERENCE.verify_project_frames(self.record, KEY, {name: job for name, job in frames.items() if name != 'B'})

    def test_restart_refuses_changed_objects_and_saved_frame(self):
        prior = self.prior()
        restart = self.frames(('RESTART',))
        for bad in (dict(prior, objects=dict(prior['objects'], target_id='115')),
                    dict(prior, frames={'jobs': {'B': {'rgba_sha256': 'f' * 64}}})):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'restarted scene or frame differs'):
                REFERENCE.verify_project_frames(self.record, KEY, restart, bad)
        meta, response, image = restart['RESTART']
        stale = meta.replace(b'counter_before=0', b'counter_before=2').replace(b'counter_after=1', b'counter_after=3')
        with self.assertRaisesRegex(ValueError, 'render counter'):
            REFERENCE.verify_project_frames(self.record, KEY, {'RESTART': (stale, response, image)}, prior)

    def test_project_runner_refuses_restart_after_uncertain_first_session(self):
        report = {}
        with tempfile.TemporaryDirectory(prefix='aehl-failed-session-') as workspace, \
                patch.object(LAUNCHER.ops, 'OUT', Path(workspace).resolve()), \
                patch.object(LAUNCHER.ops, 'record'), patch.object(LAUNCHER.ops, 'check_absent'), \
                patch.object(LAUNCHER, 'manifest', return_value=self.record), \
                patch.object(LAUNCHER, 'project_session', side_effect=ValueError('unknown first outcome')) as session, \
                patch.object(LAUNCHER, 'archive_project') as handoff:
            with self.assertRaisesRegex(ValueError, 'unknown first outcome'):
                LAUNCHER.run_project(report)
            session.assert_called_once_with(self.record, None)
            handoff.assert_not_called()
            self.assertNotEqual(LAUNCHER.final_status(report), 'PASS')

    def test_project_status_needs_both_owned_exits_same_project_and_restoration(self):
        source = self.prior()['project_sha256']
        fields = dict(build=self.record['build_id'], exit_code=0, absence=True,
                      registration='PASS', registration_scope='BRIDGE_ONLY', frames={'pixel_status': 'PASS'},
                      project_sha256=source, installed_key=KEY)
        first = dict(fields, owned_process=self.first, application='PASS', registration_callback='OBSERVED',
                     project_bridge=self.bridge(self.first, 456000789, 'RESIDENT'))
        second = dict(fields, owned_process=self.second, application='RESTORED', registration='LISTED',
                      registration_callback='NOT_OBSERVED', project_bridge=self.bridge(self.second, 458000021, 'LOADED'))
        report = dict(project_sessions=[first, second], missing_guest='REFUSED',
                      exit_code=0, absence=True, cleanup='RESTORED', recovery_only=False)
        self.assertEqual(LAUNCHER.final_status(report), 'PASS')
        for second_changes in (dict(owned_process=self.first), dict(project_sha256='f' * 64),
                               dict(exit_code=1), dict(absence=False), dict(application='PASS'),
                               dict(registration_scope='NATIVE'), dict(registration_callback='OBSERVED'),
                               dict(project_bridge={}),
                               dict(project_bridge=self.bridge(self.second, 458000021, 'RESIDENT')),
                               dict(project_bridge=dict(second['project_bridge'], sha256='f' * 64))):
            with self.subTest(changes=second_changes):
                changed = dict(report, project_sessions=[first, dict(second, **second_changes)])
                self.assertEqual(LAUNCHER.final_status(changed), 'NOT_VERIFIED')
        for changes in (dict(project_sessions=[first]), dict(missing_guest='ACCEPTED'),
                        dict(cleanup='PENDING'), dict(recovery_only=True), dict(error='unknown outcome')):
            with self.subTest(changes=changes):
                self.assertEqual(LAUNCHER.final_status(dict(report, **changes)), 'NOT_VERIFIED')
        wrong_first = dict(first, registration='LISTED', registration_callback='NOT_OBSERVED',
                           project_bridge=self.bridge(self.first, 456000789, 'LOADED'))
        self.assertEqual(LAUNCHER.final_status(dict(report, project_sessions=[wrong_first, second])), 'NOT_VERIFIED')

    def bridge(self, observed, birth, mode):
        return dict(build=self.record['build_id'], pid=str(observed['pid']), birth=str(birth), key=str(KEY),
                    sha256=self.marker_sha, mode=mode)

    def write_open(self, control, observed, birth, path, before, after):
        digest = hashlib.sha256((control / path).read_bytes()).hexdigest()
        self.write(control, 'project-open', receipt('AEHL-PROJECT-OPEN-1', dict(
            build=self.record['build_id'], pid=observed['pid'], birth=birth, key=KEY, project_sha256=digest,
            revision_before=before, revision_after=after)))

    @staticmethod
    def write(control, name, raw):
        path = control / name
        path.write_bytes(raw)
        path.chmod(0o600)

    def write_frames(self, control, states):
        for state, (meta, queue, image) in self.frames(states).items():
            folder = f'queue-{state}'
            (control / folder).mkdir(mode=0o700, exist_ok=True)
            self.write(control, f'started-{state}', (self.record['run_id'] + '-' + state + '\n').encode())
            self.write(control, f'metadata-{state}', meta)
            self.write(control, f'response-{state}', queue)
            self.write(control, f'{folder}/control{JOBS[state][0]:05}.png', image)

    def write_project_ready(self, control, observed, birth, prior, project):
        build = self.record['build_id']
        request = self.request(observed, birth, 1000000, 'PROJECT' if prior is None else 'RESTART', prior)
        for name in ('request', 'project-ready'):
            self.write(control, name, request)
        for name in ('begin', 'consumed'):
            self.write(control, name, (build + '\n').encode())
        self.write(control, 'color-engine', b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n')
        for state in REFERENCE.project_states(prior):
            (control / f'queue-{state}').mkdir(mode=0o700)
        name = self.record['config']['calibration_name'].encode().hex()
        match = self.record['match_name'].encode().hex()
        for index in range(3):
            self.write(control, f'names-{index}', receipt('AEHL-CAL-NAMES-1', dict(
                build=build, sample=index, count=801, traversed=801, terminal='EXPLICIT_NONE', exact=1,
                revision=8 if prior is None else 22, complete='YES', stage='name-observation-complete',
                own_observations=1, own_0_key=KEY, own_0_name_hex=name, own_0_match_hex=match)))
        if prior is None:
            self.write(control, 'Input.aep', b'owned input project before applying the bridge')
            self.write_open(control, observed, birth, 'Input.aep', 3, 8)
            self.write(control, 'color-adjusted', b'AEHL-CAL-COLOR-1\n')
            self.write(control, 'project-negatives', b'CANCEL|CLOSE|TIMEOUT')
            self.write_frames(control, ('BEFORE',))
        else:
            self.write(control, 'Project.aep', project)
        return request

    def finish_project(self, control, observed, birth, prior, request, project):
        build = self.record['build_id']
        original_mode = b'PROJECT' if prior is None else b'RESTART'
        revision = 25 if prior is None else 6
        self.write(control, 'project-connect', request.replace(b'OWNED-SIMPLEST-' + original_mode,
                                                              b'OWNED-SIMPLEST-CONNECT'))
        mode = 'RESIDENT' if prior is None else 'LOADED'
        self.write(control, 'project-bridge', receipt('AEHL-PROJECT-BRIDGE-1', self.bridge(observed, birth, mode)))
        if prior is not None:
            self.write_open(control, observed, birth, 'Project.aep', 22, 5)
        self.write(control, 'result', receipt('AEHL-CAL-RESULT-2', dict(
            build=build, key=KEY, status='LISTED_APPLIED_QUEUE_EXPORTED', stage='project',
            render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS', cleanup_safe='YES')))
        self.write(control, 'cleanup-safe', (f'AEHL-CAL-CLEANUP-1\nbuild={build}\npid={observed["pid"]}\n'
                                             f'birth={birth}\nAEHL-CAL-OWNED-1\n{revision}\n').encode('ascii'))
        name = self.record['config']['calibration_name'].encode().hex()
        match = self.record['match_name'].encode().hex()
        startup = dict(
            build=build, binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES', metadata_entry_present=1,
            context_ready=1, last_callback_result=0, registration_started=1, registration_completed=1,
            global_setup_calls=1, parameter_setup_calls=1, registration_name_hex=name, registration_match_hex=match)
        if prior is not None:
            startup.update(context_ready=0, registration_started=0, registration_completed=0, callback_address=0,
                           registration_on_main=0, host_name_status=0, host_version_status=0,
                           host_name_hex='', host_version_hex='', parameter_setup_calls=0)
        self.write(control, 'marker-startup', receipt('AEHL-CAL-MARKER-STARTUP-1', startup))
        registry = dict(build=build, mode='bridge', key=KEY, pid=observed['pid'], birth=birth,
                        count=801, traversed=801, terminal='EXPLICIT_NONE', registry_sha256='e' * 64,
                        target_matches=1, guest_matches=0, guest_sha256=self.guest_sha)
        self.write(control, 'simplest-before', receipt('AEHL-SIMPLEST-1', dict(
            registry, phase='BEFORE', guest_image='ABSENT')))
        self.write(control, 'simplest-after', receipt('AEHL-SIMPLEST-1', dict(
            registry, phase='AFTER', guest_image='EXACT_OWN_RESIDENT_IMAGE')))
        self.write_frames(control, ('AFTER', 'A', 'OFF', 'B') if prior is None else ('RESTART',))
        if prior is None:
            self.write(control, 'Project.aep', project)
        self.write(control, 'project-final', receipt('AEHL-PROJECT-1', dict(
            build=build, pid=observed['pid'], birth=birth, key=KEY, revision=revision,
            project_sha256=hashlib.sha256(project).hexdigest())))

    def test_complete_first_and_restart_receipts_are_bound_to_ready_project(self):
        project = b'owned synthetic project'
        with tempfile.TemporaryDirectory(prefix='aehl-simplest-project-') as workspace:
            root = Path(workspace).resolve()
            first = root / 'first-control'
            second = root / 'control'
            first.mkdir(mode=0o700)
            second.mkdir(mode=0o700)
            first_request = self.write_project_ready(first, self.first, 456000789, None, project)
            baseline = REFERENCE.project_ready(self.record, first, self.first, None)
            self.write(first, 'project-connect', first_request)
            with self.assertRaisesRegex(ValueError, 'operation already started'):
                REFERENCE.project_ready(self.record, first, self.first, None)
            (first / 'project-connect').unlink()
            self.finish_project(first, self.first, 456000789, None, first_request, project)
            initial = REFERENCE.project_evidence(self.record, first, self.first, None, baseline)
            self.assertEqual(initial['application'], 'PASS')
            self.assertEqual(initial['registration_callback'], 'OBSERVED')
            self.assertEqual(initial['project_bridge']['mode'], 'RESIDENT')
            self.assertEqual(initial['negatives'], 'CANCEL|CLOSE|TIMEOUT')
            self.assertEqual(initial['project_sha256'], hashlib.sha256(project).hexdigest())

            second_request = self.write_project_ready(second, self.second, 458000021, initial, project)
            self.write(second, 'Project.aep', b'changed project')
            with self.assertRaisesRegex(ValueError, 'original project'):
                REFERENCE.project_ready(self.record, second, self.second, initial)
            self.write(second, 'Project.aep', project)
            self.write(second, 'project-ready', first_request)
            with self.assertRaisesRegex(ValueError, 'request or readiness'):
                REFERENCE.project_ready(self.record, second, self.second, initial)
            self.write(second, 'project-ready', second_request)
            restarted = REFERENCE.project_ready(self.record, second, self.second, initial)
            self.finish_project(second, self.second, 458000021, initial, second_request, project)
            final = REFERENCE.project_evidence(self.record, second, self.second, initial, restarted)
            self.assertEqual(final['application'], 'RESTORED')
            self.assertEqual(final['registration'], 'LISTED')
            self.assertEqual(final['registration_callback'], 'NOT_OBSERVED')
            self.assertEqual(final['project_bridge']['mode'], 'LOADED')
            self.assertEqual(final['project_open']['revision_before'], '22')
            self.assertEqual(final['project_open']['revision_after'], '5')
            self.assertEqual(final['project_sha256'], initial['project_sha256'])
            self.write_open(second, self.second, 458000021, 'Project.aep', 21, 5)
            with self.assertRaisesRegex(ValueError, 'project open identity'):
                REFERENCE.project_evidence(self.record, second, self.second, initial, restarted)
            self.write_open(second, self.second, 458000021, 'Project.aep', 22, 5)
            self.write(second, 'project-connect', second_request)
            with self.assertRaisesRegex(ValueError, 'project connection differs'):
                REFERENCE.project_evidence(self.record, second, self.second, initial, restarted)

    def test_two_host_probe_refuses_before_publication_and_checks_both_births(self):
        host = str(LAUNCHER.live.HOST)
        pair = [dict(self.first, executable=host), dict(self.second, executable=host)]
        lookup = {item['pid']: item for item in pair}
        args = ['203', '456000789', '247', '458000021']
        with tempfile.TemporaryDirectory(prefix='aehl-two-hosts-test-') as workspace, \
                patch.object(LAUNCHER.ops, 'OUT', Path(workspace).resolve()), \
                patch.object(LAUNCHER.ops.preflight, 'process_state', return_value='ABSENT'), \
                patch.object(LAUNCHER.ops, 'process_identity', side_effect=lookup.__getitem__), \
                patch.object(LAUNCHER.live, 'processes', return_value=[203, 247]), \
                patch.object(LAUNCHER.live.common, 'sha_trusted_binary', return_value=LAUNCHER.live.HOST_SHA), \
                patch.object(LAUNCHER.live, 'publish') as publish, patch.object(LAUNCHER.ops, 'only_host') as owner, \
                patch.object(LAUNCHER.subprocess, 'Popen') as spawn, patch('builtins.print'):
            proof = Path(workspace) / 'two-hosts.json'
            with self.assertRaises(ValueError):
                LAUNCHER.check_two_hosts(self.record, [*args[:3], '458000022'])
            self.assertFalse(proof.exists())
            LAUNCHER.check_two_hosts(self.record, args)
            self.assertEqual(json.loads(proof.read_bytes()), dict(
                build=self.record['build_id'], processes=pair, admission='REFUSED', published=False))
            publish.assert_not_called()
            owner.assert_not_called()
            spawn.assert_not_called()

    def test_project_handoff_retains_first_artifacts_and_refuses_a_changed_project(self):
        project = b'owned project'
        prior = self.prior()
        with tempfile.TemporaryDirectory(prefix='aehl-project-handoff-') as workspace:
            out = Path(workspace).resolve()
            control = out / 'control'
            control.mkdir(mode=0o700)
            self.write(control, 'Project.aep', b'changed before handoff')
            self.write(control, 'first-only', b'first session proof')
            original = control.stat()
            with patch.object(LAUNCHER.ops, 'OUT', out), patch.object(LAUNCHER.ops, 'check_absent'), \
                    patch.object(LAUNCHER.ops, 'rename_exclusive', side_effect=Path.rename) as rename:
                with self.assertRaises(ValueError):
                    LAUNCHER.archive_project(prior)
                rename.assert_not_called()
                self.assertFalse((out / 'first-control').exists())
                self.write(control, 'Project.aep', project)
                LAUNCHER.archive_project(prior)
                rename.assert_called_once_with(control, out / 'first-control')
            archived = out / 'first-control'
            self.assertEqual(archived.stat().st_ino, original.st_ino)
            self.assertEqual((archived / 'first-only').read_bytes(), b'first session proof')
            self.assertEqual(tuple(p.name for p in control.iterdir()), ('Project.aep',))
            self.assertEqual((control / 'Project.aep').read_bytes(), (archived / 'Project.aep').read_bytes())

    def test_missing_guest_uses_the_real_project_gate_without_opening_or_sending(self):
        with tempfile.TemporaryDirectory(prefix='aehl-missing-project-guest-') as workspace:
            out = Path(workspace).resolve()
            work = out / 'work'
            work.mkdir(mode=0o700)
            with patch.object(LAUNCHER.ops, 'OUT', out), patch.object(LAUNCHER.ops, 'WORK', work), \
                    patch.object(LAUNCHER, 'launch_host') as launch, patch.object(LAUNCHER.live, 'publish') as publish:
                LAUNCHER.check_missing_version(self.record)
            missing = out / 'missing-version'
            self.assertEqual(tuple(missing.iterdir()), ())
            self.assertEqual(json.loads((work / 'missing-version.json').read_bytes()), dict(
                build=self.record['build_id'], path=str(missing), expected=self.guest_sha,
                admission='REFUSED', published=False))
            launch.assert_not_called()
            publish.assert_not_called()
