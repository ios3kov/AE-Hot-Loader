"""Restore then one Continue; natural fixture exit, no Kill/detach/PC edit."""
import re,time
from experiments.ordinary_discovery.terminal_owned_adapter import OwnedAdapter
from experiments.ordinary_discovery.sw_terminal_receipt import require,restoration


def completion_receipts(raw):
    require(isinstance(raw,bytes) and len(raw)<=4096,'completion extent')
    lines=raw.decode('ascii').splitlines()
    require(len(lines)==4 and re.fullmatch(r'READY [0-9a-f]+ [0-9]+',lines[0]),'completion line inventory')
    expected=['RETURN 1 1 0 1122334455667788','SCOPE_COMPLETE 1 1 0 1122334455667788','NEXT_CALLBACK 1 1 0 1122334455667788']
    require(lines[1:]==expected,'return/scope/subsequent callback mismatch')
    return {'normal_return':lines[1],'scope_completed':lines[2],'subsequent_callback':lines[3],'boundary':'OWNED_FIXTURE_ONLY_NOT_AE'}


class ContinuingAdapter(OwnedAdapter):
    def capture(self,*args):
        captured=super().capture(*args);self.snapshot=captured;return captured
    def remove(self,site,deadline):
        log=super().remove(site,deadline);restoration(log,site,self.original)
        self.restored=True;return log
    def close_failed_owned(self):raise ValueError('failure termination is not admitted')
    def close_owned(self,deadline):
        require(getattr(self,'restored',False) and hasattr(self,'snapshot'),'validated capture/restoration required')
        require(not getattr(self,'continued',False),'post-capture continuation consumed')
        self.verify_stopped();snap=self.snapshot
        require(self.process.GetStopID()==snap['stop_id'],'post-restoration stop identity')
        thread=self.thread(snap['thread']);frame=thread.GetFrameAtIndex(0)
        for name,value in {'pc':snap['pc'],'sp':snap['sp'],**snap['registers']}.items():
            reg=frame.FindRegister(name);require(reg.IsValid() and reg.GetValueAsUnsigned()==value,'post-restoration register '+name)
        data=frame.FindRegister('q0').GetData();require(data.GetByteSize()==16,'post-restoration q0 extent')
        raw=[]
        for i in range(16):
            error=self.lldb.SBError();raw.append(data.GetUnsignedInt8(error,i));require(error.Success(),'post-restoration q0 byte')
        require(bytes(raw)==snap['q0'],'post-restoration q0 changed')
        require(time.monotonic()<deadline,'capture/restoration deadline')
        self.continued=True
        completion_deadline=time.monotonic()+10
        self.completion={'continue_count':1,'resume_pc':snap['pc'],'stop_id':snap['stop_id'],'deadline':completion_deadline,'events':[]}
        require(self.process.Continue().Success(),'one post-capture Continue failed')
        event_count=0
        while time.monotonic()<completion_deadline:
            event=self.lldb.SBEvent()
            if not self.listener.WaitForEvent(1,event):continue
            event_count+=1
            require(event_count<=128,'completion event budget')
            require(self.lldb.SBProcess.EventIsProcessEvent(event),'unexpected completion event')
            ep=self.lldb.SBProcess.GetProcessFromEvent(event)
            require(ep.GetUniqueID()==self.process.GetUniqueID() and ep.GetProcessID()==self.process.GetProcessID(),'foreign completion process')
            if not event.GetType() & self.lldb.SBProcess.eBroadcastBitStateChanged:continue
            state=self.lldb.SBProcess.GetStateFromEvent(event)
            self.completion['events'].append({'state':int(state)})
            require(state!=self.lldb.eStateStopped,'unexpected stop after continuation')
            if state==self.lldb.eStateExited:
                require(self.process.GetState()==self.lldb.eStateExited and self.process.GetExitStatus()==0,'normal zero exit required')
                break
            # An already exited child can precede delivery of its running event.
            # Keep consuming this exact SB process; only the matching exit event,
            # status/receipts and independent absence can complete the episode.
        else:raise ValueError('normal completion deadline')
        require(time.monotonic()<completion_deadline,'normal completion deadline')
        self.completion['receipts']=completion_receipts(self.output.read_bytes())
        self.completion['exit_status']=self.process.GetExitStatus()
        self.shutdown_deadline=time.monotonic()+5
        require(self.exit_close(self.shutdown_deadline) is True,'natural-exit backend closure unconfirmed')
        return True
