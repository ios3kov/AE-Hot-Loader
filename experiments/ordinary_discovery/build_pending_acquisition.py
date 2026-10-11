#!/usr/bin/env python3
"""Build and exercise only injected blocking acquisition operations.

No AE, debugger, task-right acquisition, dialog, install or signing mutation.
The existing NativeMachOperations is linked solely to verify its inert guard.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path("experiments/ordinary_discovery")
SOURCES = (
    SOURCE / "PendingAcquisition.hpp",
    SOURCE / "build_pending_acquisition.py",
    Path("tests/pending_acquisition.cpp"),
    SOURCE / "TaskControlSupervisor.hpp",
    SOURCE / "NativeTaskControl.hpp",
    SOURCE / "NativeTaskControl.cpp",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise SystemExit("BLOCKED: exact preparation build requires macOS arm64")
    directory = ROOT / "build-ae-hot-loader"
    directory.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="pending-acquisition-", dir=directory))
    commands: list[dict] = []

    def command(args: list[str]) -> str:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=90)
        commands.append({"argv": args, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (output / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode != 0:
            raise RuntimeError(f"check failed; retained receipts: {output / 'commands.json'}")
        return result.stdout

    baseline = command(["git", "rev-parse", "HEAD"]).strip()
    dirty = command(["git", "status", "--porcelain"])
    compiler = command(["xcrun", "--find", "clang++"]).strip()
    version = command([compiler, "--version"])
    sdk = command(["xcrun", "--show-sdk-path"]).strip()
    pins = [{"path": str(path), "sha256": digest(ROOT / path)} for path in SOURCES]
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra",
             "-Wpedantic", "-Werror", "-isysroot", sdk]
    native = str(SOURCE / "NativeTaskControl.cpp")
    artifacts = []
    expected = None
    for kind, extra in (
        ("plain", []),
        ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
        ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"]),
    ):
        binary = output / ("pending-acquisition-tests-" + kind)
        command([compiler, *flags, *extra, "tests/pending_acquisition.cpp", native, "-o", str(binary)])
        tests = [json.loads(line) for line in command([str(binary)]).splitlines()]
        if len(tests) != 21 or any(t.get("result") != "PASS" for t in tests):
            raise RuntimeError("incomplete preparation test receipt")
        if expected is None:
            expected = tests
        elif tests != expected:
            raise RuntimeError("instrumented test scope differs")
        (output / (kind + "-tests.json")).write_text(json.dumps(tests, indent=2) + "\n")
        artifacts.append({"path": str(binary), "sha256": digest(binary), "kind": kind,
                          "uuid": command(["xcrun", "dwarfdump", "--uuid", str(binary)]),
                          "test_count": len(tests), "result": "PASS_EXERCISED_OFFLINE_PATHS"})
    current = [{"path": str(path), "sha256": digest(ROOT / path)} for path in SOURCES]
    if pins != current:
        raise RuntimeError("candidate source changed during verification")
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": baseline, "dirty_state_before_build": dirty,
        "scope": "OFFLINE_BLOCKING_ACQUISITION_OWNER", "source_pins": pins,
        "compiler": compiler, "compiler_version": version, "flags": flags,
        "artifacts": artifacts, "native_tests": expected,
        "OS": platform.platform(), "sdk": sdk,
        "AE_allowed": False, "runtime_allowed": False, "approval_consumed": False,
        "native_acquisition": "NOT_RUN", "authorization_dialog": "NOT_RUN",
        "actual_child_lifecycle": "NOT_IMPLEMENTED", "actual_final_reap": "NOT_RUN",
        "bounded_pending_shutdown": "NOT_ESTABLISHED",
    }
    (output / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS_OFFLINE_PENDING_OWNER", "tests": 21,
                      "receipt": str(output / "build-receipt.json"), "AE_allowed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
