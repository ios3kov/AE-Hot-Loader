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

    def caught_receipts(self):
        values=[('ENTER',1,0,1,0),('WORKER_PROGRESS',1,0,1,0),('ENTER',2,1,2,0),
                ('WORKER_PROGRESS',2,1,2,0),('CHOICE',2,1,2,1),('BEFORE_THROW',2,1,2,0),
                ('CLEANUP',2,1,2,0),('CHILD_CAUGHT',1,0,1,1),('OUTER_NORMAL',1,0,1,1),
                ('CLEANUP',1,0,1,0),('DRIVER_RESULT',1,0,1,1)]
        return [dict(zip(('kind','id','parent','depth','outcome'),v)) for v in values]

    def test_receipts_retire_child_separately_from_outer(self):
        p=self.entered();p.feed('return',7,(1,1,1000))
        r=reconcile(p.complete(),'\n'.join(json.dumps(v) for v in self.caught_receipts()))
        self.assertEqual(r['retired_child'],dict(id=2,exit='UNWOUND'))
        self.assertEqual(r['outer_completion'],dict(id=1,exit='NORMAL',outcome=1))

    def test_missing_cleanup_refused(self):
        p=self.entered();p.feed('return',7,(1,1,1000));rows=self.caught_receipts();rows.pop(6)
        with self.assertRaises(ValueError):reconcile(p.complete(),'\n'.join(json.dumps(v) for v in rows))

    def test_missing_catch_refused(self):
        p=self.entered();p.feed('return',7,(1,1,1000));rows=self.caught_receipts();rows.pop(7)
        with self.assertRaises(ValueError):reconcile(p.complete(),'\n'.join(json.dumps(v) for v in rows))


if __name__=='__main__':unittest.main()
