import importlib.util
from pathlib import Path
import unittest

FILE = Path(__file__).resolve().parents[1]/'experiments/ordinary_discovery/scalar_step.py'
spec = importlib.util.spec_from_file_location('scalar_step', FILE)
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)


class ScalarEdges(unittest.TestCase):
    def test_null_branch_skips_atomic(self):
        pc = 0; seen = []
        while pc != 28:
            seen.append(pc); pc = module.successor('flt', pc, {'x8': 0})
        self.assertEqual(seen, [0, 4, 20, 24])

    def test_nonnull_branch_includes_atomic(self):
        pc = 0; seen = []
        while pc != 28:
            seen.append(pc); pc = module.successor('flt', pc, {'x8': 0x100000000})
        self.assertEqual(seen, [0, 4, 8, 12, 16, 20, 24])

    def test_wrong_pc_and_unavailable_branch_refuse(self):
        for role, offset, regs in [('flt', 28, {}), ('plug', 8, {}), ('bad', 0, {}),
                                   ('flt', 4, {}), ('flt', 4, {'x8': True}), ('flt', 4, {'x8': -1})]:
            with self.assertRaises(ValueError): module.successor(role, offset, regs)

    def test_plug_store_edges(self):
        self.assertEqual(module.successor('plug', 0, {}), 4)
        self.assertEqual(module.successor('plug', 4, {}), 8)

    def test_replay_wrong_edge_and_register_mutation_refuse(self):
        regs = {r: 0 for r in module.REGS}
        module.verify_edge('plug', 4, 8, regs, regs)
        for pc, post in [(4, regs), (8, dict(regs, x0=1))]:
            with self.assertRaises(ValueError): module.verify_edge('plug', 4, pc, regs, post)

    def test_ldadd_output_width(self):
        pre = {r: 0 for r in module.REGS}; post = dict(pre, x10=41)
        module.verify_edge('flt', 16, 20, pre, post)
        with self.assertRaises(ValueError): module.verify_edge('flt', 16, 20, pre, dict(post, x10=2**32))

    def test_protocol_refuses_default_continue_wrong_thread_and_two_steps(self):
        good = 'send packet: $vCont;s:7#00'
        self.assertEqual(module.step_packets(good, 7)['resume'], 'vCont;s:7')
        for bad in ['send packet: $vCont;s:8#00', 'send packet: $vCont;s:7;c#00', good + good, '']:
            with self.assertRaises(ValueError): module.step_packets(bad, 7)

    def test_memory_activity_remains_visible(self):
        text = 'send packet: $vCont;s:7#00\nsend packet: $x1234,4#00\nread packet: $T05memory:1234=abcd;#00'
        result = module.step_packets(text, 7)
        self.assertEqual(result['memory_requests'], 1)
        self.assertEqual(result['unsolicited_memory'], 1)


if __name__ == '__main__': unittest.main()
