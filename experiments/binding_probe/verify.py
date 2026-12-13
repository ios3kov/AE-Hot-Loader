"""Check a completed, quiescent private probe directory. Never contact a host.

The observer supplies the original build manifest digest and expected owner
out of band. This check cannot authenticate a writer or detect disk rollback.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import time


REQUIRED = {'Panel.jsx', 'ProbeConfig.hpp', 'AEHLBinding.plugin/Contents/MacOS/AEHLBinding',
            'AEHLBinding.plugin/Contents/Info.plist', 'AEHLBinding.plugin/Contents/Resources/AEHLBinding.rsrc'}
EVIDENCE = {'owner.txt', 'panel.claim', 'ready.txt', 'terminal.txt'}


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate manifest field')
    return result


def read(path, limit):
    require(not path.is_symlink() and path.is_file(), 'expected regular file')
    st = path.stat()
    require(st.st_nlink == 1 and 0 < st.st_size <= limit, 'invalid file extent')
    return path.read_bytes()


def verify(out, manifest_sha256, expected_owner):
    """Only VISIBLE is positive. Missing, stale or conflicting evidence raises ValueError."""
    try:
        out = Path(out)
        control = out / 'control'
        require(not out.is_symlink() and not control.is_symlink(), 'linked directory')
        private = control.stat()
        require(private.st_uid == os.geteuid() and private.st_mode & 0o7777 == 0o700, 'unsafe control directory')
        raw = read(out / 'manifest.json', 1024 * 1024)
        require(hashlib.sha256(raw).hexdigest() == manifest_sha256, 'untrusted manifest')
        manifest = json.loads(raw, object_pairs_hook=unique)
        require(isinstance(manifest, dict) and isinstance(manifest.get('files'), dict), 'manifest shape')
        files = manifest['files']
        require(REQUIRED <= files.keys(), 'incomplete build')
        actual = {}
        for path in out.rglob('*'):
            if control in path.parents or path == out / 'manifest.json':
                continue
            require(not path.is_symlink(), 'linked build input')
            if not path.is_dir():
                actual[path.relative_to(out).as_posix()] = hashlib.sha256(read(path, 64 << 20)).hexdigest()
        require(actual == files, 'build changed')
        match = re.fullmatch(r'([0-9a-f]{32}):([1-9][0-9]{0,9}):([1-9][0-9]{0,15}):([0-9a-f]{32})',
                             expected_owner)
        require(match and int(match[1], 16) and match[1] == manifest.get('build_id') and int(match[2]) <= 2147483647
                and int(match[4], 16), 'owner identity')
        require({p.name for p in control.iterdir()} == EVIDENCE, 'missing or conflicting evidence')
        owner = expected_owner.encode('ascii')
        require(read(control / 'owner.txt', 256) == owner, 'owner mismatch')
        claim = read(control / 'panel.claim', 256)
        require(re.fullmatch(owner + b':[0-9a-f]{32}', claim) and int(claim[-32:], 16), 'ticket mismatch')
        require(read(control / 'ready.txt', 64) == match[1].encode('ascii') + b'\n', 'wrong panel')
        require(read(control / 'terminal.txt', 256) == b'VISIBLE\n' + claim + b'\n', 'unverified reply')
        start, issued, ready, end = [(control / name).stat().st_mtime_ns for name in
                                     ('owner.txt', 'panel.claim', 'ready.txt', 'terminal.txt')]
        require(start <= issued <= ready <= end and end - start < 120_000_000_000 and
                end - ready < 30_000_000_000 and 0 <= time.time_ns() - end < 120_000_000_000,
                'stale or unordered evidence')
        require({p.name for p in control.iterdir()} == EVIDENCE, 'late conflict')
    except OSError as exc:
        raise ValueError('unavailable evidence') from exc
    return 'VISIBLE'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--owner', required=True)
    args = parser.parse_args()
    try:
        print(verify(args.out, args.manifest_sha256, args.owner))
    except ValueError as error:
        parser.exit(1, f'REFUSED: {error}\n')
