#!/usr/bin/env python3
"""Build and check an owned native child; acquisition and clock remain injected.

No AE, debugger, task APIs, signing mutation or forced termination. Native runs
must use the authorized environment supporting child metadata/thread execution.
Inspection timeout means failure plus cooperative fake-only drain, never kill.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import tempfile

from check_native_child_fixture import run_checks

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path("experiments/ordinary_discovery")
SOURCES = tuple(SOURCE / name for name in (
    "native_child_fixture.cpp", "check_native_child_fixture.py", "build_native_child_fixture.py",
    "PendingAcquisition.hpp", "TaskControlSupervisor.hpp",
))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise SystemExit("BLOCKED: owned fixture requires macOS arm64")
    output = Path(tempfile.mkdtemp(prefix="native-child-fixture-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(output)}), flush=True)
    commands = []

    def command(args: list[str]) -> str:
        # Only compiler/read-only tools here. Never timeout-kill a native fixture.
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=90)
        commands.append({"argv": args, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (output / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode != 0:
            raise RuntimeError(f"tool failed; receipts: {output}")
        return result.stdout

    baseline = command(["git", "rev-parse", "HEAD"]).strip()
    dirty = command(["git", "status", "--porcelain"])
    compiler = command(["xcrun", "--find", "clang++"]).strip()
    version = command([compiler, "--version"])
    sdk = Path(command(["xcrun", "--show-sdk-path"]).strip())
    headers = [sdk / "usr/include" / p for p in (
        "spawn.h", "sys/spawn.h", "sys/wait.h", "sys/signal.h", "libproc.h", "sys/resource.h",
    )]
    pins = [{"path": str(p), "sha256": digest(ROOT / p)} for p in SOURCES]
    prior_review = ROOT / "docs/research/pending_acquisition_owner_review.json"
    preserved = json.loads(prior_review.read_text())["preserved_pins"]
    # Protect all 37 historical anchors plus the completed pending-owner sources.
    for name in ("PendingAcquisition.hpp", "build_pending_acquisition.py"):
        p = SOURCE / name
        preserved.append({"path": str(p), "sha256": digest(ROOT / p)})
    def verify_preserved() -> None:
        for row in preserved:
            if digest(ROOT / row["path"]) != row["sha256"]:
                raise RuntimeError(f"protected anchor changed: {row['path']}")
    verify_preserved()
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra",
             "-Wpedantic", "-Werror", "-isysroot", str(sdk)]
    artifacts = []
    forbidden = {"_task_for_pid", "_task_terminate", "_mach_port_deallocate", "_kill", "_ptrace",
                 "_thread_set_exception_ports", "_thread_swap_exception_ports"}
    for kind, extra in (
        ("plain", []),
        ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
        ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"]),
    ):
        binary = output / ("aehl-native-child-fixture-" + kind)
        command([compiler, *flags, *extra, str(SOURCE / "native_child_fixture.cpp"), "-o", str(binary)])
        binary_digest = digest(binary)
        imports = command(["nm", "-u", str(binary)])
        if forbidden.intersection(imports.split()):
            raise RuntimeError("forbidden direct native import in fixture")
        case_dir = output / kind
        case_dir.mkdir()
        tests = run_checks(binary, case_dir)  # no external timeout/kill wrapper
        if len(tests) != 8 or digest(binary) != binary_digest:
            raise RuntimeError("test coverage or binary continuity failed")
        artifacts.append({"path": str(binary), "sha256": binary_digest, "kind": kind,
                          "uuid": command(["xcrun", "dwarfdump", "--uuid", str(binary)]),
                          "tests": tests, "direct_forbidden_imports": []})
    verify_preserved()
    if pins != [{"path": str(p), "sha256": digest(ROOT / p)} for p in SOURCES]:
        raise RuntimeError("candidate sources changed during verification")
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": baseline, "dirty_state_before_build": dirty,
        "scope": "OWNED_NATIVE_CHILD_WITH_INJECTED_ACQUISITION", "source_pins": pins,
        "compiler": compiler, "compiler_version": version, "flags": flags,
        "OS": platform.platform(), "sdk": str(sdk),
        "sdk_headers": [{"path": str(p), "sha256": digest(p)} for p in headers],
        "preserved_pins": preserved, "artifacts": artifacts,
        "AE_allowed": False, "runtime_allowed": False, "approval_consumed": False,
        "native_acquisition": "NOT_RUN", "authorization_dialog": "NOT_RUN",
        "actual_owned_child_lifecycle": "PASS_EXERCISED_PATHS",
        "actual_final_reap": "PASS_EXACT_CHILD_EXIT_37_AFTER_JOIN",
        "clock": "INJECTED_ABSOLUTE_TICKS", "automatic_kill": False,
        "real_right_cleanup": "NOT_RUN", "crash_recovery": "NOT_ESTABLISHED",
        "bounded_real_pending_shutdown": "NOT_ESTABLISHED",
    }
    (output / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS_OWNED_NATIVE_FIXTURE", "cases_per_build": 8,
                      "builds": 3, "receipt": str(output / "build-receipt.json"), "AE_allowed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
