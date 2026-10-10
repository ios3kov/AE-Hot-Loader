"""Scalar-only scope does not confer ownership or live lineage."""
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experiments/ordinary_discovery'))
import collect_module_scalar_sites as scalar


class ModuleScalarSiteTests(unittest.TestCase):
    def test_equal_addresses_and_null_results_never_establish_lineage(self):
        for value in (0, 12345):
            row = scalar.project('provider-store-after', {'x19': value, 'x0': value})
            self.assertEqual(row['status'], 'UNATTRIBUTED_SNAPSHOT')
            self.assertEqual(row['lineage'], 'UNKNOWN')
            self.assertEqual(row['object_generation'], 'UNKNOWN')

    def test_extra_fields_cannot_expand_capture(self):
        for extra in ('match_name', 'payload', 'memory', 'x1'):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, 'scope'):
                scalar.project('provider-store-after', {'x19': 1, 'x0': 2, extra: 3})

    def test_invalid_scalar_rejected(self):
        for value in (True, -1, 2**64, '123', None, b'123'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'unsigned scalar'):
                scalar.project('provider-store-after', {'x19': 1, 'x0': value})

    def test_unknown_site_missing_register_and_mutation(self):
        with self.assertRaises(ValueError):
            scalar.project('caller-selected-address', {})
        with self.assertRaises(ValueError):
            scalar.project('provider-store-after', {'x19': 1})
        source = {'x19': 1, 'x0': 2}
        row = scalar.project('provider-store-after', source)
        source['x0'] = 99
        self.assertEqual(row['registers']['x0'], 2)

    def test_dirty_source_refuses_before_image_or_output(self):
        with mock.patch.object(scalar.abi, 'source_identity', side_effect=ValueError('dirty')), \
                mock.patch.object(scalar, 'Image') as image, \
                mock.patch.object(scalar.tempfile, 'mkdtemp') as folder:
            with self.assertRaisesRegex(ValueError, 'dirty'):
                scalar.collect()
            image.assert_not_called()
            folder.assert_not_called()
