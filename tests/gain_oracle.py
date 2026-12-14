"""Check synthetic ARGB8 frames from the selected Skeleton and its bridge."""
import hashlib
from pathlib import Path
import sys


def check(text):
    lines = text.splitlines()
    for label, level in [('A', 51), ('B', 153)]:
        prefix = f'FRAME_{label}='
        records = [line[len(prefix):] for line in lines if line.startswith(prefix)]
        if len(records) != 1:
            raise ValueError(f'expected one frame {label}')
        frame = bytes.fromhex(records[0])
        row = bytes((255, level, level, level)) * 64
        if frame != (row + bytes(16)) * 48:
            raise ValueError(f'frame {label} does not match the expected pixels or row padding')
        print(f'frame {label}: {hashlib.sha256(row * 48).hexdigest()}')


if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text())
