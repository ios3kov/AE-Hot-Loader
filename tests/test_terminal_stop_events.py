"""Public-event/policy contracts; fake tests do not prove native execution."""
import types,time,unittest
from experiments.ordinary_discovery.terminal_stop_events import wait_stopped
from experiments.ordinary_discovery.terminal_breakpoint_policy import immediate_updates,SETTING

class EventTests(unittest.TestCase):
    def setUp(self):
        self.process=types.SimpleNamespace(GetUniqueID=lambda:10,GetState=lambda:1,GetStopID=lambda:14)
        self.event=types.SimpleNamespace(GetType=lambda:1)
        self.lldb=types.SimpleNamespace(SBEvent=lambda:self.event,eStateStopped=1,eStateExited=2,SBProcess=types.SimpleNamespace(eBroadcastBitStateChanged=1,EventIsProcessEvent=lambda e:True,GetProcessFromEvent=lambda e:self.process,GetStateFromEvent=lambda e:1,GetRestartedFromEvent=lambda e:False))
        self.listener=types.SimpleNamespace(WaitForEvent=lambda timeout,event:True)
        self.receipts=[]
    def wait(self):return wait_stopped(self.lldb,self.listener,self.process,lambda:True,7,time.monotonic()+1,self.receipts)
    def test_stopped_event_without_running_event_is_sufficient(self):
        self.assertEqual(self.wait(),14);self.assertFalse(self.receipts[0]['restarted'])
    def test_stale_stop_is_refused_not_skipped(self):
        self.process.GetStopID=lambda:7
        with self.assertRaisesRegex(ValueError,'stale'):self.wait()
    def test_restarted_or_wrong_current_state_refused(self):
        self.lldb.SBProcess.GetRestartedFromEvent=lambda e:True
        with self.assertRaisesRegex(ValueError,'restarted'):self.wait()
        self.setUp();self.process.GetState=lambda:3
        with self.assertRaisesRegex(ValueError,'state mismatch'):self.wait()
    def test_non_state_events_have_a_bounded_budget(self):
        self.event.GetType=lambda:4
        with self.assertRaisesRegex(ValueError,'event budget'):self.wait()
        self.assertEqual(len(self.receipts),128)
    def test_policy_requires_exact_false_readback(self):
        results=[]
        class Result:
            def Succeeded(self):return True
            def GetOutput(self):return self.output
        def handle(command,result):
            results.append(command);result.output=SETTING+' (boolean) = false\n' if command.startswith('settings show') else ''
        debugger=types.SimpleNamespace(GetCommandInterpreter=lambda:types.SimpleNamespace(HandleCommand=handle))
        immediate_updates(types.SimpleNamespace(SBCommandReturnObject=Result),debugger,True)
        self.assertEqual(results,['settings set '+SETTING+' false','settings show '+SETTING])
        def bad(command,result):result.output=SETTING+' (boolean) = true\n'
        debugger.GetCommandInterpreter=lambda:types.SimpleNamespace(HandleCommand=bad)
        with self.assertRaisesRegex(ValueError,'still enabled'):immediate_updates(types.SimpleNamespace(SBCommandReturnObject=Result),debugger)
if __name__=='__main__':unittest.main()
