"""Check two-scene native and bridge evidence without launching After Effects."""
from copy import deepcopy
import hashlib
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_simplest_project import LAUNCHER

RUN = 'b' * 32
NATIVE_RUN = 'd' * 32
OWNER = dict(pid=123, start='567.88', executable='/test/After Effects')
NATIVE_OWNER = dict(pid=122, start='566.77', executable=OWNER['executable'])
PROFILES = ('retime', 'glow')
SLOTS = ((0x06400013, 0x08B01489), (0x02008254, 0x08F0148F))
REFERENCES = dict(native_run_id=NATIVE_RUN, native_commit='c' * 40,
                  native_report_sha256='7' * 64, native_manifest_sha256='8' * 64,
                  native_comparison='PASS')


def scene(profile, bridge):
    index = PROFILES.index(profile)
    package = Path('/test/fixtures') / ('Twixtor.plugin' if index == 0 else 'S_Glow.plugin')
    owner = OWNER if bridge else NATIVE_OWNER
    flags, flags2 = SLOTS[index]
    guest = dict(name=profile, bundle=str(package), sha256='ef'[index] * 64, flags=flags, flags2=flags2)
    frames = dict(scene_profile=profile, scope='BRIDGE_TEMPORAL' if bridge else 'NATIVE_TEMPORAL',
                  pixel_status='PASS', jobs=dict.fromkeys(LAUNCHER.job_states(
                      dict(scene_profile=profile, compatibility='native-motion')), {}))
    record = dict(owned_process=dict(owner), registration='PASS', application='PASS',
                  registration_scope='BRIDGE_ONLY' if bridge else 'NATIVE', frames=frames)
    if bridge:
        record.update(generic_slot_index=index + 1, generic_guest=guest)
        frames.update(REFERENCES)
    else:
        record.update(compatibility='native-motion', motion_guest=guest)
    return record


def report(bridge):
    return dict(build=RUN if bridge else NATIVE_RUN, registration='PASS',
                registration_scope='BRIDGE_ONLY' if bridge else 'NATIVE', reference='PASS',
                cleanup='RESTORED', absence=True, owned_process=dict(OWNER if bridge else NATIVE_OWNER),
                exit_code=0, recovery_only=False, manifest_sha256='9' * 64,
                scene_pair={profile: scene(profile, bridge) for profile in PROFILES})


