import struct,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.terminal_reader_frames import validate,add
class FrameTests(unittest.TestCase):
    def setUp(self):
        # Independent expected same-stack example from documented prologue sizes.
        self.sp=0x10000;self.bases={'FLT':0x100000000,'AEGP':0x200000000,'OWN':0x300000000}
        offsets=[0x20,0xa0,0x120,0x1e0,0x330,0x360,0x3c0,0x880]
        parents=[0xa0,0x120,0x1e0,0x330,0x360,0x3c0,0x880,0xf10]
        images=['FLT','FLT','AEGP','OWN','OWN','OWN','OWN','OWN'];returns=[0x97f8c,0xf6d8,0x42624,0x23ed4,0x16ba4,0x14a98,0x1247c,0x10308]
        self.manifest={'saved_frames':[dict(address_from_reader_sp=a,parent_fp_from_reader_sp=p,LR_image=i,LR_vm=l,extent=16) for a,p,i,l in zip(offsets,parents,images,returns)],'anchor_fp_from_reader_sp':0x330,'anchor_sp_from_reader_sp':0x1f0}
        self.records=[(self.sp+a,struct.pack('<2Q',self.sp+p,self.bases[i]+l)) for a,p,i,l in zip(offsets,parents,images,returns)]
        self.anchor=[1,5,1,123,796,0x222,0x333,self.sp+0x330,self.sp+0x1f0]
    def test_expected_chain(self):self.assertEqual(validate(self.manifest,self.sp,self.bases,self.records,self.anchor),'PASS_FRAME_ARITHMETIC_ONLY')
    def test_wrong_return_parent_extent_or_order_refused(self):
        for index in range(8):
            for word in range(2):
                records=list(self.records);a,raw=records[index];pair=list(struct.unpack('<2Q',raw));pair[word]+=16;records[index]=(a,struct.pack('<2Q',*pair))
                with self.subTest(index=index,word=word),self.assertRaises(ValueError):validate(self.manifest,self.sp,self.bases,records,self.anchor)
        with self.assertRaises(ValueError):validate(self.manifest,self.sp,self.bases,list(reversed(self.records)),self.anchor)
    def test_wrapped_address_changed_anchor_and_missing_frame_refused(self):
        with self.assertRaises(ValueError):add((1<<64)-8,0,16)
        with self.assertRaises(ValueError):validate(self.manifest,self.sp+1,self.bases,self.records,self.anchor)
        anchor=list(self.anchor);anchor[7]+=16
        with self.assertRaises(ValueError):validate(self.manifest,self.sp,self.bases,self.records,anchor)
        with self.assertRaises(ValueError):validate(self.manifest,self.sp,self.bases,self.records[:-1],self.anchor)
if __name__=='__main__':unittest.main()
