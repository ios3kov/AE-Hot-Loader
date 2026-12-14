"""Stage the reviewed Simplest reference without executing or re-signing it."""
import hashlib
import os
from pathlib import Path
import stat
import subprocess

KIT = (Path(__file__).resolve().parents[2] /
       'build-ae-hot-loader/third-party/simplest-83dcc93734fd-arm64')
RECEIPT = '4494cc348e72572ba9454e569ee348de603b80bf8b22e66586278215334710fd'
PIPL = 'f81d59910c699eb5ac2f8969e9e7693547c2eb02746b2c41f40114d4b134c6a9'
BUNDLE = 'Simplest.plugin'
BINARY = 'Contents/MacOS/Simplest'
MATCH = 'ADBE Simplest'
VERSION = 524288
FILES = {
    'Contents/Info.plist': 'fd834570c40e049232cc083333a560c065318805878b682fba7f1da139dcf6c9',
    BINARY: '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b',
    'Contents/PkgInfo': 'e13c5afd5f73acd972f0bc6472b86b8b0adf50bb82ed19a4680978469d45675a',
    'Contents/Resources/Simplest.rsrc': '7bde50d4c31f3d5fc5612523e4b9f61b6694987ae02d434f43b347a54470ff00',
    'Contents/_CodeSignature/CodeResources': 'e9e1927c93846a74309e0913a205760223dcf20bf1d13a2bd49e848d231f5997',
}
DIRS = {parent for file in FILES for parent in Path(file).parents}


def need(condition, subject):
    if not condition:
        raise ValueError(f'unexpected Simplest {subject}')


def private(path):
    info = path.lstat()
    need(stat.S_ISDIR(info.st_mode) and path.resolve(strict=True) == path and
         info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700, 'directory')


def read(path, digest, mode):
    info = path.lstat()
    limit = 491600 if digest == FILES[BINARY] else 8192
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
         and stat.S_IMODE(info.st_mode) == mode and 0 < info.st_size <= limit, path.name)
    flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW_ANY', os.O_NOFOLLOW)
    with os.fdopen(os.open(path, flags), 'rb') as stream:
        need(os.path.samestat(info, os.fstat(stream.fileno())), path.name)
        data = stream.read(limit + 1)
    need(len(data) == info.st_size and hashlib.sha256(data).hexdigest() == digest, path.name)
    return data


def verify_bundle(bundle):
    need(bundle.name == BUNDLE, 'bundle name')
    private(bundle.parent)
    paths = DIRS | set(map(Path, FILES))
    for folder in sorted(DIRS):
        directory = bundle / folder
        private(directory)
        need(set(directory.iterdir()) == {bundle / p for p in paths if p.parent == folder and p != folder},
             'bundle inventory')
    # The reviewed originals are owner-writable. All staged copies are read-only.
    writable = 0o200 if bundle.parent == KIT else 0
    contents = {rel: read(bundle / rel, digest, writable | (0o500 if rel == BINARY else 0o400))
                for rel, digest in FILES.items()}
    attrs = subprocess.check_output(['/usr/bin/xattr', '-r', bundle], timeout=10)
    need(all(line.endswith(b': com.apple.provenance') for line in attrs.splitlines()), 'extended attributes')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', bundle], check=True, timeout=10)
    return contents


def stage(kit, out, mode):
    need(mode == 'native' and kit.absolute() == KIT, 'source or profile')
    private(KIT)
    private(out)
    read(KIT / 'files.sha256', RECEIPT, 0o600)
    source = verify_bundle(KIT / BUNDLE)
    bundle = out / BUNDLE
    for folder in sorted(DIRS):
        (bundle / folder).mkdir(mode=0o700)
    for rel, data in source.items():
        with (bundle / rel).open('xb') as stream:
            stream.write(data)
            os.fchmod(stream.fileno(), 0o500 if rel == BINARY else 0o400)
    need(verify_bundle(bundle) == source, 'copy')
    return bundle


def verify_simplest(record, base):
    need(record.get('simplest') == 'native' and record.get('reference_queue') is True
         and record.get('explicit_terminal') is True and record.get('recorded_match') is True
         and not {'bridge_marker', 'skeleton', 'skeleton_guest', 'skeleton_receipt_sha256'}.intersection(record)
         and all(record.get(key) is False for key in (
             'leased_match', 'snapshot_match', 'selected_match', 'terminal_reader', 'guarded_idle',
             'trace_identity', 'registration_route_discriminator', 'resource_only_marker')), 'profile')
    need(record['simplest_guest'] == dict(bundle=BUNDLE, files=FILES)
         and record['simplest_receipt_sha256'] == RECEIPT
         and record['resource_pipl_identity'] == dict(status='PASS', match=MATCH, pipl_sha256=PIPL)
         and type(record['marker_version']) is int and record['marker_version'] == VERSION, 'identity')
    config = record['config']
    install = Path(config['calibration_module']).parents[3]
    need(config['calibration_guest_module'] == config['calibration_marker_module'] == str(install / BUNDLE / BINARY)
         and config['calibration_guest_sha256'] == config['calibration_marker_sha256'] == FILES[BINARY]
         and config['calibration_build'] == record['build_id'] and config['calibration_token'] == record['token']
         and config['calibration_name'] == 'Simplest' and config['calibration_guest_match'] ==
         config['calibration_match'] == record['match_name'] == record['resource_match_name'] == MATCH, 'configuration')
    guest, observer = record['bundles']
    need(guest['bundle'] == BUNDLE and guest['files'] == FILES and guest['binary_sha256'] == FILES[BINARY]
         and guest['build_id'] == 'Simplest:' + RECEIPT and 'command' not in guest
         and {line.split()[-1] for line in guest['exports'].splitlines()} ==
         {'_EffectMain', '_PluginDataEntryFunction2'}, 'guest')
    need(observer['build_id'] == record['build_id'] and
         [flag for flag in observer['command'] if flag.startswith('-DAEHL_')] == [
             '-DAEHL_BUILD_ID="' + record['build_id'] + '"', '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u',
             '-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_SIMPLEST=1'], 'observer')
    need(set(record['offline_tests']) == {'inert', 'backend', 'request', 'frame', 'recorded_match'}, 'tests')
    verify_bundle(base / BUNDLE)
