"""Continuation policy controls; fake backend is not host certification."""
import tempfile,time,types,unittest
from unittest.mock import patch
from pathlib import Path
import test_terminal_controller as core_controls
import test_terminal_sb_adapter as adapter_controls
from experiments.ordinary_discovery.continuing_adapter import ContinuingAdapter,completion_receipts
from experiments.ordinary_discovery.continuing_lifecycle import NaturalExitClosure

OUTPUT=b'READY 11000 123\nRETURN 1 1 0 1122334455667788\nSCOPE_COMPLETE 1 1 0 1122334455667788\nNEXT_CALLBACK 1 1 0 1122334455667788\n'
class PolicyTests(unittest.TestCase):
    def test_return_scope_next_callback_are_distinct_required_receipts(self):
        self.assertEqual(completion_receipts(OUTPUT)['boundary'],'OWNED_FIXTURE_ONLY_NOT_AE')
        for raw in [OUTPUT.replace(b'NEXT_CALLBACK',b'SCOPE_COMPLETE'),OUTPUT.replace(b'RETURN 1 1',b'RETURN 1 2'),OUTPUT.replace(b'SCOPE_COMPLETE 1 1 0',b'SCOPE_COMPLETE 1 1 2'),OUTPUT+OUTPUT,OUTPUT.replace(b'1122334455667788',b'0000000000000000'),OUTPUT[:50]]:
            with self.assertRaises(ValueError):completion_receipts(raw)
    def test_separate_continue_gates_and_no_failure_Kill(self):
        setup=core_controls.ControllerTests();setup.setUp();c=setup.controller;c.closure_mode='RESTORE_CONTINUE'
        r=c.run(0x11000,setup.anchor);self.assertFalse(r['released']);self.assertEqual(setup.backend.operations,[])
        setup.setUp();c=setup.controller;c.closure_mode='RESTORE_CONTINUE'
        c.gates.update({k:True for k in ['post_capture_continue','normal_completion_boundary','exit_backend_closure']});c.failure_close_authorized=True
        r=c.run(0x11000,setup.anchor);self.assertFalse(r['released']);self.assertEqual(setup.backend.operations,[])
    def test_controller_capture_rejection_restores_without_continuing(self):
        setup=core_controls.ControllerTests();setup.setUp();c=setup.controller;c.closure_mode='RESTORE_CONTINUE'
        c.gates.update({k:True for k in ['post_capture_continue','normal_completion_boundary','exit_backend_closure']});c.failure_close_authorized=False
        def invalid(*args):raise ValueError('attribution refused')
        c.capture_validator=invalid
        r=c.run(0x11000,setup.anchor)
        self.assertFalse(r['captured']);self.assertIn('controller-validated',r['cleanup_reason'])
        self.assertEqual(r['state'],'RESTORED');self.assertNotIn('CLOSE',r['events'])
    def test_native_exit_closure_refuses_live_process(self):
        p=types.SimpleNamespace(GetProcessID=lambda:1,GetState=lambda:5)
        c=NaturalExitClosure(types.SimpleNamespace(eStateExited=10),None,p,{'pid':1,'executable':'/own/aehl-sw-continue'},None)
        with self.assertRaisesRegex(ValueError,'natural exit required'):c.close(time.monotonic()+1)
    def test_natural_backend_exit_does_not_require_live_identity(self):
        calls=[]
        p=types.SimpleNamespace(GetProcessID=lambda:1,GetState=lambda:10)
        sb=types.SimpleNamespace(Destroy=lambda d:calls.append('destroy'),Terminate=lambda:calls.append('terminate'))
        c=NaturalExitClosure(types.SimpleNamespace(eStateExited=10,SBDebugger=sb),None,p,{'pid':1,'executable':'/own/aehl-sw-continue'},{'pid':2})
        with patch('experiments.ordinary_discovery.continuing_lifecycle.wait_absent',return_value=True),patch('experiments.ordinary_discovery.continuing_lifecycle.absent',return_value=True),patch('experiments.ordinary_discovery.continuing_lifecycle.process_identity',side_effect=AssertionError('no live lookup')):
            self.assertTrue(c.close(time.monotonic()+1))
        self.assertEqual(calls,['destroy','terminate']);self.assertTrue(c.receipt['server_already_absent'])
    def test_reused_backend_pid_is_refused_before_destroy(self):
        p=types.SimpleNamespace(GetProcessID=lambda:1,GetState=lambda:10)
        c=NaturalExitClosure(types.SimpleNamespace(eStateExited=10),None,p,{'pid':1,'executable':'/own/aehl-sw-continue'},{'pid':2,'start':'old'})
        with patch('experiments.ordinary_discovery.continuing_lifecycle.wait_absent',return_value=True),patch('experiments.ordinary_discovery.continuing_lifecycle.absent',return_value=False),patch('experiments.ordinary_discovery.continuing_lifecycle.process_identity',return_value={'pid':2,'start':'new'}):
            with self.assertRaisesRegex(ValueError,'backend identity'):c.close(time.monotonic()+1)
        self.assertFalse(c.closed)
    def test_identity_exit_race_requires_independent_absence(self):
        for disappears in [True,False]:
            calls=[]
            p=types.SimpleNamespace(GetProcessID=lambda:1,GetState=lambda:10)
            sb=types.SimpleNamespace(Destroy=lambda d:calls.append('destroy'),Terminate=lambda:calls.append('terminate'))
            c=NaturalExitClosure(types.SimpleNamespace(eStateExited=10,SBDebugger=sb),None,p,{'pid':1,'executable':'/own/aehl-sw-continue'},{'pid':2})
            with patch('experiments.ordinary_discovery.continuing_lifecycle.wait_absent',side_effect=[True,disappears,True]),patch('experiments.ordinary_discovery.continuing_lifecycle.absent',return_value=False),patch('experiments.ordinary_discovery.continuing_lifecycle.process_identity',side_effect=ValueError('path unavailable')):
                if disappears:
                    self.assertTrue(c.close(time.monotonic()+1));self.assertTrue(c.receipt['identity_raced_with_exit'])
                else:
                    with self.assertRaisesRegex(ValueError,'absence unconfirmed'):c.close(time.monotonic()+1)
                    self.assertEqual(calls,[]);self.assertFalse(c.closed)
    def make_adapter(self):
        setup=adapter_controls.AdapterTests();setup.setUp();a=object.__new__(ContinuingAdapter);a.__dict__.update(setup.adapter.__dict__)
        a.restored=True;a.snapshot={'stop_id':14,'thread':123,'pc':0x1234,'sp':0x10000,'registers':{'x29':0x10020,'x20':0x10040},'q0':bytes.fromhex('887766554433221100ffeeddccbbaa99')}
        a.process.GetProcessID=lambda:9;a.process.GetExitStatus=lambda:0
        a.calls=0;a._state=1;a.process.GetState=lambda:a._state
        def continued():a.calls+=1;a._state=2;return types.SimpleNamespace(Success=lambda:True)
        a.process.Continue=continued;a.lldb.SBProcess.GetStateFromEvent=lambda e:2;a.exit_close=lambda deadline:True
        a.directory=tempfile.TemporaryDirectory();a.output=Path(a.directory.name)/'stdout';a.output.write_bytes(OUTPUT)
        self.addCleanup(a.directory.cleanup)
        return a
    def test_one_continue_only_after_unchanged_restored_context(self):
        a=self.make_adapter();self.assertTrue(a.close_owned(time.monotonic()+1));self.assertEqual(a.calls,1)
        self.assertEqual(a.completion['exit_status'],0)
        with self.assertRaisesRegex(ValueError,'consumed'):a.close_owned(time.monotonic()+1)
        self.assertEqual(a.calls,1)
    def test_failed_restoration_or_changed_pc_never_continues(self):
        for kind in ['restoration','pc']:
            a=self.make_adapter()
            if kind=='restoration':a.restored=False
            else:a.snapshot['pc']=0x1238
            with self.assertRaises(ValueError):a.close_owned(time.monotonic()+1)
            self.assertEqual(a.calls,0)
    def test_completion_mismatch_stays_refused_after_one_continue(self):
        a=self.make_adapter();a.output.write_bytes(OUTPUT.replace(b'NEXT_CALLBACK',b'WRONG'))
        with self.assertRaises(ValueError):a.close_owned(time.monotonic()+1)
        self.assertEqual(a.calls,1)
if __name__=='__main__':unittest.main()
