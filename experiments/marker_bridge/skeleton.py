"""Offline staging and preflight for one local Xcode build of the Adobe sample."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

RECEIPT = 'ef4337b6819e3b2189de97ad78f6e3839e2f70f1e08c0a64eb0bbd28a6f9f205'
PIPL = '03c495ad507b5af15264b468440f128a4e6a4540136b3eac2378d825376ab38c'
BUNDLE = 'Skeleton.plugin'
BINARY = 'Contents/MacOS/Skeleton'
FILES = {
    'Contents/Info.plist': '5bf6314d97f6ccee1ab223dd748d2f08b3a2a0f7a7778403e6544ec9b9cf142e',
    BINARY: '5495d92aa577a89d8e2bda543fa6756ca01ce5f544fb3949bc868a95969778b4',
    'Contents/PkgInfo': 'e13c5afd5f73acd972f0bc6472b86b8b0adf50bb82ed19a4680978469d45675a',
    'Contents/Resources/Skeleton.rsrc': 'c9eb945e2eafee445194b675b3781f81a903660482370ceaab82bf7143ad1c39',
    'Contents/_CodeSignature/CodeResources': 'a5aae571382229952710feaa5ba2cb4a84cd40e0f9f408b6cdcd8f7a334966e3',
}


def need(condition):
    if not condition:
        raise ValueError('unexpected Skeleton artifact, selection or evidence')


def read(path, digest):
    info = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(info.st_mode) and
         info.st_nlink == 1 and info.st_uid == os.getuid() and 0 < info.st_size <= 128 * 1024)
    with path.open('rb') as stream:
        data = stream.read(128 * 1024 + 1)
    need(hashlib.sha256(data).hexdigest() == digest)
    return data


def private(root):
    info = root.lstat()
    need(root.resolve(strict=True) == root and stat.S_ISDIR(info.st_mode) and
         info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700)


def verify_bundle(bundle):
    private(bundle.parent)
    dirs = {parent for file in FILES for parent in Path(file).parents}
    for folder in dirs:
        path = bundle / folder
        need(path.resolve(strict=True) == path and path.is_dir() and
             set(path.iterdir()) == {bundle / item for item in dirs | set(map(Path, FILES))
                                    if item.parent == folder and item != folder})
    contents = {rel: read(bundle / rel, sha) for rel, sha in FILES.items()}
    attrs = subprocess.check_output(['/usr/bin/xattr', '-r', bundle], timeout=10)
    need(b'com.apple.quarantine' not in attrs)
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', bundle], check=True, timeout=10)
    return contents


def stage(kit, out, mode):
    private(kit)
    private(out)
    receipt = json.loads(read(kit / 'receipt.json', RECEIPT))
    need(receipt['files'] == FILES and mode in ('native', 'bridge'))
    source = verify_bundle(kit / BUNDLE)
    root = out if mode == 'native' else out / 'private'
    if mode == 'bridge':
        root.mkdir(mode=0o700)
        with (out / 'GainConfig.hpp').open('x') as header:
            header.write('static constexpr const char* gain_root = ' + json.dumps(str(root)) + ';\n')
    bundle = root / BUNDLE
    for rel, data in source.items():
        destination = bundle / rel
        destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(data)
        destination.chmod(0o500 if rel == BINARY else 0o400)
    need(verify_bundle(bundle) == source)
    return bundle


def verify_skeleton(record, base):
    mode = record['skeleton']
    config = record['config']
    need(mode in ('native', 'bridge') and record['skeleton_guest'] == dict(bundle=BUNDLE, files=FILES)
         and record['skeleton_receipt_sha256'] == RECEIPT and config['calibration_guest_sha256'] == FILES[BINARY])
    bundle = base / BUNDLE if mode == 'native' else base / 'private' / BUNDLE
    if mode == 'bridge':
        private(bundle.parent)
        need(set(bundle.parent.iterdir()) == {bundle} and config['calibration_guest_module'] == str(bundle / BINARY))
    else:
        need(record['resource_pipl_identity'] == dict(status='PASS', match='ADBE Skeleton', pipl_sha256=PIPL) and
             config['calibration_guest_module'] == config['calibration_marker_module'] and
             config['calibration_marker_sha256'] == FILES[BINARY] and record['bundles'][0]['files'] == FILES)
    verify_bundle(bundle)
    need(stat.S_IMODE((bundle / BINARY).stat().st_mode) == 0o500)
    checks = record['offline_tests']
    output = checks['gain'].splitlines()
    digests = []
    for state, level in (('A', 51), ('B', 153)):
        row = bytes((255, level, level, level)) * 64
        prefix = 'FRAME_' + state + '='
        need([line for line in output if line.startswith(prefix)] == [prefix + ((row + bytes(16)) * 48).hex()])
        digests.append('frame ' + state + ': ' + hashlib.sha256(row * 48).hexdigest())
    need(checks['gain_oracle'].splitlines() == digests)
