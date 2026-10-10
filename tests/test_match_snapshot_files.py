import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1]/'experiments/match_snapshot/prepare.py'
SPEC = importlib.util.spec_from_file_location('match_snapshot_prepare', PATH)
PREP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREP)


def export_image(flags=0, terminal=b'\x00\x74'):
    # Independent tiny fixture: root edge '_f' → regular terminal address0x74.
    trie = b'\x00\x01_f\x00\x06' + bytes([len(terminal)]) + terminal + b'\x00'
    image = PREP.Image.__new__(PREP.Image)
    image.commands = [(0x80000033, 0, 16)]
    import struct
    image.data = struct.pack('<IIII', 0x80000033, 16, 16, len(trie)) + trie
    if flags:
        image.data = image.data[:23] + bytes([flags]) + image.data[24:]
    return image


class MatchSnapshotFilesTests(unittest.TestCase):
    def test_regular_export(self):
        result = export_image().export('_f')
        self.assertEqual((result['flags'], result['address'], result['terminal_raw']),
                         (0, 0x74, '0074'))

    def test_unsupported_export_kinds(self):
        for flags in (1, 2, 4, 8, 16):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                export_image(flags=flags).export('_f')

    def test_missing_symbol(self):
        with self.assertRaises(ValueError):
            export_image().export('_g')

    def test_extra_terminal_payload(self):
        with self.assertRaises(ValueError):
            export_image(terminal=b'\x00\x74\x00').export('_f')

    def test_truncated_trie(self):
        image = export_image()
        image.data = image.data[:-1]
        with self.assertRaises(ValueError):
            image.export('_f')

    def test_duplicate_export_command(self):
        image = export_image()
        image.commands *= 2
        with self.assertRaises(ValueError):
            image.export('_f')


if __name__ == '__main__':
    unittest.main()
