"""Pinned new arithmetic: failures cannot fall back to historical eight frames."""
import copy,json,struct,unittest
from pathlib import Path
from experiments.ordinary_discovery.guarded_reader_frames import validate
class GuardedFramesTests(unittest.TestCase):
    def setUp(self):
        self.m=json.loads((Path(__file__).resolve().parents[1]/'docs/research/guarded_idle_ancestry.json').read_text())
        self.sp=0x10000;self.bases={'OWN':0,'FLT':0,'AEGP':0}
        self.anchor=[1,101,1,7,703,1,1,0x10330,0x101f0]
        # Independent reviewed FP positions from the new compiled prologues.
        positions=[(0x20,0xa0),(0xa0,0x120),(0x120,0x1e0),(0x1e0,0x330),(0x330,0x360),(0x360,0x3c0),(0x3c0,0x870),(0x870,0xf40),(0xf40,0x1520),(0x1520,0x1c00),(0x1c00,0x2090),(0x2090,0x20e0)]
        self.records=[]
        for (a,p),row in zip(positions,self.m['saved_frames']):
            lr=row['LR_vm'];lr=lr[0] if isinstance(lr,list) else lr
            self.records.append((self.sp+a,struct.pack('<2Q',self.sp+p,lr)))
    def test_reviewed_new_positions_and_both_poll_edges(self):
        self.assertEqual(validate(self.m,self.sp,self.bases,self.records,self.anchor),'PASS_GUARDED_FRAME_ARITHMETIC_ONLY')
        a,raw=self.records[9];fp,_=struct.unpack('<2Q',raw);self.records[9]=(a,struct.pack('<2Q',fp,self.m['saved_frames'][9]['LR_vm'][1]))
        validate(self.m,self.sp,self.bases,self.records,self.anchor)
    def test_every_parent_or_return_mutation_refuses(self):
        for i in range(12):
            for word in range(2):
                records=self.records.copy();a,raw=records[i];v=list(struct.unpack('<2Q',raw));v[word]+=4;records[i]=(a,struct.pack('<2Q',*v))
                with self.assertRaises(ValueError):validate(self.m,self.sp,self.bases,records,self.anchor)
    def test_old_count_anchor_mismatch_and_overflow_refuse(self):
        with self.assertRaises(ValueError):validate(self.m,self.sp,self.bases,self.records[:8],self.anchor)
        anchor=self.anchor.copy();anchor[7]+=16
        with self.assertRaises(ValueError):validate(self.m,self.sp,self.bases,self.records,anchor)
        with self.assertRaises(ValueError):validate(self.m,(1<<64)-16,self.bases,self.records,self.anchor)
        m=copy.deepcopy(self.m);m['collector_bytes']['frames']=128
        with self.assertRaises(ValueError):validate(m,self.sp,self.bases,self.records,self.anchor)
