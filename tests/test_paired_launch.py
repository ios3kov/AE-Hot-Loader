"""Exercise the two-build confirmation and recovery gate with no AE or installation."""
from contextlib import redirect_stdout
import io
import os
from types import SimpleNamespace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_simplest_project import load
from test_slotset_pair import report

paired = load('paired_launch')


class PairedLaunch(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(io.StringIO()))
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.stages = []
        self.records = []
        self.launched = []
        self.snapshot = dict(files={str(i): [1, i, 'digest'] for i in range(10)}, roots={})
        for index in range(2):
            folder = root / str(index)
            folder.mkdir()
            pin = str(index + 1) * 64
            self.stages.append((folder, pin))
            run = report(bool(index))['build']
            record = dict(run_id=run, build_id='f' * 40 + ':' + run, bundles=[])
            if index:
                record['generic'] = 'universal'
            else:
                record.update(motion_guest=dict(bundle='/first.plugin', sha256='3'*64, version='1'),
                              second_guest=dict(bundle='/second.plugin', sha256='4'*64, version='2'))
            self.records.append(record)
        self.enterContext(patch.object(paired.sys.stdin, 'isatty', return_value=True))
        self.enterContext(patch.object(paired, 'os', SimpleNamespace(
            getuid=lambda: 101, geteuid=lambda: 101, umask=lambda _: None, path=os.path, fsync=os.fsync)))
        self.enterContext(patch.object(paired, '_records', return_value=self.records))
        self.enterContext(patch.object(paired, '_snapshot', side_effect=lambda: dict(files=dict(self.snapshot['files']), roots={})))
        self.enterContext(patch.object(paired, '_configure', side_effect=self.configure))
        self.prompt = self.enterContext(patch('builtins.input', return_value='ПЕРЕНЕСТИ 10'))
        self.arguments = self.enterContext(patch.object(paired.launch, 'prepare_scene_pair'))
        self.enterContext(patch.multiple(paired.ops, WORK=None, prepare=lambda: self.snapshot['files'],
                                        check_absent=lambda: None, environment=lambda: None,
                                        copies=lambda: {}, _supervise=self.supervise))
        self.fail = False
        self.diagnostic = set()
        self.false_pass = False
        self.damage = False
        self.summary = self.stages[1][0] / 'scene-pair-summary.json'

    def configure(self, stage):
        paired.ops.WORK = stage[0] / 'work'

    def supervise(self, recovery, approved, assess, verify):
        self.assertFalse(recovery)
        self.assertEqual(self.prompt.call_count, 1)
        self.assertEqual(approved, self.snapshot['files'])
        folder, pin = self.stages[len(self.launched)]
        sample = report(bool(self.launched))
        sample['manifest_sha256'] = pin
        diagnostic = len(self.launched) in self.diagnostic
        if diagnostic:
            frames = sample['scene_pair']['retime']['frames']
            frames.update(pixel_status=paired.launch.DIAGNOSTIC, watermark='VISIBLE_ORANGE_CROSS')
            if self.launched:
                frames['native_comparison'] = 'EXACT_RGBA_WITH_VISIBLE_CROSS'
            sample['reference'] = paired.launch.DIAGNOSTIC
        self.launched.append(folder)
        (paired.ops.WORK / 'backup').mkdir(parents=True)
        if self.fail:
            sample['cleanup'] = 'PENDING'
        if self.damage:
            self.snapshot['files']['4'] = [2, 20, 'different']
        (paired.ops.WORK / 'report-1.json').write_text(json.dumps(sample))
        return 2 if diagnostic and not self.false_pass else 0

    def test_cross_stays_diagnostic_after_both_sessions(self):
        self.diagnostic = {0, 1}
        self.assertEqual(paired.run(self.stages), 'DIAGNOSTIC_VISIBLE_CROSS')
        summary = json.loads(self.summary.read_text())
        self.assertEqual(summary['status'], 'DIAGNOSTIC_VISIBLE_CROSS')
        self.assertEqual(len(self.launched), 2)
        self.prompt.assert_called_once()

    def test_mixed_cross_and_clean_cannot_pass(self):
        self.diagnostic = {0}
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertEqual(json.loads(self.summary.read_text())['status'], 'NOT_VERIFIED')

    def test_cross_must_not_receive_clean_return_code(self):
        self.diagnostic = {0, 1}
        self.false_pass = True
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertEqual(len(self.launched), 1)

    def test_one_confirmation_two_runs_pinned_reference_and_no_replay(self):
        paired.run(self.stages)
        self.assertEqual(len(self.launched), 2)
        self.prompt.assert_called_once()
        summary = json.loads(self.summary.read_text())
        self.assertEqual(summary['status'], 'PASS')
        self.assertEqual(len(set(summary['projects'])), 4)
        self.assertEqual(self.arguments.call_args.args[1], [
            '--runtime-bundle', '/first.plugin', '/second.plugin',
            '--native-reference', str(self.stages[0][0]), '--native-reference-sha256',
            summary['sessions'][0]['report_sha256']])
        with self.assertRaises((FileExistsError, ValueError)):
            paired.run(self.stages)
        self.assertEqual(len(self.launched), 2)

    def test_no_confirmation_no_runs(self):
        self.prompt.return_value = 'cancel'
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertFalse(self.launched)
        self.assertFalse(self.summary.exists())

    def test_restoration_failure_blocks_bridge(self):
        self.fail = True
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertEqual(len(self.launched), 1)
        self.assertEqual(json.loads(self.summary.read_text())['status'], 'NOT_VERIFIED')

    def test_changed_original_blocks_bridge_even_after_restored_report(self):
        self.damage = True
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertEqual(len(self.launched), 1)
