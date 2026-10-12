#!/usr/bin/env python3
"""Compile injected one-call failure integration. No native IPC/task or AE effects."""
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
    out = Path(tempfile.mkdtemp(prefix="one-call-failure-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=60)
        commands.append({"argv": argv, "returncode": r.returncode, "stdout": r.stdout, "stderr": r.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if r.returncode not in expected:
            raise RuntimeError("Check failed; retained evidence: " + str(out))
        return r

    index_path = ROOT / "docs/research/single_envelope_owner.json"
    index = json.loads(index_path.read_text())
    previous_path = ROOT / index["build_receipt"]
    if sha(previous_path) != index["build_receipt_sha256"] or sha(ROOT / index["review"]) != index["review_sha256"]:
        raise RuntimeError("Previous receiver evidence changed")
    previous = json.loads(previous_path.read_text())
    protected = {p["path"]: p for p in previous["preserved_pins"] + previous["source_pins"]}
    for p in [index_path, previous_path, ROOT / index["review"]]:
        protected[str(p.relative_to(ROOT))] = {"path": str(p.relative_to(ROOT)), "sha256": sha(p)}

    def verify():
        for p in protected.values():
            if sha(ROOT / p["path"]) != p["sha256"]:
                raise RuntimeError("Protected file changed: " + p["path"])
        gate = json.loads((ROOT / "docs/research/cessation_gate_decision.json").read_text())
        historical = ROOT / gate["historical_owner_snapshot"]
        for p in gate["superseded_source_pins"]:
            if sha(historical / p["path"]) != p["sha256"]:
                raise RuntimeError("Historical source snapshot changed")

    verify()
    compiler = command(["xcrun", "--find", "clang++"]).stdout.strip()
    sdk = command(["xcrun", "--show-sdk-path"]).stdout.strip()
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra", "-Werror", "-pthread", "-isysroot", sdk]
    tests = []
    for name, extra in [("plain", []), ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
                        ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"])]:
        binary = out / ("one-call-tests-" + name)
        command([compiler, *flags, *extra, "tests/one_call_receive_failure.cpp",
                 "experiments/ordinary_discovery/SingleEnvelopeOwner.cpp", "-o", str(binary)])
        imports = command(["nm", "-u", str(binary)]).stdout
        (out / (name + "-imports.txt")).write_text(imports)
        result = command([str(binary)])
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        if len(rows) != 23 or len({r["case"] for r in rows}) != 23 or any(r["result"] != "PASS" for r in rows) or result.stderr:
            raise RuntimeError("Receiver/session criterion or diagnostics failed")
        tests.append({"configuration": name, "binary": str(binary), "sha256": sha(binary), "rows": rows})
    regressions = []
    for name, sources, count in [
        ("previous-receiver", ["tests/single_envelope_owner.cpp", "experiments/ordinary_discovery/SingleEnvelopeOwner.cpp"], 28),
        ("retained-adapter", ["tests/retained_terminal_operations.cpp", "experiments/ordinary_discovery/RetainedTerminalOperations.cpp"], 18),
        ("terminal-owner", ["tests/terminal_session_owner.cpp"], 34)]:
        binary = out / name
        command([compiler, *flags, *sources, "-o", str(binary)])
        result = command([str(binary)])
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        if len(rows) != count or any(r["result"] != "PASS" for r in rows) or result.stderr:
            raise RuntimeError("Unchanged regression failed")
        regressions.append({"name": name, "rows": rows, "sha256": sha(binary)})
    command(["python3", "-m", "unittest", "discover", "-s", "tests", "-p", "test_terminal_disposition_contract.py", "-v"])
    preflight = json.loads(command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,)).stdout)
    if preflight != previous["old_preflight"]:
        raise RuntimeError("Original preflight changed")
    own = ["experiments/ordinary_discovery/OneCallReceiveSession.hpp",
           "experiments/ordinary_discovery/build_one_call_receive_failure.py",
           "tests/one_call_receive_failure.cpp"]
    snapshot = out / "source-snapshot"
    for p in own:
        target = snapshot / p
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, target)
    scanner = command(["python3", "/Users/os3kov/.codex/skills/production-engineering/scripts/audit.py",
                       str(snapshot), "--profile", "code", "--format", "json"])
    (out / "scanner.json").write_text(scanner.stdout)
    headers = [Path(sdk) / "usr/include/mach" / p for p in ["message.h", "ndr.h", "exception_types.h", "mach_port.h"]]
    verify()
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": command(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "branch": command(["git", "branch", "--show-current"]).stdout.strip(),
        "scope": "one public injected receive and terminal-failure reservation; native IPC/task/AE unadmitted",
        "source_pins": [{"path": p, "sha256": sha(ROOT / p)} for p in own],
        "preserved_pins": list(protected.values()), "historical_snapshot_verification": "PASS",
        "compiler": {"path": compiler, "sha256": sha(compiler)}, "SDK": sdk,
        "SDK_pins": [{"path": str(p.resolve()), "sha256": sha(p)} for p in headers + [Path(sdk) / "SDKSettings.json"]],
        "flags": flags, "environment": platform.platform(), "tests": tests, "case_executions": 69,
        "regressions": regressions, "old_preflight": preflight,
        "scanner": {"path": str(out / "scanner.json"), "exit_code": scanner.returncode},
        "AE_allowed": False, "runtime_allowed": False, "live_authorization_consumed": False,
        "native_receive": "NOT_RUN", "native_cleanup": "NOT_RUN", "native_task_acquisition": "NOT_RUN",
        "native_termination": "NOT_RUN", "actual_child_wait": "NOT_RUN", "AE_launch": "NOT_RUN",
        "native_sender_and_queue_provider": "NOT_IMPLEMENTED", "persistent_native_driver": "NOT_IMPLEMENTED",
        "admission_gate": "STOP_AT_NATIVE_R1_ACCEPTANCE_R2_ATTRIBUTION_AND_R3_ENDPOINT_SCOPE",
        "result": "PASS_INJECTED_ONE_CALL_FAILURE_TRANSITION_NATIVE_UNADMITTED",
    }
    (out / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "build-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
