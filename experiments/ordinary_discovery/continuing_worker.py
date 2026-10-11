"""One restore/continue integration; fresh owned return fixture only, no AE."""
import ctypes,hashlib,json,os,re,shlex,signal,struct,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.standalone_scalar import bootstrap
from experiments.ordinary_discovery.sw_terminal_worker import arch_info,save
from experiments.ordinary_discovery.run_no_scan_directory_probe import process_identity
from experiments.ordinary_discovery.continuing_lifecycle import NaturalExitClosure
from experiments.ordinary_discovery.terminal_owned_adapter import validate_fixture
from experiments.ordinary_discovery.continuing_adapter import ContinuingAdapter
from experiments.ordinary_discovery.terminal_controller import Controller,GATES
from experiments.ordinary_discovery.terminal_stop_events import wait_stopped
from experiments.ordinary_discovery.terminal_breakpoint_policy import immediate_updates
from experiments.ordinary_discovery.sw_terminal_receipt import require
from experiments.startup_trace.image import Image


def backend_identity(runtime):
    lib=ctypes.CDLL('/usr/lib/libproc.dylib')
    lib.proc_listchildpids.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_int];lib.proc_listchildpids.restype=ctypes.c_int
    pids=(ctypes.c_int*64)();count=lib.proc_listchildpids(os.getpid(),pids,ctypes.sizeof(pids))
    require(0<count<64,'backend child inventory')
    matches=[]
    for pid in pids[:count]:
        ident=process_identity(pid)
        if ident['executable']==runtime['server']:matches.append(ident)
    require(len(matches)==1,'one owned backend');return matches[0]


