"""Test SDK class policy and inspect real PiPLs without loading guests."""
import unittest

from experiments.marker_bridge import classes, generic
from test_effect_discovery import KIT, SHARED, USER


class ClassPolicy(unittest.TestCase):
    def test_static_contracts(self):
        for pair in ((0, 0), (0x02000440, 0x08800000), (0x02008441, 0x18001408),
                     (0x06008464, 0x08001408), (0, 0x02001400)):
            with self.subTest(pair=pair):
                self.assertIsNone(classes.rejection(*pair))

    def test_rejections(self):
        for flags, flags2, reason in (
            (True, 0, 'INVALID_FLAGS'), (0, 2**32, 'INVALID_FLAGS'),
            (0, 1 << 31, 'RESERVED_BITS'), (1 << 31, 0, 'AUDIO_EFFECT'),
            (1 << 18, 0, 'NO_RENDER'), (1 << 21, 0, 'OBSOLETE'),
            (1 << 23, 0, 'PIPL_OVERRIDE'), (1 << 17, 0, 'TRANSIENT_OUTPUT'),
            (0, 1 << 17, 'AUTOMATIC_WITHOUT_WIDE'), (0, 1 << 21, 'GUID_WITHOUT_SMART'),
            (0, 1 << 24, 'ASYNC_WITHOUT_UI'), (1 << 4, 1 << 27, 'MFR_WITHOUT_FLATTEN'),
            (0, 1 << 28, 'MUTABLE_WITHOUT_MFR'), (0, 1 << 12, 'FLOAT_WITHOUT_SMART'),
            (0, 1 << 25, 'GPU_WITHOUT_SMART'), (0, (1 << 25) | (1 << 10), 'GPU_WITHOUT_FLOAT'),
            (0, 1 << 29, 'DIRECTX_WITHOUT_GPU'),
        ):
            with self.subTest(reason=reason):
                self.assertEqual(classes.rejection(flags, flags2), reason)

    def test_real_pipl_only(self):
        cases = (
            (KIT, 0x02000440, 0x08800000),
            (USER / 'RSMB6AE/RSMB64.plugin', 0x06400013, 0x08b21489),
            (SHARED / 'Twixtor8AE/TwixtorAE64.plugin', 0x06400013, 0x08b01489),
            (SHARED / 'BorisFX/Sapphire Plug-ins/Sapphire Lighting/S_Glow.plugin', 0x02008254, 0x08f0148f),
            (SHARED / 'RGSGrowBounds.plugin', 0x02008441, 0x18001408),
            (SHARED / 'GridWarp.plugin', 0x06008464, 0x08001408),
        )
        available = [(path, flags, flags2) for path, flags, flags2 in cases if path.is_dir()]
        if not available:
            self.skipTest('Optional macOS plug-in fixtures unavailable')
        for path, flags, flags2 in available:
            with self.subTest(bundle=path.name):
                guest = generic.inspect_bundle(path)
                self.assertEqual((guest['flags'], guest['flags2']), (flags, flags2))
                self.assertIsNone(classes.rejection(flags, flags2))
                self.assertEqual(guest['runtime'], 'NOT_RUN')
