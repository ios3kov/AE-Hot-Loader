"""Bounded owned-fixture validation. No Adobe launch, installation or debugger API."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)  # Preserve previous evidence.
results = []


def run(args):
    done = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=60)
    results.append(dict(argv=args, status=done.returncode, stdout=done.stdout, stderr=done.stderr))
    if done.returncode:
        (OUT / "failure.json").write_text(json.dumps(results, indent=2))
        raise RuntimeError("owned validation command failed")
    return done.stdout


options = ["xcrun", "clang++", "-std=c++17", "-O1", "-g", "-fno-omit-frame-pointer",
           "-Wall", "-Wextra", "-Werror", "-pthread"]
for name, flags in [("control", []), ("control-asan", ["-fsanitize=address,undefined"])]:
    run(options + flags + ["tests/invoke_gate.cpp", "-o", str(OUT / name)])
    assert run([str(OUT / name)]).strip() == "PASS_OWNED_INVOKE_GATE_17_CASES"
run(options + ["tests/startup_recorded_match.cpp", "-o", str(OUT / "recorded-match")])
run([str(OUT / "recorded-match")])
run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_startup_match_receipt.py"])
run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_match_snapshot_receipt.py"])
disassembly = run(["xcrun", "llvm-objdump", "--disassemble", "--demangle", str(OUT / "control")])
(OUT / "disassembly.txt").write_text(disassembly)
lines = disassembly.splitlines()
start = next(i for i, line in enumerate(lines) if line.startswith("000000") and "invoke_gate::Invoke<" in line)
end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("000000"))
body = lines[start:end]
instructions = []
for line in body[1:]:
    match = re.match(r"([0-9a-f]+): ([0-9a-f]{8})\s+(.+)", line)
    if match:
        instructions.append(dict(address=int(match[1], 16), word=match[2], assembly=match[3]))
assert instructions[0]["word"] == "d10243ff"  # SUB SP, SP, 0x90
assert instructions[4]["word"] == "a9087bfd"  # saved FP/LR at SP+0x80
assert instructions[5]["word"] == "910203fd"  # FP=SP+0x80
assert any(row["word"] == "aa0303f5" for row in instructions)  # captured function -> x21
assert any(row["word"] == "a90377f4" for row in instructions)  # output and FP into anchor
assert any(row["word"] == "f90023e8" for row in instructions)  # SP into anchor
calls = [row for row in instructions if row["word"] == "d63f02a0"]  # BLR x21
assert len(calls) == 1
identity = run(["xcrun", "dwarfdump", "--uuid", str(OUT / "control")]).strip()
paths = [ROOT / "experiments/startup_calibration/InvokeGate.hpp", ROOT / "tests/invoke_gate.cpp",
         Path(__file__).resolve(), OUT / "control", OUT / "control-asan"]
manifest = dict(schema=1, scope="OWNED_FIXTURE_ONLY_NOT_AE_ADMITTED",
                parent_head=run(["git", "rev-parse", "HEAD"]).strip(),
                source_sha256={str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):
                               hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                control_uuid=identity, entry=instructions[0]["address"], frame_size=0x90, fp_from_sp=0x80,
                typed_call=calls[0]["address"], continuation=calls[0]["address"] + 4,
                instructions=instructions, checks=results,
                full_AE_chain="NOT_REBUILT_NOT_ADMITTED", hardware_activation="UNKNOWN")
(OUT / "verification.json").write_text(json.dumps(manifest, indent=2) + "\n")
print("PASS_OWNED_GATE_AND_REGRESSION; exact fixture frame saved; AE NOT RUN")
