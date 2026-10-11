"""Adapter contract controls only; no LLDB import, debugger or application run."""
import json,struct,sys,tempfile,time,types,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.terminal_sb_adapter import SBAdapter
class Error:
    def __init__(self):self.ok=True
    def Success(self):return self.ok
class Register:
    def __init__(self,value,width=8):self.value=value;self.width=width
    def IsValid(self):return True
    def GetValueAsUnsigned(self):return self.value
    def GetByteSize(self):return self.width
    def GetData(self):return self
    def GetUnsignedInt8(self,error,index):return self.value[index]
class Thread:
    def __init__(self,registers):self.registers=registers;self.thread=123;self.reason=3
    def GetThreadID(self):return self.thread
    def GetStopReason(self):return self.reason
    def GetStopReasonDataCount(self):return 2
    def GetStopReasonDataAtIndex(self,index):return 2 if index==0 else 1
    def GetFrameAtIndex(self,index):return self
    def FindRegister(self,name):return self.registers[name]
class Process:
    def __init__(self,thread,storage):self.thread=thread;self.storage=storage;self.reads=[];self.stop_queries=0
    def GetUniqueID(self):return 101
    def GetState(self):return 1
    def GetStopID(self):self.stop_queries+=1;return 14
    def GetNumThreads(self):return 1
    def GetThreadAtIndex(self,index):return self.thread
    def ReadMemory(self,address,size,error):self.reads.append((address,size));return self.storage[address]
class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.manifest=json.loads((ROOT/'docs/research/terminal_reader_candidate_manifest.json').read_text());sp=0x10000
        self.bases={'FLT':0x100000000,'AEGP':0x200000000,'OWN':0x300000000};self.anchor=[1,5,1,123,796,2,3,sp+0x330,sp+0x1f0]
        regs={key:Register(value) for key,value in {'sp':sp,'pc':0x1234,'x29':sp+0x20,'x20':sp+0x40,'x8':93,'x9':0x40000,'x10':0x1000,'x21':0x100,'x22':796}.items()}
        regs['q0']=Register(bytes.fromhex('887766554433221100ffeeddccbbaa99'),16);self.thread=Thread(regs)
        storage={0x11000:struct.pack('<9Q',*self.anchor)}
        for r in self.manifest['saved_frames']:storage[sp+r['address_from_reader_sp']]=struct.pack('<2Q',sp+r['parent_fp_from_reader_sp'],self.bases[r['LR_image']]+r['LR_vm'])
        self.process=Process(self.thread,storage);self.adapter=object.__new__(SBAdapter)
        self.adapter.lldb=types.SimpleNamespace(eStateStopped=1,eStateExited=2,eStopReasonNone=0,eStopReasonInvalid=-1,eStopReasonBreakpoint=3,SBError=Error)
        self.adapter.process=self.process;self.adapter.identity_check=lambda:True;self.adapter.bp=types.SimpleNamespace(GetID=lambda:2,GetLocationAtIndex=lambda i:types.SimpleNamespace(GetID=lambda:1));self.adapter.release_stop_id=7
        self.adapter.listener=types.SimpleNamespace(WaitForEvent=lambda timeout,event:True)
        self.adapter.lldb.SBEvent=lambda:types.SimpleNamespace(GetType=lambda:1)
        self.adapter.lldb.SBProcess=types.SimpleNamespace(EventIsProcessEvent=lambda event:True,GetProcessFromEvent=lambda event:self.process,GetStateFromEvent=lambda event:1,GetRestartedFromEvent=lambda event:False,eBroadcastBitStateChanged=1)
    def capture(self):return self.adapter.capture(0x1234,0x11000,self.anchor,self.manifest,self.bases,time.monotonic()+1)
    def test_fresh_stop_full_q0_and_exact_200_byte_reads(self):
        result=self.capture();self.assertEqual(result['q0'].hex(),'887766554433221100ffeeddccbbaa99')
        self.assertGreaterEqual(self.process.stop_queries,2);self.assertEqual(sum(size for _,size in self.process.reads),200)
        self.assertEqual(len(self.process.reads),9);self.assertEqual(result['effective_address'],0x405d0)
    def test_wrong_thread_short_q0_and_changed_identity_refused(self):
        for kind in ['thread','q0','identity']:
            self.setUp()
            if kind=='thread':self.thread.thread=124
            if kind=='q0':self.thread.registers['q0'].width=15
            if kind=='identity':self.adapter.identity_check=lambda:False
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.capture()
            self.assertEqual(self.process.reads,[])
    def test_changed_invoke_sp_refuses_before_frame_reads(self):
        self.thread.registers['sp'].value+=16
        self.thread.registers['x29'].value+=16
        self.thread.registers['x20'].value+=16
        with self.assertRaisesRegex(ValueError,'anchor before frame access'):self.capture()
        self.assertEqual(self.process.reads,[])
    def test_foreign_or_missing_process_event_never_captures(self):
        self.adapter.lldb.SBProcess.GetProcessFromEvent=lambda event:types.SimpleNamespace(GetUniqueID=lambda:102)
        with self.assertRaisesRegex(ValueError,'foreign process event'):self.capture()
        self.assertEqual(self.process.reads,[])
    def test_restarted_stop_and_changed_stop_during_capture_refuse(self):
        self.adapter.lldb.SBProcess.GetRestartedFromEvent=lambda event:True
        with self.assertRaisesRegex(ValueError,'restarted'):self.capture()
        self.assertEqual(self.process.reads,[])
        self.setUp()
        original=self.adapter.capture_context
        def changed(*args):
            result=original(*args);self.process.GetStopID=lambda:15;return result
        self.adapter.capture_context=changed
        with self.assertRaisesRegex(ValueError,'stop changed during capture'):self.capture()
    def test_wrong_location_id_is_not_the_selected_hit(self):
        self.adapter.bp.GetLocationAtIndex=lambda i:types.SimpleNamespace(GetID=lambda:99)
        with self.assertRaisesRegex(ValueError,'location'):self.capture()
        self.assertEqual(self.process.reads,[])
        self.assertEqual(self.adapter.stop_diagnostic['threads'][0]['reason_data'],[2,1])
    def test_incomplete_then_completed_journal_waits(self):
        seen=[]
        self.adapter.log=lambda start: seen.append(start) or ('partial' if len(seen)==1 else 'complete')
        def validator(text):
            if text!='complete':raise ValueError('not completed')
        self.assertEqual(self.adapter.poll(validator,time.monotonic()+1,50),'complete');self.assertEqual(seen,[50,50])
    def test_journal_deadline_does_not_become_ack(self):
        self.adapter.log=lambda start:'partial'
        with self.assertRaisesRegex(ValueError,'journal deadline'):self.adapter.poll(lambda text:None,time.monotonic()-1)
if __name__=='__main__':unittest.main()
