#!/usr/bin/env python3
"""Prepare local signed caller copies; inspect only those copies and their selves.

Explicit scope: ad-hoc signing of fresh outputs, no keychain/certificate access;
no AE, debugger, task-right acquisition, authorization grant/dialog or installation.
The original native preparation and all its source/build evidence are preserved.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path("experiments/ordinary_discovery")
KEY = "com.apple.security.cs.debugger"
IDENTIFIER = "com.ios3kov.aehl.debugger-caller-preparation"
SOURCES = (SOURCE / "debugger_caller_preparation.cpp", SOURCE / "debugger_caller.entitlements",
           SOURCE / "build_debugger_caller.py", SOURCE / "TaskControlSupervisor.hpp",
           SOURCE / "NativeTaskControl.hpp", SOURCE / "NativeTaskControl.cpp")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_entitlements(blob: bytes, enabled: bool) -> bool:
    value = plistlib.loads(blob)
    return (type(value) is dict and set(value) == {KEY} and
            type(value[KEY]) is bool and value[KEY] is enabled)


def main() -> int:
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise SystemExit("BLOCKED: requires selected macOS arm64 environment")
    entitlements = ROOT / SOURCE / "debugger_caller.entitlements"
    if not exact_entitlements(entitlements.read_bytes(), True):
        raise RuntimeError("unexpected entitlement scope")
    build_root = ROOT / "build-ae-hot-loader"
    build_root.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="debugger-caller-", dir=build_root))
    commands: list[dict] = []

    def command(args: list[str], expected: tuple[int, ...] = (0,),
                extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        if extra_env:
            env.update(extra_env)
        result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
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
    pins = [{"path": str(p), "sha256": digest(ROOT / p)} for p in SOURCES]
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra",
             "-Wpedantic", "-Werror", "-isysroot", str(sdk)]
    unsigned = output / "aehl-caller-linker-control"
    command([compiler, *flags, str(SOURCE / "debugger_caller_preparation.cpp"),
             str(SOURCE / "NativeTaskControl.cpp"), "-framework", "Security",
             "-framework", "CoreFoundation", "-o", str(unsigned)])
    missing = json.loads(command([str(unsigned), "--self-entitlement"], expected=(2,)).stdout)
    if missing["debugger_entitlement"] != "ABSENT" or missing["error_code"] != 0:
        raise RuntimeError("linker control did not show missing entitlement")
    false_plist = output / "false-control.entitlements"
    false_plist.write_bytes(plistlib.dumps({KEY: False}))
    variants = []
    for name, plist, expected_value, expected_exit in (
        ("aehl-caller-false-control", false_plist, "BOOLEAN_FALSE", 2),
        ("aehl-debugger-caller-preparation", entitlements, "BOOLEAN_TRUE", 0),
    ):
        binary = output / name
        shutil.copy2(unsigned, binary)
        command(["/usr/bin/codesign", "--force", "--sign", "-", "--options", "runtime",
                 "--timestamp=none", "--identifier", IDENTIFIER,
                 "--entitlements", str(plist), str(binary)])
        command(["/usr/bin/codesign", "--verify", "--strict", str(binary)])
        signature = command(["/usr/bin/codesign", "-d", "--verbose=4", str(binary)]).stderr
        xml = command(["/usr/bin/codesign", "-d", "--entitlements", "-", "--xml", str(binary)]).stdout
        if not exact_entitlements(xml.encode(), expected_value == "BOOLEAN_TRUE"):
            raise RuntimeError("signed entitlement differs from exact requested dictionary")
        if "adhoc" not in signature or "runtime" not in signature:
            raise RuntimeError("missing signature/runtime flags")
        before = digest(binary)
        own = json.loads(command([str(binary), "--self-entitlement"], expected=(expected_exit,)).stdout)
        if own["debugger_entitlement"] != expected_value or own["error_code"] != 0:
            raise RuntimeError("self entitlement query did not match signed control")
        if own["eligibility"] != "UNKNOWN" or own["AE_allowed"] or own["runtime_allowed"]:
            raise RuntimeError("self receipt overstates admission")
        description = json.loads(command([str(binary), "--describe"]).stdout)
        refusal_cases = ([], ["--pid", "101"], ["--launch", "After Effects"],
                         ["--authorize"], ["--self-entitlement", "--live"])
        for args in refusal_cases:
            refused = command([str(binary), *args], expected=(64,))
            if json.loads(refused.stderr)["status"] != "BLOCKED_BEFORE_LAUNCH":
                raise RuntimeError("missing live-route refusal")
        env = json.loads(command([str(binary), "--describe"], extra_env={
            "AEHL_RUNTIME_ALLOWED": "1", "AEHL_TASK_CONTROL_ADMITTED": "1"}).stdout)
        if env != description or digest(binary) != before:
            raise RuntimeError("environment enabled runtime or candidate bytes changed")
        variants.append({"path": str(binary), "sha256": before, "signature": signature,
                         "signed_entitlements": plistlib.loads(xml.encode()), "self_receipt": own,
                         "description": description, "CLI_refusals": len(refusal_cases),
                         "env_cannot_enable_runtime": "PASS",
                         "uuid": command(["xcrun", "dwarfdump", "--uuid", str(binary)]).stdout,
                         "imports": command(["xcrun", "nm", "-u", str(binary)]).stdout})
    if pins != [{"path": str(p), "sha256": digest(ROOT / p)} for p in SOURCES]:
        raise RuntimeError("source changed during checks")
    header = sdk / "System/Library/Frameworks/Security.framework/Headers/SecTask.h"
    receipt = {"schema": 1, "baseline": baseline, "scope": "SIGNED_CALLER_SELF_INSPECTION_ONLY",
               "compiler": compiler, "compiler_version": compiler_version, "flags": flags,
               "source_pins": pins, "SecTask_header": {"path": str(header), "sha256": digest(header)},
               "linker_control": missing, "variants": variants,
               "signing": "LOCAL_ADHOC_FRESH_COPIES_ONLY", "eligibility": "UNKNOWN",
               "authorization": "NOT_RUN", "task_API": "NOT_RUN", "AE": "NOT_RUN",
               "AE_allowed": False, "runtime_allowed": False, "approval_consumed": False}
    (output / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "PASS_SIGNING_AND_SELF_ENTITLEMENT_CHECKS",
                      "receipt": str(output / "build-receipt.json"),
                      "eligibility": "UNKNOWN", "AE_allowed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
