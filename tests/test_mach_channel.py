import unittest
from experiments.ordinary_discovery.mach_channel import enabled_sites, interpret_readback

class MachChannelTests(unittest.TestCase):
    def test_enabled_hardware_only(self):
        self.assertEqual(enabled_sites(dict(bvr=[4096,8192]+[0]*14,bcr=[1,0]+[0]*14,mdscr_el1=0)),{4096})
        with self.assertRaises(ValueError): enabled_sites(dict(bvr=[0]*16,bcr=[True]*16,mdscr_el1=0))

    def receipt(self):
        state=dict(bvr=[4096,8192]+[0]*14,bcr=[1,1]+[0]*14,mdscr_el1=0)
        return dict(status='TRANSFERRED_STATE_CAPTURED',cleanup=True,census_return=0,census_count=1,
                    threads=[dict(id_return=0,state_return=0,id_count=6,state_count=130,thread_id=7,state=state)],
                    template=dict(return_=0)) | {'template': {'return':0,'count':130,'state':state}}

    def test_real_state_success_is_bounded(self):
        result=interpret_readback(self.receipt(),dict(plug=4096,flt=8192),[7])
        self.assertEqual(result['status'],'CAPTURED_EXPECTED_SITES')
        self.assertEqual(result['later_inheritance'],'UNKNOWN')
        self.assertEqual(result['software_fallback'],'UNKNOWN')

    def test_missing_site_and_thread_are_not_full_coverage(self):
        r=self.receipt()
        self.assertEqual(interpret_readback(r,dict(plug=4096,flt=16384),[7])['status'],'CAPTURED_WITH_COVERAGE_GAPS')
        self.assertFalse(interpret_readback(r,dict(plug=4096,flt=8192),[7,8])['census_matches'])

    def test_invalid_counts_and_duplicate_threads_refuse(self):
        r=self.receipt();r['threads'][0]['state_count']=129
        with self.assertRaises(ValueError):interpret_readback(r,dict(plug=4096),[7])
        r=self.receipt();r['threads']*=2;r['census_count']=2
        with self.assertRaises(ValueError):interpret_readback(r,dict(plug=4096),[7])

    def test_denied_read_remains_unknown(self):
        self.assertEqual(interpret_readback(dict(status='TRANSFERRED_READ_BLOCKED'),dict(plug=4096),[7])['physical_coverage'],'UNKNOWN')

if __name__=='__main__':unittest.main()
