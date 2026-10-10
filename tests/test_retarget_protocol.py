import unittest
from experiments.ordinary_discovery.retarget_protocol import Pairing
from experiments.ordinary_discovery.run_retarget_control import oracle
from experiments.ordinary_discovery.review_retarget import packets


class PairingTests(unittest.TestCase):
    def root(self, p, mode=0):
        p.feed('call', 7, (1, 0, 1, mode, 1000))
        p.feed('entry', 7, (1, 0, 1, mode, 1000))

    def test_normal_and_sequential(self):
        p = Pairing('normal'); self.root(p)
        p.feed('return', 7, (1000,))
        p.feed('call', 7, (3, 0, 1, 0, 1000))
        p.feed('entry', 7, (3, 0, 1, 0, 1000))
        p.feed('return', 7, (1000,)); p.complete()

    def test_nested_pairing(self):
        p = Pairing('reentry'); self.root(p, 1)
        p.feed('call', 7, (2, 1, 2, 0, 700)); p.feed('entry', 7, (2, 1, 2, 0, 700))
        with self.assertRaisesRegex(ValueError, 'continuation'): p.feed('return', 7, (1000,))
        p.feed('return', 7, (700,)); p.feed('return', 7, (1000,))
        self.assertEqual(p.completed, [2, 1])

    def test_unwind_not_normal(self):
        p = Pairing('unwind'); self.root(p, 2)
        p.feed('call', 7, (2, 1, 2, 3, 700)); p.feed('entry', 7, (2, 1, 2, 3, 700))
        with self.assertRaisesRegex(ValueError, 'unwind'): p.feed('return', 7, (700,))
        p.feed('catch', 7, (1,)); self.assertEqual(p.unwound, [2, 1])

    def test_entry_without_executed_call(self):
        with self.assertRaises(ValueError): Pairing('normal').feed('entry', 7, (1, 0, 1, 0, 1000))

    def test_arguments_changed(self):
        p = Pairing('normal'); p.feed('call', 7, (1, 0, 1, 0, 1000))
        with self.assertRaises(ValueError): p.feed('entry', 7, (3, 0, 1, 0, 1000))

    def test_wrong_parent(self):
        p = Pairing('reentry'); self.root(p, 1)
        with self.assertRaises(ValueError): p.feed('call', 7, (2, 0, 2, 0, 700))

    def test_wrong_thread(self):
        p = Pairing('normal'); self.root(p)
        with self.assertRaises(ValueError): p.feed('return', 8, (1000,))

    def test_missing_worker_refused(self):
        with self.assertRaises(ValueError): oracle('normal', '')

    def test_hardware_ack_and_internal_software_separated(self):
        result = packets('send packet: $Z1,100,4#00\nread packet: $OK#00\n'
                         'send packet: $Z0,200,4#00\nread packet: $OK#00\n')
        self.assertEqual(result['counts']['Z1'], 1)
        self.assertEqual(result['counts']['Z0'], 1)

    def test_failed_hardware_ack_refused(self):
        with self.assertRaises(ValueError): packets('send packet: $Z1,100,4#00\nread packet: $E01#00\n')

    def test_missing_hardware_ack_refused(self):
        with self.assertRaises(ValueError): packets('send packet: $Z1,100,4#00\n')


if __name__ == '__main__': unittest.main()
