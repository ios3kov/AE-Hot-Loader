"""Exact disposable child identity and independent absence; never an AE lifecycle."""
import errno,os,time
from experiments.ordinary_discovery.run_no_scan_directory_probe import process_identity
from experiments.ordinary_discovery.sw_terminal_receipt import require


def absent(pid):
    try:
        os.kill(pid,0)
    except ProcessLookupError:
        return True
    except OSError as exc:
        require(exc.errno==errno.ESRCH,'absence check failed')
        return True
    return False


def wait_absent(pid,deadline):
    while time.monotonic()<deadline:
        if absent(pid):return True
        time.sleep(.02)
    return False


class OwnedClosure:
    def __init__(self,lldb,debugger,process,owned,server):
        require(owned['executable'].endswith('/aehl-sw-terminal'),'disposable fixture only')
        self.lldb=lldb;self.debugger=debugger;self.process=process
        self.owned=owned;self.server=server;self.receipt={};self.closed=False
    def identity(self):
        return process_identity(self.owned['pid'])==self.owned
    def close(self,deadline):
        require(self.identity() and self.process.GetProcessID()==self.owned['pid'],'closure identity')
        require(self.process.GetState()==self.lldb.eStateStopped,'terminal closure requires stopped target')
        require(process_identity(self.server['pid'])==self.server,'backend identity')
        require(self.process.Kill().Success(),'terminal fixture Kill failed')
        require(wait_absent(self.owned['pid'],deadline),'fixture absence unconfirmed')
        self.lldb.SBDebugger.Destroy(self.debugger)
        self.lldb.SBDebugger.Terminate()
        require(wait_absent(self.server['pid'],deadline),'backend absence unconfirmed')
        self.closed=True
        self.receipt={'process':self.owned,'server':self.server,'process_absence':'CONFIRMED','server_absence':'CONFIRMED','resume_after_capture':False}
        return True
    def failure(self):
        # Independent disposal allowance; never extends the capture deadline or
        # turns unknown restoration into a successful observation.
        return self.close(time.monotonic()+5)
