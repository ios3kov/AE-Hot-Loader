import json
import unittest
from experiments.ordinary_discovery.pinned_protocol import PinnedPairing,reconcile


class PinnedProtocolTests(unittest.TestCase):
    def entered(self):
        p=PinnedPairing()
        for role,values in [('call',(1,0,1,0,1000)),('entry',(1,0,1,0,1000)),
                            ('child_call',(2,1,2,0,700)),('child_entry',(2,1,2,0,700))]:
            p.feed(role,7,values)
        return p

    def test_normal_distinct_returns(self):
        p=self.entered(); p.feed('child_return',7,(2,0,700)); p.feed('return',7,(1,0,1000))
        self.assertEqual(p.complete()['child_exit'],'NORMAL_RETURN_OBSERVED')

    def test_unexpected_return_is_unknown_without_receipts(self):
        p=self.entered(); p.feed('return',7,(1,1,1000))
        r=p.complete(); self.assertTrue(r['discontinuity'])
        self.assertEqual(r['child_exit'],'UNKNOWN_PENDING_RECEIPTS')
        with self.assertRaises(ValueError):reconcile(r,'')

    def test_ra_never_pops_child_as_normal(self):
        p=self.entered()
        with self.assertRaises(ValueError):p.feed('child_return',7,(1,1,1000))

    def test_wrong_outer_sp(self):
        with self.assertRaises(ValueError):self.entered().feed('return',7,(1,1,700))

    def test_wrong_outer_id(self):
        with self.assertRaises(ValueError):self.entered().feed('return',7,(2,1,1000))

    def test_wrong_child_id(self):
        with self.assertRaises(ValueError):self.entered().feed('child_return',7,(1,0,700))

    def test_extra_nesting_refused(self):
        with self.assertRaises(ValueError):self.entered().feed('child_call',7,(3,2,3,0,400))

    def test_retired_child_return_refused(self):
        p=self.entered();p.feed('return',7,(1,1,1000))
        with self.assertRaises(ValueError):p.feed('child_return',7,(2,0,700))

    def test_return_outcome_contradicts_rb(self):
        p=self.entered();p.feed('child_return',7,(2,0,700))
        with self.assertRaises(ValueError):p.feed('return',7,(1,1,1000))

    def test_wrong_thread(self):
        with self.assertRaises(ValueError):self.entered().feed('return',8,(1,1,1000))

    def test_missing_outer_return_refused(self):
        with self.assertRaises(ValueError):self.entered().complete()


if __name__=='__main__':unittest.main()
