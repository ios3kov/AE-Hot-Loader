import json,struct,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.terminal_controller import Controller,GATES,decode_ready
from test_sw_terminal_receipt import JOURNAL

PROTECT=lambda p:'::mach_vm_protect ( task = 0x11, addr = 0x1234, size = 4, set_max = 0, prot = %d ) err = 0x00000000'%p
INSTALL=JOURNAL.replace('4: ::mach_vm_write',PROTECT(3)+'\n4: ::mach_vm_write').replace('6: MachTask::ReadMemory',PROTECT(5)+'\n6: MachTask::ReadMemory')
label='MachProcess::DisableBreakpoint ( addr = 0x1234, remove = 1 )'
REMOVE=INSTALL.replace('MachProcess::CreateBreakpoint ( addr = 0x1234, length = 4, hardware = 0)',label).replace('02 3c 08 4e','TEMP').replace('00 00 20 d4','02 3c 08 4e').replace('TEMP','00 00 20 d4').replace('MachProcess::EnableBreakpoint ( addr = 0x1234 ) : SUCCESS.',label+' => success')
class Backend:
    basis='SIMULATED_REPLAY'
    def __init__(self,m,anchor):self.operations=[];self.m=m;self.anchor=anchor;self.problem=None
    def verify_ready(self,a,r):self.operations.append('ready')
    def install(self,s,d):self.operations.append('install');return INSTALL.replace('MATTR_VAL_CACHE_FLUSH','BAD') if self.problem=='activation' else INSTALL
    def release(self):self.operations.append('release')
    def capture(self,*args):
        self.operations.append('capture');sp=0x10000;bases={'FLT':0x100000000,'AEGP':0x200000000,'OWN':0x300000000}
        frames=[(sp+r['address_from_reader_sp'],struct.pack('<2Q',sp+r['parent_fp_from_reader_sp'],bases[r['LR_image']]+r['LR_vm'])) for r in self.m['saved_frames']]
        if self.problem=='ancestry':frames[0]=(frames[0][0],bytes(16))
        return dict(pc=0x1234,thread=124 if self.problem=='thread' else 123,sp=sp,frames=frames,anchor=self.anchor,q0=bytes.fromhex('887766554433221100ffeeddccbbaa99'))
    def verify_stopped(self):self.operations.append('stopped')
    def remove(self,s,d):self.operations.append('remove');return REMOVE.replace('=> success','=> failure') if self.problem=='restoration' else REMOVE
    def close_owned(self,d):self.operations.append('close');return self.problem!='closure'
class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.m=json.loads((ROOT/'docs/research/terminal_reader_candidate_manifest.json').read_text());self.anchor=[1,5,1,123,796,2,3,0x10330,0x101f0]
        self.backend=Backend(self.m,self.anchor)
        self.controller=Controller(self.backend,self.m,{'FLT':0x100000000,'AEGP':0x200000000,'OWN':0x300000000},0x1234,'023c084e',40,{k:True for k in GATES},clock=lambda:0)
    def test_complete_schedule_and_one_shot(self):
        result=self.controller.run(0x11000,self.anchor)
        self.assertEqual(result['status'],'PASS_TERMINAL_CONTROLLER_EPISODE');self.assertEqual(result['capture']['D'],0x1122334455667788)
        self.assertEqual(self.backend.operations,['ready','install','ready','release','capture','stopped','remove','close'])
        with self.assertRaisesRegex(ValueError,'consumed'):self.controller.run(0x11000,self.anchor)
    def test_every_missing_gate_prevents_backend_operations(self):
        for gate in GATES:
            self.setUp();self.controller.gates[gate]=False
            result=self.controller.run(0x11000,self.anchor)
            self.assertEqual(self.backend.operations,[],gate);self.assertFalse(result['released'])
    def test_bad_activation_never_releases(self):
        self.backend.problem='activation';result=self.controller.run(0x11000,self.anchor)
        self.assertFalse(result['released']);self.assertNotIn('release',self.backend.operations)
    def test_wrong_hit_or_frame_is_not_capture(self):
        for problem in ['thread','ancestry']:
            self.setUp();self.backend.problem=problem;result=self.controller.run(0x11000,self.anchor)
            self.assertFalse(result['captured']);self.assertEqual(result['closure'],'CONFIRMED')
    def test_missing_restoration_preserves_session(self):
        self.backend.problem='restoration';result=self.controller.run(0x11000,self.anchor)
        self.assertTrue(result['captured']);self.assertNotIn('close',self.backend.operations);self.assertNotEqual(result['status'],'PASS_TERMINAL_CONTROLLER_EPISODE')
    def test_authorized_failure_disposal_closes_without_passing(self):
        self.backend.problem='restoration'
        self.controller.failure_close_authorized=True
        self.backend.close_failed_owned=lambda: self.backend.operations.append('failure-close') or True
        result=self.controller.run(0x11000,self.anchor)
        self.assertEqual(result['closure'],'CONFIRMED_FAILURE_TERMINATION')
        self.assertEqual(result['status'],'REFUSED')
        self.assertIn('cleanup_reason',result)
        self.assertNotIn('close',self.backend.operations)
    def test_failure_disposal_without_confirmation_stays_unresolved(self):
        self.backend.problem='restoration';self.controller.failure_close_authorized=True
        self.backend.close_failed_owned=lambda:False
        result=self.controller.run(0x11000,self.anchor)
        self.assertEqual(result['closure'],'PRESERVED_UNCONFIRMED')
        self.assertEqual(result['status'],'REFUSED')
    def test_expired_episode_never_installs(self):
        self.controller.clock=lambda:40;result=self.controller.run(0x11000,self.anchor)
        self.assertEqual(self.backend.operations,[]);self.assertFalse(result['released'])
    def test_missing_closure_ack_never_passes(self):
        self.backend.problem='closure';result=self.controller.run(0x11000,self.anchor)
        self.assertNotEqual(result['status'],'PASS_TERMINAL_CONTROLLER_EPISODE');self.assertEqual(result['closure'],'PRESERVED_UNCONFIRMED')
    def test_ready_duplicate_wrong_call_and_word_width(self):
        text='AEHL-CAL-MATCH-CALL-1\npid=9\nepisode=5\ncall=1\nkey=796\nphase=TERMINAL_READY\nmechanism=SIGSTOP_SW_PREPARED\nanchor=69632\n'+''.join('word%d=%d\n'%(i,v) for i,v in enumerate(self.anchor))
        self.assertEqual(decode_ready(text.encode(),{'pid':9,'call':1}),(69632,self.anchor))
        for bad in [text+'call=1\n',text.replace('word2=1','word2=2'),text.replace('word0=1','word0='+str(1<<64))]:
            with self.assertRaises(ValueError):decode_ready(bad.encode(),{'pid':9,'call':1})
if __name__=='__main__':unittest.main()
