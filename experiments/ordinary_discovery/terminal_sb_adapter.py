"""SB adapter for an already admitted stopped process; no attach/launch/kill APIs.

This adapter alone is NOT an AE runtime admission. Exact loaded-code validation,
service-operation allowance and a safe terminal close callback belong to launcher.
"""
import re,signal,struct,time
from pathlib import Path
from experiments.ordinary_discovery.sw_terminal_receipt import require,installation,restoration
from experiments.ordinary_discovery.terminal_reader_frames import add

class SBAdapter:
    basis='SB_RUNTIME_ADAPTER'
    def __init__(self,lldb,target,process,identity_check,journal,close_callback,original,listener=None):
        self.lldb=lldb;self.target=target;self.process=process
        self.identity_check=identity_check;self.journal=Path(journal)
        require(isinstance(original,str) and re.fullmatch('[0-9a-f]{8}',original) and original!='000020d4','original instruction width')
        self.original=original
        require(target.GetDebugger().GetAsync(),'asynchronous debugger required')
        require(listener is not None,'process-event listener required')
        self.listener=listener
        self.close_callback=close_callback;self.bp=None;self.removal_offset=None
    def verify_stopped(self):
        require(self.identity_check() is True,'owned process identity')
        require(self.process.GetState()==self.lldb.eStateStopped,'target not stopped')
    def read(self,address,size):
        require(type(address) is int and address>0 and size in (16,72),'bounded owned read')
        add(address,0,size)
        error=self.lldb.SBError();raw=self.process.ReadMemory(address,size,error)
        require(error.Success() and isinstance(raw,bytes) and len(raw)==size,'owned read result')
        return raw
    def thread(self,thread_id):
        matches=[self.process.GetThreadAtIndex(i) for i in range(self.process.GetNumThreads()) if self.process.GetThreadAtIndex(i).GetThreadID()==thread_id]
        require(len(matches)==1,'selected thread correspondence');return matches[0]
    def anchor_thread(self,anchor):
        return anchor[3]
    def verify_ready(self,address,anchor):
        self.verify_stopped();thread=self.thread(self.anchor_thread(anchor))
        require(thread.GetStopReason()==self.lldb.eStopReasonSignal and thread.GetStopReasonDataAtIndex(0)==signal.SIGSTOP,'READY signal stop')
        require(self.read(address,72)==struct.pack('<9Q',*anchor),'READY anchor storage')
    def log(self,start=0):
        raw=self.journal.read_bytes();require(len(raw)<=16*1024*1024 and len(raw)>=start,'backend journal bounds')
        return raw[start:].decode('latin1')
    def poll(self,validator,deadline,start=0):
        reason='no completed journal receipt'
        while time.monotonic()<deadline:
            text=self.log(start)
            try:validator(text);return text
            except ValueError as exc:reason=str(exc)
            time.sleep(.02)
        raise ValueError('journal deadline: '+reason)
    def install(self,site,deadline):
        self.verify_stopped();start=self.journal.stat().st_size
        self.bp=self.target.BreakpointCreateByAddress(site)
        require(self.bp.IsValid() and not self.bp.IsHardware() and self.bp.GetNumLocations()==1,'one intentional software site')
        require(self.bp.GetLocationAtIndex(0).GetAddress().GetLoadAddress(self.target)==site,'selected location')
        # Original word supplied by the validated caller; never guessed from SB's
        # trap-substituted memory read. Installation parser is used by controller.
        return self.poll(lambda text: installation(text,site,self.original),deadline,start)
    def release(self):
        self.verify_stopped();self.release_stop_id=self.process.GetStopID()
        require(self.process.Continue().Success(),'RELEASE failed')
    def capture(self,site,address,anchor,manifest,bases,deadline):
        while time.monotonic()<deadline:
            require(self.identity_check() is True,'process identity during wait')
            event=self.lldb.SBEvent()
            delivered=self.listener.WaitForEvent(1,event)
            if not delivered:continue
            require(self.lldb.SBProcess.EventIsProcessEvent(event),'unexpected event category')
            event_process=self.lldb.SBProcess.GetProcessFromEvent(event)
            require(event_process.GetUniqueID()==self.process.GetUniqueID(),'foreign process event')
            state=self.lldb.SBProcess.GetStateFromEvent(event)
            require(state!=self.lldb.eStateExited,'exit before selected hit')
            if state==self.lldb.eStateStopped and self.process.GetStopID()!=self.release_stop_id:break
        else:raise ValueError('selected hit deadline')
        self.verify_stopped()
        hit=[self.process.GetThreadAtIndex(i) for i in range(self.process.GetNumThreads()) if self.process.GetThreadAtIndex(i).GetStopReason() not in (self.lldb.eStopReasonNone,self.lldb.eStopReasonInvalid)]
        self.stop_diagnostic={'stop_id':self.process.GetStopID(),'threads':[{'id':self.process.GetThreadAtIndex(i).GetThreadID(),'reason':int(self.process.GetThreadAtIndex(i).GetStopReason())} for i in range(self.process.GetNumThreads())]}
        require(len(hit)==1 and hit[0].GetThreadID()==self.anchor_thread(anchor),'unexpected stopping thread')
        thread=hit[0]
        require(thread.GetStopReason()==self.lldb.eStopReasonBreakpoint and thread.GetStopReasonDataCount()==2 and thread.GetStopReasonDataAtIndex(0)==self.bp.GetID(),'selected breakpoint reason')
        frame=thread.GetFrameAtIndex(0)
        def reg(name):
            value=frame.FindRegister(name);require(value.IsValid(),'register '+name);return value.GetValueAsUnsigned()
        return self.capture_context(frame,reg,site,address,anchor,manifest,bases,thread)
    def capture_context(self,frame,reg,site,address,anchor,manifest,bases,thread):
        sp=reg('sp');require(reg('pc')==site and reg('x29')==add(sp,0x20),'reader PC/FP')
        require(reg('x20')==add(sp,0x40),'reader result address')
        q=frame.FindRegister('q0');require(q.IsValid() and q.GetByteSize()==16,'q0 width')
        data=q.GetData();require(data.GetByteSize()==16,'q0 data width')
        values=[]
        for i in range(16):
            error=self.lldb.SBError();values.append(data.GetUnsignedInt8(error,i));require(error.Success(),'q0 byte')
        require(sp>0 and sp%16==0,'reader SP alignment')
        require(anchor[7]==add(sp,manifest['anchor_fp_from_reader_sp']) and anchor[8]==add(sp,manifest['anchor_sp_from_reader_sp']),'anchor before frame access')
        frozen=list(struct.unpack('<9Q',self.read(address,72)))
        require(frozen==anchor,'frozen anchor before frame access')
        records=[]
        for row in manifest['saved_frames']:
            location=add(sp,row['address_from_reader_sp'],16);records.append((location,self.read(location,16)))
        scalars={name:reg(name) for name in ['x8','x9','x10','x20','x21','x22']}
        effective=add(scalars['x9'],scalars['x8']*16,16)
        return dict(pc=site,thread=thread.GetThreadID(),sp=sp,q0=bytes(values),frames=records,anchor=frozen,registers=scalars,effective_address=effective)
    def remove(self,site,deadline):
        self.verify_stopped();require(self.bp is not None and self.bp.IsValid(),'unknown removal scope')
        self.removal_offset=self.journal.stat().st_size
        require(self.target.BreakpointDelete(self.bp.GetID()),'selected removal request')
        return self.poll(lambda text:restoration(text,site,self.original),deadline,self.removal_offset)
    def close_owned(self,deadline):
        self.verify_stopped();require(self.close_callback(deadline) is True,'owned terminal closure unconfirmed')
        return True