def main():
    directory=Path(sys.argv[1]).resolve();profile=json.loads((directory/'profile.json').read_text())
    runtime=json.loads((directory/'runtime.json').read_text());binary=Path(profile['binary'])
    require(profile['scope']=='OWNED_RESTORE_CONTINUE' and binary.name=='aehl-sw-continue' and not binary.is_symlink(),'fixture-only profile')
    image=Image(binary);require(image.sha256==profile['sha256'] and image.uuid==profile['uuid'],'fixture identity')
    for name,digest in profile['sources'].items():require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'integration source changed')
    lldb,boot=bootstrap(runtime);save(directory/'bootstrap.json',boot)
    debugger=lldb.SBDebugger.Create(False);debugger.SetAsync(True)
    process=None;owned=None;closure=None;report={'status':'REFUSED','AE':'NOT_RUN','basis':'GENUINE_SB_INTEGRATION'}
    deadline=time.monotonic()+40
    try:
        target=debugger.CreateTarget(str(binary));require(target.IsValid(),'target creation')
        report['immediate_breakpoints']=immediate_updates(lldb,debugger,configure=True)
        command=lldb.SBCommandReturnObject()
        debugger.GetCommandInterpreter().HandleCommand('log enable -f '+shlex.quote(str(directory/'remote.log'))+' gdb-remote packets',command)
        require(command.Succeeded(),'packet logging')
        listener=lldb.SBListener('terminal-integrated');launch=target.GetLaunchInfo();launch.SetListener(listener)
        launch.SetLaunchFlags(lldb.eLaunchFlagDebug|lldb.eLaunchFlagStopAtEntry)
        launch.AddOpenFileAction(0,'/dev/null',True,False)
        for fd,name in [(1,'stdout.log'),(2,'stderr.log')]:
            (directory/name).touch(exist_ok=False);launch.AddOpenFileAction(fd,str(directory/name),False,True)
        error=lldb.SBError();process=target.Launch(launch,error)
        require(process.IsValid() and process.GetProcessID()>0,'no launched target')
        # Capture OS identity before trusting debugger state/error; retain it even
        # when launch reports failure on an actually suspended OS process.
        owned=process_identity(process.GetProcessID());save(directory/'owned-process.json',owned)
        require(owned['executable']==str(binary),'owned executable')
        server=backend_identity(runtime);save(directory/'owned-server.json',server)
        require(hashlib.sha256(Path(server['executable']).read_bytes()).hexdigest()==profile['server_sha256'],'backend bytes')
        closure=NaturalExitClosure(lldb,debugger,process,owned,server)
        require(error.Success(),'launch error: '+str(error))
        report['launch_events']=[]
        def wait_stop(previous):
            wait_stopped(lldb,listener,process,closure.identity,previous,deadline,report['launch_events'])
            require(process.GetNumThreads()==1,'fixture worker scope')
            return process.GetThreadAtIndex(0)
        first=wait_stop(-1);require(first.GetStopReason() in [lldb.eStopReasonExec,lldb.eStopReasonSignal],'initial stop')
        signals=process.GetUnixSignals()
        require(signals.SetShouldStop(signal.SIGSTOP,True) and signals.SetShouldSuppress(signal.SIGSTOP,True),'SIGSTOP policy setup')
        require(signals.GetShouldStop(signal.SIGSTOP) and signals.GetShouldSuppress(signal.SIGSTOP),'SIGSTOP policy readback')
        before=process.GetStopID();require(process.Continue().Success(),'initial continuation');gate=wait_stop(before)
        require(gate.GetStopReason()==lldb.eStopReasonSignal and gate.GetStopReasonDataAtIndex(0)==signal.SIGSTOP,'READY stop')
        ready=re.fullmatch(r'READY ([0-9a-f]+) ([0-9]+)\n',(directory/'stdout.log').read_text());require(ready,'real READY')
        address=int(ready[1],16);thread=int(ready[2]);require(gate.GetThreadID()==thread,'READY thread')
        module=target.GetModuleAtIndex(0)
        require(module.GetUUIDString().lower()==profile['uuid'],'loaded fixture UUID')
        load=target.FindFunctions('sw_load').GetContextAtIndex(0).GetSymbol().GetStartAddress().GetLoadAddress(target)
        require(load>0,'loaded own entry');slide=load-profile['load_vm'];site=slide+profile['site_vm']
        # Admit this bounded pre-patch read in addition to capture's88 bytes.
        err=lldb.SBError();code=process.ReadMemory(load,24,err)
        require(err.Success() and code==image.bytes(profile['load_vm'],24),'loaded exact six instructions')
        adapter=ContinuingAdapter(lldb,target,process,closure.identity,directory/'debugserver.log',closure.close,profile['original'],listener=listener)
        anchor=list(struct.unpack('<9Q',adapter.read(address,72)))
        require(anchor[:4]==[0x53575445524d3031,1,thread,1] and anchor[4]==load and anchor[8]==site,'READY fixture words')
        manifest={'profile':'OWNED_SW_TERMINAL','invoke_continuation':profile['invoke_continuation']}
        adapter.exit_close=closure.close
        adapter.output=directory/'stdout.log'
        gates={key:True for key in GATES+('post_capture_continue','normal_completion_boundary','exit_backend_closure')}
        # The scoped authorizations/procedures are explicit in profile, never an
        # AE admission. Future capture/restoration results are not prerequisites.
        report['pre_release']={'gates':gates,'signal':{'stop':True,'suppress':True},'target_architecture':arch_info(owned['pid']),'server_architecture':arch_info(server['pid']),'loaded_code_hex':code.hex(),'slide':slide,'anchor':anchor,'address':address}
        controller=Controller(adapter,manifest,{'OWN':slide},site,profile['original'],deadline,gates,capture_validator=validate_fixture,anchor_thread_index=2,failure_close_authorized=False,closure_mode='RESTORE_CONTINUE')
        report.update(controller.run(address,anchor));report['AE']='NOT_RUN'
        report['stop_diagnostic']=getattr(adapter,'stop_diagnostic',None)
        report['capture_events']=getattr(adapter,'event_receipts',[])
        report['installation_policy']=getattr(adapter,'breakpoint_policy',None)
        report['completion']=getattr(adapter,'completion',None)
    except Exception as exc:report['reason']=str(exc)
    finally:
        if closure is not None and not closure.closed:
            try:
                require(process.GetState()==lldb.eStateExited,'live process preserved: no Kill/resume/detach repair')
                require(closure.close(time.monotonic()+5) is True,'exited backend closure');report['failure_disposition']='CLOSED_AFTER_EXIT_ONLY'
            except Exception as exc:report['failure_disposition']='PRESERVED_UNCONFIRMED';report['cleanup_reason']=str(exc)
        if closure is not None:report['closure_receipt']=closure.receipt
        save(directory/'result.json',report)
        if closure is None or not closure.closed:
            print('MANUAL_ATTENTION: owned integration preserved',flush=True)
            # Preserve backend only if an actual owned target has not been closed.
            if owned is not None:
                while True:time.sleep(1)
            lldb.SBDebugger.Destroy(debugger);lldb.SBDebugger.Terminate()
    print(json.dumps({'status':report['status'],'closure':report.get('closure'),'AE':'NOT_RUN'}),flush=True)

if __name__=='__main__':main()
