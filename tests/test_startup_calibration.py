"""Portable behavior checks; no proprietary SDK or AE runtime required by CI."""
import importlib.util
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("calibration_oracle", ROOT / "experiments/startup_calibration/oracle.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)
spec = importlib.util.spec_from_file_location("calibration_png", ROOT / "experiments/startup_calibration/png_frame.py")
png = importlib.util.module_from_spec(spec)
spec.loader.exec_module(png)


def encode_test_png(argb, *, transparent=False):
    """Encode synthetic world bytes into the queue fixture's 64×48 PNG scope."""
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    rows = []
    for y in range(48):
        row = bytearray(b"\0")
        for x in range(64):
            offset = 4 * (y * 64 + x)
            row.extend(argb[offset + 1:offset + 4])
            if transparent:
                row.append(0)
        rows.append(row)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 48, 8, 6 if transparent else 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows)))
            + chunk(b"IEND", b""))


class StartupCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory(prefix="aehl-calibration-tests-")
        cls.binary = Path(cls.folder.name) / "core"
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            cls.folder.cleanup()
            raise RuntimeError("C++ compiler unavailable")
        try:
            subprocess.run([compiler, "-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                str(ROOT / "tests/startup_calibration_core.cpp"), "-o", str(cls.binary)],
                check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        except BaseException:
            cls.folder.cleanup()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_one_shot_opaque_cursor_reentry_partial_failure_and_project_guards(self):
        result = subprocess.run([str(self.binary)], check=True, capture_output=True, timeout=15)
        self.assertEqual(result.stdout, b"CALIBRATION_CORE_CASES=36 PASS; Adobe_calls=0; render=NOT_RUN\n")

    def test_bounded_own_name_projection_cursor_refusals_and_monotonic_schedule(self):
        result = subprocess.run([str(self.binary), "names"], check=True, capture_output=True, timeout=15)
        self.assertEqual(result.stdout, b"NAME_PROJECTION_CASES=17 PASS; Adobe_calls=0; apply=NOT_RUN\n")

    def test_route_selection_requires_exact_owned_names_and_complete_unique_keys(self):
        result = subprocess.run([str(self.binary), "routes"], check=True, capture_output=True, timeout=15)
        self.assertEqual(result.stdout, b"ROUTE_SELECTION_CASES=12 PASS; Adobe_calls=0; apply=NOT_RUN\n")

    def test_actual_color_script_refusals_stop_later_setters_and_hide_raw_errors(self):
        result = subprocess.run(["node", str(ROOT / "tests/startup_color_script.mjs")],
            check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
        self.assertEqual(result.stdout, b"COLOR_SCRIPT_CASES=41 PASS; model-only; Adobe_calls=0\n")

    def test_native_kernel_agrees_with_independent_oracle_and_preserves_padding(self):
        data = subprocess.run([str(self.binary), "pixels"], check=True, capture_output=True, timeout=15).stdout
        result = oracle.compare(data, 19, 11, 0x345678, stride=83)
        self.assertEqual(result["pixel_status"], "PASS")
        for row in range(11):
            self.assertEqual(data[row * 83 + 76:(row + 1) * 83], b"\xA5" * 7)

    def test_ordered_render_pair_rejects_stale_foreign_blank_and_transparent_frames(self):
        output = subprocess.run([str(self.binary), "pair"], check=True, capture_output=True, timeout=15).stdout
        frame_size = 64 * 48 * 4
        self.assertEqual(len(output), 2 * frame_size)
        frame_a, frame_b = output[:frame_size], output[frame_size:]
        seed = 0x345678
        self.assertEqual(frame_a, oracle.expected(64, 48, seed, state="A"))
        self.assertEqual(frame_b, oracle.expected(64, 48, seed, state="B"))
        self.assertNotEqual(frame_a, frame_b)

        png_a, png_b = encode_test_png(frame_a), encode_test_png(frame_b)
        self.assertEqual(png.compare_pair(png_a, png_b, seed, oracle)["pixel_status"], "PASS")
        for label, wrong_b in [
            ("stale A", png_a),
            ("blank", encode_test_png(bytes(frame_size))),
            ("transparent B", encode_test_png(frame_b, transparent=True)),
            ("foreign seed", encode_test_png(oracle.expected(64, 48, seed + 1, state="B"))),
        ]:
            with self.subTest(label=label):
                self.assertEqual(png.compare_pair(png_a, wrong_b, seed, oracle)["pixel_status"], "FAIL")
        with self.assertRaises(ValueError):
            png.compare_pair(png_a, b"", seed, oracle)

    def test_signed_adapter_evidence_requires_both_unique_correct_frames(self):
        seed = 0x345678
        lines = []
        for state, label in [("A", "FRAME_ARGB8_HEX="), ("B", "FRAME_B_ARGB8_HEX=")]:
            pixels = oracle.expected(5, 3, seed, state=state)
            padded = b"".join(pixels[row:row + 20] + b"\xA5" * 12 for row in range(0, 60, 20))
            lines.append(label + padded.hex())
        a, b = lines
        self.assertEqual(len(oracle.check_adapter("\n".join(lines), seed)), 2)
        for evidence in (a, "\n".join([a, b, b]), a + "\nFRAME_B_ARGB8_HEX=" + a.split("=")[1]):
            with self.assertRaises(ValueError):
                oracle.check_adapter(evidence, seed)

    def test_oracle_rejects_wrong_seed_order_corruption_and_alpha(self):
        frame = oracle.expected(5, 3, 0x345678)
        for seed, order in [(0x345679, "ARGB8"), (0x345678, "RGBA8")]:
            self.assertEqual(oracle.compare(frame, 5, 3, seed, order)["pixel_status"], "FAIL")
        for index in (0, 5, len(frame) - 1):
            changed = bytearray(frame); changed[index] ^= 1
            self.assertEqual(oracle.compare(changed, 5, 3, 0x345678)["differing_channels"], 1)

    def test_oracle_rejects_truncation_trailing_bytes_invalid_depth_stride_dimensions(self):
        for data, width, height, seed, order, stride in [
            (b"", 1, 1, 0, "ARGB8", 4), (b"\0" * 5, 1, 1, 0, "ARGB8", 4),
            (b"\0" * 4, 1, 1, 0, "ARGB16", 4), (b"", 0, 1, 0, "ARGB8", 4),
            (b"", 4097, 1, 0, "ARGB8", 4), (b"", 1, 1, -1, "ARGB8", 4),
            (b"", 1, 1, 0x1000000, "ARGB8", 4),
            (b"\0" * 4, 1, 1, 0, "ARGB8", -4), (b"\0" * 4, 1, 1, 0, "ARGB8", 3)]:
            with self.assertRaises(ValueError): oracle.compare(data, width, height, seed, order, stride)


if __name__ == "__main__":
    unittest.main()
