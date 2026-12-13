"""Explicit native test against the SDK named by AEHL_MFR_TEST_SDK."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_mfr_reference import BUILD, ROOT, independent_pixels


class MFRNativeTests(unittest.TestCase):
    def test_effect_callbacks_and_pixels_on_public_sdk(self):
        self.assertEqual(sys.platform, 'darwin')
        sdk = Path(os.environ['AEHL_MFR_TEST_SDK']).resolve(strict=True) / 'Headers'
        address = os.environ.get('AEHL_MFR_TEST_SANITIZER', 'address,undefined')
        self.assertIn(address, ('address,undefined', 'thread'))
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-native-') as directory:
            root = Path(directory).resolve()
            anchor, executable = root / 'anchor.dylib', root / 'mfr_native'
            subprocess.run(['/usr/bin/clang++', '-arch', 'arm64', '-dynamiclib',
                            '-x', 'c++', '-', '-o', str(anchor)],
                           input=b'extern "C" void AEHLMfrAnchor() {}', check=True, timeout=45)
            subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra',
                            '-Werror', '-Wno-deprecated-declarations', '-fsanitize=' + address,
                            '-I' + str(sdk), '-I' + str(sdk / 'SP'), f'-DAEHL_MFR_BUILD="{BUILD}"',
                            f'-DAEHL_MFR_AGENT="{anchor}"', str(ROOT / 'tests/mfr_native.cpp'),
                            str(ROOT / 'experiments/addressed_agent/MfrEffect.cpp'), '-o', str(executable)],
                           check=True, timeout=45)
            result = subprocess.run([str(executable)], check=True, capture_output=True, timeout=20)
            self.assertEqual(result.stderr, b'')
            self.assertEqual(len(result.stdout.splitlines()), 2)
            for expected_frame, row in zip((1, 23), result.stdout.decode('ascii').splitlines()):
                frame, seed, pixels = row.split()
                self.assertEqual(int(frame), expected_frame)
                expected_seed, expected_rgba = independent_pixels(BUILD, expected_frame, b'startend')
                self.assertEqual(int(seed), expected_seed)
                self.assertEqual(bytes.fromhex(pixels), expected_rgba)


if __name__ == '__main__':
    unittest.main()