class SlotsetPairStatus(unittest.TestCase):
    def test_requires_complete_native_and_bridge_pairs(self):
        for bridge in (False, True):
            result = report(bridge)
            with self.subTest(bridge=bridge):
                self.assertTrue(LAUNCHER.pair_status(result))
                self.assertEqual(LAUNCHER.final_status(result), 'PASS')
                for key in PROFILES:
                    damaged = deepcopy(result)
                    del damaged['scene_pair'][key]
                    self.assertFalse(LAUNCHER.pair_status(damaged))

    def test_rejects_scene_replay_cross_host_and_failed_frame(self):
        failures = {
            'different native report': lambda pair: pair['retime']['frames'].update(native_report_sha256='2' * 64),
            'same scene twice': lambda pair: pair.update(glow=deepcopy(pair['retime'])),
            'wrong slot': lambda pair: pair['glow'].update(generic_slot_index=1),
            'foreign pid': lambda pair: pair['glow']['owned_process'].update(pid=100),
            'foreign birth': lambda pair: pair['glow']['owned_process'].update(start='567.89'),
            'different native run': lambda pair: pair['retime']['frames'].update(native_run_id='9' * 32),
            'missing frame': lambda pair: pair['glow']['frames']['jobs'].pop('EXPANDED'),
            'not rendered': lambda pair: pair['retime']['frames'].update(pixel_status='UNKNOWN'),
            'no comparison': lambda pair: pair['glow']['frames'].update(native_comparison='NOT_RUN'),
        }
        for name, change in failures.items():
            damaged = report(True)
            change(damaged['scene_pair'])
            with self.subTest(name=name):
                self.assertFalse(LAUNCHER.pair_status(damaged))

    def test_visible_orange_cross_can_only_be_diagnostic(self):
        for bridge in (False, True):
            result = report(bridge)
            result['reference'] = 'DIAGNOSTIC_VISIBLE_CROSS'
            retime = result['scene_pair']['retime']['frames']
            retime.update(pixel_status='DIAGNOSTIC_VISIBLE_CROSS', watermark='VISIBLE_ORANGE_CROSS')
            if bridge:
                retime['native_comparison'] = 'EXACT_RGBA_WITH_VISIBLE_CROSS'
            with self.subTest(bridge=bridge):
                self.assertFalse(LAUNCHER.pair_status(result))
                self.assertTrue(LAUNCHER.pair_status(result, diagnostic=True))
                self.assertEqual(LAUNCHER.final_status(result), 'DIAGNOSTIC_VISIBLE_CROSS')
                self.assertEqual(LAUNCHER.final_status(dict(result, reference='PASS')), 'NOT_VERIFIED')
                self.assertEqual(LAUNCHER.final_status(dict(result, cleanup='UNKNOWN')), 'NOT_VERIFIED')
                result['scene_pair']['glow']['frames']['watermark'] = 'VISIBLE_ORANGE_CROSS'
                self.assertFalse(LAUNCHER.pair_status(result, diagnostic=True))
                self.assertEqual(LAUNCHER.final_status(result), 'NOT_VERIFIED')

    def test_diagnostic_reference_still_needs_exact_comparison_and_all_frames(self):
        result = report(True)
        result['reference'] = 'DIAGNOSTIC_VISIBLE_CROSS'
        retime = result['scene_pair']['retime']['frames']
        retime.update(pixel_status='DIAGNOSTIC_VISIBLE_CROSS', watermark='VISIBLE_ORANGE_CROSS',
                      native_comparison='EXACT_RGBA_WITH_VISIBLE_CROSS')
        for wrong in ('PASS', 'NOT_RUN', 'UNKNOWN'):
            damaged = deepcopy(result)
            damaged['scene_pair']['retime']['frames']['native_comparison'] = wrong
            with self.subTest(wrong=wrong):
                self.assertEqual(LAUNCHER.final_status(damaged), 'NOT_VERIFIED')
        del retime['jobs']['RESTORE']
        self.assertEqual(LAUNCHER.final_status(result), 'NOT_VERIFIED')

    def test_restoration_still_required_for_success(self):
        result = report(True)
        self.assertEqual(LAUNCHER.final_status(dict(result, cleanup='UNKNOWN')), 'NOT_VERIFIED')
        self.assertEqual(LAUNCHER.final_status(dict(result, absence=False)), 'NOT_VERIFIED')
        self.assertEqual(LAUNCHER.final_status(dict(result, exit_code=1)), 'NOT_VERIFIED')


class ScenePairStaging(unittest.TestCase):
    def setUp(self):
        self.kit = LAUNCHER.live.pair_kit()
        temporary = self.enterContext(tempfile.TemporaryDirectory(prefix='slotset-pair-test-'))
        self.out = Path(temporary).resolve()

    def test_preparation_has_two_distinct_private_roots_and_no_guest(self):
        record = self.kit.prepare_runtime(self.out)
        self.assertNotIn('generic_guest', record)
        self.assertNotIn('generic_source', record)
        self.assertFalse((self.out/'private').exists())
        directories = record['generic_directories']
        self.assertEqual(set(directories), set(PROFILES))
        self.assertNotEqual(directories['retime'], directories['glow'])
        for scene_name in PROFILES:
            root = self.out/scene_name/'private'
            self.assertEqual(list(root.iterdir()), [])
            self.assertEqual(self.kit.kit.private_identity(root), directories[scene_name])

    def test_swapped_scene_refuses_both_packages_before_installation(self):
        views = {profile: dict(pair_profile=profile, scene_profile=profile,
                              generic_guest={}, generic_source='/approved.plugin') for profile in PROFILES}
        views['glow']['scene_profile'] = 'retime'
        with patch.object(self.kit, '_scope'), patch.object(self.kit.kit, 'verify'), \
                patch.object(self.kit.oracle, 'verify_source'), patch.object(self.kit.kit, 'install') as install, \
                self.assertRaises(ValueError):
            self.kit.install_pair(dict(scene_records=views), self.out, lambda *args: None)
        install.assert_not_called()


