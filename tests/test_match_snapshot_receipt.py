"""Synthetic journal tamper controls. No Adobe code is loaded."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
D=load('snapshot_receipt_test',ROOT/'experiments/match_snapshot/receipt.py')
def raw(values):return ('AEHL-CAL-SNAPSHOT-1\n'+''.join(k+'='+str(v)+'\n' for k,v in values.items())).encode()

class SnapshotReceiptTests(unittest.TestCase):
    def setUp(self):
        # Independent synthetic 37-row fixture. No Adobe files/runtime required.
        import hashlib
        positions=[(0,0x42554,268),(0,0x98c40,12),(0,0x98c10,12),(1,0xf674,1132),
            (1,0x97ecc,1232),(1,0x458c,12),(1,0x4b9c,176),(1,0xa74e4,32),
            (1,0xa8624,92),(1,0xb6a94,80),(0,0xb4500,8),(0,0xb44e0,8),
            (0,0xb1228,28),(0,0xb1294,24),(0,0xb2ba8,12),(0,0xb34b8,4),(0,0xb124c,4),
            (1,0xc78e4,28),(1,0xc7960,24),(1,0xc9cfc,12),(1,0xc9e84,4),(1,0xc7914,4),
            (1,0xc7bdc,8),(1,0xc795c,4),(1,0xc796c,24),(1,0xcacfc,12),(1,0xcbbf8,4),
            (1,0xc7918,4),(1,0xc99c4,8),(1,0xc795c,4),(1,0xc7960,24),(1,0xc9cfc,12),
            (1,0xc9d40,4),(1,0xc790c,4),(1,0xc79ec,8),(1,0xc795c,4),(1,0xcd578,8)]
        ranges=[dict(image=('AEGP','FLT')[image],offset=offset,extent=extent,
            expected_hex=None if i in (10,11,36) else bytes([i+1]*extent).hex())
            for i,(image,offset,extent) in enumerate(positions)]
        images={k:dict(sha256='0'*64,uuid='owned-fixture') for k in ('AEGP','FLT')}
        identities=[(k,images[k]['sha256'],images[k]['uuid']) for k in ('AEGP','FLT')]
        digest=hashlib.sha256(json.dumps([identities,ranges],sort_keys=True).encode()).hexdigest()
        self.record={'snapshot_manifest':dict(ranges=ranges,digest=digest,images=images)}
        bases=[0x100000000,0x200000000];address=bases[0]+0x42554
        self.begin=dict(build='owned',pid='1',birth='2',episode='100',call='1',thread='3',suite='AEGP Effect Suite',
            version='5',key='703',table='9',key_origin='NameProjection_Observe_returned_Next',capacity='48',output='8',
            address=str(address),monotonic_ms='100')
        self.end=dict(self.begin,error='0',reentry='NO',monotonic_ms='102')
        del self.end['address'] # Actual RETURN schema omits CALL_INTENT-only metadata.
        common={k:v for k,v in self.begin.items() if k!='monotonic_ms'}
        common.update(manifest=digest,base0=str(bases[0]),base1=str(bases[1]),claim='UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE')
        self.open=dict(common,phase='ACQUIRED');self.close=dict(common,phase='RELEASED',close_ok='YES')
        self.pre=dict(common,phase='PRE',monotonic_ms='101')
        for index,r in enumerate(ranges):
            image=('AEGP','FLT').index(r['image']); base=bases[image]
            data=r['expected_hex']
            if data is None:
                ptr=bases[1]+(0xf674 if index==10 else 0xfe30) if index in (10,11) else 0x300001000
                data=ptr.to_bytes(8,'little').hex()
                path=b'/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib' if index in (10,11) else b'/usr/lib/libc++abi.dylib'
                symbol=b'flt_fixture' if index in (10,11) else b'__gxx_personality_v0'
                binding_base=bases[1] if index in (10,11) else 0x300000000
                self.pre[f'b{index}']=f'{ptr},{binding_base},{path.hex()},{symbol.hex()},{binding_base},2000000,5,1'
            self.pre[f'r{index}']=f"{image},{r['offset']},{r['extent']},{data},{base},2000000,5,{base},2000000,5"
        self.post=dict(self.pre,phase='POST',monotonic_ms='103')
    def verify(self):return D.verify(self.record,*map(raw,(self.open,self.pre,self.post,self.close)),self.begin,self.end)
    def test_bounded_result(self):
        v=self.verify();self.assertEqual(v['status'],'PAIRED_EQUAL_DIAGNOSTIC_SNAPSHOTS')
        self.assertFalse(v['directly_observed_reader_entry']);self.assertEqual(v['retention'],'UNKNOWN')
    def test_selected_key_implication(self):
        self.begin['key']=self.end['key']='796'
        for phase in (self.open,self.pre,self.post,self.close):phase['key']='796'
        selected=dict(status='OWN_MARKER_KEY_SELECTED_AND_MATCHED',key=796,derived_index=94)
        v=D.verify(self.record,*map(raw,(self.open,self.pre,self.post,self.close)),self.begin,self.end,selected)
        self.assertEqual(v['necessary_reader_entry'],'CONDITIONAL_ON_VALIDATED_CFG_AND_EXECUTION_PREMISES')
        selected['key']=797
        with self.assertRaises(ValueError):D.verify(self.record,*map(raw,(self.open,self.pre,self.post,self.close)),self.begin,self.end,selected)

    def test_pairing_order_and_claim_tampering(self):
        for target,key,value in [('post','episode','101'),('close','close_ok','NO'),('pre','monotonic_ms','99'),
            ('post','claim','IMMUTABLE'),('end','key','704'),('end','error','1'),('begin','address','1')]:
            with self.subTest(target=target,key=key):
                self.setUp();getattr(self,target)[key]=value
                with self.assertRaises(ValueError):self.verify()
    def test_bytes_bindings_and_mapping_tampering(self):
        for key in ('r0','r10','b10','b36'):
            with self.subTest(key=key):
                self.setUp();self.post[key]+='00'
                with self.assertRaises(ValueError):self.verify()
        self.setUp();parts=self.pre['r0'].split(',');parts[6]=parts[9]='0'
        self.pre['r0']=self.post['r0']=','.join(parts)
        with self.assertRaises(ValueError):self.verify()
    def test_equal_wrong_samples_refused(self):
        # Equal samples with wrong immutable bytes or an encoded disk slot are not success.
        for index in (0,10,36):
            self.setUp();parts=self.pre[f'r{index}'].split(',');parts[3]='00'*int(parts[2])
            self.pre[f'r{index}']=self.post[f'r{index}']=','.join(parts)
            with self.assertRaises(ValueError):self.verify()
        self.setUp();v=self.pre['b36'].split(',');v[6]='1'
        self.pre['b36']=self.post['b36']=','.join(v)
        with self.assertRaises(ValueError):self.verify()
    def test_missing_duplicate_and_extra(self):
        for bad in (raw(self.pre)+b'r0=0\n',raw(self.pre)+b'extra=1\n',raw(self.pre).replace(b'phase=PRE\n',b'')):
            with self.assertRaises(ValueError):D.verify(self.record,raw(self.open),bad,raw(self.post),raw(self.close),self.begin,self.end)

if __name__=='__main__':unittest.main()
