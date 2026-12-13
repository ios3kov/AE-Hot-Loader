"""Build a single-use, standalone diagnostic kit. Never install or start AE."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile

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


def build_reader(kit, build_id, sdk, recovery=False, reader_lease=False):
    """One signed startup effect with a unique match. No reference marker code enters it."""
    sys.path.insert(0, str(ROOT / 'experiments/ordinary_discovery'))
    from build_registration_pair import pipl
    name = 'AEHL MFR ' + build_id[:12]
    match = 'AEHL.MFR.' + build_id[:22]
    data = pipl(name, match, out_flags=4, out_flags2=1 << 27)
    bundle = kit / 'AEHLMFR.plugin'
    contents = bundle / 'Contents'
    binary = contents / 'MacOS/AEHLMFR'
    binary.parent.mkdir(parents=True)
    resources = contents / 'Resources'
    resources.mkdir()
    info = dict(CFBundleExecutable=binary.name, CFBundleIdentifier='com.os3kov.AEHL.MFR.' + build_id,
                CFBundlePackageType='eFKT', CFBundleSignature='FXTC', CFBundleVersion='1', LSRequiresCarbon=True)
    (contents / 'Info.plist').write_bytes(plistlib.dumps(info))
    text = "data 'PiPL' (16000) {\n" + '\n'.join(
        '$"' + data[i:i+32].hex() + '"' for i in range(0, len(data), 32)) + '\n};\n'
    resource = resources / 'AEHLMFR.rsrc'
    with tempfile.TemporaryDirectory(prefix='mfr-rez-') as directory:
        source = Path(directory) / 'reader.r'
        source.write_text(text, encoding='ascii')
        subprocess.run(['Rez', '-useDF', source, '-o', resource], check=True, timeout=30)
    dump = subprocess.check_output(['DeRez', '-useDF', '-only', 'PiPL', resource], timeout=30)
    if bytes.fromhex(b''.join(re.findall(rb'\$"([0-9A-Fa-f ]+)"', dump)).decode()) != data:
        raise ValueError('Wrong MFR PiPL data')
    media = Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore'
    agent = media / ('AEHLDiagnostics-' + build_id[:12] + '.plugin') / 'Contents/MacOS/AEHotLoaderAgent'
    subprocess.run(['clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0', '-O2',
                    '-bundle', '-fvisibility=hidden', '-Wall', '-Wextra', '-Werror',
                    '-I' + str(sdk / 'Headers'), '-I' + str(sdk / 'Headers/SP'),
                    *(['-DAEHL_MFR_RECOVERY=1'] if recovery else []),
                    *(['-DAEHL_MFR_READER_LEASE=1'] if reader_lease else []),
                    '-DAEHL_MFR_BUILD=' + json.dumps(build_id), '-DAEHL_MFR_AGENT=' + json.dumps(str(agent)),
                    '-DAEHL_MFR_NAME=' + json.dumps(name), '-DAEHL_MFR_MATCH=' + json.dumps(match),
                    '-Wl,-exported_symbol,_EffectMain,-exported_symbol,_PluginDataEntryFunction2',
                    Path(__file__).with_name('MfrEffect.cpp'), '-o', binary], check=True, timeout=90)
    subprocess.run(['/usr/bin/codesign', '--force', '--sign', '-', bundle], check=True, timeout=30)
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', bundle], check=True, timeout=30)
    exports = subprocess.check_output(['nm', '-gU', binary], text=True, timeout=20)
    if {line.split()[-1] for line in exports.splitlines()} != {'_EffectMain', '_PluginDataEntryFunction2'}:
        raise ValueError('Wrong MFR exports')


def build(out, reference_marker_kit=None, mfr_sdk=None, recovery=False, reader_lease=False,
          selected_admission_sdk=None):
    if selected_admission_sdk is not None and (reference_marker_kit is None or mfr_sdk is not None):
        raise ValueError('Selected admission requires the pinned reference without the MFR profile')
    if reader_lease and not recovery:
        raise ValueError('A reader lease requires --mfr-recovery')
    if recovery and mfr_sdk is None:
        raise ValueError('Recovery requires the opt-in MFR profile')
    commit = git(ROOT, 'rev-parse', 'HEAD')
    if git(ROOT, 'status', '--porcelain') or out.is_relative_to(ROOT):
        raise ValueError('Use a clean checkout and a new output directory outside the repository')
    if mfr_sdk is not None and (reference_marker_kit is None or not str(out).isascii()):
        raise ValueError('MFR requires the pinned reference and an ASCII output path')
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
    env.pop('AEHL_SELECTED_ADMISSION_SDK', None)
    env.pop('AEHL_MFR_SDK', None)
    env.pop('AEHL_MFR_RECOVERY', None)
    env.pop('AEHL_MFR_READER_LEASE', None)
    if reader_lease:
        env['AEHL_MFR_READER_LEASE'] = '1'
    if recovery:
        env['AEHL_MFR_RECOVERY'] = '1'
    scripts = list(SCRIPTS)
    temporary_manifest = None
    if reference_marker_kit is not None:
        sys.path.insert(0, str(ROOT / 'experiments/ordinary_discovery'))
        import selected_module
        selected = selected_module.stage_agent_selection(reference_marker_kit, out)
        env['AEHL_SELECTED_REFERENCE_ROOT'] = str(selected)
        sdk = mfr_sdk or selected_admission_sdk
        if sdk is not None:
            sdk = sdk.resolve(strict=True)
            path = ROOT / 'experiments/startup_calibration/build.py'
            loader = importlib.util.spec_from_file_location('selected_sdk_checks', path)
            calibration = importlib.util.module_from_spec(loader)
            loader.loader.exec_module(calibration)
            source = reference_marker_kit / 'manifest.json'
            if digest(source) != selected_module._MARKER_MANIFEST or \
                    calibration.sdk_files(sdk) != json.loads(source.read_bytes())['sdk_files']:
                raise ValueError('The selected profile requires the exact reference SDK files')
        if selected_admission_sdk is not None:
            env['AEHL_SELECTED_ADMISSION_SDK'] = str(sdk)
        if mfr_sdk is not None:
            mfr_sdk = sdk
            env['AEHL_MFR_SDK'] = str(mfr_sdk)
            scripts += ['addressed_agent/mfr.py', 'startup_calibration/oracle.py',
                        'startup_calibration/png_frame.py']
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
    if mfr_sdk is not None:
        build_reader(kit, build_id, mfr_sdk, recovery, reader_lease)
    for relative in scripts:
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
    if selected_admission_sdk is not None:
        spec.update(selected_admission=True)
    if mfr_sdk is not None:
        spec.update(mfr=True)
        if recovery:
            spec.update(mfr_recovery=True)
        if reader_lease:
            spec.update(mfr_reader_lease=True)
    manifest.write_text(json.dumps(spec, sort_keys=True))
    pin = digest(manifest)
    command = out / 'RUN_ONCE.command'
    # Validate frozen local helpers before Python imports any of them.
    command.write_text('#!/bin/zsh -f\nset -eu\ncd -- ' + shlex.quote(str(out)) +
                       '\n/usr/bin/shasum -a 256 -c <<\'PINS\'\n' +
                       ''.join(f'{files["experiments/" + p]}  experiments/{p}\n' for p in scripts) +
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
    parser.add_argument('--selected-admission-sdk', type=Path,
                        help='check the selected marker and installed keys without registration using SDK 25.6_61 Examples')
    parser.add_argument('--mfr-sdk', type=Path, help='opt in to one 23-frame job using SDK 25.6_61 Examples')
    parser.add_argument('--mfr-recovery', action='store_true',
                        help='cancel one bound agent read before authorizing the 23-frame job')
    parser.add_argument('--mfr-reader-lease', action='store_true',
                        help='retain only the already loaded diagnostic reader across both recovery phases')
    args = parser.parse_args()
    build(args.out.resolve(), args.reference_marker_kit, args.mfr_sdk, args.mfr_recovery,
          args.mfr_reader_lease, args.selected_admission_sdk)
