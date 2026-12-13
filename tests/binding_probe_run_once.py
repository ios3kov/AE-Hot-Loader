"""Exercise the proposed one-run installation using only synthetic directories."""
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().parents[1] / 'experiments/binding_probe'


class BindingProbeRunOnceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, 'path', [str(SOURCE), *sys.path]):
            import run_once
        cls.runner = run_once

    @contextmanager
    def workspace(self):
        with tempfile.TemporaryDirectory(prefix='aehl-launch-test-') as folder, ExitStack() as mocks:
            root = Path(folder).resolve()
            work, out, media, panels = (root / name for name in ('work', 'out', 'media', 'panels'))
            bundle, panel = 'AEHLBinding.plugin', 'AEHLBinding.jsx'
            media_names, panel_names = ('AEHotLoaderAgent.plugin',), ('AE Hot Loader.jsx',)
            for directory in (out, media, panels):
                directory.mkdir(mode=0o700)
            (out / 'AEHLBinding.plugin').mkdir()
            (out / 'AEHLBinding.plugin/module').write_bytes(b'owned test module')
            (out / 'Panel.jsx').write_bytes(b'owned test panel')
            original_bundle = media / media_names[0]
            original_bundle.mkdir()
            (original_bundle / 'module').write_bytes(b'preexisting module')
            original_panel = panels / panel_names[0]
            original_panel.write_bytes(b'preexisting panel')
            (media / 'ThirdParty.plugin').write_bytes(b'unrelated plug-in')
            (panels / 'ThirdParty.jsx').write_bytes(b'unrelated panel')
            mocks.enter_context(patch.multiple(
                self.runner, WORK=work, OUT=out, MEDIA=media, PANELS=panels,
                BUNDLE=bundle, PANEL=panel, MEDIA_NAMES=media_names, PANEL_NAMES=panel_names,
            ))
            state = mocks.enter_context(patch.object(self.runner.preflight, 'process_state', return_value='ABSENT'))
            if sys.platform != 'darwin':
                def synthetic_rename(src, dst):
                    # Linux CI cannot exercise Darwin's atomic RENAME_EXCL syscall.
                    if os.path.lexists(dst):
                        raise FileExistsError(dst)
                    Path(src).rename(dst)
                mocks.enter_context(patch.object(self.runner, 'rename_exclusive', side_effect=synthetic_rename))
            yield work, media, panels, original_bundle, original_panel, bundle, panel, state

    def assert_original(self, media, panels, original_bundle, original_panel):
        self.assertEqual((original_bundle / 'module').read_bytes(), b'preexisting module')
        self.assertEqual(original_panel.read_bytes(), b'preexisting panel')
        self.assertEqual((media / 'ThirdParty.plugin').read_bytes(), b'unrelated plug-in')
        self.assertEqual((panels / 'ThirdParty.jsx').read_bytes(), b'unrelated panel')

    def test_active_or_unknown_ae_does_not_change_installation(self):
        for process, status in [('After Effects', 'PRESENT'), ('aerender', 'PRESENT'), ('After Effects', 'UNKNOWN')]:
            with self.subTest(process=process, status=status), self.workspace() as fixture:
                work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
                state.side_effect = lambda name: status if name == process else 'ABSENT'
                with self.assertRaises((OSError, ValueError)):
                    self.runner.install()
                self.assert_original(media, panels, original_bundle, original_panel)
                self.assertFalse((media / bundle).exists())
                self.assertFalse((panels / panel).exists())

    def test_install_then_recover_preserves_originals_and_refuses_replay(self):
        with self.workspace() as fixture:
            work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
            self.runner.install()
            self.assertTrue((work / 'journal.json').is_file())
            self.assertFalse(original_bundle.exists())
            self.assertFalse(original_panel.exists())
            self.assertEqual((media / bundle / 'module').read_bytes(), b'owned test module')
            self.assertEqual((panels / panel).read_bytes(), b'owned test panel')
            state.return_value = 'PRESENT'
            with self.assertRaises((OSError, ValueError)):
                self.runner.recover()
            self.assertFalse(original_bundle.exists())
            self.assertTrue((media / bundle).is_dir())
            state.return_value = 'ABSENT'
            self.runner.recover()
            self.runner.recover()
            self.assert_original(media, panels, original_bundle, original_panel)
            self.assertFalse((media / bundle).exists())
            self.assertFalse((panels / panel).exists())
            with self.assertRaises((OSError, ValueError)):
                self.runner.install()
            self.assert_original(media, panels, original_bundle, original_panel)

    def test_unowned_destination_is_not_replaced(self):
        with self.workspace() as fixture:
            work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
            occupied = panels / panel
            occupied.write_bytes(b'occurring outside this invocation')
            with self.assertRaises((OSError, ValueError)):
                self.runner.install()
            self.assertEqual(occupied.read_bytes(), b'occurring outside this invocation')
            self.assert_original(media, panels, original_bundle, original_panel)

    def test_mismatched_artifact_is_blocked_before_installation(self):
        with self.workspace() as fixture:
            work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
            out = self.runner.OUT
            (out / 'control').mkdir(mode=0o700)
            digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            manifest = out / 'manifest.json'
            manifest.write_text(json.dumps({
                'build_id': self.runner.BUILD,
                'files': {name: digest(out / name) for name in ('AEHLBinding.plugin/module', 'Panel.jsx')},
            }))
            expected = digest(manifest)
            (out / 'Panel.jsx').write_bytes(b'changed after build')
            with patch.object(self.runner, 'MANIFEST_SHA', expected), patch.object(self.runner, 'signed') as signed:
                with self.assertRaises(ValueError):
                    self.runner.artifact()
            signed.assert_not_called()
            self.assertFalse(work.exists())
            self.assert_original(media, panels, original_bundle, original_panel)

    def test_recovery_does_not_move_or_overwrite_a_replacement(self):
        for replacement in ('deployed', 'original name'):
            with self.subTest(replacement=replacement), self.workspace() as fixture:
                work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
                self.runner.install()
                path = panels / panel if replacement == 'deployed' else original_panel
                path.write_bytes(b'new owner bytes')
                with self.assertRaises((OSError, ValueError)):
                    self.runner.recover()
                self.assertEqual(path.read_bytes(), b'new owner bytes')
                self.assertEqual((media / 'ThirdParty.plugin').read_bytes(), b'unrelated plug-in')
                self.assertIn(b'preexisting panel', [p.read_bytes() for p in work.rglob('*') if p.is_file()])

    def test_failed_second_install_move_is_recoverable_without_data_loss(self):
        with self.workspace() as fixture:
            work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
            rename = self.runner.rename_exclusive
            interrupted = False

            def fail_panel(src, dst):
                nonlocal interrupted
                if Path(dst) == panels / panel:
                    self.assertEqual((media / bundle / 'module').read_bytes(), b'owned test module')
                    interrupted = True
                    raise OSError('simulated second installation failure')
                return rename(src, dst)

            with patch.object(self.runner, 'rename_exclusive', side_effect=fail_panel):
                with self.assertRaisesRegex(OSError, 'simulated second installation failure'):
                    self.runner.install()
            self.assertTrue(interrupted)
            self.runner.recover()
            self.assert_original(media, panels, original_bundle, original_panel)
            self.assertFalse((media / bundle).exists())
            self.assertFalse((panels / panel).exists())

    def test_forged_owner_cannot_reach_verification_or_process_control(self):
        with self.workspace() as fixture:
            work, media, panels, original_bundle, original_panel, bundle, panel, state = fixture
            self.runner.install()
            control = self.runner.OUT / 'control'
            control.mkdir(mode=0o700)
            child = Mock(pid=1234)
            child.poll.return_value = None

            def start(*argv, **kwargs):
                owner = f'{self.runner.BUILD}:4321:123000123:' + 'c' * 32
                (control / 'owner.txt').write_text(owner)
                (control / 'owner.txt').chmod(0o600)
                (control / 'panel.ticket').write_text(owner + ':' + 'd' * 32)
                (control / 'panel.ticket').chmod(0o600)
                return child

            identity = {'pid': child.pid, 'start': '123.123', 'executable': str(self.runner.preflight.HOST)}
            with patch.object(self.runner.subprocess, 'Popen', side_effect=start) as spawn, \
                    patch.object(self.runner, 'process_identity', return_value=identity), \
                    patch.object(self.runner, 'only_host'), \
                    patch.object(self.runner, 'loaded'), \
                    patch.object(self.runner, 'verify') as verify:
                with self.assertRaises((OSError, ValueError)):
                    self.runner.run_host({})
            spawn.assert_called_once()
            verify.assert_not_called()
            child.terminate.assert_not_called()
            child.kill.assert_not_called()
            self.assertTrue((media / bundle).is_dir())
            self.assertFalse(original_bundle.exists())
            self.runner.recover()
            self.assert_original(media, panels, original_bundle, original_panel)
