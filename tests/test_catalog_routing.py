"""Exact class routing, refusal and lifecycle without loading a guest."""
import json
from pathlib import Path
import tempfile
import unittest

from experiments.marker_bridge import generic
from test_simplest_project import LAUNCHER


class ClassRouting(unittest.TestCase):
    def test_catalog_uses_exact_contracts(self):
        rows = generic.load_catalog()
        record = dict(class_catalog=rows)
        for i, (first, second) in enumerate(generic.catalog_pairs(record)):
            self.assertEqual(generic.slot_index(first, second, record), i)
        self.assertEqual(generic.slot_index(0x06400013, 0x08B21489, record), 0)
        self.assertGreater(generic.slot_index(0x02000000, 0, record), 2)
        self.assertGreater(generic.slot_index(0x02000440, 0x08800000, record), 2)
        with self.assertRaisesRegex(ValueError, 'AUDIO_EFFECT'):
            generic.slot_index(0x80000000, 0, record)
        with self.assertRaisesRegex(ValueError, 'CLASS_NOT_INSTALLED'):
            generic.slot_index(1, 0, record)

    def test_reject_substitution_and_duplicates(self):
        rows = generic.load_catalog()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder).resolve() / 'classes.json'
            for bad in (rows + [rows[-1]], rows[::-1], rows + [[True, 0]],
                        rows + [[0x06400013, 0x08B21489]], rows + [[0x80000000, 0]]):
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    generic.load_catalog(path)

    def test_legacy_dispatch_requires_no_smart_callbacks(self):
        data = (b'AEHL-GENERIC-DISPATCH-1\nbuild=b\nquery_enter=0\nquery_exit=0\nquery_error=0\n'
                b'pre_enter=0\npre_exit=0\npre_error=0\nstage=NONE\nerror=0\n')
        check = LAUNCHER.reference.verify_dispatch
        final = {'pre_renders': '0'}
        self.assertEqual(check('b', final, data, pick=True, legacy=True)['stage'], 'NONE')
        with self.assertRaises(ValueError):
            check('b', final, data, pick=True)
        with self.assertRaises(ValueError):
            check('b', final, data.replace(b'NONE', b'PRE_EXIT'), pick=True, legacy=True)
