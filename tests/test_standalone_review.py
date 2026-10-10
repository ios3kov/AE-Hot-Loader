import copy
import unittest
from experiments.ordinary_discovery.standalone_review import verify_control


def complete_journal():
    rows = []
    def add(operation, pending=None, **fields):
        n = len(rows)+1
        rows.append(dict(sequence=n, monotonic_ns=n*100, host_thread=7, operation=operation,
                         pending=pending, **fields))
    stop_id = 0
    for operation in ['LAUNCH'] + ['CONTINUE']*4 + ['STEP']*15:
        add(operation+'_BEGIN', operation)
        add(operation+'_RETURN', operation, success=True)
        add('STOP_EVENT', operation, state=5, restarted=False)
        stop_id += 3; add('STOP_ACCEPT', operation, stop_id=stop_id)
    add('FINALIZE_BEGIN')
    add('FINALIZE_RETURN', cleanup_safe=True, detach='PASS')
    return rows


class StandaloneReview(unittest.TestCase):
    def test_complete_bound_control(self):
        r = verify_control(complete_journal())
        self.assertEqual(r['accepted_stops'], 20)
        self.assertEqual(r['physical_restoration'], 'UNKNOWN')

    def test_other_owner_refuses(self):
        rows = complete_journal(); rows[5]['host_thread'] = 8
        with self.assertRaises(ValueError): verify_control(rows)

    def test_missing_or_failed_return_refuses(self):
        for mutation in ('WAIT_RETURN', False):
            rows = complete_journal()
            if mutation is False: rows[1]['success'] = False
            else: rows[1]['operation'] = mutation
            with self.assertRaises(ValueError): verify_control(rows)

    def test_old_or_restarted_stop_refuses(self):
        rows = complete_journal(); rows[7]['stop_id'] = rows[3]['stop_id']
        with self.assertRaises(ValueError): verify_control(rows)
        rows = complete_journal(); rows[2]['restarted'] = True
        with self.assertRaises(ValueError): verify_control(rows)

    def test_overlap_refuses(self):
        rows = complete_journal(); rows[1].update(operation='STEP_BEGIN', pending='STEP')
        with self.assertRaises(ValueError): verify_control(rows)

    def test_incomplete_cleanup_refuses(self):
        rows = complete_journal()
        with self.assertRaises(ValueError): verify_control(rows[:-1])
        rows[-1]['cleanup_safe'] = False
        with self.assertRaises(ValueError): verify_control(rows)


if __name__ == '__main__': unittest.main()
