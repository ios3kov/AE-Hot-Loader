#!/usr/bin/env python3
"""Offline ledger checks and compiler syntax only. No child/target launcher."""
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
    out = Path(tempfile.mkdtemp(prefix="terminal-disposition-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        result = subprocess.run(argv, cwd=ROOT, text=True, capture_output=True, timeout=60)
        commands.append({"argv": argv, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode not in expected:
            raise RuntimeError("Offline check failed; evidence: " + str(out))
        return result

    previous_path = ROOT / "docs/research/mach_collector_protocol_review.json"
    previous = json.loads(previous_path.read_text())
    preserved = list({p["path"]: p for p in previous["preserved_pins"] + previous["source_pins"]}.values())

    def verify():
        for pin in preserved:
            if sha(ROOT / pin["path"]) != pin["sha256"]:
                raise RuntimeError("Protected pin changed: " + pin["path"])

    verify()
    tests = command(["python3", "-m", "unittest", "discover", "-s", "tests", "-p",
                     "test_terminal_disposition_contract.py", "-v"])
    compiler = command(["xcrun", "--find", "clang"]).stdout.strip()
    sdk = Path(command(["xcrun", "--show-sdk-path"]).stdout.strip())
    flags = ["-std=c11", "-arch", "arm64", "-Wall", "-Wextra", "-Werror", "-isysroot", str(sdk)]
    source = "tests/terminal_disposition_api_syntax.c"
    command([compiler, *flags, "-fsyntax-only", source])
    deps = command([compiler, *flags, "-M", source]).stdout
    (out / "syntax-dependencies.txt").write_text(deps)
    if " " in str(sdk):
        raise RuntimeError("Unsupported SDK path in dependency parser")
    headers = [sdk / "SDKSettings.json", sdk / "usr/include/mach/task.defs",
               sdk / "usr/include/mach/mach_port.defs"]
    headers += [Path(p) for p in deps.replace("\\\n", " ").split(":", 1)[1].split()
                if p.startswith(str(sdk))]
    sdk_pins = [{"path": str(p), "sha256": sha(p)} for p in dict.fromkeys(headers)]
    preflight_run = command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,))
    preflight = json.loads(preflight_run.stdout)
    if preflight != previous["old_preflight"]:
        raise RuntimeError("Existing preflight changed")
    own = ["experiments/ordinary_discovery/terminal_disposition_contract.py",
           "experiments/ordinary_discovery/prepare_terminal_disposition.py",
           "tests/test_terminal_disposition_contract.py", source]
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
        "scope": "offline terminal disposition ledger and SDK syntax only",
        "source_pins": [{"path": p, "sha256": sha(ROOT / p)} for p in own],
        "prior_receipt": {"path": str(previous_path.relative_to(ROOT)), "sha256": sha(previous_path)},
        "preserved_pins": preserved, "SDK": str(sdk), "SDK_pins": sdk_pins,
        "compiler": {"path": compiler, "sha256": sha(compiler)},
        "environment": platform.platform(), "tests_log": tests.stderr,
        "tests_result": "PASS_OFFLINE_CAUSAL_CONTROLS", "API_syntax": "PASS",
        "scanner": {"path": str(out / "scanner.json"), "exit_code": scanner.returncode},
        "old_preflight": preflight, "AE_allowed": False,
        "task_terminate": "NOT_RUN", "final_child_wait": "NOT_RUN",
        "Mach_disposal": "NOT_RUN", "Mach_IPC": "NOT_RUN", "AE_launch": "NOT_RUN",
        "observer_admission": "BLOCKED_BEFORE_MUTATION", "live_authorization_consumed": False,
        "result": "PASS_OFFLINE_TERMINAL_CONTRACT_NATIVE_TRANSACTION_UNESTABLISHED",
    }
    (out / "review-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "review-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
