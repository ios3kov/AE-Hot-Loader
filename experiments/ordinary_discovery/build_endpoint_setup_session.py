#!/usr/bin/env python3
"""Injected endpoint ownership/registration checks. No native Mach or AE episode."""
import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [
    "experiments/ordinary_discovery/EndpointGrant.hpp",
    "experiments/ordinary_discovery/EndpointSetupSession.hpp",
    "experiments/ordinary_discovery/SingleEnvelopeOwner.hpp",
    "experiments/ordinary_discovery/OneCallReceiveSession.hpp",
    "experiments/ordinary_discovery/build_endpoint_setup_session.py",
    "tests/endpoint_setup_session.cpp", "tests/endpoint_setup_fixture.hpp",
    "tests/one_call_receive_fixture.hpp", "tests/one_call_receive_failure.cpp",
    "tests/single_envelope_owner.cpp",
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text())
    out = Path(tempfile.mkdtemp(prefix="endpoint-setup-check-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=60)
        commands.append({"argv": argv, "returncode": r.returncode, "stdout": r.stdout, "stderr": r.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if r.returncode not in expected:
            raise RuntimeError("Check failed; retained evidence: " + str(out))
        return r

    expected_modified = set(baseline["expected_modified"])
    if len(baseline["protected_pins"]) != 133 or len(expected_modified) != 4:
        raise RuntimeError("Unexpected evidence baseline scope")

    def verify():
        for p in baseline["protected_pins"]:
            if sha(p["historical_path"]) != p["sha256"]:
                raise RuntimeError("Historical evidence changed: " + p["path"])
            if p["path"] not in expected_modified and sha(ROOT / p["path"]) != p["sha256"]:
                raise RuntimeError("Protected current file changed: " + p["path"])

    verify()
    old_index = json.loads((ROOT / "docs/research/one_call_receive_failure.json").read_text())
    old = json.loads((ROOT / old_index["build_receipt"]).read_text())
    compiler = command(["xcrun", "--find", "clang++"]).stdout.strip()
    sdk = command(["xcrun", "--show-sdk-path"]).stdout.strip()
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra", "-Werror", "-pthread", "-isysroot", sdk]
    tests = []
    configurations = [("plain", []), ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
                      ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"])]
    for name, extra in configurations:
        for case, source, count in [("endpoint", "tests/endpoint_setup_session.cpp", 31),
                                    ("one-call", "tests/one_call_receive_failure.cpp", 23),
                                    ("envelope", "tests/single_envelope_owner.cpp", 28)]:
            binary = out / (case + "-" + name)
            command([compiler, *flags, *extra, source, "experiments/ordinary_discovery/SingleEnvelopeOwner.cpp", "-o", str(binary)])
            imports = command(["nm", "-u", str(binary)]).stdout
            (out / (case + "-" + name + "-imports.txt")).write_text(imports)
            r = command([str(binary)])
            rows = [json.loads(line) for line in r.stdout.splitlines()]
            if len(rows) != count or len({v["case"] for v in rows}) != count or any(v["result"] != "PASS" for v in rows) or r.stderr:
                raise RuntimeError("Scenario/diagnostic failure: " + str(binary))
            tests.append({"suite": case, "configuration": name, "rows": rows, "binary_sha256": sha(binary)})
            print(json.dumps({"suite": case, "configuration": name, "cases": count, "result": "PASS"}), flush=True)
    regressions = []
    for case, sources, count in [
        ("terminal-owner", ["tests/terminal_session_owner.cpp"], 34),
        ("retained-adapter", ["tests/retained_terminal_operations.cpp", "experiments/ordinary_discovery/RetainedTerminalOperations.cpp"], 18),
    ]:
        binary = out / case
        command([compiler, *flags, *sources, "-o", str(binary)])
        r = command([str(binary)])
        rows = [json.loads(line) for line in r.stdout.splitlines()]
        if len(rows) != count or any(v["result"] != "PASS" for v in rows) or r.stderr:
            raise RuntimeError("Regression failed: " + case)
        regressions.append({"suite": case, "rows": rows, "binary_sha256": sha(binary)})
    command(["python3", "-m", "unittest", "discover", "-s", "tests", "-p", "test_terminal_disposition_contract.py", "-v"])
    preflight = json.loads(command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,)).stdout)
    if preflight != old["old_preflight"]:
        raise RuntimeError("Original nine-blocker preflight changed")
    snapshot = out / "source-snapshot"
    for p in SOURCES:
        target = snapshot / p
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, target)
    command(["python3", "-m", "py_compile", str(snapshot / SOURCES[4])])
    scanner = command(["python3", "/Users/os3kov/.codex/skills/production-engineering/scripts/audit.py",
                       str(snapshot), "--profile", "code", "--format", "json"])
    (out / "scanner.json").write_text(scanner.stdout)
    verify()
    headers = [Path(sdk) / "usr/include/mach" / p for p in ["exception_types.h", "message.h", "mach_port.h"]]
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": baseline["baseline"], "branch": command(["git", "branch", "--show-current"]).stdout.strip(),
        "build_head": command(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "result": "PASS_INJECTED_ENDPOINT_SETUP_REGISTRATION_NATIVE_UNADMITTED",
        "scope": "move-only endpoint handoff, rooted unknown retention, separate registration/output ledger",
        "baseline_manifest": str(args.baseline.resolve()), "baseline_manifest_sha256": sha(args.baseline),
        "protected_pins": baseline["protected_pins"], "historical_verification": "PASS_133_HASHES",
        "current_verification": "PASS_129_UNCHANGED_HASHES",
        "superseded_source_pins": [p for p in baseline["protected_pins"] if p["path"] in expected_modified],
        "source_pins": [{"path": p, "sha256": sha(ROOT / p)} for p in SOURCES],
        "compiler": {"path": compiler, "sha256": sha(compiler)}, "SDK": sdk,
        "SDK_pins": [{"path": str(p.resolve()), "sha256": sha(p)} for p in headers + [Path(sdk) / "SDKSettings.json"]],
        "flags": flags, "environment": platform.platform(), "tests": tests, "regressions": regressions,
        "case_executions": 298, "offline_ledger_methods": 19, "old_preflight": preflight,
        "scanner": {"path": str(out / "scanner.json"), "scope": "Python only; C++ separately reviewed and sanitizer-tested"},
        "retention": "in-process rooted sessions; private destruction; 256 bounded roots per profile; not crash durability",
        "native_provider": "NOT_IMPLEMENTED_INERT_POLICY_ONLY", "A02": "PROPOSED_NOT_ADOPTED",
        "AE_allowed": False, "runtime_allowed": False, "live_authorization_consumed": False,
        "native_allocation": "NOT_RUN", "native_make_send": "NOT_RUN", "native_registration": "NOT_RUN",
        "native_receive": "NOT_RUN", "native_cleanup": "NOT_RUN", "native_task_acquisition": "NOT_RUN",
        "native_termination": "NOT_RUN", "actual_child_wait": "NOT_RUN", "AE_launch": "NOT_RUN",
        "admission_gate": "STOP_AT_NATIVE_R1_ACCEPTANCE_R2_ATTRIBUTION_AND_R3_ENDPOINT_SCOPE",
    }
    (out / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "build-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
