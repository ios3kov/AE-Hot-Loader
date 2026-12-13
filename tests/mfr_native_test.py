"""Explicit native test against the SDK named by AEHL_MFR_TEST_SDK."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_agent_requests import rust_compiler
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

    def test_depth_changes_only_after_the_native_and_script_blank_guards(self):
        sdk = Path(os.environ['AEHL_MFR_TEST_SDK']).resolve(strict=True) / 'Headers'
        sanitizer = os.environ.get('AEHL_MFR_TEST_SANITIZER', 'address,undefined')
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-fixture-') as directory:
            executable = Path(directory) / 'mfr_fixture'
            subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra',
                            '-Werror', '-fsanitize=' + sanitizer,
                            '-I' + str(sdk), '-I' + str(sdk / 'SP'), f'-DAEHL_MFR_BUILD="{BUILD}"',
                            '-DAEHL_MFR_OUT="/owned/frames"', str(ROOT / 'tests/mfr_fixture_native.cpp'),
                            '-o', str(executable)], check=True, timeout=45)
            subprocess.run([str(executable)], check=True, timeout=20)
            script = subprocess.check_output([str(executable), '--emit-blank-script'], timeout=20)
            subprocess.run(['node', str(ROOT / 'tests/mfr_fixture_script.cjs')], input=script,
                           check=True, timeout=10)

    def test_bounded_sdk_script_results_release_both_handles_and_suites(self):
        sdk = Path(os.environ['AEHL_MFR_TEST_SDK']).resolve(strict=True) / 'Headers'
        sanitizer = os.environ.get('AEHL_MFR_TEST_SANITIZER', 'address,undefined')
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-script-') as directory:
            executable = Path(directory) / 'mfr_script'
            subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra',
                            '-Werror', '-fsanitize=' + sanitizer, '-I' + str(sdk), '-I' + str(sdk / 'SP'),
                            str(ROOT / 'tests/mfr_script_native.cpp'), '-o', str(executable)],
                           check=True, timeout=45)
            subprocess.run([str(executable)], check=True, timeout=20)

    def test_recovery_cancels_reserved_readers_before_a_single_fresh_arm(self):
        sdk = Path(os.environ['AEHL_MFR_TEST_SDK']).resolve(strict=True) / 'Headers'
        sanitizer = os.environ.get('AEHL_MFR_TEST_SANITIZER', 'address,undefined')
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-recovery-') as directory:
            root = Path(directory).resolve()
            anchor, executable = root / 'anchor.dylib', root / 'mfr_recovery'
            subprocess.run(['/usr/bin/clang++', '-arch', 'arm64', '-dynamiclib',
                            '-x', 'c++', '-', '-o', str(anchor)],
                           input=b'extern "C" void AEHLMfrAnchor() {}', check=True, timeout=45)
            subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra',
                            '-Werror', '-fsanitize=' + sanitizer, '-I' + str(sdk), '-I' + str(sdk / 'SP'),
                            f'-DAEHL_MFR_BUILD="{BUILD}"', f'-DAEHL_MFR_AGENT="{anchor}"',
                            '-DAEHL_MFR_RECOVERY=1', str(ROOT / 'tests/mfr_recovery_native.cpp'),
                            str(ROOT / 'experiments/addressed_agent/MfrEffect.cpp'), '-o', str(executable)],
                           check=True, timeout=45)
            subprocess.run([str(executable)], check=True, timeout=20)

    def test_recovery_bridge_never_replays_an_unknown_or_consumed_attempt(self):
        with tempfile.TemporaryDirectory(prefix="aehl-mfr-recovery-bridge-") as folder:
            root = Path(folder).resolve()
            binary, control = root / "bridge", root / "control"
            for profile in ([], ["--cfg", "aehl_mfr_lease"]):
                subprocess.run([rust_compiler(), "--edition=2024", "-D", "warnings", *profile,
                                "tests/mfr_recovery_state.rs", "-o", str(binary)],
                               check=True, cwd=ROOT, timeout=60,
                               env={**os.environ, "AEHL_MFR_CONTROL": str(control), "AEHL_MFR_RECOVERY": "1"})
                for mode in ("valid", "early-b", "linked-a", "stale-a", "failure-a", "failure-b",
                             "publication-conflict", "pending-conflict", "stale-b", "expired-b", "changed-receipt",
                             "owner-loss", "changed-permit-a", "linked-b", "conflict-b", "pending-b"):
                    with self.subTest(lease=bool(profile), mode=mode):
                        control.mkdir(mode=0o700)
                        try:
                            subprocess.run([str(binary), mode], check=True, timeout=8)
                        finally:
                            shutil.rmtree(control)

    def test_reader_lease_holds_only_an_exact_already_loaded_macho_bundle(self):
        sanitizer = os.environ.get("AEHL_MFR_TEST_SANITIZER", "address,undefined")
        with tempfile.TemporaryDirectory(prefix="aehl-mfr-reader-lease-") as folder:
            root = Path(folder).resolve()
            reader, foreign, incomplete = (root / name for name in ("reader", "foreign", "incomplete"))
            alias, absent, binary = (root / name for name in ("alias", "absent", "lease_test"))
            for path, code in (
                (reader, b"int EffectMain(void){return 796;} int PluginDataEntryFunction2(void){return 101;}"),
                (foreign, b"int EffectMain(void){return 42;} int PluginDataEntryFunction2(void){return 21;}"),
                (incomplete, b"int EffectMain(void){return 1;}"),
            ):
                subprocess.run(["/usr/bin/clang", "-arch", "arm64", "-bundle", "-x", "c", "-",
                                "-o", str(path)], input=code, check=True, timeout=45)
            alias.symlink_to(reader)
            subprocess.run(["/usr/bin/clang++", "-std=c++17", "-arch", "arm64", "-Wall", "-Wextra",
                            "-Werror", "-fsanitize=" + sanitizer,
                            str(ROOT / "tests/mfr_reader_lease_native.cpp"),
                            "-o", str(binary)], check=True, timeout=45)
            subprocess.run([str(binary), str(reader), str(foreign), str(alias), str(absent), str(incomplete)],
                           check=True, timeout=20)


if __name__ == '__main__':
    unittest.main()
