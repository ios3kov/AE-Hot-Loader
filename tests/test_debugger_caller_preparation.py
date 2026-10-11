"""Exact signing-scope checks; no signing or native operation in these tests."""
import importlib.util
from pathlib import Path
import plistlib
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "debugger_caller_builder", ROOT / "experiments/ordinary_discovery/build_debugger_caller.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class ExactEntitlementScope(unittest.TestCase):
    def test_true_and_false_remain_distinct(self):
        true = plistlib.dumps({builder.KEY: True})
        false = plistlib.dumps({builder.KEY: False})
        self.assertTrue(builder.exact_entitlements(true, True))
        self.assertTrue(builder.exact_entitlements(false, False))
        self.assertFalse(builder.exact_entitlements(true, False))
        self.assertFalse(builder.exact_entitlements(false, True))

    def test_integer_one_is_not_boolean_entitlement(self):
        self.assertFalse(builder.exact_entitlements(plistlib.dumps({builder.KEY: 1}), True))

    def test_string_true_is_not_boolean_entitlement(self):
        self.assertFalse(builder.exact_entitlements(plistlib.dumps({builder.KEY: "true"}), True))

    def test_extra_capability_is_rejected(self):
        blob = plistlib.dumps({builder.KEY: True, "com.apple.security.cs.allow-jit": True})
        self.assertFalse(builder.exact_entitlements(blob, True))

    def test_empty_or_non_dictionary_is_rejected(self):
        for value in ({}, [True], True):
            with self.subTest(value=value):
                self.assertFalse(builder.exact_entitlements(plistlib.dumps(value), True))

    def test_retained_source_has_only_debugger_boolean(self):
        source = ROOT / "experiments/ordinary_discovery/debugger_caller.entitlements"
        self.assertTrue(builder.exact_entitlements(source.read_bytes(), True))


if __name__ == "__main__":
    unittest.main()