class PairReceipts(unittest.TestCase):
    def setUp(self):
        self.reference = LAUNCHER.reference
        self.build = 'a' * 40 + ':' + RUN
        self.control = Path('/owned/control')
        self.observed = OWNER
        self.record = dict(build_id=self.build, token='1'*32,
                           bundles=[{}, {'binary_sha256': '2'*64}], scene_records={
                               profile: {'generic_source': f'/owned/{profile}.plugin'} for profile in PROFILES
                           })
        self.files = {}
        self.enterContext(patch.object(self.reference.live, 'common', SimpleNamespace(
            private_directory=lambda path: None, read=lambda path, limit: self.files[path])))
        self.descriptors = {profile: ('fixture ' + profile + '\n').encode() for profile in PROFILES}
        self.kit = SimpleNamespace(descriptor=lambda child, owner, deadline:
                                   self.descriptors[Path(child['generic_source']).stem])
        self.enterContext(patch.object(self.reference.live, 'generic_package', return_value=self.kit))

    def test_one_bridge_request_binds_both_descriptors_in_order(self):
        first, second = (self.descriptors[profile] for profile in PROFILES)
        digests = [hashlib.sha256(data).hexdigest().encode() for data in (first, second)]
        prefix = (f"AEHL-CAL-REQUEST-2 {'1'*32} 123 567000088 1000 OWNED-GENERIC-PAIR {'2'*64} ").encode()
        request = prefix + b' '.join(digests) + b'\n'
        self.files.update({
            self.control/'request': request,
            self.control/'retime/generic-candidate': first,
            self.control/'glow/generic-candidate': second,
        })
        selected = self.reference._pair_request(self.record, self.control, self.observed, True)
        self.assertEqual([selected[p]['descriptor_sha256'] for p in PROFILES], [d.decode() for d in digests])
        for bad in (prefix + b' '.join(reversed(digests)) + b'\n', prefix + digests[0] + b'\n',
                    request.replace(b' 123 ', b' 124 '), request.replace(b' 567000088 ', b' 567000089 ')):
            self.files[self.control/'request'] = bad
            with self.subTest(request=bad), self.assertRaises(ValueError):
                self.reference._pair_request(self.record, self.control, self.observed, True)
        self.files[self.control/'request'] = request
        self.files[self.control/'glow/generic-candidate'] = first
        with self.assertRaises(ValueError):
            self.reference._pair_request(self.record, self.control, self.observed, True)

    def test_native_readout_has_one_request_without_bridge_digests(self):
        self.files[self.control/'request'] = (
            f"AEHL-CAL-REQUEST-2 {'1'*32} 123 567000088 1000 OWNED-NATIVE-PAIR {'2'*64}\n".encode()
        )
        self.assertEqual(self.reference._pair_request(self.record, self.control, self.observed, False), {})

    def test_transition_binds_first_saved_project_and_second_initial_revision(self):
        check = {
            'retime': dict(generic={'saved': {'project_sha256': 'a'*64, 'revision': '102'}},
                           enumeration={'count': 801, 'revision': 2}, installed_key=90),
            'glow': dict(generic={'saved': {'project_sha256': 'b'*64, 'revision': '195'}},
                         enumeration={'count': 801, 'revision': 3}, installed_key=91),
        }
        record = (f"AEHL-PAIR-TRANSITION-1\nbuild={self.build}\npid=123\nbirth=567000088\n"
                  f"project_sha256={'a'*64}\nrevision_before=102\nrevision_after=3\n").encode()
        self.files.update({
            self.control/'pair-transition': record,
            self.control/'result': b'owned second result',
            self.control/'glow/result': b'owned second result',
        })
        self.reference._pair_transition(self.record, self.control, self.observed, check, True)
        self.assertEqual(check['glow']['transition']['revision_after'], '3')
        for bad in (record.replace(b'pid=123', b'pid=124'), record.replace(b'revision_before=102', b'revision_before=103'),
                    record.replace(b'revision_after=3', b'revision_after=102'), record.replace(b'a'*64, b'b'*64)):
            self.files[self.control/'pair-transition'] = bad
            with self.subTest(transition=bad), self.assertRaises(ValueError):
                self.reference._pair_transition(self.record, self.control, self.observed, check, True)
        self.files[self.control/'pair-transition'] = record
        check['glow']['installed_key'] = 90
        with self.assertRaises(ValueError):
            self.reference._pair_transition(self.record, self.control, self.observed, check, True)


