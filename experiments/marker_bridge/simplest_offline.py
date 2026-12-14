"""Build and check the isolated Simplest bridge against the accepted AE reference.

Only the test host loads the bridge. No installation, AE session or guest rebuild.
"""
import argparse
from datetime import datetime, timezone
import importlib.util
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

EXPORTS = guest.EXPORTS
compare = guest.compare
MODES = {'plain': [], 'asan_ubsan': ['-fsanitize=address,undefined', '-fno-sanitize-recover=all'],
         'tsan': ['-fsanitize=thread']}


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
                  native=guest.NATIVE, native_report_sha256=guest.REPORT, native_manifest_sha256=guest.MANIFEST,
                  version=guest.VERSION, files=guest.FILES, receipt_sha256=guest.RECEIPT,
                  install='NOT RUN', AE_load='NOT RUN', modes={})
    try:
        pins = build.sdk_files(sdk)
        frames = guest.native_frames(pins, reference)
        report.update(sdk_files=pins, compiler=build.run('/usr/bin/clang++', '--version'),
                      system_sdk=build.run('/usr/bin/xcrun', '--show-sdk-version'))
        (out / 'logs').mkdir(mode=0o700)
        bundle = guest.stage(guest.KIT, out, 'bridge')
        config = out / 'SimplestConfig.hpp'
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
