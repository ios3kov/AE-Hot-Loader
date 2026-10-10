import unittest
from experiments.ordinary_discovery.eager_review import restoration
from experiments.ordinary_discovery.standalone_review import verify_control
from tests.test_standalone_review import complete_journal


def packets(values): return '\n'.join(d+' packet: $'+p+'#00' for d,p in values)
GOOD=[('send','z1,1000,4'),('read','OK'),('send','vCont;s:7'),('read','T05thread:7;'),('send','Z1,1000,4'),('read','OK')]


class EagerReview(unittest.TestCase):
    def test_post_step_success(self):
        self.assertEqual(restoration(packets(GOOD),0x1000,7)['status'],'PASS_PROTOCOL_RESTORE_BEFORE_CHECKPOINT')

    def test_error_missing_wrong_order_extra_execution_refuse(self):
        variants=[GOOD[:-1]+[('read','E01')], GOOD[:-2], GOOD[-2:]+GOOD[:-2],
                  GOOD+[('send','vCont;c')], GOOD[:3]+GOOD[4:], GOOD+GOOD[-2:]]
        for values in variants:
            with self.assertRaises(ValueError): restoration(packets(values),0x1000,7)

    def test_wrong_address_or_thread_refuses(self):
        for address,tid in ((0x2000,7),(0x1000,8)):
            with self.assertRaises(ValueError): restoration(packets(GOOD),address,tid)

    def test_bounded_completion_requires_zero_exit(self):
        rows=complete_journal()[:-2]
        for op,fields,pending in [('CONTINUE_BEGIN',{},'CONTINUE'),('CONTINUE_RETURN',{'success':True},'CONTINUE'),
                                  ('EXIT_ACCEPT',{'state':10,'exit_status':0},'CONTINUE'),('FINALIZE_BEGIN',{},None),
                                  ('FINALIZE_RETURN',{'cleanup_safe':True,'detach':'ALREADY_EXITED'},None)]:
            n=len(rows)+1; rows.append(dict(sequence=n,monotonic_ns=n*100,host_thread=7,operation=op,pending=pending,**fields))
        self.assertEqual(verify_control(rows,True)['counts']['CONTINUE'],5)
        rows[-3]['exit_status']=5
        with self.assertRaises(ValueError): verify_control(rows,True)


if __name__=='__main__': unittest.main()
