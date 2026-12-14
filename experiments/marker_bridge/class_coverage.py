"""Anonymous counts of observed PiPL classes, SDK decisions and strict package selection.

This audit never stages, loads or executes effect code. Its metadata-only reader
cannot return a selection descriptor. A known flag pair does not admit a file.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import plistlib
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes
import discovery
import generic


def metadata_only(data):
    """Read unambiguous effect flag words despite unrelated property defects."""
    if not 8 <= len(data) <= 65536:
        return None
    version, count = struct.unpack_from('>II', data)
    if version or not 1 <= count <= 256:
        return None
    offset, fields = 8, {}
    for _ in range(count):
        if offset + 16 > len(data):
            return None
        vendor, key, index, size = struct.unpack_from('>4s4sII', data, offset)
        offset += 16
        end = offset + size
        if end > len(data):
            return None
        if vendor == b'8BIM' and key in (b'kind', b'eGLO', b'eGL2'):
            if key in fields or size != 4 or index != 0:
                return None
            fields[key] = data[offset:end]
        offset = end + (-size % 4)
    if offset != len(data) or fields.get(b'kind') != b'eFKT':
        return None
    return tuple(int.from_bytes(fields[k], 'big') if k in fields else None for k in (b'eGLO', b'eGL2'))


def packages(roots):
    found = set()
    def fail(exc):
        raise exc
    for root in roots:
        root = Path(root).absolute()
        if not root.is_dir() or root.resolve(strict=True) != root:
            raise ValueError('expected canonical scan root')
        for directory, dirs, _ in os.walk(root, onerror=fail):
            for name in dirs.copy():
                path = Path(directory) / name
                if path.is_symlink() or path.suffix in ('.app', '.framework'):
                    dirs.remove(name)
                elif path.suffix in ('.plugin', '.bundle'):
                    dirs.remove(name)
                    found.add(path)
    return sorted(found)


def read_file(path, limit):
    if path.resolve(strict=True) != path or not path.is_file() or path.stat().st_size > limit:
        raise ValueError('invalid metadata source')
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('metadata size changed')
    return data


def observe(path):
    resources = path / 'Contents/Resources'
    files = list(resources.rglob('*.rsrc')) if not resources.is_symlink() else []
    if len(files) != 1:
        return None, 'NO_SINGLE_RESOURCE'
    try:
        raw = discovery.read_resource(read_file(files[0], 16 << 20))
    except (OSError, ValueError):
        return None, 'RESOURCE_NOT_READ'
    pair = metadata_only(raw)
    if pair is None:
        return None, 'NO_UNIQUE_EFFECT'
    info = plistlib.loads(read_file(path / 'Contents/Info.plist', 1 << 20))
    stem = info.get('CFBundleExecutable', path.stem)
    if not isinstance(stem, str) or not stem or '/' in stem or stem in ('.', '..'):
        return None, 'INVALID_EXECUTABLE'
    module = path / 'Contents/MacOS' / stem
    if module.resolve(strict=True) != module or not module.is_file():
        return None, 'INVALID_EXECUTABLE'
    image = subprocess.run(['/usr/bin/lipo', '-archs', module], timeout=20, capture_output=True)
    if image.returncode or b'arm64' not in image.stdout.split():
        return None, 'NO_ARM64'
    if None in pair:
        return None, 'INCOMPLETE_FLAGS'
    if classes.rejection(*pair):
        return pair, 'SDK_REFUSED'
    if path.suffix != '.plugin':
        return pair, 'BUNDLE_FORMAT'
    if info.get('CFBundlePackageType') != 'eFKT':
        return pair, 'PACKAGE_TYPE'
    try:
        guest = generic.selection(path, path.parent)
    except subprocess.CalledProcessError as exc:
        return pair, 'SIGNATURE_INVALID' if exc.cmd[0] == '/usr/bin/codesign' else 'XATTR_FAILURE'
    except ValueError as exc:
        if 'quarantined' in str(exc):
            return pair, 'QUARANTINE'
        if not module.stat().st_mode & 0o111:
            return pair, 'NO_EXECUTE_BIT'
        if len(list(module.parent.iterdir())) > 1:
            return pair, 'MULTIPLE_BINARIES'
        if 'duplicate PiPL' in str(exc):
            return pair, 'DUPLICATE_PROPERTY'
        if 'unsupported PiPL format' in str(exc):
            return pair, 'PIPL_VERSION'
        return pair, 'STRICT_DISCOVERY_FAILED'
    if pair != (guest['flags'], guest['flags2']):
        raise ValueError('flag words changed during inspection')
    return pair, 'SELECTION_PASS'

def summary(rows):
    totals = Counter()
    reasons = defaultdict(Counter)
    for key, outcomes in rows.items():
        pair = tuple(int(word, 16) for word in key.split('/'))
        code = classes.rejection(*pair)
        count = sum(outcomes.values())
        totals['observed_pairs'] += 1
        totals['observed_records'] += count
        if code:
            reasons[code]['pairs'] += 1
            reasons[code]['records'] += count
            continue
        totals['sdk_pairs'] += 1
        totals['sdk_records'] += count
        selected = outcomes.get('SELECTION_PASS', 0)
        strict = selected + sum(outcomes.get(k, 0) for k in ('QUARANTINE', 'SIGNATURE_INVALID', 'XATTR_FAILURE'))
        totals['strict_pairs'] += int(bool(strict))
        totals['strict_records'] += strict
        totals['selected_pairs'] += int(bool(selected))
        totals['selected_records'] += selected
        for key, value in outcomes.items():
            if key != 'SELECTION_PASS':
                reasons[key]['records'] += value
                reasons[key]['pairs'] += 1
    return dict(totals=totals, reasons=dict(reasons))


def audit(roots):
    rows, other = defaultdict(Counter), Counter()
    with ThreadPoolExecutor(max_workers=5) as pool:
        for pair, status in pool.map(observe, packages(roots)):
            if pair is None:
                other[status] += 1
            else:
                rows['%08x/%08x' % pair][status] += 1
    return dict(summary(rows), rows=dict(rows), outside_pairs=other, host_test='NOT_RUN')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('roots', type=Path, nargs='+')
    result = audit(parser.parse_args().roots)
    print(json.dumps(result, sort_keys=True, indent=2))
