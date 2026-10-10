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


if __name__ == '__main__': unittest.main()
