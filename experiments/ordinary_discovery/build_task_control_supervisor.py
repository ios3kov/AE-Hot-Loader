#!/usr/bin/env python3
"""Build/inspect preparation artifacts and run injected-operations tests only.

No AE/debugger/process fixture, native task-right call, install, entitlement or
signing mutation. Output is a fresh directory; retained evidence is never reused.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path("experiments/ordinary_discovery")
SOURCES = (
    SOURCE / "TaskControlSupervisor.hpp",
    SOURCE / "NativeTaskControl.hpp",
    SOURCE / "NativeTaskControl.cpp",
    SOURCE / "task_control_supervisor.cpp",
    SOURCE / "build_task_control_supervisor.py",
    Path("tests/task_control_supervisor.cpp"),
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise SystemExit("BLOCKED: this build receipt requires macOS arm64")
    build_root = ROOT / "build-ae-hot-loader"
    build_root.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="task-control-preparation-", dir=build_root))
    commands: list[dict] = []

    def command(args: list[str], expected: tuple[int, ...] = (0,),
                extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        if extra_env:
            env.update(extra_env)
        result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=90)
        commands.append({"argv": args, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (output / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode not in expected:
            raise RuntimeError(f"command failed: {args[0]} (see {output / 'commands.json'})")
        return result

    baseline = command(["git", "rev-parse", "HEAD"]).stdout.strip()
    compiler = command(["xcrun", "--find", "clang++"]).stdout.strip()
    sdk = Path(command(["xcrun", "--show-sdk-path"]).stdout.strip())
    compiler_version = command([compiler, "--version"]).stdout
    pins = [{"path": str(path), "sha256": digest(ROOT / path)} for path in SOURCES]
    api_headers = ["mach/mach_traps.h", "mach/mach_port.h", "mach/task.h", "mach/mach_time.h"]
    header_pins = [{"path": str(sdk / "usr/include" / path),
                    "sha256": digest(sdk / "usr/include" / path)} for path in api_headers]
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra",
             "-Wpedantic", "-Werror", "-isysroot", str(sdk)]
    binary = output / "aehl-task-control-preparation"
    tests = output / "task-control-tests"
    native = str(SOURCE / "NativeTaskControl.cpp")
    command([compiler, *flags, str(SOURCE / "task_control_supervisor.cpp"), native, "-o", str(binary)])
    command([compiler, *flags, "tests/task_control_supervisor.cpp", native, "-o", str(tests)])
    test_output = command([str(tests)]).stdout
    tests_receipt = [json.loads(line) for line in test_output.splitlines()]
    if len(tests_receipt) != 26 or any(item["result"] != "PASS" for item in tests_receipt):
        raise RuntimeError("incomplete native test receipt")
    (output / "native-tests.json").write_text(json.dumps(tests_receipt, indent=2) + "\n")
    description = json.loads(command([str(binary), "--describe"]).stdout)
    if description["runtime_allowed"] or description["AE_allowed"] or description["approval_consumed"]:
        raise RuntimeError("preparation binary unexpectedly enables runtime")
    refusal_cases = ([], ["--launch", "After Effects"], ["--pid", "101"],
                     ["--describe", "--live"], ["--terminate", "42"])
    for args in refusal_cases:
        result = command([str(binary), *args], expected=(64,))
        if json.loads(result.stderr)["status"] != "BLOCKED_BEFORE_LAUNCH":
            raise RuntimeError("missing CLI refusal")
    env_description = json.loads(command([str(binary), "--describe"], extra_env={
        "AEHL_RUNTIME_ALLOWED": "1", "AEHL_TASK_CONTROL_ADMITTED": "1"}).stdout)
    if env_description != description:
        raise RuntimeError("environment changed runtime gate")
    binary_info = command(["/usr/bin/file", str(binary)]).stdout
    uuid = command(["xcrun", "dwarfdump", "--uuid", str(binary)]).stdout
    imports = command(["xcrun", "nm", "-u", str(binary)]).stdout
    signing = command(["/usr/bin/codesign", "-d", "--verbose=4", str(binary)])
    verification = command(["/usr/bin/codesign", "--verify", "--strict", str(binary)])
    entitlements = command(["/usr/bin/codesign", "-d", "--entitlements", "-", str(binary)])
    sanitizer_binary = output / "task-control-tests-sanitized"
    command([compiler, *flags, "-fsanitize=address,undefined", "-fno-omit-frame-pointer",
             "tests/task_control_supervisor.cpp", native, "-o", str(sanitizer_binary)])
    sanitized = command([str(sanitizer_binary)]).stdout
    if [json.loads(line) for line in sanitized.splitlines()] != tests_receipt:
        raise RuntimeError("sanitizer test scope differs")
    if pins != [{"path": str(path), "sha256": digest(ROOT / path)} for path in SOURCES]:
        raise RuntimeError("source changed during build/checks")
    receipt = {
        "schema": 1, "baseline": baseline, "scope": "NATIVE_PREPARATION_OFFLINE_ONLY",
        "source_pins": pins, "api_header_pins": header_pins,
        "compiler": compiler, "compiler_version": compiler_version, "flags": flags,
        "artifact": {"path": str(binary), "sha256": digest(binary), "file": binary_info,
                     "uuid": uuid, "imports": imports,
                     "signing_stdout": signing.stdout, "signing_stderr": signing.stderr,
                     "verification_returncode": verification.returncode,
                     "entitlements_stdout": entitlements.stdout,
                     "entitlements_stderr": entitlements.stderr},
        "tests_artifacts": [{"path": str(path), "sha256": digest(path)}
                            for path in (tests, sanitizer_binary)],
        "description": description, "native_tests": {"count": len(tests_receipt), "result": "PASS"},
        "sanitizers": {"address": "PASS_EXERCISED_OFFLINE_PATHS", "undefined": "PASS_EXERCISED_OFFLINE_PATHS"},
        "cli_refusals": {"count": len(refusal_cases), "result": "PASS"},
        "env_cannot_enable_runtime": "PASS", "acquisition": "NOT_RUN",
        "eligibility": "UNKNOWN", "child_lifecycle": "NOT_IMPLEMENTED",
        "final_reap": "NOT_PROVED", "AE_allowed": False, "runtime_allowed": False,
        "approval_consumed": False, "CI": "NOT_RUN",
    }
    (output / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS_PREPARATION_CHECKS", "receipt": str(output / "build-receipt.json"),
                      "native_tests": len(tests_receipt), "AE_allowed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
