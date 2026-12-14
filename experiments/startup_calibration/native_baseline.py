"""Offline verification of pinned native motion references. Never launches a host."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

REVISION = '8db83af2b881cce716339783cec0249bcba1bb31'
# The paired report pins all fourteen native PNG and decoded RGBA hashes.
# Only its three Glow frames qualify as the single-effect reference.
FIXTURE_RUN = '097e5b520d70407bb57bd9f22a11aeba'
FIXTURE_REPORT_SHA = 'c25e7eb27c6712da254d3986fd378d40993a046a0dfb12db8c8449b13b282965'
FIXTURE_MANIFEST_SHA = 'c01404abf336ed98932979d6ac7a3b5aea1962e12611965d3853a272545ee25d'
FIXTURE_CONFIG_SHA = 'dda37ab95e7fdfea53e35e439bc1f2732ae72f1c7cd798b24f4742591a2b4d5b'
FIXTURE_COMMIT = 'bfabd95ce640c36934b2c0bbf83178fd1735835e'
FIXTURE_SOURCE_SHA = '317f7945de07ffb6acfa2b2431f7b9b2fc280aae8cc588dd4f9ec1ac90ab9a14'

# Exact manifests pin original source inventories, SDK inputs, commands and signed bundle files.
PINS = {
    '9963cce7b70949d1b45a1e8b9ed8bc73': (
        'd15c1147c07ed649a1709bfebfe1e088fdd1e3bb76dabcb3b38d0e9c49d4c7fb',
        '7cee62143fbc6ea68810fb30d07249bc9535b83d3cbe2ae53d56d4babd08faa9',
        'aa35cd4dbe1940ff5e44f91c2a911aadcd3899bfc2c2bb50d53ed6d46da8335e'),
    '5c3fbee435b34f029c9f8481df0ea0b0': (
        '5d6f4ac0065388e03ed5ace0d7273b44175e5e31be9f3d16108b2e2bc0e15d9e',
        '08a77d77ca272ef5a629216ebfb7e165530613dd9400c2856608b684623f0678',
        '5be4704388d3608a358cf4e8fb23f1a659dafeef8fbc8e019cd42de9ad3be14b'),
}


def need(ok, message):
    if not ok:
        raise ValueError('Native reference: ' + message)


def identity(record, native, manifest):
    run = native['run_id']
    need(run in PINS and hashlib.sha256(manifest).hexdigest() == PINS[run][0]
         and json.loads(manifest) == native, 'unreviewed native manifest')
    source = record['source']
    need(record.get('generic') == 'universal' and record.get('generic_runtime') is True
         and native['source']['commit'] == REVISION and source['clean'] is True
         and re.fullmatch('[0-9a-f]{40}', source['commit'])
         and record['config']['calibration_executable'] == native['config']['calibration_executable']
         and all(record[k] == native[k] for k in ('compiler', 'system_sdk', 'sdk_files')),
         'host, SDK or toolchain mismatch')
    for file in ('MotionScene.hpp', 'QueueControl.hpp', 'png_frame.py', 'identity.py'):
        key = 'experiments/startup_calibration/' + file
        need(source['tracked_sha256'][key] == native['source']['tracked_sha256'][key], 'changed input ' + key)
    return dict(native_commit=REVISION, manifest_sha256=PINS[run][0], report_sha256=PINS[run][1],
                config_sha256=PINS[run][2], build=record['build_id'], source_sha256=source['inventory_sha256'],
                signed_binaries=[item['binary_sha256'] for item in native['bundles']])


def verify(record, native, manifest):
    """A same-source run retains the original policy. Cross-revision runs require offline proof."""
    if native['source'] == record['source'] and 'native_baselines' not in record:
        return True
    proof = identity(record, native, manifest)
    stored = record.get('native_baselines', {})
    need(stored.keys() == PINS.keys() and stored[native['run_id']] == proof
         and record['native_reference_sha256'] == proof['report_sha256'], 'missing or changed offline proof')
    return True


def command(*args):
    subprocess.run(args, check=True, timeout=90, stdin=subprocess.DEVNULL, capture_output=True)


def verify_artifacts(native, out, common):
    """Recheck native files on disk on every replay of a cross-revision reference."""
    digest = FIXTURE_CONFIG_SHA if native['run_id'] == FIXTURE_RUN else PINS[native['run_id']][2]
    need(common.sha(out / 'CalibrationConfig.hpp') == digest, 'changed native configuration')
    for item in native['bundles']:
        original = out / item['bundle']
        need(common.bundle_hashes(original) == item['files'], 'original bundle changed')
        command('/usr/bin/codesign', '--verify', '--strict', original)


def verify_fixture(record, native, manifest, out, common):
    """Accept one immutable two-scene capture solely for the isolated Glow run."""
    need(record.get('isolated_glow') is True and record.get('generic') == 'universal'
         and record.get('generic_auto') is True and record.get('generic_runtime') is True
         and record.get('scene_profile') == 'glow' and 'slotset' in record
         and not {'scene_pair', 'generic_project', 'native_baselines', 'scene_records'}.intersection(record)
         and record['native_reference_sha256'] == FIXTURE_REPORT_SHA
         and hashlib.sha256(manifest).hexdigest() == FIXTURE_MANIFEST_SHA
         and json.loads(manifest) == native and native['run_id'] == FIXTURE_RUN
         and native['build_id'] == FIXTURE_COMMIT + ':' + FIXTURE_RUN
         and native['source']['commit'] == FIXTURE_COMMIT
         and native['source']['inventory_sha256'] == FIXTURE_SOURCE_SHA, 'unexpected Glow capture or scope')
    current = record['source']
    inventory = json.dumps(current['tracked_sha256'], sort_keys=True, separators=(',', ':')).encode()
    need(current['clean'] is True and re.fullmatch('[0-9a-f]{40}', current['commit'])
         and hashlib.sha256(inventory).hexdigest() == current['inventory_sha256']
         and record['build_id'] == current['commit'] + ':' + record['run_id']
         and record['config']['calibration_executable'] == native['config']['calibration_executable']
         and all(record[k] == native[k] for k in ('compiler', 'system_sdk', 'sdk_files')),
         'source identity, host, SDK or compiler changed')
    for file in ('GlowScene.hpp', 'GlowControls.hpp', 'TwixtorScene.hpp', 'TwixtorControls.hpp',
                 'SceneControls.hpp', 'QueueControl.hpp', 'png_frame.py', 'identity.py'):
        key = 'experiments/startup_calibration/' + file
        need(current['tracked_sha256'][key] == native['source']['tracked_sha256'][key],
             'changed fixture input ' + key)
    verify_artifacts(native, out, common)


def reproduce(record, reference, sdk):
    """Rebuild the *native* code at current HEAD with the original identities, never in the original output."""
    live = reference.live
    common = live.common
    proofs = {}
    for run, (_, _, config_sha) in PINS.items():
        out = live.ROOT / 'build-ae-hot-loader' / ('startup-calibration-' + run)
        common.private_directory(out)
        manifest = common.read(out / 'manifest.json', 4 * 1024 * 1024)
        native = json.loads(manifest)
        need(run == native['run_id'], 'wrong reference path')
        proof = identity(record, native, manifest)
        verify_artifacts(native, out, common)
        live.verify_native_motion(native, out)
        for item in native['bundles']:
            original = out / item['bundle']
            with tempfile.TemporaryDirectory(prefix='aehl-native-check-') as directory:
                copy = Path(directory).resolve() / original.name
                shutil.copytree(original, copy, symlinks=True)
                need(common.bundle_hashes(copy) == item['files'], 'copied bundle changed')
                binary = copy / 'Contents/MacOS' / copy.stem
                binary.unlink()
                # Use only the exact compile command authenticated by the pinned manifest digest.
                args = item['command'].copy()
                source = Path(args[args.index('-o')-1])
                need(args[0] == 'clang++' and source.parent == live.ROOT / 'experiments/startup_calibration'
                     and '-I' + str(sdk / 'Headers') in args and '-I' + str(out) in args, 'build path changed')
                args[args.index('-o')+1] = str(binary)
                command('/usr/bin/clang++', *args[1:])
                command('/usr/bin/codesign', '--force', '--sign', '-', copy)
                command('/usr/bin/codesign', '--verify', '--strict', copy)
                need(common.bundle_hashes(copy) == item['files'] and common.sha(binary) == item['binary_sha256'],
                     'rebuilt native artifact differs')
        need(common.sha(out / 'CalibrationConfig.hpp') == config_sha, 'configuration changed during rebuild')
        proofs[run] = proof
    for run, proof in proofs.items():
        output = live.ROOT / 'build-ae-hot-loader' / ('startup-calibration-' + run)
        reference.native_reference(dict(record, native_baselines=proofs, native_reference=str(output),
                                        native_reference_sha256=proof['report_sha256']))
    return proofs
