import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.ordinary_discovery.sw_terminal_receipt import installation, protection_cycle, restoration

JOURNAL = '''1: MachProcess::CreateBreakpoint ( addr = 0x1234, length = 4, hardware = 0)
2: MachTask::ReadMemory ( addr = 0x1234, size = 4, buf = 0x7777) => 4 bytes read
3: 0x00001234: 02 3c 08 4e
4: ::mach_vm_write ( task = 0x11, addr = 0x1234, data = 0x88, dataCnt = 4 ) err = 0x00000000
5: ::vm_machine_attribute ( task = 0x11, addr = 0x1234, size = 4, attr = MATTR_CACHE, mattr_value => MATTR_VAL_CACHE_FLUSH ) err = 0x00000000
6: MachTask::ReadMemory ( addr = 0x1234, size = 4, buf = 0x9999) => 4 bytes read
7: 0x00001234: 00 00 20 d4
8: MachProcess::EnableBreakpoint ( addr = 0x1234 ) : SUCCESS.
'''

class SWReceiptTests(unittest.TestCase):
    def test_complete_lower_receipt(self):
        self.assertEqual(installation(JOURNAL, 0x1234, '023c084e')['status'], 'RAW_SW_INSTALL_RECEIPT')

    def test_plausible_false_acknowledgements_refused(self):
        mutations = [
            JOURNAL.replace('err = 0x00000000', 'err = 0x00000005', 1),
            JOURNAL.replace('size = 4, attr', 'size = 8, attr'),
            JOURNAL.replace('00 00 20 d4', '02 3c 08 4e'),
            JOURNAL.replace('00 00 20 d4', '00 00 20'),
            JOURNAL.replace('7: 0x00001234', '7: 0x00001238'),
            JOURNAL.replace('6: MachTask::ReadMemory', '6: SBProcess::ReadMemory'),
            JOURNAL.replace('hardware = 0', 'hardware = 1'),
            JOURNAL.replace('task = 0x11, addr = 0x1234, size', 'task = 0x22, addr = 0x1234, size'),
            JOURNAL.replace('MATTR_VAL_CACHE_FLUSH', 'MATTR_VAL_CACHE_SYNC'),
            JOURNAL.replace('err = 0x00000000\n6:', 'err = 0x00000005\n6:'),
            JOURNAL.replace('SUCCESS.', 'FAILED.'),
            JOURNAL.replace('7: 0x00001234: 00 00 20 d4', '7: unrelated event\n8: 0x00001234: 00 00 20 d4'),
        ]
        for bad in mutations:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                installation(bad, 0x1234, '023c084e')

    def test_cache_before_write_refused(self):
        lines = JOURNAL.splitlines()
        lines[3], lines[4] = lines[4], lines[3]
        with self.assertRaises(ValueError): installation('\n'.join(lines),0x1234,'023c084e')

    def test_completed_new_generation_and_later_change(self):
        result=installation(JOURNAL+JOURNAL,0x1234,'023c084e')
        self.assertEqual(result['prior_installation_count'],1)
        with self.assertRaises(ValueError):
            installation(JOURNAL+'MachProcess::DisableBreakpoint ( addr = 0x1234, remove = 1 )',0x1234,'023c084e')

    def test_copy_fallback_and_restore_failure(self):
        rows='''::mach_vm_protect ( task = 0x11, addr = 0x1234, size = 4, set_max = 0, prot = 3 ) err = 0x00000002
::mach_vm_protect ( task = 0x11, addr = 0x1234, size = 4, set_max = 0, prot = 19 ) err = 0x00000000
::mach_vm_protect ( task = 0x11, addr = 0x1234, size = 4, set_max = 0, prot = 5 ) err = 0x00000000'''
        self.assertEqual(len(protection_cycle(rows,0x1234)['rows']),3)
        with self.assertRaises(ValueError):
            protection_cycle(rows.replace('prot = 5 ) err = 0x00000000','prot = 5 ) err = 0x00000002'),0x1234)

class RestorationTests(unittest.TestCase):
    def test_complete_and_incomplete_journal(self):
        label='MachProcess::DisableBreakpoint ( addr = 0x1234, remove = 1 )'
        middle=JOURNAL.splitlines()[1:-1]
        middle[1]=middle[1].replace('02 3c 08 4e','00 00 20 d4')
        middle[-1]=middle[-1].replace('00 00 20 d4','02 3c 08 4e')
        protect=lambda prot: '::mach_vm_protect ( task = 0x11, addr = 0x1234, size = 4, set_max = 0, prot = %d ) err = 0x00000000' % prot
        journal='\n'.join([label]+middle[:2]+[protect(3)]+middle[2:4]+[protect(5)]+middle[4:]+[label+' => success'])
        self.assertEqual(restoration(journal,0x1234,'023c084e')['status'],'RAW_SW_RESTORATION_RECEIPT')
        bads=[journal.rsplit('\n',1)[0], journal.replace('prot = 5 ) err = 0x00000000','prot = 5 ) err = 0x00000002'), journal.replace('02 3c 08 4e','00 00 20 d4'), journal.replace('dataCnt = 4','dataCnt = 8'), journal.replace('MATTR_VAL_CACHE_FLUSH','MATTR_VAL_CACHE_SYNC'),journal+'\n::mach_vm_write ( task = 0x11, addr = 0x1234, dataCnt = 4 ) err = 0x00000000']
        for bad in bads:
            with self.subTest(bad=bad),self.assertRaises(ValueError): restoration(bad,0x1234,'023c084e')

if __name__ == '__main__': unittest.main()