class PairLaunch(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(tempfile.TemporaryDirectory(prefix='pair-launch-test-'))
        self.out = Path(temporary).resolve()
        self.control = self.out/'control'
        self.events = []
        self.bridge = False
        self.missing_glow = False
        self.prior = NATIVE_OWNER

        def status_record():
            paired = dict(scene_pair=True, scene_records={profile: {'profile': profile} for profile in PROFILES},
                          build_id='a'*40 + ':' + RUN, token='1'*32, bundles=[{}, {'binary_sha256': '2'*64}])
            if self.bridge:
                paired.update(generic='universal', generic_auto=True)
            return paired

        def owner():
            return OWNER if self.bridge else NATIVE_OWNER

        def read(path, limit):
            data = path.read_bytes()
            if len(data) > limit:
                raise ValueError('oversized fixture')
            return data

        def fingerprint(folder):
            return {file.relative_to(folder): file.read_bytes() for file in folder.rglob('*') if file.is_file()}

        def write(path, data):
            with path.open('xb') as stream:
                stream.write(data)

        def publish(folder, data, leaf='request'):
            self.events.append(('publish', folder.relative_to(self.control), leaf))
            write(folder/leaf, data)
            if leaf != 'request':
                return
            for profile in PROFILES:
                if profile == 'glow' and self.missing_glow:
                    break
                sub = folder/profile
                write(sub/'cleanup-safe', profile.encode())
                write(sub/'result', (profile + ' result').encode())
            write(folder/'result', b'refused' if self.missing_glow else b'glow result')

        def exit_child():
            self.events.append('exit')
            return 0

        def launch(record, folder):
            self.events.append('ready')
            self.assertEqual(folder, self.control)
            self.assertEqual({p.name for p in folder.iterdir()}, set(PROFILES))
            for profile in PROFILES:
                states = LAUNCHER.job_states(dict(scene_profile=profile, compatibility='native-motion'))
                self.assertEqual({p.name for p in (folder/profile).iterdir()}, {'queue-' + s for s in states})
            return SimpleNamespace(pid=owner()['pid'], poll=lambda: None, wait=exit_child), owner(), lambda: None, None

        def bind(record, out, sources):
            self.assertEqual(self.events, ['ready'])
            self.assertEqual(set(sources), set(PROFILES))
            self.events.append('bind')
            return dict(record)

        def install(record, out, rename):
            self.assertEqual(self.events[-2:], [('inspect', 'retime'), ('inspect', 'glow')])
            self.events.append('install')
            return {p: 'private-' + p for p in PROFILES}

        def proof(raw, scene, observed, age, result):
            self.assertEqual(observed, owner())
            self.assertEqual(raw, scene['profile'].encode())
            self.assertEqual(result, (scene['profile'] + ' result').encode())
            self.events.append(('proof', scene['profile']))

        def evidence(record, folder, observed):
            self.assertEqual(observed, owner())
            self.assertEqual(self.events.count(('proof', 'retime')), 1)
            self.assertEqual(self.events.count(('proof', 'glow')), 1)
            self.events.append('evidence')
            return {profile: scene(profile, self.bridge) for profile in PROFILES}

        self.enterContext(patch.object(LAUNCHER, 'manifest', side_effect=status_record))
        self.enterContext(patch.object(LAUNCHER, 'launch_host', side_effect=launch))
        self.enterContext(patch.object(LAUNCHER, 'verify_pair'))
        self.enterContext(patch.object(LAUNCHER, 'pair_failure', return_value='second scene refused'))
        self.enterContext(patch.object(LAUNCHER, 'inspect_runtime',
                            side_effect=lambda child, kit: self.events.append(('inspect', child['profile']))))
        pair_kit = SimpleNamespace(bind_pair=bind, install_pair=install,
            verify_pair=lambda record, out, installed: {p: 'private-' + p for p in PROFILES} if installed else None)
        self.enterContext(patch.object(LAUNCHER.live, 'pair_kit', return_value=pair_kit))
        self.enterContext(patch.object(LAUNCHER.live, 'publish', side_effect=publish))
        self.enterContext(patch.object(LAUNCHER.live, 'write', side_effect=write))
        self.enterContext(patch.object(LAUNCHER.live, 'cleanup_proof', side_effect=proof))
        self.enterContext(patch.object(LAUNCHER.reference, 'pair_evidence', side_effect=evidence))
        self.enterContext(patch.object(LAUNCHER.reference, 'pair_reference',
                                      side_effect=lambda record: ({}, {'owned_process': self.prior})))
        self.enterContext(patch.object(LAUNCHER, 'generic_package', return_value=SimpleNamespace(
            descriptor=lambda child, observed, deadline: (child['profile'] + ' descriptor').encode())))
        self.enterContext(patch.object(LAUNCHER, 'ops', SimpleNamespace(
            OUT=self.out, MEDIA=self.out/'media', BUNDLE='owned',
            private_directory=lambda path, empty: path.mkdir(mode=0o700),
            installed=lambda: None, rename_exclusive=lambda *_: None,
            record=lambda *_: None, read=read, fingerprint=fingerprint, check_absent=lambda: None,
        )))

    def start(self):
        result = {'build': RUN if self.bridge else NATIVE_RUN}
        if self.bridge:
            sources = {p: Path('/owned')/(p + '.plugin') for p in PROFILES}
            LAUNCHER.run_pair(result, sources, ('/native-reference', '7' * 64))
        else:
            LAUNCHER.run_pair(result)
        return result

    def test_native_one_process_proves_both_scenes(self):
        result = self.start()
        self.assertEqual(self.events, ['ready', ('publish', Path('.'), 'request'),
                                      ('proof', 'retime'), ('proof', 'glow'), 'evidence', 'exit', 'evidence'])
        self.assertTrue(result['absence'])
        self.assertEqual(result['registration_scope'], 'NATIVE')
        request = (self.control/'request').read_bytes()
        self.assertIn(b' OWNED-NATIVE-PAIR ', request)
        self.assertEqual(len(request.split()), 7)

    def test_bridge_publishes_both_descriptors_before_one_process_request(self):
        self.bridge = True
        result = self.start()
        self.assertEqual(self.events.count('ready'), 1)
        self.assertEqual(self.events.count('exit'), 1)
        self.assertEqual(result['registration_scope'], 'BRIDGE_ONLY')
        self.assertEqual(self.events[5:8], [('publish', Path('retime'), 'generic-candidate'),
                                           ('publish', Path('glow'), 'generic-candidate'),
                                           ('publish', Path('.'), 'request')])
        digests = [hashlib.sha256((self.control/p/'generic-candidate').read_bytes()).hexdigest().encode()
                   for p in PROFILES]
        self.assertEqual((self.control/'request').read_bytes().split()[-2:], digests)

    def test_reused_native_owner_blocks_bridge_install_and_request(self):
        self.bridge = True
        self.prior = OWNER
        with self.assertRaises(ValueError):
            self.start()
        self.assertNotIn('install', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_missing_second_scene_fails_without_combined_receipt(self):
        self.missing_glow = True
        with self.assertRaisesRegex(ValueError, 'second scene refused'):
            self.start()
        self.assertIn(('proof', 'retime'), self.events)
        self.assertNotIn(('proof', 'glow'), self.events)
        self.assertNotIn('exit', self.events)
        self.assertFalse((self.control/'checked.json').exists())


class PairArguments(unittest.TestCase):
    def test_bridge_cli_binds_exact_sources_in_native_scene_order(self):
        with tempfile.TemporaryDirectory(prefix='pair-arguments-') as temporary:
            root = Path(temporary).resolve()
            sources = {p: root/(p + '.plugin') for p in PROFILES}
            for path in sources.values():
                path.mkdir()
            native = dict(scene_records={p: {'motion_guest': {'bundle': str(sources[p]), 'sha256': '2'*64}}
                                         for p in PROFILES})
            args = ['--runtime-bundle', *(str(sources[p]) for p in PROFILES),
                    '--native-reference', str(root), '--native-reference-sha256', '7'*64]
            record = dict(scene_pair=True, generic='universal', generic_auto=True)
            terminal = SimpleNamespace()
            with patch.object(LAUNCHER, 'ops', terminal), \
                    patch.object(LAUNCHER.reference, 'pair_reference', return_value=(native, {})), \
                    patch.object(LAUNCHER, 'run_pair') as run:
                LAUNCHER.prepare_scene_pair(record, args)
                result = {}
                terminal.run_host(result)
                run.assert_called_once_with(result, sources, (str(root), '7'*64))
                swapped = [args[0], args[2], args[1], *args[3:]]
                with self.assertRaises(ValueError):
                    LAUNCHER.prepare_scene_pair(record, swapped)
                self.assertEqual(run.call_count, 1)


if __name__ == '__main__':
    unittest.main()
