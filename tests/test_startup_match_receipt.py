"""Owned synthetic decoder controls; no live Adobe provenance claim."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('match_receipt',
    Path(__file__).resolve().parents[1] / 'experiments/startup_calibration/match_receipt.py')
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)


def record(schema, values):
    return (schema+'\n'+''.join(k+'='+str(v)+'\n' for k,v in values.items())).encode()


class MatchReceiptTests(unittest.TestCase):
    def setUp(self):
        self.common = dict(build='source:run',pid=123,birth=456,episode=100,call=1,
            thread=999,suite='AEGP Effect Suite',version=5,key=703,table=4096,
            key_origin='NameProjection_Observe_returned_Next',capacity=48,output=8192)
        self.key = dict(build='source:run',pid=123,birth=456,table=4096,input=0,key=703,error=0,monotonic_ms=99)
        self.begin = dict(self.common,phase='CALL_INTENT',function_hex=(0x1100).to_bytes(8,'little').hex(),
            address=0x1100,attribution='DLADDR_METADATA_ONLY',loaded_uuid='UNKNOWN',
            mapping_continuity='UNKNOWN',monotonic_ms=100)
        self.end = dict(self.common,phase='RETURN',error=0,reentry='NO',output_valid='YES',
            match_hex=b'ADBE example'.hex(),monotonic_ms=101)
        self.provider = dict(build='source:run',pid=123,birth=456,status='IMAGE_DESCRIBED',
            address=0x1100,base=0x1000,offset=0x100,path_hex=b'/owned/image'.hex(),ownership='NOT_ACQUIRED')

    def verify(self, raws=None):
        raws = raws or [record('AEHL-CAL-MATCH-KEY-1',self.key),
            record('AEHL-CAL-MATCH-CALL-1',self.begin),record('AEHL-CAL-MATCH-CALL-1',self.end),
            record('AEHL-CAL-PROVIDER-1',self.provider)]
        return decoder.verify('source:run',123,456,4096,*raws)

    def selected_fixture(self):
        self.key.update(input=795,key=796,monotonic_ms=98)
        self.begin.update(key=796,key_origin='OwnMarker_Selected_Returned_Next')
        self.end.update(key=796,key_origin='OwnMarker_Selected_Returned_Next',match_hex=b'marker'.hex())
        row=dict(build='source:run',pid=123,birth=456,table=4096,suite='AEGP Effect Suite',version=5,
            acquisition=90,enumeration=95,complete='YES',policy='EXACT_RUN_MARKER_V1',candidates=1,
            next_event=187,input=795,key=796,next_error=0,next_ms=98,discovery_call=188,
            discovery_error=0,discovery_ms=99,identity_hex=b'marker'.hex(),expected_hex=b'marker'.hex(),
            captured_call=1,captured_episode=100,selection_ms=100,member_continuity='UNKNOWN')
        return row

    def verify_selected(self,row):
        raws=[record('AEHL-CAL-MATCH-KEY-1',self.key),record('AEHL-CAL-MATCH-CALL-1',self.begin),
            record('AEHL-CAL-MATCH-CALL-1',self.end),record('AEHL-CAL-PROVIDER-1',self.provider)]
        return decoder.verify('source:run',123,456,4096,*raws,
            selection=(record('AEHL-CAL-SELECTION-1',row),b'marker'))

    def test_selected_own_key(self):
        row=self.selected_fixture();self.assertEqual(self.verify_selected(row)['key'],796)
        v=decoder.verify_selection(record('AEHL-CAL-SELECTION-1',row),b'marker',
            {k:str(v) for k,v in self.key.items()},{k:str(v) for k,v in self.begin.items()},
            {k:str(v) for k,v in self.end.items()})
        self.assertEqual(v['derived_index'],94);self.assertEqual(v['member_continuity'],'UNKNOWN')

    def test_selection_tampering(self):
        for field,value in [('build','other'),('pid',124),('table',4097),('input',794),('key',797),
            ('candidates',2),('complete','NO'),('next_error',1),('discovery_error',1),
            ('next_event',188),('discovery_call',187),('enumeration',101),('selection_ms',103),
            ('identity_hex',b'other'.hex()),('expected_hex',b'other'.hex()),('captured_call',2),
            ('captured_episode',101),('member_continuity','PROVEN')]:
            self.setUp();row=self.selected_fixture();row[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):self.verify_selected(row)
        self.setUp();row=self.selected_fixture();self.end['match_hex']=b'other'.hex()
        with self.assertRaises(ValueError):self.verify_selected(row)

    def test_selected_lane_boundaries(self):
        for key,okay in [(703,True),(33469,True),(702,False),(33470,False),(65536+796,False)]:
            self.setUp();row=self.selected_fixture();row['key']=self.key['key']=self.begin['key']=self.end['key']=key
            if okay:self.assertEqual(self.verify_selected(row)['key'],key)
            else:
                with self.assertRaises(ValueError):self.verify_selected(row)

    def test_completed_receipt_preserves_unknowns(self):
        result = self.verify()
        self.assertEqual(result['status'],'RECORDED_LOCAL_MATCH_COMPLETED')
        for field in ('loaded_uuid','mapping_continuity','downstream_reader_execution',
                      'descriptor_lifetime','published_member_identity'):
            self.assertEqual(result[field],'UNKNOWN')

    def test_refusal_matrix(self):
        cases = [('key','key',704),('key','input',1),('key','error',1),('key','monotonic_ms',102),
            ('begin','pid',124),('begin','birth',457),('begin','build','other'),
            ('begin','table',4097),('begin','function_hex','0011'),('begin','address',0x1101),
            ('begin','loaded_uuid','invented'),('begin','attribution','UNKNOWN_PAC'),
            ('end','key',704),('end','episode',101),('end','thread',1000),('end','output',8193),
            ('end','call',2),('end','error',1),('end','reentry','YES'),('end','output_valid','NO'),
            ('end','monotonic_ms',98),('provider','offset',257),('provider','address',0x1101),
            ('provider','path_hex',b'relative'.hex()),('provider','ownership','ACQUIRED')]
        for row, field, value in cases:
            with self.subTest(row=row,field=field):
                old = getattr(self,row)[field];getattr(self,row)[field] = value
                with self.assertRaises(ValueError):self.verify()
                getattr(self,row)[field] = old

    def test_malformed_and_overflow(self):
        for value in ('', '00', 'zz', b'A'*48, b'A\0B'):
            with self.subTest(value=value):
                self.end['match_hex'] = value.hex() if isinstance(value,bytes) else value
                with self.assertRaises(ValueError):self.verify()
        self.end['match_hex'] = b'valid'.hex()
        self.begin['capacity'] = self.end['capacity'] = 49
        with self.assertRaises(ValueError):self.verify()

    def test_missing_duplicate_extra_and_unterminated(self):
        raws = [record('AEHL-CAL-MATCH-KEY-1',self.key),record('AEHL-CAL-MATCH-CALL-1',self.begin),
            record('AEHL-CAL-MATCH-CALL-1',self.end),record('AEHL-CAL-PROVIDER-1',self.provider)]
        for bad in (raws[2]+b'error=0\n',raws[2]+b'extra=1\n',raws[2].replace(b'reentry=NO\n',b''),
                    raws[2][:-1],b'x'*4097,b''):
            with self.assertRaises(ValueError):self.verify(raws[:2]+[bad]+raws[3:])

    def test_lease_receipt_and_refusals(self):
        self.begin['loaded_uuid']='a1e61d1111e031e580fc1a594c5d1f31'
        self.begin['mapping_continuity']='MODULE_LEASE_NORMAL_LOADER'
        common=dict(build='source:run',pid=123,birth=456,base=0x1000,
            uuid_hex=self.begin['loaded_uuid'],path_hex=self.provider['path_hex'])
        start=dict(common,phase='ACQUIRED',anchor=0x1000+0x7fcc,flags='NOLOAD_LAZY_LOCAL_FIRST',
            header_extent=4920,exec_begin=0x1000,exec_end=0x1000+737280,monotonic_ms=98)
        end=dict(common,phase='RELEASED',close_error=0,monotonic_ms=102)
        def verify():
            return decoder.verify('source:run',123,456,4096,
                record('AEHL-CAL-MATCH-KEY-1',self.key),record('AEHL-CAL-MATCH-CALL-1',self.begin),
                record('AEHL-CAL-MATCH-CALL-1',self.end),record('AEHL-CAL-PROVIDER-1',self.provider),
                lease=(record('AEHL-CAL-LEASE-1',start),record('AEHL-CAL-LEASE-1',end)))
        self.assertEqual(verify()['status'],'LEASED_LOCAL_MATCH_COMPLETED')
        for row,field,value in [(start,'base',4097),(start,'anchor',4096),
                (start,'uuid_hex','0'*32),(start,'monotonic_ms',101),(start,'exec_end',4352),
                (end,'monotonic_ms',100),(end,'close_error',1),(end,'birth',457)]:
            old=row[field]; row[field]=value
            with self.assertRaises(ValueError):verify()
            row[field]=old
        with self.assertRaises(ValueError):self.verify() # A lease claim without its receipt refuses.


if __name__ == '__main__':unittest.main()
