"""Check paired-session evidence and launcher order without running After Effects."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_simplest_project import LAUNCHER


STATES = ('OFF_A', 'OFF_B', 'A', 'B', 'CHANGE', 'RESTORE')
RUN = 'a' * 32
REFERENCES = (('/test/native-first', '1' * 64), ('/test/native-second', '2' * 64))
SOURCES = (Path('/test/first.plugin'), Path('/test/second.plugin'))
PINS = {
    'generic_engine_sha256': '3' * 64,
    'slot_sha256': '4' * 64,
    'observer_sha256': '5' * 64,
    'pipl_sha256': '6' * 64,
}


def receipt(index, selection='DIAGNOSTIC'):
    return dict(
        build=RUN, registration_scope='BRIDGE_ONLY', registration='PASS', application='PASS',
        generic_scene='universal', generic_runtime=True, selection=selection,
        generic_guest=dict(sha256='abcd'[index] * 64, flags=0x06400013,
                           flags2=(0x08B21489, 0x08BA1489)[index]),
        native_reference_sha256=REFERENCES[index][1],
        frames=dict(pixel_status='PASS', scope='BRIDGE_TEMPORAL', native_comparison='PASS',
                    native_report_sha256=REFERENCES[index][1], jobs=dict.fromkeys(STATES, {})),
        exit_code=0, absence=True, **PINS,
        owned_process=dict(executable='/test/After Effects', pid=index + 40, start=f'{123 + index}.2'),
    )


class UniversalEvidence(unittest.TestCase):
    def test_requires_two_distinct_guests_against_fresh_native_references(self):
        first, second = receipt(0), receipt(1)
        report = dict(build=RUN, universal_sessions=[first, second], archive_verified=True)
        self.assertTrue(LAUNCHER.universal_status(report))
        changes = {
            'same guest': lambda item: item['generic_guest'].update(sha256=first['generic_guest']['sha256']),
            'same flags': lambda item: item['generic_guest'].update(flags2=first['generic_guest']['flags2']),
            'same process': lambda item: item['owned_process'].update(pid=first['owned_process']['pid']),
            'same birth': lambda item: item['owned_process'].update(start=first['owned_process']['start']),
            'different slot': lambda item: item.update(slot_sha256='7' * 64),
            'different PiPL': lambda item: item.update(pipl_sha256='7' * 64),
            'different observer': lambda item: item.update(observer_sha256='7' * 64),
            'different engine': lambda item: item.update(generic_engine_sha256='7' * 64),
            'mixed consent': lambda item: item.update(selection='MANUAL'),
            'no exit': lambda item: item.update(absence=False),
            'failed comparison': lambda item: item['frames'].update(native_comparison='UNKNOWN'),
            'missing cache proof': lambda item: item['frames']['jobs'].pop('CHANGE'),
            'different reference receipt': lambda item: item['frames'].update(native_report_sha256='9' * 64),
            'same native reference': lambda item: (item.update(native_reference_sha256=REFERENCES[0][1]),
                                                   item['frames'].update(native_report_sha256=REFERENCES[0][1])),
        }
        for label, mutate in changes.items():
            altered = deepcopy(report)
            mutate(altered['universal_sessions'][1])
            with self.subTest(label=label):
                self.assertFalse(LAUNCHER.universal_status(altered))
        self.assertFalse(LAUNCHER.universal_status(dict(report, archive_verified=False)))

    def test_final_status_requires_pair_native_match_and_restored_installation(self):
        report = dict(build=RUN, universal_sessions=[receipt(0), receipt(1)], archive_verified=True,
                      exit_code=0, absence=True, cleanup='RESTORED', recovery_only=False)
        self.assertEqual(LAUNCHER.final_status(report), 'PASS')
        self.assertEqual(LAUNCHER.final_status(dict(report, cleanup='UNKNOWN')), 'NOT_VERIFIED')
        report['universal_sessions'][1]['frames']['native_report_sha256'] = '9' * 64
        self.assertEqual(LAUNCHER.final_status(report), 'NOT_VERIFIED')

    def test_render_queue_exception_before_any_guest_render_refuses_cleanup(self):
        build = '7' * 40 + ':' + RUN
        files = {
            'result': ('AEHL-CAL-RESULT-2\nbuild=' + build + '\nstatus=PARTIAL_UNKNOWN\n'
                       'stage=rsmb-response\ncleanup=PASS\nrender=UNKNOWN\n').encode(),
            'generic-failure': ('AEHL-GENERIC-FAILURE-1\nbuild=' + build + '\nphase=2\nerror=0\n'
                                'command=0\nfailures=0\nglobal=1\nparameters=1\nsequences=2\n'
                                'renders=0\npre_renders=0\nsmart_renders=0\n').encode(),
            'response-A': b'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage=render\nreason=script-exception\n',
        }
        reads = []
        def read(path, limit):
            reads.append(path.name)
            if path.name not in files:
                raise FileNotFoundError(path)
            return files[path.name]
        with patch.object(LAUNCHER, 'ops', SimpleNamespace(read=read)), \
                patch.object(LAUNCHER.live, 'cleanup_proof') as cleanup, \
                self.assertRaisesRegex(
                    ValueError, r'rsmb-response.*phase=2.*global=1.*pre_renders=0.*smart_renders=0.*script-exception'
                ):
            LAUNCHER.verify_cleanup(dict(build_id=build, generic='universal'), Path('/owned/control'), {})
        cleanup.assert_not_called()
        self.assertIn('generic-failure', reads)
        self.assertIn('response-A', reads)
        self.assertNotIn('generic-before', reads)
        self.assertNotIn('cleanup-safe', reads)


class UniversalOrchestration(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.report = {'build': RUN}
        self.record = dict(generic='universal', generic_runtime=True, run_id=RUN, generic_auto=True)
        self.pins = {'first-control': 'control-pin', 'first-private': 'private-pin'}
        self.change_archive = False
        self.fail_first = False
        self.fail_archive = False

        def host(session, *, prior, native_reference, **choice):
            index = int(prior is not None)
            self.assertEqual(choice, {('runtime_bundle' if self.record['generic_auto'] else 'runtime_folder'):
                                      SOURCES[index]})
            self.assertEqual(native_reference, REFERENCES[index])
            if index:
                self.assertIs(prior, self.report['universal_sessions'][0])
                self.assertEqual(self.events[-1], 'archive')
            self.events.append(f'host-{index}')
            session.update(receipt(index, 'DIAGNOSTIC' if self.record['generic_auto'] else 'MANUAL'))
            if not index and self.fail_first:
                session['absence'] = False

        def archive(session):
            self.assertEqual(self.events, ['host-0'])
            self.assertTrue(session['absence'])
            if self.fail_archive:
                raise ValueError('archive does not match first session')
            self.events.append('archive')
            return self.pins

        def fingerprint(path):
            self.events.append(path.name)
            return 'changed' if self.change_archive else self.pins[path.name]

        ops = SimpleNamespace(OUT=Path('/test/output'), MEDIA=Path('/test/media'), BUNDLE='owned',
                              installed=lambda: None, check_absent=lambda: None,
                              environment=lambda staged: None, fingerprint=fingerprint)
        self.enterContext(patch.object(LAUNCHER, 'ops', ops))
        self.enterContext(patch.object(LAUNCHER, 'manifest', return_value=self.record))
        self.enterContext(patch.object(LAUNCHER, 'verify_pair'))
        self.enterContext(patch.object(LAUNCHER.live, 'verify_sources'))
        self.run_real_host = LAUNCHER.run_host
        self.enterContext(patch.object(LAUNCHER, 'run_host', side_effect=host))
        self.enterContext(patch.object(LAUNCHER, 'archive_universal', side_effect=archive))

    def run_pair(self, references=REFERENCES):
        LAUNCHER.run_universal(self.report, *SOURCES, references)

    def test_reuses_signed_slot_only_after_first_verified_exit_and_archive(self):
        self.run_pair()
        self.assertEqual(self.events, ['host-0', 'archive', 'host-1', 'first-control', 'first-private'])
        self.assertTrue(self.report['archive_verified'])
        self.assertTrue(LAUNCHER.universal_status(self.report))

    def test_manual_mode_passes_each_folder_and_requires_manual_receipts(self):
        self.record['generic_auto'] = False
        self.run_pair()
        self.assertEqual([item['selection'] for item in self.report['universal_sessions']], ['MANUAL', 'MANUAL'])

    def test_first_refusal_does_not_archive_or_start_second(self):
        self.fail_first = True
        with self.assertRaises(ValueError):
            self.run_pair()
        self.assertEqual(self.events, ['host-0'])
        self.assertNotIn('archive_verified', self.report)

    def test_archive_refusal_prevents_second_launch(self):
        self.fail_archive = True
        with self.assertRaisesRegex(ValueError, 'archive does not match'):
            self.run_pair()
        self.assertEqual(self.events, ['host-0'])

    def test_changed_archive_after_second_run_refuses_combined_success(self):
        self.change_archive = True
        with self.assertRaises(ValueError):
            self.run_pair()
        self.assertEqual(self.events, ['host-0', 'archive', 'host-1', 'first-control'])
        self.assertFalse(LAUNCHER.universal_status(self.report))

    def test_second_owner_reuse_refuses_before_selection(self):
        prior = receipt(0)
        self.enterContext(patch.object(LAUNCHER, 'ops',
                            SimpleNamespace(OUT=Path('/test/output'), private_directory=lambda *_args, **_kw: None)))
        self.enterContext(patch.object(LAUNCHER, 'job_states', return_value=()))
        self.enterContext(patch.object(LAUNCHER, 'launch_host',
                            return_value=(None, prior['owned_process'], None, None)))
        with patch.object(LAUNCHER, 'runtime_selection') as selection, self.assertRaises(ValueError):
            # Use the actual run_host while keeping the paired orchestrator mocked.
            self.run_real_host({}, prior=prior)
        selection.assert_not_called()

    def test_repeated_native_reference_never_starts_first_session(self):
        with self.assertRaises(ValueError):
            self.run_pair((REFERENCES[0], REFERENCES[0]))
        self.assertEqual(self.events, [])


if __name__ == '__main__':
    unittest.main()
