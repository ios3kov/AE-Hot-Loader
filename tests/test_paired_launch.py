"""Exercise the two-build confirmation and recovery gate with no AE or installation."""
from contextlib import redirect_stdout
import hashlib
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
        if sample['registration_scope'] == 'BRIDGE_ONLY' and self.records[1].get('isolated_glow'):
            self.isolation_receipts(folder, sample)
        if self.fail:
            sample['cleanup'] = 'PENDING'
        if self.damage:
            self.snapshot['files']['4'] = [2, 20, 'different']
        (paired.ops.WORK / 'report-1.json').write_text(json.dumps(sample))
        return 2 if diagnostic and not self.false_pass else 0

    def isolate(self):
        folder = self.stages[1][0] / 'source' / 'S_Glow.plugin'
        folder.mkdir(parents=True)
        self.records[0]['second_guest'].update(bundle=str(folder), match='S_Glow', uuid='a'*32)
        self.records[1].update(isolated_glow=True, scene_pair=True, token='e'*32,
                               bundles=[dict(bundle=name, binary_sha256='b'*64) for name in ('marker', 'observer')])
        self.change_policy = False

    def isolation_receipts(self, folder, sample):
        record, source = self.records[1], self.records[0]['second_guest']
        owner = sample['owned_process']
        glow = sample['scene_pair']['glow']
        guest = glow['generic_guest']
        guest.update(match=source['match'], uuid=source['uuid'], module='/private/MacOS/S_Glow', sha256=source['sha256'])
        bound = dict(record, scene_records={'glow': dict(generic_source=source['bundle'], generic_guest=guest)})
        deadline = 123456
        control = folder / 'control'
        control.mkdir()
        request = paired.launch.reference.absence_request(bound, owner, deadline)
        (control/'absence-request').write_bytes(request)
        identity = paired.launch.reference._absence_identity(bound)
        proof = dict(build=record['build_id'], pid=str(owner['pid']), birth=str(paired.live.birth(owner)),
                     count='101', traversed='101', registry_sha256='9'*64, terminal='EXPLICIT_NONE',
                     guest_matches='0', image='ABSENT', **identity)
        (control/'absence-proof').write_text('AEHL-ABSENCE-1\n' + ''.join(f'{k}={v}\n' for k, v in proof.items()))
        glow['absence_proof'] = proof
        for scene in sample['scene_pair'].values():
            scene['generic'] = dict.fromkeys(('before', 'connected', 'after'), dict(proof))
        glow['generic']['runtime'] = dict(source=source['bundle'], deadline=deadline)
        policy = paired.launch.isolation_prefix(Path(source['bundle']))[-1]
        digest = hashlib.sha256(policy.encode()).hexdigest()
        sample.update(isolated_glow=True, isolation_policy_sha256='7'*64 if self.change_policy else digest)
        intent = dict(build=record['build_id'], process=owner, deadline=deadline, policy_sha256=digest,
                      request_sha256=hashlib.sha256(request).hexdigest())
        (paired.ops.WORK/'absence-intent.json').write_text(json.dumps(intent))

    def test_isolated_bridge_replays_absence_and_policy(self):
        self.isolate()
        self.assertEqual(paired.run(self.stages), 'PASS')
        self.prompt.assert_called_once()
        summary = json.loads(self.summary.read_text())
        self.assertTrue(summary['isolated_glow'])
        self.assertEqual(summary['sessions'][1]['absence_proof']['guest_matches'], '0')

    def test_changed_policy_blocks_summary(self):
        self.isolate()
        self.change_policy = True
        with self.assertRaises(ValueError):
            paired.run(self.stages)
        self.assertEqual(json.loads(self.summary.read_text())['status'], 'NOT_VERIFIED')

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
