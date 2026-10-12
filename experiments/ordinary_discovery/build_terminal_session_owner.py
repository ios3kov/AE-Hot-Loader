#!/usr/bin/env python3
"""Compile/run injected owner tests. No native child, task operation or launcher."""
import hashlib
import json
import platform
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = Path(tempfile.mkdtemp(prefix="terminal-session-owner-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        result = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=60)
        commands.append({"argv": argv, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode not in expected:
            raise RuntimeError("Check failed; retained evidence: " + str(out))
        return result

    previous_path = ROOT / "docs/research/terminal_disposition_contract.json"
    previous = json.loads(previous_path.read_text())
    prior_receipt_path = ROOT / previous["receipt"]
    if sha(prior_receipt_path) != previous["receipt_sha256"]:
        raise RuntimeError("Previous receipt changed")
    prior_receipt = json.loads(prior_receipt_path.read_text())
    preserved = list({p["path"]: p for p in
                      prior_receipt["source_pins"] + prior_receipt["preserved_pins"]}.values())
    historical_path = ROOT / "docs/research/terminal_session_owner.json"
    historical = json.loads(historical_path.read_text())
    historical_receipt_path = ROOT / historical["build_receipt"]
    if sha(historical_receipt_path) != historical["build_receipt_sha256"]:
        raise RuntimeError("Historical owner receipt changed")
    historical_snapshot = historical_receipt_path.parent / "source-snapshot"
    for pin in historical["source_pins"]:
        if sha(historical_snapshot / pin["path"]) != pin["sha256"]:
            raise RuntimeError("Historical owner source snapshot changed")
    # Latest owner code intentionally changes. Keep its old source snapshot and
    # receipt intact instead of relabelling the old evidence as a current build.
    gate_paths = ["experiments/startup_calibration/InvokeGate.hpp",
                  "experiments/startup_calibration/TerminalReaderGate.hpp",
                  "experiments/startup_calibration/IndependentRelease.hpp",
                  "experiments/startup_calibration/CalibrationObserver.cpp",
                  "docs/research/independent_match_release_contract.json"]
    preserved += [{"path": p, "sha256": sha(ROOT / p)} for p in gate_paths]
    preserved += [{"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in
                  [historical_path, historical_receipt_path,
                   ROOT / "docs/C1_TERMINAL_SESSION_OWNER_2026-10-12.md"]]

    def verify():
        for pin in preserved:
            if sha(ROOT / pin["path"]) != pin["sha256"]:
                raise RuntimeError("Protected file changed: " + pin["path"])
        for pin in historical["source_pins"]:
            if sha(historical_snapshot / pin["path"]) != pin["sha256"]:
                raise RuntimeError("Historical owner snapshot changed")

    verify()
    compiler = command(["xcrun", "--find", "clang++"]).stdout.strip()
    sdk = command(["xcrun", "--show-sdk-path"]).stdout.strip()
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra", "-Werror", "-pthread",
             "-isysroot", sdk]
    tests = []
    forbidden = {"_task_for_pid", "_pid_for_task", "_task_terminate", "_mach_port_deallocate",
                 "_mach_msg", "_mach_port_mod_refs", "_waitpid", "_fork", "_posix_spawn"}
    for name, extra in [("plain", []),
                        ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
                        ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"])]:
        binary = out / ("owner-tests-" + name)
        command([compiler, *flags, *extra, "tests/terminal_session_owner.cpp", "-o", str(binary)])
        imports = command(["nm", "-u", str(binary)]).stdout
        names = {line.split()[-1] for line in imports.splitlines() if line.split()}
        if names.intersection(forbidden):
            raise RuntimeError("Unexpected native target operation import")
        (out / (name + "-imports.txt")).write_text(imports)
        result = command([str(binary)])
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        if len(rows) != 34 or any(row["result"] != "PASS" for row in rows) or result.stderr:
            raise RuntimeError("Injected owner tests or diagnostics failed")
        tests.append({"configuration": name, "binary": str(binary), "sha256": sha(binary), "rows": rows})
    # Adjacent offline contract and original acquisition behavior, not host runs.
    command(["python3", "-m", "unittest", "discover", "-s", "tests", "-p",
             "test_terminal_disposition_contract.py", "-v"])
    legacy = out / "original-acquisition-tests"
    command([compiler, *flags, "tests/original_child_acquisition.cpp", "-o", str(legacy)])
    legacy_run = command([str(legacy)])
    if legacy_run.stderr:
        raise RuntimeError("Original injected test diagnostics")
    preflight = json.loads(command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,)).stdout)
    if preflight != prior_receipt["old_preflight"]:
        raise RuntimeError("Original observer preflight changed")
    own = ["experiments/ordinary_discovery/TerminalSessionOwner.hpp",
           "experiments/ordinary_discovery/build_terminal_session_owner.py", "tests/terminal_session_owner.cpp"]
    snapshot = out / "source-snapshot"
    snapshot.mkdir()
    for path in own:
        target = snapshot / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, target)
    scanner = command(["python3", "/Users/os3kov/.codex/skills/production-engineering/scripts/audit.py",
                       str(snapshot), "--profile", "code", "--format", "json"])
    (out / "scanner.json").write_text(scanner.stdout)
    verify()
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": command(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "branch": command(["git", "branch", "--show-current"]).stdout.strip(),
        "scope": "native threads, injected task/wait API only",
        "source_pins": [{"path": p, "sha256": sha(ROOT / p)} for p in own],
        "prior_receipt": {"path": str(previous_path.relative_to(ROOT)), "sha256": sha(previous_path)},
        "preserved_pins": preserved, "tests": tests, "case_executions": 102,
        "superseded_source_pins": historical["source_pins"],
        "historical_owner_snapshot": str(historical_snapshot.relative_to(ROOT)),
        "historical_owner_snapshot_verification": "PASS",
        "gate_review_pins": [p for p in preserved if p["path"] in gate_paths],
        "gate_decision": "STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE",
        "legacy_stdout": legacy_run.stdout, "legacy_stderr": legacy_run.stderr,
        "compiler": {"path": compiler, "sha256": sha(compiler)}, "SDK": sdk,
        "flags": flags, "environment": platform.platform(),
        "scanner": {"path": str(out / "scanner.json"), "exit_code": scanner.returncode},
        "old_preflight": preflight, "AE_allowed": False,
        "native_task_acquisition": "NOT_RUN", "native_termination": "NOT_RUN",
        "actual_child_wait": "NOT_RUN", "Mach_disposal": "NOT_RUN", "AE_launch": "NOT_RUN",
        "collector_integration": "NOT_IMPLEMENTED", "live_authorization_consumed": False,
        "result": "PASS_INJECTED_EXECUTION_CESSATION_PROCESS_WIDE_PREMISE_UNESTABLISHED",
    }
    (out / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "build-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
