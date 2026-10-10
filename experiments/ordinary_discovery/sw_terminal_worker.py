"""One disposable SW terminal capture. No AE, attach, expressions, stepping or detach."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import signal
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.ordinary_discovery.standalone_scalar import bootstrap
from experiments.ordinary_discovery.run_no_scan_directory_probe import process_identity
from experiments.ordinary_discovery.sw_terminal_receipt import require, installation, protection_cycle, restoration
from experiments.startup_trace.image import Image

def save(path, value):
    with path.open('x') as f:
        json.dump(value, f, indent=2); f.write('\n')

def arch_info(pid):
    lib = ctypes.CDLL('/usr/lib/libproc.dylib')
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    pair = (ctypes.c_int32 * 2)()
    require(lib.proc_pidinfo(pid, 19, 0, pair, 8) == 8, 'runtime architecture unavailable')
    require(pair[0] == 0x100000c and (pair[1] & 0xffffff) in (0, 2), 'unsupported runtime architecture')
    return dict(cpu=pair[0], subtype=pair[1], slice='arm64e' if pair[1] & 0xffffff == 2 else 'arm64')

def main():
    directory = Path(sys.argv[1]).resolve()
    profile = json.loads((directory/'profile.json').read_text())
    binary=Path(profile['binary'])
    require(binary.parent==directory and binary.name=='aehl-sw-terminal' and not binary.is_symlink(), 'fixture scope')
    image=Image(binary)
    require(image.sha256==profile['sha256'] and image.uuid==profile['uuid'], 'fixture bytes changed')
    for name,digest in profile['sources'].items():
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'source changed')
    runtime = json.loads((directory/'runtime.json').read_text())
    lldb, boot = bootstrap(runtime)
    save(directory/'bootstrap.json', boot)
    debugger = lldb.SBDebugger.Create(False); debugger.SetAsync(True)
    process = None; owned = None; server = None
    report = dict(status='REFUSED', released=False, captured=False, cleanup_safe=False, AE='NOT_RUN',
                  process_id=None,server_absence='NOT_CHECKED')
    deadline = time.monotonic()+40
    try:
        target = debugger.CreateTarget(profile['binary'])
        require(target.IsValid(), 'target unavailable')
        command = lldb.SBCommandReturnObject()
        debugger.GetCommandInterpreter().HandleCommand('log enable -f '+shlex.quote(str(directory/'remote.log'))+' gdb-remote packets', command)
        require(command.Succeeded(), 'packet logging unavailable')
        # Explicit software mechanism; only this selected fixture site is requested.
        bp = target.BreakpointCreateByName('sw_consumer')
        require(bp.IsValid() and not bp.IsHardware() and bp.GetNumLocations()==1, 'selected software site')
        listener = lldb.SBListener('sw-terminal')
        launch = target.GetLaunchInfo(); launch.SetListener(listener)
        launch.SetLaunchFlags(lldb.eLaunchFlagDebug | lldb.eLaunchFlagStopAtEntry)
        launch.AddOpenFileAction(0, '/dev/null', True, False)
        for fd, name in [(1,'stdout.log'), (2,'stderr.log')]:
            (directory/name).touch(exist_ok=False)
            launch.AddOpenFileAction(fd, str(directory/name), False, True)
        error = lldb.SBError()
        process = target.Launch(launch, error)
        require(error.Success() and process.IsValid(), 'launch refused: '+str(error))
        owned = process_identity(process.GetProcessID())
        report['process_id']=owned
        require(owned['executable']==profile['binary'], 'owned executable mismatch')
        save(directory/'owned-process.json', owned)
        seen = -1
        def stop():
            nonlocal seen
            while time.monotonic()<deadline:
                event=lldb.SBEvent()
                listener.WaitForEvent(1,event)
                if process.GetState()==lldb.eStateStopped and process.GetStopID()!=seen:
                    seen=process.GetStopID()
                    require(process_identity(owned['pid'])==owned, 'process identity changed')
                    require(process.GetNumThreads()==1, 'unexpected fixture worker')
                    return process.GetThreadAtIndex(0)
                require(process.GetState()!=lldb.eStateExited, 'exit before capture')
            raise ValueError('fixed episode deadline')
        first=stop()
        require(first.GetStopReason() in [lldb.eStopReasonExec,lldb.eStopReasonSignal], 'initial stop')
        require(process.Continue().Success(),'initial continue')
        gate=stop()
        require(gate.GetStopReason()==lldb.eStopReasonSignal and gate.GetStopReasonDataAtIndex(0)==signal.SIGSTOP,'owned gate SIGSTOP')
        ready=re.fullmatch(r'READY ([0-9a-f]+) ([0-9]+)\n',(directory/'stdout.log').read_text())
        require(ready,'owned READY format')
        anchor_ptr=int(ready[1],16); thread_id=int(ready[2])
        require(gate.GetThreadID()==thread_id,'kernel-thread/SBThread correspondence')
        def read(address,size):
            require(0<size<=72,'owned read extent')
            err=lldb.SBError(); data=process.ReadMemory(address,size,err)
            require(err.Success() and len(data)==size,'owned read failed')
            return data
        anchor=read(anchor_ptr,72); fields=struct.unpack('<9Q',anchor)
        require(fields[:4]==(0x53575445524d3031,1,thread_id,1),'anchor identity')
        site=bp.GetLocationAtIndex(0).GetAddress().GetLoadAddress(target)
        require(fields[8]==site,'anchor selected site')
        # Only own debugger child metadata. No external process probing/attach.
        lib=ctypes.CDLL('/usr/lib/libproc.dylib')
        lib.proc_listchildpids.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_int]
        lib.proc_listchildpids.restype=ctypes.c_int
        pids=(ctypes.c_int*64)(); count=lib.proc_listchildpids(os.getpid(),pids,ctypes.sizeof(pids))
        require(0<count<64,'child inventory')
        matches=[]
        for pid in pids[:count]:
            identity=process_identity(pid)
            if identity['executable']==runtime['server']: matches.append(identity)
        require(len(matches)==1,'own debugserver identity')
        server=matches[0]
        report['server']=dict(identity=server,architecture=arch_info(server['pid']),sha256=hashlib.sha256(Path(server['executable']).read_bytes()).hexdigest())
        require(report['server']['sha256']==profile['server_sha256'],'server file mismatch')
        report['target_architecture']=arch_info(owned['pid'])
        # Backend logs can contain arbitrary bytes. Latin1 preserves every byte;
        # individual accepted receipts still use strict ASCII field grammar.
        logs=(directory/'debugserver.log').read_bytes().decode('latin1')
        require(len(logs)<16*1024*1024,'backend log budget')
        report['activation']=installation(logs,site,profile['original'])
        lo,hi=report['activation']['log_lines']
        report['activation']['protection']=protection_cycle('\n'.join(logs.splitlines()[lo-1:hi]),site)
        report['anchor']=dict(address=anchor_ptr,words=list(fields),raw_hex=anchor.hex())
        save(directory/'activation.json',report)
        require(time.monotonic()<deadline,'expired before RELEASE')
        report['released']=True
        require(process.Continue().Success(),'RELEASE continue refused')
        hit=stop()
        require(hit.GetThreadID()==thread_id and hit.GetStopReason()==lldb.eStopReasonBreakpoint,'selected hit reason/thread')
        require(hit.GetStopReasonDataCount()==2 and hit.GetStopReasonDataAtIndex(0)==bp.GetID(),'selected hit attribution')
        frame=hit.GetFrameAtIndex(0)
        def reg(name):
            v=frame.FindRegister(name); require(v.IsValid(),'register '+name)
            return v.GetValueAsUnsigned()
        require(reg('pc')==site,'consumer stop PC')
        require(reg('x1')==anchor_ptr and reg('x0')==fields[5],'executed load operands')
        fp=reg('fp'); sp=reg('sp')
        require(fp==sp and sp+16==fields[7],'reader/Invoke stack contract')
        saved=struct.unpack('<2Q',read(fp,16))
        slide=site-profile['site_vm']
        require(saved==(fields[6],profile['invoke_continuation']+slide),'exact reader-to-Invoke frame')
        require(read(anchor_ptr,72)==anchor,'frozen anchor changed')
        q=frame.FindRegister('q0'); require(q.IsValid() and q.GetByteSize()==16,'full q0 metadata')
        data=q.GetData(); require(data.GetByteSize()==16,'full q0 data')
        qbytes=[]
        for i in range(16):
            err=lldb.SBError(); value=data.GetUnsignedInt8(err,i)
            require(err.Success(),'q0 byte adapter'); qbytes.append(value)
        raw=bytes(qbytes)
        require(raw.hex()=='887766554433221100ffeeddccbbaa99','executed load q0 oracle')
        report.update(captured=True,capture=dict(site=site,stop_id=seen,thread=thread_id,
                      q0_hex=raw.hex(),fp=fp,sp=sp,saved_frame=list(saved)),status='CAPTURED_PENDING_RESTORATION')
        save(directory/'capture.json',report)
        # Terminal: do not step over, skip or resume the restored consumer.
        journal_start = (directory/'debugserver.log').stat().st_size
        require(target.BreakpointDelete(bp.GetID()),'selected removal failed')
        last_reason = 'selected removal incomplete'
        while time.monotonic() < deadline:
            journal = (directory/'debugserver.log').read_bytes()
            require(len(journal) <= 16*1024*1024, 'backend journal budget')
            try:
                report['restoration'] = restoration(journal[journal_start:].decode('latin1'), site, profile['original'])
                break
            except ValueError as exc:
                last_reason = str(exc)
                # No execution request: only await the asynchronous journal.
                time.sleep(0.02)
        else:
            raise ValueError('restoration deadline: '+last_reason)
        report['status']='PASS_OWNED_TERMINAL_SW_LOAD'
    except Exception as exc:
        report['reason']=str(exc)
    finally:
        if process is not None and process.IsValid() and owned is not None:
            try:
                require(process_identity(owned['pid'])==owned and process.GetState()==lldb.eStateStopped,'unsafe terminal cleanup context')
                err=process.Kill(); require(err.Success(),'owned terminal Kill failed')
                end=time.monotonic()+5
                while time.monotonic()<end:
                    try: process_identity(owned['pid'])
                    except ValueError: report['cleanup_safe']=True; break
                    time.sleep(.05)
            except Exception as exc:
                report['cleanup_reason']=str(exc)
        save(directory/'result.json',report)
        if report['cleanup_safe']:
            lldb.SBDebugger.Destroy(debugger); lldb.SBDebugger.Terminate()
            if server is not None:
                end=time.monotonic()+5
                while time.monotonic()<end:
                    try: process_identity(server['pid'])
                    except ValueError: report['server_absence']='CONFIRMED'; break
                    time.sleep(.05)
                if report['server_absence']!='CONFIRMED':
                    report['status']='REFUSED';report['reason']='debugserver absence unconfirmed'
            save(directory/'closure.json',report)
        else:
            print('MANUAL_ATTENTION: owned session retained',flush=True)
            while True: time.sleep(1)
    print(json.dumps({'status':report['status'],'reason':report.get('reason'),'cleanup_safe':report['cleanup_safe']}),flush=True)

if __name__=='__main__': main()
