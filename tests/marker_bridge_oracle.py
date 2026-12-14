"""Verify bridge fixture frames using the independent marker oracle."""
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/startup_calibration"))
from oracle import compare


def check(output, seed=0x7666FB):
    records = output.splitlines()
    if records.count(f"SEED={seed}") != 1:
        raise ValueError("incorrect seed")
    for state in ("A", "B"):
        prefix = f"FRAME_{state}="
        frames = [line[len(prefix):] for line in records if line.startswith(prefix)]
        if len(frames) != 1:
            raise ValueError(f"expected one bridge frame {state}")
        result = compare(bytes.fromhex(frames[0]), 64, 48, seed, stride=272, state=state)
        if result["pixel_status"] != "PASS":
            raise ValueError(f"bridge frame {state} differs from the oracle")
        print(f"frame {state}: {result['packed_sha256']}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: marker_bridge_oracle.py output [decimal-seed]")
    check(Path(sys.argv[1]).read_text(), *[int(value) for value in sys.argv[2:]])
