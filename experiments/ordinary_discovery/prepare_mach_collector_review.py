#!/usr/bin/env python3
"""Generate/review SDK MIG and execute synthetic dispatch only. No host launcher.

Generated clients are retained for provenance but never compiled or invoked.
Generated server tests contain only fabricated scalar port names; no Mach IPC.
"""
import hashlib
import json
import platform
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = Path(tempfile.mkdtemp(prefix="mach-collector-review-", dir=ROOT / "build-ae-hot-loader"))
    print(json.dumps({"output": str(out)}), flush=True)
    commands = []

    def command(argv, expected=(0,)):
        result = subprocess.run(argv, cwd=ROOT, text=True, capture_output=True, timeout=90)
        commands.append({"argv": argv, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        if result.returncode not in expected:
            raise RuntimeError("Review command failed; evidence retained at " + str(out))
        return result

    previous = json.loads((ROOT / "docs/research/original_child_acquisition_review.json").read_text())
    build_path = Path(previous["build_receipt"])
    if sha(build_path) != previous["build_receipt_sha256"]:
        raise RuntimeError("Acquisition build receipt changed")
    build = json.loads(build_path.read_text())
    # Reuse immutable receipts, not a rebuilt candidate or new acquisition trial.
    preserved = list({p["path"]: p for p in
                      previous["source_pins"] + build["preserved_pins"]}.values())

    def verify_preserved():
        for pin in preserved:
            if sha(ROOT / pin["path"]) != pin["sha256"]:
                raise RuntimeError("Preserved pin changed: " + pin["path"])

    verify_preserved()
    sdk = Path(command(["xcrun", "--show-sdk-path"]).stdout.strip())
    compiler = command(["xcrun", "--find", "clang"]).stdout.strip()
    mig = command(["xcrun", "--find", "mig"]).stdout.strip()
    migcom = command(["xcrun", "--find", "migcom"]).stdout.strip()
    generated = {}
    for name, defines in [("plain", []), ("audit", ["-DMACH_EXC_SERVER_AUDITTOKEN=1"])]:
        target = out / name
        target.mkdir()
        argv = [mig, "-arch", "arm64", "-isysroot", str(sdk), *defines,
                "-server", str(target / "mach_excServer.c"),
                "-sheader", str(target / "mach_excServer.h"),
                "-header", str(target / "mach_excUser.h"),
                "-user", str(target / "mach_excUser.c"),
                str(sdk / "usr/include/mach/mach_exc.defs")]
        command(argv)
        generated[name] = [{"path": str(p), "sha256": sha(p)}
                           for p in sorted(target.iterdir())]

    # Capture actual preprocessor dependencies of the selected defs.
    dep = command([compiler, "-arch", "arm64", "-isysroot", str(sdk), "-x", "c", "-M",
                   "-DMACH_EXC_SERVER_AUDITTOKEN=1", str(sdk / "usr/include/mach/mach_exc.defs")])
    (out / "mach-exc-dependencies.txt").write_text(dep.stdout)
    # SDK paths have no spaces in this environment; fail instead of misparsing if changed.
    if " " in str(sdk):
        raise RuntimeError("Dependency pathname parser requires this SDK path without spaces")
    deps = dep.stdout.replace("\\\n", " ").split(":", 1)[1].split()
    headers = [sdk / "SDKSettings.json", sdk / "usr/include/mach/thread_act.defs",
               sdk / "usr/include/mach/task.defs", sdk / "usr/include/mach/thread_info.h",
               sdk / "usr/include/mach/message.h", sdk / "usr/include/mach/mig_errors.h",
               sdk / "usr/include/mach/arm/thread_status.h", *map(Path, deps)]
    sdk_pins = [{"path": str(p), "sha256": sha(p)} for p in dict.fromkeys(headers)]

    flags = ["-std=c11", "-arch", "arm64", "-O0", "-g", "-Wall", "-Wextra", "-Werror",
             "-isysroot", str(sdk), "-D__MigTypeCheck=1", "-I", str(out / "audit")]
    source = ROOT / "tests/mach_exception_dispatch_review.c"
    server = out / "audit/mach_excServer.c"
    obj = out / "mach-exc-audit.o"
    command([compiler, *flags, "-c", str(server), "-o", str(obj)])
    imports = command(["nm", "-u", str(obj)]).stdout
    (out / "generated-server-imports.txt").write_text(imports)
    names = {line.split()[-1] for line in imports.splitlines() if line.split()}
    allowed = {"_NDR_record", "_catch_mach_exception_raise", "_catch_mach_exception_raise_state",
               "_catch_mach_exception_raise_state_identity"}
    if not names <= allowed:
        raise RuntimeError("Unexpected generated dispatcher external operation: " + repr(names - allowed))
    tests = []
    for name, extra in [("plain", []), ("asan-ubsan", ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"])]:
        binary = out / ("dispatch-" + name)
        command([compiler, *flags, *extra, str(source), str(server), "-o", str(binary)])
        result = command([str(binary)])
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        if len(rows) != 17 or any(row["result"] != "PASS" for row in rows) or result.stderr:
            raise RuntimeError("Synthetic dispatcher behavior failed")
        tests.append({"configuration": name, "binary": str(binary), "sha256": sha(binary), "rows": rows})
    before = command(["python3", "experiments/ordinary_discovery/disposable_preflight.py"], (2,))
    preflight = json.loads(before.stdout)
    if preflight["AE_allowed"] is not False or len(preflight["blockers"]) != 9:
        raise RuntimeError("Existing observer refusal changed")
    verify_preserved()
    own = [source, Path(__file__).resolve()]
    receipt = {
        "schema": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": command(["git", "rev-parse", "HEAD"]).stdout.strip(),
        "branch": command(["git", "branch", "--show-current"]).stdout.strip(),
        "scope": "SDK generated dispatcher and synthetic storage only",
        "source_pins": [{"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in own],
        "preserved_pins": preserved, "SDK": str(sdk), "SDK_pins": sdk_pins,
        "tools": [{"path": p, "sha256": sha(p)} for p in [compiler, mig, migcom]],
        "compiler_version": command([compiler, "--version"]).stdout,
        "environment": platform.platform(), "generated": generated, "object_imports": sorted(names),
        "tests": tests, "case_executions": 34, "old_preflight": preflight,
        "AE_allowed": False, "native_acquisition": "NOT_RUN", "Mach_IPC": "NOT_RUN",
        "route_mutation": "NOT_RUN", "patch": "NOT_RUN", "register_reads": "NOT_RUN",
        "AE_launch": "NOT_RUN", "live_authorization_consumed": False,
        "result": "PASS_LOCAL_DISPATCH_REVIEW_STOP_BEFORE_ROUTE_MUTATION",
    }
    (out / "review-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": str(out / "review-receipt.json"), "result": receipt["result"]}), flush=True)


if __name__ == "__main__":
    main()
