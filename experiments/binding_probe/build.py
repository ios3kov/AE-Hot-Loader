"""Build the offline AEGP and matching panel in a new private directory. Never install."""
import argparse
import ctypes
import json
from pathlib import Path
import plistlib
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'ordinary_discovery'
sys.path.insert(0, str(SHARED))
from build_no_scan_directory_probe import EXPECTED_HOST, cpp, run, sha

PINS = {
    'Headers/AE_GeneralPlug.h': '30d12ec3eb5af1a902c7414053b1be1da0204b226e0b1cdc71272be1e137000c',
    'Resources/AE_General.r': 'a21776f5087f4afb6a63d1c815696b44e3b68bc166546c3a9cf0a7d791eb60c5',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', required=True, type=Path, help='SDK 25.6_61 Examples directory')
    parser.add_argument('--out', required=True, type=Path, help='new offline output directory')
    args = parser.parse_args()
    sdk = args.sdk.resolve(strict=True)
    out = args.out.resolve()
    for name, digest in PINS.items():
        if sha(sdk / name) != digest:
            parser.error('unexpected SDK input: ' + name)
    sources = [HERE / f for f in ('build.py', 'verify.py', 'Probe.cpp', 'Protocol.hpp', 'Panel.jsx')]
    sources += [SHARED / f for f in ('build_no_scan_directory_probe.py', 'PicaProbeHost.hpp',
                                    'ResourcePassJournal.hpp', 'ResourcePassGate.hpp')]
    inputs = {str(p.relative_to(HERE.parent)): sha(p) for p in sources}
    out.mkdir(mode=0o700)
    control = out / 'control'
    control.mkdir(mode=0o700)
    build, reply = secrets.token_hex(16), secrets.token_hex(16)
    config = dict(build=build, reply=reply, host=EXPECTED_HOST, control=control)
    (out / 'ProbeConfig.hpp').write_text(''.join(
        f'static constexpr const char* {key} = {cpp(value)};\n' for key, value in config.items()))
    panel = (HERE / 'Panel.jsx').read_text()
    for key in ('build', 'reply', 'control'):
        panel = panel.replace('"' + '@' + key.upper() + '@' + ('/' if key == 'control' else '') + '"',
                              cpp(str(config[key]) + ('/' if key == 'control' else '')))
    (out / 'Panel.jsx').write_text(panel)
    stem = 'AEHLBinding'
    bundle = out / (stem + '.plugin')
    contents = bundle / 'Contents'
    (contents / 'MacOS').mkdir(parents=True)
    (contents / 'Resources').mkdir()
    (contents / 'Info.plist').write_bytes(plistlib.dumps(dict(
        CFBundleExecutable=stem, CFBundleName=stem, CFBundleIdentifier='com.os3kov.AEHotLoader.Binding.' + build,
        CFBundlePackageType='AEgx', CFBundleSignature='FXTC', CFBundleVersion='1', LSRequiresCarbon=True)))
    resource = out / 'Probe.r'
    resource.write_text('''#include "AE_General.r"
resource 'PiPL' (16000) {{
Kind { AEGP }, Name { "AEHLBinding" }, Category { "General Plugin" }, CodeMacARM64 { "EntryPointFunc" }
}};
''')
    run('Rez', '-useDF', '-i', str(sdk / 'Resources'), str(resource),
        '-o', str(contents / 'Resources' / (stem + '.rsrc')))
    binary = contents / 'MacOS' / stem
    command = ['clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0',
               '-Wall', '-Wextra', '-Werror', '-O2', '-bundle', '-fvisibility=hidden',
               '-Wl,-exported_symbol,_EntryPointFunc', '-I' + str(out), '-I' + str(sdk / 'Headers'),
               '-I' + str(sdk / 'Headers/SP'), str(HERE / 'Probe.cpp'), '-o', str(binary)]
    subprocess.run(command, check=True, timeout=120)
    run('codesign', '--force', '--sign', '-', str(bundle))
    run('codesign', '--verify', '--strict', str(bundle))
    if [line.split()[-1] for line in run('nm', '-gU', str(binary)).splitlines()] != ['_EntryPointFunc']:
        raise ValueError('unexpected exports')
    entry = ctypes.CDLL(str(binary)).EntryPointFunc
    entry.argtypes = [ctypes.c_void_p, ctypes.c_int32, ctypes.c_int32, ctypes.c_int32, ctypes.c_void_p]
    if entry(None, 0, 0, 0, None) != 0 or list(control.iterdir()):
        raise ValueError('inert entry failed')
    if any(sha(HERE.parent / name) != digest for name, digest in inputs.items()):
        raise ValueError('source changed during build')
    manifest = dict(build_id=build, source_inputs=inputs, sdk_pins=PINS, command=command,
                    compiler=run('clang++', '--version'), ae_runtime='NOT_RUN',
                    files={str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()})
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print(build, sha(binary))
    print("manifest_sha256", sha(out / 'manifest.json'))


if __name__ == '__main__':
    main()
