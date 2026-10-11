"""Release backend only after natural exit. No authority for Kill/live detach."""
from experiments.ordinary_discovery.run_no_scan_directory_probe import process_identity
from experiments.ordinary_discovery.terminal_owned_lifecycle import absent,wait_absent
from experiments.ordinary_discovery.sw_terminal_receipt import require

class NaturalExitClosure:
    def __init__(self,lldb,debugger,process,owned,server):
        require(owned['executable'].endswith('/aehl-sw-continue'),'continuing fixture only')
        self.lldb=lldb;self.debugger=debugger;self.process=process
        self.owned=owned;self.server=server;self.closed=False;self.receipt={}
    def identity(self):return process_identity(self.owned['pid'])==self.owned
    def close(self,deadline):
        require(self.process.GetProcessID()==self.owned['pid'] and self.process.GetState()==self.lldb.eStateExited,'natural exit required before backend close')
        require(wait_absent(self.owned['pid'],deadline),'natural-exit process absence unconfirmed')
        # debugserver can exit naturally after W00 before SB debugger destruction.
        # An absent PID requires no live identity lookup. A present/reused PID must
        # still match; absence never authorizes termination of a replacement.
        server_already_absent=absent(self.server['pid'])
        identity_raced_with_exit=False
        if not server_already_absent:
            try:
                current=process_identity(self.server['pid'])
            except Exception:
                # Identity lookup failure is not absence. Only an independent
                # ESRCH before the original shutdown deadline closes this race.
                require(wait_absent(self.server['pid'],deadline),'backend identity unavailable; absence unconfirmed')
                server_already_absent=True;identity_raced_with_exit=True
            else:
                require(current==self.server,'owned backend identity')
        self.lldb.SBDebugger.Destroy(self.debugger);self.lldb.SBDebugger.Terminate()
        require(wait_absent(self.server['pid'],deadline),'backend absence unconfirmed')
        self.closed=True
        self.receipt={'process':self.owned,'server':self.server,'process_absence':'CONFIRMED','server_absence':'CONFIRMED','server_already_absent':server_already_absent,'identity_raced_with_exit':identity_raced_with_exit,'Kill':False,'live_detach':False,'profile':'NORMAL_EXIT_THEN_BACKEND_CLOSE'}
        return True
