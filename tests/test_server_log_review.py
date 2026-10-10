import unittest
from experiments.ordinary_discovery.server_log_review import review


class ServerLogReview(unittest.TestCase):
    def test_ok_alone_does_not_certify_hardware(self):
        r = review('getpkt: $Z1,1234,4#00\nputpkt: $OK#00')
        self.assertEqual(r['hardware_enable_calls'], 0)
        self.assertEqual(r['physical_restoration'], 'UNKNOWN')

    def test_successful_backend_is_only_inventory(self):
        r = review('getpkt: $Z1,1234,4#00\nEnableHardwareBreakpoint(addr = 0x1234, size = 4)\n'
                   'EnableHardwareBreakpoint() SetDBGState() => 0x00000000.\nputpkt: $OK#00')
        self.assertEqual(r['zero_set_debug_state'], 1)
        self.assertEqual(r['all_target_threads'], 'UNKNOWN')

    def test_failure_is_not_lost(self):
        r = review('getpkt: $Z1,1234,4#00\nEnableHardwareBreakpoint(addr = 0x1234, size = 4)\n'
                   'EnableHardwareBreakpoint() SetDBGState() => 0x00000005.\nputpkt: $OK#00')
        self.assertEqual(r['nonzero_set_debug_state'], 1)
        self.assertEqual(r['zero_set_debug_state'], 0)

    def test_batch_and_remove_remain_ordered(self):
        r = review('getpkt: $jMultiBreakpoint:{"breakpoint_requests":["z1,1234,4","Z0,4567,4"]}#00\n'
                   'putpkt: $["OK","OK"]#00\ngetpkt: $Z1,1234,4#00')
        self.assertEqual(r['operations'][0]['requested_operations'], ['z1,1234,4', 'Z0,4567,4'])
        self.assertEqual(r['explicit_software_requests'], 1)
        self.assertEqual(r['operations'][1]['responses'], [])

    def test_next_request_cannot_supply_previous_success(self):
        r = review('getpkt: $Z1,1234,4#00\ngetpkt: $Z1,4567,4#00\n'
                   'EnableHardwareBreakpoint(addr = 0x4567, size = 4)\n'
                   'EnableHardwareBreakpoint() SetDBGState() => 0x00000000.')
        self.assertEqual(r['operations'][0]['backend'], [])
        self.assertEqual(r['operations'][1]['backend'][0]['address'], 0x4567)

    def test_non_ascii_packet_bytes_do_not_hide_operations(self):
        r = review(b'getpkt: $Z1,1234,4#00\nnoise: \xf9\nputpkt: $OK#00'.decode('latin-1'))
        self.assertEqual(r['operations'][0]['requested_operations'], ['Z1,1234,4'])

    def test_budget_refuses(self):
        with self.assertRaises(ValueError): review('a' * (16 * 1024 * 1024 + 1))


if __name__ == '__main__': unittest.main()
