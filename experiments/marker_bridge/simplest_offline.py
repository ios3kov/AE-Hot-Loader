"""Build and check the isolated Simplest bridge against the accepted AE reference.

Only the test host loads the bridge. No installation, AE session or guest rebuild.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / 'build-ae-hot-loader'
CALIBRATION = HERE.parent / 'startup_calibration'
spec = importlib.util.spec_from_file_location('calibration_build', CALIBRATION / 'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
guest = build.load('simplest_guest', HERE / 'simplest.py')
reference = build.load('simplest_reference', CALIBRATION / 'reference.py')
common = reference.live.common
need = reference.need

# Accepted 3.2 run. Its historical manifest pins both the SDK and guest version.
NATIVE = '4507d71b5eb24082862f7bf74c408e19'
MANIFEST = 'c072b075160d7570429b2f628866888780419a1bd19488a00a91a28d2e22da59'
REPORT = 'b8af7e84a2ecd03d9c1693b11c633b5ae0d3726df480d8632caf6097ca829415'
RGBA = {
    'A': '7815d79e5fe4ddb430494fc740a90caac59c25c3d3ef4786064ea7aac336618d',
    'B': '69178613244d1118f1dc25297881d43711b51d39d764a92cc1c92e2fd318b5bd',
    'OFF': '132ec25af41902e217557d812915632de023968f61dd1e566f8435b448d328c5',
}
EXPORTS = ('_EffectMain', '_AEHL_MarkerBuildIdentity', '_AEHL_MarkerStartupState',
           '_PluginDataEntryFunction2', '_AEHL_SimplestConnect', '_AEHL_BridgeCounter')
MODES = {'plain': [], 'asan_ubsan': ['-fsanitize=address,undefined', '-fno-sanitize-recover=all'],
         'tsan': ['-fsanitize=thread']}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native_frames(sdk_files):
    base = OUTPUT / ('startup-calibration-' + NATIVE)
    work = Path.home() / 'Library/Application Support' / ('AEHL-reference-' + NATIVE)
    manifest = common.read(base / 'manifest.json', 4 * 1024 * 1024)
    raw = common.read(work / 'report-1797242081709011000.json', 64 * 1024)
    need(digest(manifest) == MANIFEST and digest(raw) == REPORT, 'native evidence changed')
    record, report = json.loads(manifest), json.loads(raw)
    need(report['build'] == record['run_id'] == NATIVE and report['manifest_sha256'] == MANIFEST
         and record['sdk_files'] == sdk_files and report['registration_scope'] == 'NATIVE'
         and report['reference'] == 'PASS' and report['cleanup'] == 'RESTORED', 'native scope or SDK differs')
    guest.verify_simplest(record, base)
    control = base / 'control'
    checked = reference.evidence(record, control, report['owned_process'])
    need(checked.items() <= report.items(), 'native queue receipts changed')
    frames = {}
    for state, expected in RGBA.items():
        filename = 'control00001.png' if state == 'A' else 'control00002.png'
        data = common.read(control / ('queue-' + state) / filename, reference.live.png.MAX_FILE)
        rgba, info = reference.live.png.decode(data)
        job = report['frames']['jobs'][state]
        need(info['source_channels'] == 4 and digest(data) == job['png_sha256']
             and digest(rgba) == job['rgba_sha256'] == expected, 'native PNG changed: ' + state)
        frames[state] = rgba
    return frames


def compare(log, build, frames):
    """Require one fresh, complete transcript. Diagnostics on stderr also fail the run."""
    need(isinstance(log, bytes) and len(log) <= 80000 and frames.keys() == RGBA.keys(),
         'unexpected bridge output')
    lines = log.split(b'\n')
    need(len(lines) == 7 and lines[:2] == [b'AEHL-SIMPLEST-OFFLINE-1', b'BUILD=' + build.encode('ascii')]
         and lines[-2:] == [b'PARTIAL_REFUSED=8 PREVIOUS_PRESERVED=1 RETRY=PASS CLEANUP=PASS', b''],
         'incomplete bridge run, diagnostic or missing refusal evidence')
    results = {}
    for state, line in zip(RGBA, lines[2:5]):
        prefix = ('FRAME_' + state + '=').encode('ascii')
        need(line.startswith(prefix) and len(line) == len(prefix) + 64 * 48 * 8, 'invalid frame: ' + state)
        argb = bytes.fromhex(line[len(prefix):].decode('ascii'))
        need(len(argb) == 64 * 48 * 4, 'invalid ARGB8 size: ' + state)
        rgba = bytearray(len(argb))
        for channel in range(4):
            rgba[channel::4] = argb[(channel + 1) % 4::4]
        results[state] = digest(rgba)
        need(rgba == frames[state] and results[state] == RGBA[state], 'RGBA8 mismatch: ' + state)
    return results


def run_mode(out, mode, flags, build_id, sdk, bundle, frames, result):
    logs = out / 'logs'

    def command(label, argv):
        path = logs / (mode + '-' + label + '.log')
        argv = list(map(str, argv))
        step = build.checks.run_command(argv, ROOT, path)
        result['steps'].append(dict(step, command=argv, sha256=common.sha(path)))
        need(step['status'] == 'PASS', 'failed ' + path.name)
        return common.read(path, build.checks.MAX_LOG)

    headers = sdk / 'Headers'
    base = ['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-mmacosx-version-min=12.0',
            '-Wall', '-Wextra', '-Werror', '-fno-omit-frame-pointer', *flags,
            '-I' + str(headers), '-I' + str(headers / 'SP'), '-I' + str(out),
            '-DAEHL_BUILD_ID=' + build.cpp(build_id), '-DAEHL_REFERENCE_QUEUE=1']
    bridge = out / ('bridge-' + mode)
    host = out / ('host-' + mode)
    command('bridge', base + ['-bundle', '-fvisibility=hidden', '-DAEHL_MARKER_SEED=0x345678u',
                              '-Wl,' + ','.join('-exported_symbol,' + symbol for symbol in EXPORTS),
                              HERE / 'SimplestBridge.cpp', '-o', bridge])
    command('host', base + [ROOT / 'tests/simplest_bridge.cpp', '-o', host])
    for path in (bridge, host):
        command(path.name + '-sign', ['/usr/bin/codesign', '--force', '--sign', '-', path])
        command(path.name + '-verify', ['/usr/bin/codesign', '--verify', '--strict', path])
        result[path.name] = common.sha(path)
    exported = command('exports', ['/usr/bin/nm', '-arch', 'arm64', '-gU', bridge])
    need({line.split()[-1].decode() for line in exported.splitlines()} == set(EXPORTS), 'bridge ABI differs')

    def verify_inputs():
        guest.verify_bundle(bundle)
        need(set(bundle.parent.iterdir()) == {bundle}, 'unexpected guest inventory')
        need(all(common.sha(path) == result[path.name] for path in (bridge, host)), 'binary changed during run')

    invocation = [host, bridge, bundle / guest.BINARY]
    verify_inputs()
    raw = command('run', invocation)
    verify_inputs()
    result.update(rgba_sha256=compare(raw, build_id, frames), differing_channels=0,
                  partial_pixels=8, previous_preserved=True, retry='PASS', cleanup='PASS')
    refusal = command('setup-release', invocation + ['--fail-setup-release'])
    verify_inputs()
    need(refusal == b'SETUP_RELEASE_REFUSED=PASS CLEANUP=PASS\n', 'setup release refusal not confirmed')
    result.update(setup_release_refused='PASS', status='PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', required=True, type=Path, help='AE SDK 25.6_61 Examples')
    parser.add_argument('--expected-commit', required=True)
    args = parser.parse_args()
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'requires macOS arm64')
    need(not any(key.startswith(('DYLD_', 'ASAN_', 'TSAN_', 'UBSAN_', 'LSAN_')) for key in os.environ),
         'custom loader or sanitizer environment')
    source = build.checks.source_identity(ROOT, args.expected_commit)
    need(source['commit'] == args.expected_commit and
         {'experiments/marker_bridge/SimplestBridge.cpp', 'tests/simplest_bridge.cpp',
          'experiments/marker_bridge/simplest_offline.py'} <= source['tracked_sha256'].keys(),
         'expected an exact commit containing the bridge, test and runner')
    sdk = args.sdk.resolve(strict=True)
    run_id = uuid.uuid4().hex
    out = OUTPUT / ('simplest-offline-' + run_id)
    common.no_links(OUTPUT)
    out.mkdir(mode=0o700)
    common.private_directory(out, empty=True)
    print(out, flush=True)
    report = dict(schema='AEHL-SIMPLEST-OFFLINE-1', status='FAIL', run_id=run_id,
                  started=datetime.now(timezone.utc).isoformat(), commit=source['commit'],
                  inventory_sha256=source['inventory_sha256'], os=platform.platform(), sdk=str(sdk),
                  native=NATIVE, native_report_sha256=REPORT, native_manifest_sha256=MANIFEST,
                  version=guest.VERSION, files=guest.FILES, receipt_sha256=guest.RECEIPT,
                  install='NOT RUN', AE_load='NOT RUN', modes={})
    try:
        pins = build.sdk_files(sdk)
        frames = native_frames(pins)
        report.update(sdk_files=pins, compiler=build.run('/usr/bin/clang++', '--version'),
                      system_sdk=build.run('/usr/bin/xcrun', '--show-sdk-version'))
        (out / 'logs').mkdir(mode=0o700)
        private = out / 'private'
        private.mkdir(mode=0o700)
        bundle = guest.stage(guest.KIT, private, 'native')
        config = out / 'SimplestConfig.hpp'
        with config.open('x') as stream:
            stream.write('static constexpr const char* simplest_root = ' + build.cpp(str(private)) + ';\n')
        report['config_sha256'] = common.sha(config)
        for mode, flags in MODES.items():
            build_id = source['commit'] + ':' + uuid.uuid4().hex
            result = dict(build_id=build_id, status='FAIL', steps=[])
            report['modes'][mode] = result
            run_mode(out, mode, flags, build_id, sdk, bundle, frames, result)
        need(common.sha(config) == report['config_sha256'] and build.sdk_files(sdk) == pins and
             build.checks.source_identity(ROOT, args.expected_commit) == source, 'configuration, SDK or source changed')
        report['status'] = 'PASS'
    except (Exception, KeyboardInterrupt) as error:
        report['error'] = str(error) or type(error).__name__
        raise
    finally:
        report['finished'] = datetime.now(timezone.utc).isoformat()
        build.checks.write_json(out / 'report.json', report)
        print(report['status'], 'report_sha256=' + common.sha(out / 'report.json'))


if __name__ == '__main__':
    main()
