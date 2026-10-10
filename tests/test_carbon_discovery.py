import unittest
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from experiments.resource_trace.carbon_discovery import marker, finish, drive


class CarbonDiscoveryTests(unittest.TestCase):
    def test_two_complete_invocations(self):
        state = (0, 0)
        for inv in (1, 2):
            for phase in range(1, 9):
                state = marker(*state, inv, phase, 1 if phase == 2 else 0, 1024 if phase == 7 else 0)
        self.assertEqual(marker(*state, 0, 9, 0, 0), (0, 9))

    def test_cannot_finish_after_first_file(self):
        with self.assertRaisesRegex(ValueError, 'order'):
            marker(1, 8, 0, 9, 0, 0)

    def test_skip_failed_read_or_wrong_count(self):
        for phase, status, actual in ((7, 1, 1024), (7, 0, 1023), (7, 0, 1025), (2, 0, 0)):
            with self.subTest(phase=phase, status=status, actual=actual):
                with self.assertRaisesRegex(ValueError, 'failed'):
                    marker(1, phase - 1, 1, phase, status, actual)
        with self.assertRaisesRegex(ValueError, 'order'):
            marker(1, 6, 1, 8, 0, 0)

    def test_replay_and_extra_invocation_refused(self):
        for args in ((1, 4, 1, 4, 0, 0), (1, 4, 2, 5, 0, 0), (2, 8, 3, 1, 0, 0), (0, 0, 0, 1, 0, 0)):
            with self.subTest(args=args):
                with self.assertRaisesRegex(ValueError, 'order'): marker(*args)

    def test_boolean_not_a_native_scalar_receipt(self):
        with self.assertRaisesRegex(ValueError, 'types'): marker(0, 0, True, 1, 0, 0)

    def test_unverified_or_changed_stop_preserved_without_debugger_mutation(self):
        api = SimpleNamespace(eStateStopped=5, eStateExited=10)
        for verified, state, epoch in ((None, 5, 1), (9, 6, 9), (9, 5, 10)):
            target, process = Mock(), Mock()
            process.IsValid.return_value = True
            process.GetProcessID.return_value = 123
            process.GetState.return_value = state
            process.GetStopID.return_value = epoch
            with self.subTest(verified=verified, state=state, epoch=epoch), tempfile.TemporaryDirectory() as d:
                finish(target, process, {}, {}, Path(d), api, verified)
                saved = json.loads((Path(d) / 'result.json').read_text())
                self.assertFalse(saved['cleanup_safe'])
                self.assertEqual(saved['detach'], 'BLOCKED_UNVERIFIED_STOP')
                process.Detach.assert_not_called()
                process.Kill.assert_not_called()
                target.BreakpointDelete.assert_not_called()

    def test_verified_stop_or_exit_uses_existing_cleanup(self):
        api = SimpleNamespace(eStateStopped=5, eStateExited=10)
        for verified, state in ((9, 5), (None, 10)):
            process = Mock()
            process.IsValid.return_value = True
            process.GetProcessID.return_value = 123
            process.GetState.return_value = state
            process.GetStopID.return_value = 9
            with patch('experiments.resource_trace.carbon_discovery.finalize') as cleanup:
                finish(None, process, {}, {}, None, api, verified)
                cleanup.assert_called_once()

    def test_unadmitted_profile_never_opens_reference_or_starts_debugger(self):
        with tempfile.TemporaryDirectory() as d:
            profile = Path(d) / 'build.json'
            profile.write_text('{}')
            with patch('experiments.resource_trace.carbon_discovery.admitted', side_effect=ValueError('refused')), \
                 patch('experiments.resource_trace.carbon_discovery.os.open') as opened, \
                 patch('experiments.resource_trace.carbon_discovery._drive') as started:
                with self.assertRaisesRegex(ValueError, 'refused'):
                    drive(profile, 'pread', 'AB')
                opened.assert_not_called()
                started.assert_not_called()
