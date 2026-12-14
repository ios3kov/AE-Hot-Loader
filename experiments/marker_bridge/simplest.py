"""Stage the reviewed Simplest reference without executing or re-signing it."""
import hashlib
import json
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
UUID = '46ab184e7186320db225129c79dcdc5e'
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
           '_PluginDataEntryFunction2', '_AEHL_SimplestConnect', '_AEHL_BridgeCounter',
           '_AEHL_SimplestRenderDiagnostic')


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


# Observed after Terminal moved the reviewed guest in run 17682f257da14ecd90ae9040d92504a7.
ROOT_MACL = 'db08243a4088eed8347b3c68b0ed5af4ba321c9c053a8296d5cd1467e1396bfa'


def verify_bundle(bundle, *, hot=False):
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
    for line in attrs.splitlines():
        if line.endswith(b': com.apple.provenance'):
            continue
        need(hot and bundle.parent.name in ('private', 'offline-only', 'replacement')
             and line == os.fsencode(bundle) + b': com.apple.macl', 'extended attributes')
        raw = subprocess.check_output(['/usr/bin/xattr', '-px', 'com.apple.macl', bundle], timeout=10)
        need(hashlib.sha256(bytes.fromhex(raw.decode('ascii'))).hexdigest() == ROOT_MACL, 'root MACL')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', bundle], check=True, timeout=10)
    return contents


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native_frames(sdk_files, reference):
    common = reference.live.common
    base = KIT.parents[1] / ('startup-calibration-' + NATIVE)
    work = Path.home() / 'Library/Application Support' / ('AEHL-reference-' + NATIVE)
    manifest = common.read(base / 'manifest.json', 4 * 1024 * 1024)
    raw = common.read(work / 'report-1797242081709011000.json', 64 * 1024)
    need(digest(manifest) == MANIFEST and digest(raw) == REPORT, 'native evidence changed')
    record, report = json.loads(manifest), json.loads(raw)
    need(report['build'] == record['run_id'] == NATIVE and report['manifest_sha256'] == MANIFEST
         and record['sdk_files'] == sdk_files and report['registration_scope'] == 'NATIVE'
         and report['reference'] == 'PASS' and report['cleanup'] == 'RESTORED', 'native scope or SDK differs')
    verify_simplest(record, base)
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


