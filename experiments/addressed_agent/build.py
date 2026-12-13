"""Build a single-use, standalone diagnostic kit. Never install or start AE."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import secrets
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import build_panel
from agent_build_identity import SELECTED_REFERENCE, git
from verify_agent_identity import verify

TARGET = 'aarch64-apple-darwin'
SCRIPTS = ['addressed_agent/launch.py', 'binding_probe/run_once.py', 'binding_probe/preflight.py',
           'binding_probe/verify.py', 'ordinary_discovery/run_no_scan_directory_probe.py']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(out, reference_marker_kit=None):
    commit = git(ROOT, 'rev-parse', 'HEAD')
    if git(ROOT, 'status', '--porcelain') or out.is_relative_to(ROOT):
        raise ValueError('Use a clean checkout and a new output directory outside the repository')
    if reference_marker_kit is not None and any(
        part.casefold() in ('adobe', 'mediacore', 'plug-ins', 'plugins') or
        part.casefold().startswith('adobe ') for part in out.parts
    ):
        raise ValueError('The private reference must stay outside Adobe directories')
    out.mkdir(mode=0o700)
    build_id = secrets.token_hex(16)
    env = dict(os.environ, PACKAGE_BUILD_ID=build_id, GITHUB_SHA=commit, CI='true',
               CARGO_TARGET_DIR=str(ROOT / 'agent/target'))
    env.pop('AEHL_SELECTED_REFERENCE_ROOT', None)
    temporary_manifest = None
    if reference_marker_kit is not None:
        sys.path.insert(0, str(ROOT / 'experiments/ordinary_discovery'))
        import selected_module
        selected = selected_module.stage_agent_selection(reference_marker_kit, out)
        env['AEHL_SELECTED_REFERENCE_ROOT'] = str(selected)
        # Use the exact same input checks as the standalone selector. The old
        # kit manifest contains launch details and must not enter this package.
        temporary_manifest = out / reference_marker_kit.name / 'manifest.json'
        temporary_manifest.parent.mkdir(mode=0o700)
        with temporary_manifest.open('xb') as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(selected_module.read(reference_marker_kit / 'manifest.json', 1024 * 1024))
    try:
        subprocess.run(['cargo', 'build', '--locked', '--offline', '--manifest-path',
                        'agent/Cargo.toml', '--release', '--target', TARGET], cwd=ROOT, env=env, check=True)
    finally:
        if temporary_manifest is not None:
            temporary_manifest.unlink()
            temporary_manifest.parent.rmdir()
    src = Path(env['CARGO_TARGET_DIR']) / TARGET / 'release'
    kit = out / 'kit'
    bundle = kit / 'AEHotLoaderAgent.plugin'
    contents = bundle / 'Contents'
    binary = contents / 'MacOS/AEHotLoaderAgent'
    binary.parent.mkdir(parents=True)
    (contents / 'Resources').mkdir()
    shutil.copy2(src / 'libae_hot_loader_agent.dylib', binary)
    shutil.copy2(src / 'ae_hot_loader_agent.rsrc', contents / 'Resources/AEHotLoaderAgent.rsrc')
    shutil.copy2(src / 'ae_hot_loader_agent_PkgInfo', contents / 'PkgInfo')
    info = plistlib.loads((src / 'ae_hot_loader_agent_Info.plist').read_bytes())
    info.update(CFBundleExecutable=binary.name, CFBundleIdentifier='com.os3kov.AEHotLoader.Agent')
    (contents / 'Info.plist').write_bytes(plistlib.dumps(info))
    subprocess.run(['/usr/bin/codesign', '--force', '--sign', '-', bundle], check=True)
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', bundle], check=True)
    record = verify(binary, commit, build_id, ROOT / 'agent/Cargo.lock',
                    selected_reference=SELECTED_REFERENCE if reference_marker_kit is not None else None)
    (out / 'identity.json').write_text(json.dumps(record, indent=2))
    build_panel.build(ROOT, kit / 'AE Hot Loader.jsx', env)
    for relative in SCRIPTS:
        destination = out / 'experiments' / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'experiments' / relative, destination)
    if git(ROOT, 'rev-parse', 'HEAD') != commit or git(ROOT, 'status', '--porcelain'):
        raise ValueError('Source changed during packaging')
    files = {str(p.relative_to(out)): digest(p) for p in out.rglob('*') if p.is_file()}
    manifest = out / 'manifest.json'
    spec = dict(build_id=build_id, commit=commit, files=files)
    if reference_marker_kit is not None:
        spec.update(selected_reference=SELECTED_REFERENCE, selected_root=str(selected))
    manifest.write_text(json.dumps(spec, sort_keys=True))
    pin = digest(manifest)
    command = out / 'RUN_ONCE.command'
    # Validate frozen local helpers before Python imports any of them.
    command.write_text('#!/bin/zsh -f\nset -eu\ncd -- ' + shlex.quote(str(out)) +
                       '\n/usr/bin/shasum -a 256 -c <<\'PINS\'\n' +
                       ''.join(f'{files["experiments/" + p]}  experiments/{p}\n' for p in SCRIPTS) +
                       'PINS\nexec ' + shlex.quote(sys.executable) +
                       ' -I -S -B experiments/addressed_agent/launch.py ' + pin + ' "$@"\n')
    command.chmod(0o700)
    print(json.dumps(dict(command=str(command), manifest_sha256=pin, command_sha256=digest(command),
                          build_id=build_id, commit=commit), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--reference-marker-kit', type=Path,
                        help='prepare and pin the private step 3 marker outside Adobe directories')
    args = parser.parse_args()
    build(args.out.resolve(), args.reference_marker_kit)
