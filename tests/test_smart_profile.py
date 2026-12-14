"""Offline admission checks for one Smart Render shell and distinct guest PiPLs."""
from pathlib import Path
import tempfile
import unittest

from experiments.marker_bridge import generic


PROFILES = (
    (0x06400013, 0x08B21489),
    (0x06400013, 0x08BA1489),
)
REFUSED = (
    (0x06408257, 0x08B8148F),  # Previous experimental shell
    (0x02000440, 0x08800000),  # Simplest
    (0x02400010, 0x08B01489),  # Vectors
    (0x06400013, 0x08B01489),
    (0x02008254, 0x08F0148F),
)


class SmartProfile(unittest.TestCase):
    def test_capabilities_and_unsupported_bits(self):
        for pair in PROFILES:
            self.assertTrue(generic.compatible(*pair))
            for word in range(2):
                for bit in range(32):
                    changed = list(pair)
                    changed[word] ^= 1 << bit
                    with self.subTest(pair=pair, word=word, bit=bit):
                        self.assertIs(generic.compatible(*changed), word == 1 and bit == 19)
                for invalid in (True, -1, str(pair[word]), float(pair[word]), 2**32 + pair[word]):
                    changed = list(pair)
                    changed[word] = invalid
                    self.assertFalse(generic.compatible(*changed))
        for pair in REFUSED:
            self.assertFalse(generic.compatible(*pair))

    def test_single_shell_multiple_descriptors_preserve_guest_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory).resolve()
            profile = generic.prepare_runtime(out, 'universal', False)
            self.assertEqual((profile['generic_flags'], profile['generic_flags2']), PROFILES[1])
            header = (out / 'GenericConfig.hpp').read_text()
            self.assertIn('generic_sdk_param_count = -1;', header)
            self.assertIn('generic_parameter_count = -1;', header)
            source = out.parent / 'Example.plugin'
            bundle = out / 'private' / source.name
            image = 'Contents/MacOS/Example'
            guest = dict(entry='Example', sha256='a' * 64, uuid='b' * 32, version='1', match='Example',
                         name='Example', eVER=1, files={image: 'a' * 64}, bundle=str(bundle), module=str(bundle / image))
            record = dict(profile, build_id='d' * 40 + ':' + 'e' * 32, token='f' * 32, run_id='e' * 32,
                          generic_source=str(source), generic_guest=guest, match_name='Slot')
            observed = dict(pid=1, start='23.42')
            for flags, flags2 in PROFILES:
                with self.subTest(flags=flags, flags2=flags2):
                    guest.update(flags=flags, flags2=flags2)
                    lines = generic.descriptor(record, observed, 123).decode().splitlines()
                    self.assertEqual(lines[14:16], [str(flags), str(flags2)])
            for flags, flags2 in REFUSED:
                with self.subTest(flags=flags, flags2=flags2), self.assertRaises(ValueError):
                    guest.update(flags=flags, flags2=flags2)
                    generic.descriptor(record, observed, 123)
            guest.update(flags=PROFILES[0][0], flags2=PROFILES[0][1])
            guest['flags2'] |= 1 << 25  # Unsupported GPU path.
            with self.assertRaises(ValueError):
                generic.descriptor(record, observed, 123)
            guest.update(flags=PROFILES[0][0], flags2=PROFILES[0][1])
            with self.assertRaises(ValueError):
                generic.descriptor(dict(record, generic_flags2=guest['flags2']), observed, 123)
            # Existing exact profiles must not inherit broader admission.
            flags, flags2 = generic.CLASSES['motion']
            guest['flags2'] |= 1 << 19
            with self.assertRaises(ValueError):
                generic.descriptor(dict(record, generic='motion', generic_flags=flags,
                                        generic_flags2=flags2), observed, 123)
