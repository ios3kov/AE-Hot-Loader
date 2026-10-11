"""Existing owned fixture's distinct one-frame contract; does not alter AE ancestry."""
import struct
from experiments.ordinary_discovery.terminal_sb_adapter import SBAdapter
from experiments.ordinary_discovery.terminal_reader_frames import add
from experiments.ordinary_discovery.sw_terminal_receipt import require


def validate_fixture(manifest,sp,bases,records,anchor):
    require(manifest['profile']=='OWNED_SW_TERMINAL' and len(records)==1,'fixture frame scope')
    require(anchor[:2]==[0x53575445524d3031,1] and anchor[3]==1,'fixture episode')
    require(sp>0 and sp%16==0 and anchor[7]==add(sp,16),'fixture reader SP')
    address,raw=records[0]
    require(address==sp and len(raw)==16,'fixture saved frame extent')
    require(struct.unpack('<2Q',raw)==(anchor[6],add(bases['OWN'],manifest['invoke_continuation'])),'fixture Invoke ancestry')


class OwnedAdapter(SBAdapter):
    def anchor_thread(self,anchor):return anchor[2]
    def capture_context(self,frame,reg,site,address,anchor,manifest,bases,thread):
        sp=reg('sp');require(sp>0 and sp%16==0,'fixture reader SP alignment')
        require(manifest['profile']=='OWNED_SW_TERMINAL','fixture profile')
        require(reg('pc')==site and reg('x29')==sp and anchor[7]==add(sp,16),'fixture PC/FP/SP')
        require(reg('x0')==anchor[5] and reg('x1')==address,'fixture executed operands')
        frozen=list(struct.unpack('<9Q',self.read(address,72)))
        require(frozen==anchor,'fixture frozen anchor')
        saved=self.read(sp,16)
        validate_fixture(manifest,sp,bases,[(sp,saved)],anchor)
        q=frame.FindRegister('q0');require(q.IsValid() and q.GetByteSize()==16,'q0 width')
        data=q.GetData();require(data.GetByteSize()==16,'q0 data width')
        values=[]
        for i in range(16):
            error=self.lldb.SBError();values.append(data.GetUnsignedInt8(error,i));require(error.Success(),'q0 byte')
        raw=bytes(values)
        require(raw.hex()=='887766554433221100ffeeddccbbaa99','fixture independent q0 oracle')
        return dict(pc=site,thread=thread.GetThreadID(),sp=sp,q0=raw,frames=[(sp,saved)],anchor=frozen,registers={name:reg(name) for name in ['x0','x1','x29']},effective_address=reg('x0'))
    def close_failed_owned(self):
        return self.failure_callback()
