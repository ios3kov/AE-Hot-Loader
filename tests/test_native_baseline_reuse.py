"""Admission and isolated reproduction of historical native motion references."""

from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


MODULE = Path(__file__).resolve().parents[1] / 'experiments/startup_calibration/native_baseline.py'
SPEC = importlib.util.spec_from_file_location('native_baseline_test', MODULE)
BASELINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASELINE)

RUNS = ('1' * 32, '2' * 32)
INPUTS = ('MotionScene.hpp', 'QueueControl.hpp', 'png_frame.py', 'identity.py')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return digest(path.read_bytes())


def bundle_hashes(bundle):
    return {item.relative_to(bundle).as_posix(): file_sha(item)
            for item in bundle.rglob('*') if item.is_file()}


class NativeBaselineReuseTests(unittest.TestCase):
    def setUp(self):
        workspace = self.enterContext(tempfile.TemporaryDirectory(prefix='native reuse '))
        self.root = Path(workspace).resolve()
        self.sdk = self.root / 'SDK'
        self.output = self.root / 'build-ae-hot-loader'
        self.source = self.root / 'experiments/startup_calibration'
        tracked = {f'experiments/startup_calibration/{name}': digest(name.encode()) for name in INPUTS}
        config = dict(calibration_executable='/Applications/After Effects.app/Contents/MacOS/After Effects')
        common = dict(config=config, compiler='clang version fixture', system_sdk='macOS fixture',
                      sdk_files={'Headers/AE_Effect.h': 'a' * 64})
        self.record = dict(common, generic='universal', generic_runtime=True,
                           build_id='b' * 40 + ':' + '3' * 32,
                           source=dict(clean=True, commit='b' * 40, inventory_sha256='c' * 64,
                                       tracked_sha256=tracked))
        self.native = {}
        self.pins = {}
        self.originals = {}
        self.binary_payloads = {}
        self.rebuilt_paths = []
        for run in RUNS:
            out = self.output / ('startup-calibration-' + run)
            out.mkdir(parents=True)
            header = out / 'CalibrationConfig.hpp'
            header.write_bytes(f'owned config {run}\n'.encode())
            bundles = []
            for stem in ('Marker', 'Observer'):
                bundle = out / (stem + '.plugin')
                binary = bundle / 'Contents/MacOS' / stem
                binary.parent.mkdir(parents=True)
                value = f'{run}:{stem}'.encode()
                binary.write_bytes(value)
                resource = bundle / 'Contents/Info.plist'
                resource.write_bytes(stem.encode())
                self.binary_payloads[(str(out), stem)] = value
                bundles.append(dict(bundle=bundle.name, files=bundle_hashes(bundle),
                                    binary_sha256=file_sha(binary),
                                    command=['clang++', '-I' + str(self.sdk / 'Headers'), '-I' + str(out),
                                             str(self.source / (stem + '.cpp')), '-o', str(binary)]))
            native = dict(common, run_id=run, compatibility='native-motion', bundles=bundles,
                          source=dict(clean=True, commit=BASELINE.REVISION, inventory_sha256='d' * 64,
                                      tracked_sha256=tracked))
            manifest = out / 'manifest.json'
            raw = json.dumps(native).encode()
            manifest.write_bytes(raw)
            self.native[run] = native, raw
            self.pins[run] = digest(raw), digest(run.encode()), file_sha(header)
            self.originals[out] = bundle_hashes(out)
        self.enterContext(patch.object(BASELINE, 'PINS', self.pins))
        tools = SimpleNamespace(private_directory=Mock(), read=lambda p, limit: p.read_bytes(),
                                sha=file_sha, bundle_hashes=bundle_hashes)
        live = SimpleNamespace(ROOT=self.root, common=tools, verify_native_motion=Mock())
        self.reference = SimpleNamespace(live=live, native_reference=Mock())

    def valid_profile(self, run=RUNS[0]):
        proofs = {key: BASELINE.identity(self.record, *value) for key, value in self.native.items()}
        return dict(self.record, native_baselines=proofs, native_reference_sha256=self.pins[run][1])

    def verify(self, profile, run=RUNS[0]):
        return BASELINE.verify(profile, *self.native[run])

    def fake_command(self, executable, *args):
        if executable.endswith('/clang++'):
            output = Path(args[args.index('-o') + 1])
            self.assertFalse(output.is_relative_to(self.root))
            self.assertFalse(output.exists())
            self.assertTrue((output.parents[1] / 'Info.plist').is_file())
            compiler_include = args[1][2:]
            output.write_bytes(self.binary_payloads[(compiler_include, output.name)])
            self.rebuilt_paths.append(output)
        else:
            self.assertEqual(executable, '/usr/bin/codesign')
            self.assertTrue(Path(args[-1]).is_dir())
            if '--sign' in args:
                self.assertFalse(Path(args[-1]).is_relative_to(self.root))

    def test_paired_capture_only_supplies_isolated_glow_with_identical_inputs(self):
        native = deepcopy(self.native[RUNS[0]][0])
        out = self.output / ('startup-calibration-' + RUNS[0])
        native.update(run_id=BASELINE.FIXTURE_RUN, build_id=BASELINE.FIXTURE_COMMIT + ':' + BASELINE.FIXTURE_RUN)
        native['source'].update(commit=BASELINE.FIXTURE_COMMIT, inventory_sha256=BASELINE.FIXTURE_SOURCE_SHA)
        tracked = native['source']['tracked_sha256']
        for file in ('GlowScene.hpp', 'GlowControls.hpp', 'TwixtorScene.hpp', 'TwixtorControls.hpp', 'SceneControls.hpp'):
            tracked['experiments/startup_calibration/' + file] = digest(file.encode())
        manifest = json.dumps(native).encode()
        self.enterContext(patch.multiple(BASELINE, FIXTURE_MANIFEST_SHA=digest(manifest),
                                        FIXTURE_CONFIG_SHA=file_sha(out/'CalibrationConfig.hpp'),
                                        command=self.fake_command))
        profile = dict(self.record, isolated_glow=True, scene_profile='glow', generic_auto=True,
                       run_id='3'*32, slotset=[{}, {}, {}], native_reference_sha256=BASELINE.FIXTURE_REPORT_SHA)

        def verify(item, raw=manifest):
            source = dict(item['source'], tracked_sha256=item.get('tracked', tracked))
            payload = json.dumps(source['tracked_sha256'], sort_keys=True, separators=(',', ':')).encode()
            source.update(inventory_sha256=digest(payload))
            BASELINE.verify_fixture(dict(item, source=source), native, raw, out, self.reference.live.common)

        verify(profile)
        for changed in (dict(compiler='other'), dict(sdk_files={}), dict(system_sdk='other'),
                        dict(scene_pair=True), dict(isolated_glow=False), dict(scene_profile='retime'),
                        dict(native_reference_sha256='0'*64), dict(build_id='unknown'),
                        dict(tracked={**tracked, 'experiments/startup_calibration/GlowScene.hpp': '0'*64})):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                verify(dict(profile, **changed))
        with self.assertRaises(ValueError):
            verify(profile, manifest + b' ')
        (out/'CalibrationConfig.hpp').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            verify(profile)

    def test_same_source_run_does_not_require_reproduction(self):
        native, manifest = self.native[RUNS[0]]
        self.assertTrue(BASELINE.verify(dict(self.record, source=native['source']), native, manifest))

    def test_cross_source_proof_binds_run_report_build_and_source(self):
        self.assertTrue(self.verify(self.valid_profile()))
        self.assertTrue(self.verify(self.valid_profile(RUNS[1]), RUNS[1]))
        for mutation in ('report', 'proof', 'build', 'source', 'missing', 'swapped', 'binary'):
            with self.subTest(mutation=mutation):
                profile = deepcopy(self.valid_profile())
                proof = profile['native_baselines'][RUNS[0]]
                if mutation == 'report':
                    profile['native_reference_sha256'] = self.pins[RUNS[1]][1]
                elif mutation == 'proof':
                    proof['config_sha256'] = 'e' * 64
                elif mutation == 'build':
                    profile['build_id'] = 'a' * 40 + ':' + '3' * 32
                elif mutation == 'source':
                    profile['source']['inventory_sha256'] = 'a' * 64
                elif mutation == 'missing':
                    del profile['native_baselines'][RUNS[1]]
                elif mutation == 'swapped':
                    profile['native_baselines'][RUNS[0]] = profile['native_baselines'][RUNS[1]]
                else:
                    proof['signed_binaries'][0] = 'f' * 64
                with self.assertRaisesRegex(ValueError, 'missing or changed offline proof'):
                    self.verify(profile)

    def test_cross_source_requires_exact_manifest_scene_sdk_and_toolchain(self):
        native, raw = self.native[RUNS[0]]
        with self.assertRaisesRegex(ValueError, 'unreviewed native manifest'):
            BASELINE.identity(self.record, native, raw + b' ')
        changed = deepcopy(native)
        changed['bundles'][0]['binary_sha256'] = 'e' * 64
        with self.assertRaisesRegex(ValueError, 'unreviewed native manifest'):
            BASELINE.identity(self.record, changed, raw)
        for change in ('scene', 'compiler', 'system_sdk', 'sdk_files', 'host', 'mode', 'clean'):
            with self.subTest(change=change):
                profile = deepcopy(self.record)
                if change == 'scene':
                    profile['source']['tracked_sha256']['experiments/startup_calibration/MotionScene.hpp'] = 'f' * 64
                elif change == 'host':
                    profile['config']['calibration_executable'] = '/unreviewed/After Effects'
                elif change == 'mode':
                    profile['generic_runtime'] = False
                elif change == 'clean':
                    profile['source']['clean'] = False
                else:
                    profile[change] = 'changed'
                with self.assertRaisesRegex(ValueError, 'changed input|host, SDK or toolchain mismatch'):
                    BASELINE.identity(profile, native, raw)

    def test_reproduces_four_copies_and_replays_both_separate_reports(self):
        with patch.object(BASELINE, 'command', side_effect=self.fake_command) as command:
            result = BASELINE.reproduce(self.record, self.reference, self.sdk)
        self.assertEqual(result, self.valid_profile()['native_baselines'])
        self.assertEqual(command.call_count, 16)
        self.assertEqual(len(set(self.rebuilt_paths)), 4)
        self.assertTrue(all(not path.exists() for path in self.rebuilt_paths))
        self.assertEqual(self.reference.live.verify_native_motion.call_count, 2)
        self.assertEqual(self.reference.native_reference.call_count, 2)
        for run, call in zip(RUNS, self.reference.native_reference.call_args_list, strict=True):
            profile, = call.args
            self.assertEqual(profile['native_reference_sha256'], self.pins[run][1])
            self.assertEqual(Path(profile['native_reference']), self.output / ('startup-calibration-' + run))
            self.assertTrue(self.verify(profile, run))
        self.assert_originals()

    def assert_originals(self):
        for output, fingerprints in self.originals.items():
            self.assertEqual(bundle_hashes(output), fingerprints)

    def test_refuses_rebuilt_binary_difference_before_report_replay(self):
        def changed_command(executable, *args):
            self.fake_command(executable, *args)
            if executable.endswith('/clang++'):
                Path(args[args.index('-o') + 1]).write_bytes(b'changed rebuild')

        with patch.object(BASELINE, 'command', side_effect=changed_command):
            with self.assertRaisesRegex(ValueError, 'rebuilt native artifact differs'):
                BASELINE.reproduce(self.record, self.reference, self.sdk)
        self.reference.native_reference.assert_not_called()
        self.assert_originals()

    def test_refuses_changed_configuration_before_compile(self):
        output = self.output / ('startup-calibration-' + RUNS[0])
        header = output / 'CalibrationConfig.hpp'
        header.write_bytes(b'different configuration')
        with patch.object(BASELINE, 'command') as command:
            with self.assertRaisesRegex(ValueError, 'changed native configuration'):
                BASELINE.reproduce(self.record, self.reference, self.sdk)
        command.assert_not_called()
        self.reference.native_reference.assert_not_called()
