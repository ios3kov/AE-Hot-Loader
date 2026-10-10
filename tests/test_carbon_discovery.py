import unittest
from experiments.resource_trace.carbon_discovery import marker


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
