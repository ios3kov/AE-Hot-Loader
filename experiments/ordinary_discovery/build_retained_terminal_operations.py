#!/usr/bin/env python3
"""Raw-call injected integration and SDK binding only; no native target action."""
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
    out = Path(tempfile.mkdtemp(prefix="retained-terminal-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=60)
        commands.append({"argv": argv, "returncode": r.returncode, "stdout": r.stdout, "stderr": r.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if r.returncode not in expected:
            raise RuntimeError("Check failed; retained evidence: " + str(out))
        return r

    gate_path = ROOT / "docs/research/cessation_gate_decision.json"
    gate = json.loads(gate_path.read_text())
    previous_path = ROOT / gate["build_receipt"]
    if sha(previous_path) != gate["build_receipt_sha256"] or sha(ROOT / gate["review"]) != gate["review_sha256"]:
        raise RuntimeError("Previous evidence changed")
    previous = json.loads(previous_path.read_text())
    protected = {p["path"]: p for p in previous["preserved_pins"] + previous["source_pins"]}
    for p in [gate_path, previous_path, ROOT / gate["review"]]:
        protected[str(p.relative_to(ROOT))] = {"path": str(p.relative_to(ROOT)), "sha256": sha(p)}
    historical = ROOT / previous["historical_owner_snapshot"]

    def verify():
        for p in protected.values():
            if sha(ROOT / p["path"]) != p["sha256"]:
                raise RuntimeError("Protected file changed: " + p["path"])
        for p in previous["superseded_source_pins"]:
            if sha(historical / p["path"]) != p["sha256"]:
                raise RuntimeError("Historical owner snapshot changed")

    verify()
    scope_path = ROOT / "docs/research/conditional_terminal_reader_scope.json"
    scope = json.loads(scope_path.read_text())
    if scope["AE_allowed"] or scope["runtime_allowed"] or scope["AE_launch_authorized"] or scope["episode_started"]:
        raise RuntimeError("Preparation scope violated")
    compiler = command(["xcrun", "--find", "clang++"]).stdout.strip()
    sdk = command(["xcrun", "--show-sdk-path"]).stdout.strip()
    flags = ["-std=c++17", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra", "-Werror", "-pthread", "-isysroot", sdk]
    tests = []
    for name, extra in [("plain", []), ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]),
                        ("tsan", ["-fsanitize=thread", "-fno-omit-frame-pointer"])]:
        binary = out / ("adapter-tests-" + name)
        command([compiler, *flags, *extra, "tests/retained_terminal_operations.cpp",
                 "experiments/ordinary_discovery/RetainedTerminalOperations.cpp", "-o", str(binary)])
        imports = command(["nm", "-u", str(binary)]).stdout
        (out / (name + "-imports.txt")).write_text(imports)
        # Real bindings are linked for exact SDK compilation; the private
        # provider is permanently unadmitted. Imports are not runtime receipts.
        rows_result = command([str(binary)])
        rows = [json.loads(line) for line in rows_result.stdout.splitlines()]
        if len(rows) != 18 or len({r["case"] for r in rows}) != 18 or any(r["result"] != "PASS" for r in rows) or rows_result.stderr:
            raise RuntimeError("Injected adapter criterion/diagnostics failed")
        tests.append({"configuration": name, "binary": str(binary), "sha256": sha(binary), "rows": rows})

    legacy = out / "unchanged-owner-tests"
    command([compiler, *flags, "tests/terminal_session_owner.cpp", "-o", str(legacy)])
    legacy_result = command([str(legacy)])
    legacy_rows = [json.loads(line) for line in legacy_result.stdout.splitlines()]
    if len(legacy_rows) != 34 or any(r["result"] != "PASS" for r in legacy_rows) or legacy_result.stderr:
        raise RuntimeError("Unchanged owner regression failed")
    preflight = json.loads(command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,)).stdout)
    if preflight != previous["old_preflight"]:
        raise RuntimeError("Observer preflight changed")
    own = ["experiments/ordinary_discovery/RetainedTerminalOperations.hpp",
           "experiments/ordinary_discovery/RetainedTerminalOperations.cpp",
           "experiments/ordinary_discovery/build_retained_terminal_operations.py",
           "tests/retained_terminal_operations.cpp", str(scope_path.relative_to(ROOT))]
    snapshot = out / "source-snapshot"
    for p in own:
        target = snapshot / p
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, target)
    scanner = command(["python3", "/Users/os3kov/.codex/skills/production-engineering/scripts/audit.py",
                       str(snapshot), "--profile", "code", "--format", "json"])
    (out / "scanner.json").write_text(scanner.stdout)
    headers = [Path(sdk) / "usr/include/mach" / name for name in ["mach_traps.h", "task.h", "mach_port.h", "port.h", "kern_return.h"]]
    sdk_settings = Path(sdk) / "SDKSettings.json"
    verify()
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": command(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "branch": command(["git", "branch", "--show-current"]).stdout.strip(),
        "scope": "real native threads, injected raw calls and child wait; prepared Mach provider unadmitted",
        "source_pins": [{"path": p, "sha256": sha(ROOT / p)} for p in own],
        "preserved_pins": list(protected.values()), "historical_snapshot_verification": "PASS",
        "compiler": {"path": compiler, "sha256": sha(compiler)}, "SDK": sdk,
        "SDK_pins": [{"path": str(p.resolve()), "sha256": sha(p)} for p in headers + [sdk_settings]],
        "flags": flags, "environment": platform.platform(), "tests": tests, "case_executions": 54,
        "unchanged_owner_cases": legacy_rows, "old_preflight": preflight,
        "scanner": {"path": str(out / "scanner.json"), "exit_code": scanner.returncode},
        "A01": "USER_ACCEPTED_ASSUMPTION_FOR_ONE_CONDITIONAL_PREPARATION",
        "AE_allowed": False, "runtime_allowed": False, "live_authorization_consumed": False,
        "native_task_acquisition": "NOT_RUN", "native_termination": "NOT_RUN", "Mach_disposal": "NOT_RUN",
        "actual_child_wait": "NOT_RUN", "IPC": "NOT_RUN", "AE_launch": "NOT_RUN",
        "collector_integration": "NOT_IMPLEMENTED", "persistent_native_driver": "NOT_IMPLEMENTED",
        "result": "PASS_INJECTED_RETAINED_ADAPTER_NATIVE_UNADMITTED",
    }
    (out / "build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "build-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
