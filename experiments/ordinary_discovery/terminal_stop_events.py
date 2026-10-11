"""Consume the primary public process event before inspecting stopped state."""
import time
from experiments.ordinary_discovery.sw_terminal_receipt import require


def wait_stopped(lldb,listener,process,identity,previous,deadline,receipts):
    while time.monotonic()<deadline:
        require(identity() is True,'process identity during event wait')
        event=lldb.SBEvent()
        if not listener.WaitForEvent(1,event):continue
        require(len(receipts)<128,'process event budget')
        require(lldb.SBProcess.EventIsProcessEvent(event),'unexpected event category')
        event_process=lldb.SBProcess.GetProcessFromEvent(event)
        require(event_process.GetUniqueID()==process.GetUniqueID(),'foreign process event')
        event_type=event.GetType()
        if not event_type & lldb.SBProcess.eBroadcastBitStateChanged:
            receipts.append({'type':event_type,'state_change':False});continue
        state=lldb.SBProcess.GetStateFromEvent(event)
        restarted=lldb.SBProcess.GetRestartedFromEvent(event)
        receipts.append({'type':event_type,'state':int(state),'restarted':bool(restarted),'unique_id':process.GetUniqueID(),'stop_id':process.GetStopID()})
        require(state!=lldb.eStateExited,'exit before selected stop')
        if state==lldb.eStateStopped:
            require(not restarted,'restarted stopped event')
            require(process.GetState()==lldb.eStateStopped,'public stop state mismatch')
            stop_id=process.GetStopID()
            require(stop_id!=previous,'stale stopped event')
            require(time.monotonic()<deadline,'stopped event deadline')
            return stop_id
    raise ValueError('selected stop event deadline')
