"""Exercise the probe's read-only environment checks using temporary files."""
from contextlib import ExitStack, contextmanager
import hashlib
import importlib.util
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('binding_preflight', ROOT / 'experiments/binding_probe/preflight.py')
PREFLIGHT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREFLIGHT)


class BindingProbePreflightTests(unittest.TestCase):
    @contextmanager
    def isolated(self, answers=None):
        with tempfile.TemporaryDirectory(prefix='aehl-preflight-') as directory, ExitStack() as patches:
            root = Path(directory).resolve()
            host = root / 'AE.app/Contents/MacOS/After Effects'
            host.parent.mkdir(parents=True)
            host.write_bytes(b'synthetic host identity')
            (host.parent.parent / 'Info.plist').write_bytes(plistlib.dumps({
                'CFBundleVersion': '25.6.0.101', 'CFBundleIdentifier': 'com.adobe.AfterEffects.application',
            }))
            media, panels = root / 'MediaCore', root / 'ScriptUI Panels'
            for directory in (media, panels):
                directory.mkdir(mode=0o700)

            def pgrep(argv, **kwargs):
                self.assertEqual(argv[:2], ['/usr/bin/pgrep', '-x'])
                self.assertIn(argv[2], ('After Effects', 'aerender'))
                self.assertLessEqual(kwargs['timeout'], 5)
                answer = (answers or {}).get(argv[2], (1, '', ''))
                if isinstance(answer, Exception):
                    raise answer
                return subprocess.CompletedProcess(argv, *answer)

            patches.enter_context(patch.multiple(
                PREFLIGHT, HOST=host, HOST_SHA=hashlib.sha256(host.read_bytes()).hexdigest(),
                MEDIA=media, PANELS=panels,
            ))
            patches.enter_context(patch.object(PREFLIGHT.platform, 'system', return_value='Darwin'))
            patches.enter_context(patch.object(PREFLIGHT.platform, 'machine', return_value='arm64'))
            run = patches.enter_context(patch.object(PREFLIGHT.subprocess, 'run', side_effect=pgrep))
            yield host, media, panels, run

    def check_flags(self, result):
        self.assertIs(result['installation_allowed'], False)
        self.assertIs(result['launch_allowed'], False)

    def test_empty_process_inventory_and_eligible_folders_are_informational(self):
        with self.isolated() as (_, media, panels, runner):
            (media / 'OtherVendor.plugin').mkdir()
            (panels / 'Personal.jsx').write_text('existing')
            result = PREFLIGHT.evaluate()
            self.assertEqual(result['status'], 'CLEAR', result)
            self.assertEqual(result['processes'], {'After Effects': 'ABSENT', 'aerender': 'ABSENT'})
            self.assertEqual(result['blockers'], [])
            self.check_flags(result)
            self.assertEqual(runner.call_count, 2)
            self.assertEqual({p.name for p in media.iterdir()}, {'OtherVendor.plugin'})
            self.assertEqual({p.name for p in panels.iterdir()}, {'Personal.jsx'})

    def test_process_visibility_failures_are_never_treated_as_absence(self):
        for answer in [(3, '', 'sysmond unavailable'), (1, '', 'permission denied'),
                       (0, 'not-a-pid\n', ''), PermissionError(), subprocess.TimeoutExpired('pgrep', 5)]:
            with self.subTest(answer=answer), self.isolated({'After Effects': answer}):
                result = PREFLIGHT.evaluate()
                self.assertEqual(result['status'], 'BLOCKED')
                self.assertEqual(result['processes']['After Effects'], 'UNKNOWN')
                self.assertTrue(result['blockers'])
                self.check_flags(result)

    def test_existing_aerender_blocks_even_when_ae_is_absent(self):
        with self.isolated({'aerender': (0, '1234\n5678\n', '')}):
            result = PREFLIGHT.evaluate()
            self.assertEqual(result['status'], 'BLOCKED')
            self.assertEqual(result['processes'], {'After Effects': 'ABSENT', 'aerender': 'PRESENT'})
            self.check_flags(result)

    def test_invalid_or_occupied_locations_block_without_touching_files(self):
        for reason in ('missing', 'linked', 'denied', 'probe in MediaCore', 'probe in ScriptUI Panels'):
            with self.subTest(reason=reason), self.isolated() as (_, media, panels, _):
                access = os.access
                if reason == 'missing':
                    media.rmdir()
                elif reason == 'linked':
                    panels.rmdir()
                    panels.symlink_to(media, target_is_directory=True)
                elif reason == 'probe in MediaCore':
                    (media / 'Ae_HoT-LoAdEr.plugin').mkdir()
                elif reason == 'probe in ScriptUI Panels':
                    (panels / 'Panel.jsx').write_text('previous probe')
                with patch.object(PREFLIGHT.os, 'access', side_effect=lambda path, flags:
                                  False if reason == 'denied' and Path(path) == panels else access(path, flags)):
                    result = PREFLIGHT.evaluate()
                self.assertEqual(result['status'], 'BLOCKED', (reason, result))
                self.assertTrue(result['blockers'])
                self.check_flags(result)
                if reason == 'probe in ScriptUI Panels':
                    self.assertEqual((panels / 'Panel.jsx').read_text(), 'previous probe')