def compare(log, build, frames=None):
    """Require one fresh, complete transcript. Diagnostics on stderr also fail the run."""
    need(isinstance(log, bytes) and len(log) <= 80000 and (frames is None or frames.keys() == RGBA.keys()),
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
        need(results[state] == RGBA[state] and (frames is None or rgba == frames[state]), 'RGBA8 mismatch: ' + state)
    return results


def stage(kit, out, mode):
    need(mode in ('native', 'bridge') and kit.absolute() == KIT, 'source or profile')
    private(KIT)
    private(out)
    read(KIT / 'files.sha256', RECEIPT, 0o600)
    source = verify_bundle(KIT / BUNDLE)
    root = out
    if mode == 'bridge':
        root = out / 'private'
        root.mkdir(mode=0o700)
        with (out / 'SimplestConfig.hpp').open('x') as stream:
            stream.write('static constexpr const char* simplest_root = ' + json.dumps(str(root)) + ';\n')
    bundle = root / BUNDLE
    for folder in sorted(DIRS):
        (bundle / folder).mkdir(mode=0o700)
    for rel, data in source.items():
        with (bundle / rel).open('xb') as stream:
            stream.write(data)
            os.fchmod(stream.fileno(), 0o500 if rel == BINARY else 0o400)
    need(verify_bundle(bundle) == source, 'copy')
    return bundle


def directory_identity(path, expected):
    private(path)
    info = path.lstat()
    need(set(path.iterdir()) == expected and os.path.samestat(info, path.lstat()), 'guest directory')
    return dict(dev=info.st_dev, ino=info.st_ino)


def empty_directory(path):
    return directory_identity(path, set())


def bundle_identity(bundle, *, hot=False):
    def entries():
        result = {}
        for rel in sorted(DIRS | set(map(Path, FILES))):
            info = (bundle / rel).lstat()
            result[str(rel)] = dict(dev=info.st_dev, ino=info.st_ino)
        return result

    before = entries()
    verify_bundle(bundle, hot=hot)
    need(before == entries(), 'guest changed during verification')
    return before


def hot_identity(bundle):
    return bundle_identity(bundle, hot=True)


def project_source(record, folder):
    need(record.get('simplest') == 'project', 'project profile')
    private(folder)
    bundle = folder / BUNDLE
    need(set(folder.iterdir()) == {bundle}, 'project guest inventory')
    need(bundle_identity(bundle) == record['simplest_source'], 'project guest replaced')


def select_hot(record, bundle):
    need(record.get('simplest') == 'hot', 'selection profile')
    need(bundle.name == BUNDLE, 'incompatible bundle')
    executables = bundle / 'Contents/MacOS'
    need(executables.resolve(strict=True) == executables and set(executables.iterdir()) == {bundle / BINARY},
         'incompatible bundle')
    need(record['simplest_source'] == hot_identity(bundle), 'guest source replaced')
    return record['simplest_source'][BINARY]


def install_hot(record, base, rename_exclusive):
    need(record.get('simplest') == 'hot', 'install profile')
    verify_simplest(record, base)
    rename_exclusive(base / 'offline-only' / BUNDLE, base / 'private' / BUNDLE)
    verify_simplest(record, base, installed=True)


def restore_hot(record, base, rename_exclusive):
    need(record.get('simplest') == 'hot', 'restore profile')
    if os.path.lexists(base / 'private' / BUNDLE):
        verify_simplest(record, base, installed=True)
        rename_exclusive(base / 'private' / BUNDLE, base / 'offline-only' / BUNDLE)
    verify_simplest(record, base)


def verify_simplest(record, base, installed=False):
    mode = record.get('simplest')
    need(type(installed) is bool and (not installed or mode == 'hot'), 'install state')
    need(mode in ('native', 'bridge', 'absence', 'hot', 'project') and record.get('reference_queue') is True
         and record.get('explicit_terminal') is True and record.get('recorded_match') is True
         and not {'bridge_marker', 'skeleton', 'skeleton_guest', 'skeleton_receipt_sha256'}.intersection(record)
         and all(record.get(key) is False for key in (
             'leased_match', 'snapshot_match', 'selected_match', 'terminal_reader', 'guarded_idle',
             'trace_identity', 'registration_route_discriminator', 'resource_only_marker')), 'profile')
    need(record['simplest_guest'] == dict(bundle=BUNDLE, files=FILES)
         and record['simplest_receipt_sha256'] == RECEIPT
         and type(record['marker_version']) is int
         and record['marker_version'] == (VERSION if mode == 'native' else 0x8001), 'identity')
    config = record['config']
    install = Path(config['calibration_module']).parents[3]
    marker, observer = record['bundles']
    run = record['run_id']
    stem = 'Simplest' if mode == 'native' else 'AEHLMarker' + run[:12]
    name = 'Simplest' if mode == 'native' else 'AEHL Opacity ' + run[:12]
    match = MATCH if mode == 'native' else 'AEHL.O.' + run[:24]
    bundle = (base if mode == 'native' else base / 'private') / BUNDLE
    need(marker['bundle'] == stem + '.plugin' and config['calibration_marker_module'] ==
         str(install / marker['bundle'] / 'Contents/MacOS' / stem)
         and config['calibration_marker_sha256'] == marker['binary_sha256']
         and config['calibration_guest_module'] == str((install / BUNDLE if mode == 'native' else bundle) / BINARY)
         and config['calibration_guest_sha256'] == FILES[BINARY] and config['calibration_guest_match'] == MATCH
         and config['calibration_build'] == record['build_id'] and config['calibration_token'] == record['token']
         and config['calibration_name'] == name and config['calibration_match'] == record['match_name'] ==
         record['resource_match_name'] == match, 'configuration')
    flags = ['-DAEHL_BUILD_ID="' + record['build_id'] + '"', '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u']
    profile = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_SIMPLEST=1']
    tests = {'inert', 'backend', 'request', 'frame', 'recorded_match'}
    exports = {line.split()[-1] for line in marker['exports'].splitlines()}
    if mode == 'native':
        need(record['resource_pipl_identity'] == dict(status='PASS', match=MATCH, pipl_sha256=PIPL)
             and marker['files'] == FILES and marker['binary_sha256'] == FILES[BINARY]
             and marker['build_id'] == 'Simplest:' + RECEIPT and 'command' not in marker
             and exports == {'_EffectMain', '_PluginDataEntryFunction2'}, 'guest')
    else:
        profile.append('-DAEHL_SIMPLEST_BRIDGE=1')
        tests.update(('simplest_bridge', 'simplest_release'))
        private(base)
        private(bundle.parent)
        need(not os.path.lexists(base / BUNDLE), 'private guest')
        if mode == 'project':
            profile.append('-DAEHL_SIMPLEST_PROJECT=1')
            tests.update(('project_selection', 'project_bridge'))
            need(record['offline_tests'].get('project_selection') == 'PROJECT_SELECTION=PASS\n'
                 and record['offline_tests'].get('project_bridge') == 'PROJECT_BRIDGE=PASS\n', 'project controls')
            project_source(record, bundle.parent)
        elif mode in ('absence', 'hot'):
            profile.append('-DAEHL_SIMPLEST_' + mode.upper() + '=1')
            tests.add('simplest_absence')
            directory = record.get('simplest_directory')
            need(directory == directory_identity(bundle.parent, {bundle} if installed else set()) and all(type(v) is int for v in directory.values())
                 and record['offline_tests'].get('simplest_absence') == 'ABSENCE=PASS\n', 'absence baseline')
            if mode == 'hot':
                source = base / 'offline-only' / BUNDLE
                directory_identity(source.parent, set() if installed else {source})
                tests.add('simplest_hot')
                need(record['offline_tests'].get('simplest_hot') == 'HOT=PASS\n', 'hot controls')
                select_hot(record, bundle if installed else source)
        else:
            need(set(bundle.parent.iterdir()) == {bundle}, 'private guest')
        marker_flags = ['-DAEHL_MARKER_NAME=' + json.dumps(name), '-DAEHL_MARKER_MATCH=' + json.dumps(match)]
        proof = record['resource_pipl_identity']
        need(marker['build_id'] == record['build_id'] and exports == set(EXPORTS)
             and marker['files']['Contents/MacOS/' + stem] == marker['binary_sha256'] != FILES[BINARY]
             and proof['status'] == 'PASS' and proof['match'] == match and len(proof['pipl_sha256']) == 64
             and set(proof['pipl_sha256']) <= set('0123456789abcdef')
             and [flag for flag in marker['command'] if flag.startswith('-DAEHL_')] == flags + marker_flags + profile,
             'bridge')
        compare(record['offline_tests']['simplest_bridge'].encode('ascii'), record['build_id'])
        need(record['offline_tests']['simplest_release'] == 'SETUP_RELEASE_REFUSED=PASS CLEANUP=PASS\n',
             'setup release refusal')
    need(observer['build_id'] == record['build_id'] and
         [flag for flag in observer['command'] if flag.startswith('-DAEHL_')] == flags + profile, 'observer')
    need(set(record['offline_tests']) == tests, 'tests')
    if mode in ('native', 'bridge'):
        verify_bundle(bundle)
