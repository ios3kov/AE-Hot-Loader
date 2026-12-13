#!/usr/bin/env python3
"""Generate Agent metadata from Git; never infer runtime identity from disk bytes."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


# The opt-in profile is reviewed against one specific startup reference. The
# native reader derives its response from retained bytes independently.
SELECTED_REFERENCE = (
    "LOCAL_SNAPSHOT_READY:7666fbbb5bc649d4bf87db9f53b8a738:4:58913:"
    "81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b:"
    "e24ea0c61846527990b04927c07e3f01aecfb9105e980e50c2e6ab7be030ec52:NOT_RUN"
)


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True,
        text=True, timeout=15,
    ).stdout.strip()


def make_identity(root: Path, env: dict[str, str]) -> dict:
    commit = git(root, "rev-parse", "HEAD")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Expected a full Git commit")
    if env.get("GITHUB_SHA") and env["GITHUB_SHA"] != commit:
        raise ValueError("GITHUB_SHA differs from checked-out source")
    clean = not git(root, "status", "--porcelain", "--untracked-files=normal")
    if not clean and (env.get("CI") == "true" or env.get("AEHL_ALLOW_DIRTY") != "1"):
        raise ValueError("Commit source first; dirty experiments require AEHL_ALLOW_DIRTY=1 outside CI")
    build_id = env.get("PACKAGE_BUILD_ID", f"local-{commit[:12]}-{'clean' if clean else 'dirty'}")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", build_id):
        raise ValueError("Invalid PACKAGE_BUILD_ID")
    target = env.get("TARGET", "")
    version = env.get("CARGO_PKG_VERSION", "")
    if target != "aarch64-apple-darwin" or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?", version):
        raise ValueError("Expected version and aarch64-apple-darwin target")
    # The lock must belong to Git, not be an accidentally generated local file.
    git(root, "ls-files", "--error-unmatch", "agent/Cargo.lock", "core/Cargo.lock")
    lock = root / "agent/Cargo.lock"
    if lock.is_symlink():
        raise ValueError("Dependency lock must not be a symlink")
    record = {
        "schema_version": 1,
        "component": "agent",
        "git_commit": commit,
        "build_id": build_id,
        "source_clean": clean,
        "target": target,
        "version": version,
        "loader_path_id": "diagnostics-only-v1",
        "dependency_lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest(),
    }
    if "AEHL_SELECTED_REFERENCE_ROOT" in env:
        record["selected_reference"] = SELECTED_REFERENCE
    return record


def cargo_lines(root: Path, env: dict[str, str]) -> list[str]:
    record = make_identity(root, env)
    lines = ["cargo:rustc-env=AEHL_AGENT_IDENTITY=" + json.dumps(record, sort_keys=True, separators=(",", ":"))]
    for field in ("build_id", "git_commit", "target", "version", "loader_path_id"):
        lines.append(f"cargo:rustc-env=AEHL_AGENT_{field.upper()}={record[field]}")
    lines.append("cargo:rustc-env=AEHL_AGENT_SOURCE_CLEAN=" + str(record["source_clean"]).lower())
    if "selected_reference" in record:
        sys.path.insert(0, str(root / "experiments/ordinary_discovery"))
        try:
            from selected_module import agent_selection, header
            selection = Path(env["AEHL_SELECTED_REFERENCE_ROOT"])
            if any(c in str(selection) for c in "\r\n"):
                raise ValueError("Invalid reference root")
            checked = agent_selection(selection)
            config = header(checked, agent=True)
            info = selection.stat()
            config += (f"static constexpr auto selected_device = {info.st_dev}ULL;\n"
                       f"static constexpr auto selected_inode = {info.st_ino}ULL;\n")
            if "AEHL_MFR_SDK" in env:
                if not re.fullmatch('[0-9a-f]{32}', record['build_id']):
                    raise ValueError("Expected a fresh MFR kit identity")
                config += "#define AEHL_MFR_BUILD " + json.dumps(record['build_id']) + "\n"
                config += "#define AEHL_MFR_OUT " + json.dumps(str(selection.parent / 'frames')) + "\n"
                lines.append("cargo:rustc-env=AEHL_MFR_CONTROL=" + str(selection.parent / 'run'))
                if env.get('AEHL_MFR_READER_LEASE') == '1':
                    if env.get('AEHL_MFR_RECOVERY') != '1':
                        raise ValueError("Reader lease requires recovery")
                    media = Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore'
                    reader = media / ('AEHLMFR-' + record['build_id'][:12] + '.plugin') / 'Contents/MacOS/AEHLMFR'
                    config += "#define AEHL_MFR_READER_LEASE 1\n"
                    config += "#define AEHL_MFR_READER " + json.dumps(str(reader)) + "\n"
        finally:
            sys.path.pop(0)
        (Path(env["OUT_DIR"]) / "SelectedResourceConfig.hpp").write_text(config, encoding="utf-8")
        lines.append("cargo:rerun-if-changed=" + str(selection))
        lines.append("cargo:rerun-if-changed=" + str(selection.parent /
                     ("startup-calibration-" + checked["build_id"]) / "manifest.json"))
        lines.append("cargo:rustc-env=AEHL_EXPECTED_REFERENCE=" + SELECTED_REFERENCE)
    # Track the commit as well as source, including detached HEAD and worktrees.
    paths = git(root, "ls-files", "-z").split("\0")
    for special in ("HEAD", "index", "packed-refs"):
        paths.append(git(root, "rev-parse", "--git-path", special))
    try:
        ref = git(root, "symbolic-ref", "-q", "HEAD")
    except subprocess.CalledProcessError:
        ref = ""  # Detached checkout: HEAD itself contains the commit.
    if ref:
        paths.append(git(root, "rev-parse", "--git-path", ref))
    for path in sorted(set(paths)):
        if not path:
            continue
        if any(char in path for char in "\r\n"):
            raise ValueError("Newlines in source paths are not supported")
        absolute = Path(path) if Path(path).is_absolute() else root / path
        lines.append("cargo:rerun-if-changed=" + str(absolute))
    for name in ("PACKAGE_BUILD_ID", "GITHUB_SHA", "CI", "AEHL_ALLOW_DIRTY", "AEHL_SELECTED_REFERENCE_ROOT"):
        lines.append("cargo:rerun-if-env-changed=" + name)
    return lines


def main() -> None:
    try:
        root = Path(__file__).resolve().parent.parent
        print("\n".join(cargo_lines(root, dict(os.environ))))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Agent build identity error: {exc}")


if __name__ == "__main__":
    main()
