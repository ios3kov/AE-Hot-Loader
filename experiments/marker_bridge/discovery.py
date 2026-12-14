"""Read macOS AE effect files without loading plug-in code or starting AE.

Select one .plugin or the immediate candidates of an explicit directory.
Static metadata cannot establish runtime support, licensing or safety.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import stat
import struct
import subprocess
from xml.parsers.expat import ExpatError


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_resource(data):
    """Follow a classic macOS resource map to a single uncompressed PiPL 16000."""
    need(isinstance(data, bytes) and 46 <= len(data) <= 16 << 20, 'invalid resource size')
    base, index, size, length = struct.unpack_from('>4I', data)
    need(16 <= base <= base + size <= index and length >= 30 and index + length == len(data)
         and data[:16] == data[index:index + 16], 'invalid resource map')
    types, names = struct.unpack_from('>HH', data, index + 24)
    need(28 <= types <= names - 2 and names <= length, 'invalid resource tables')
    types += index
    names += index
    count = 1 + struct.unpack_from('>H', data, types)[0]
    table_end = types + 2 + count * 8
    need(count <= 256 and table_end <= names, 'invalid resource type count')
    result = None
    seen, references, extents = set(), [], []
    for i in range(count):
        kind, last, offset = struct.unpack_from('>4sHH', data, types + 2 + i * 8)
        start = types + offset
        stop = start + 12 * (last + 1)
        need(kind not in seen and table_end <= start < stop <= names
             and len(extents) + last < 4096, 'invalid resource references')
        seen.add(kind)
        references.append((start, stop))
        ids = set()
        for pos in range(start, stop, 12):
            rid, name, packed = struct.unpack_from('>hHI', data, pos)
            need(rid not in ids and (name == 65535 or
                 names + name < len(data) and names + name + 1 + data[names + name] <= len(data)),
                 'invalid resource identity')
            ids.add(rid)
            at = base + (packed & 0xffffff)
            need(at + 4 <= base + size, 'resource offset outside data')
            end = at + 4 + struct.unpack_from('>I', data, at)[0]
            need(end <= base + size, 'resource payload outside data')
            extents.append((at, end))
            if kind == b'PiPL':
                need(last == 0 and rid == 16000 and not packed & 0x01000000, 'ambiguous or unsupported PiPL')
                result = data[at + 4:end]
    for ranges in (references, extents):
        ranges.sort()
        need(all(a[1] <= b[0] for a, b in zip(ranges, ranges[1:])), 'overlapping resource records')
    need(result, 'missing PiPL')
    return result


def text(value):
    need(isinstance(value, str) and value.strip() and value.isprintable() and len(value) <= 255,
         'invalid metadata string')
    return value


def parse_pipl(data):
    """Decode the big-endian 8BIM properties from a macOS PiPL."""
    need(isinstance(data, bytes) and 8 <= len(data) <= 65536, 'invalid PiPL length')
    version, count = struct.unpack_from('>II', data)
    need(version == 0 and 1 <= count <= 256, 'invalid PiPL header')
    props = {}
    pos = 8
    for _ in range(count):
        need(pos + 16 <= len(data), 'truncated PiPL property')
        vendor, key, index, size = struct.unpack_from('>4s4sII', data, pos)
        pos += 16
        end = pos + size
        padded = end + (-size % 4)
        need(vendor == b'8BIM' and index == 0 and key not in props and padded <= len(data)
             and not any(data[end:padded]), 'invalid or duplicate PiPL property')
        props[key] = data[pos:end]
        pos = padded
    need(pos == len(data) and props.get(b'kind') == b'eFKT' and props.get(b'ePVR') == b'\0\2\0\0',
         'unsupported PiPL format or effect kind')

    def string(key):
        raw = props.get(key)
        need(raw and raw[0] == len(raw) - 1, 'invalid PiPL Pascal string')
        return text(raw[1:].decode('mac_roman'))

    def word(key):
        raw = props.get(key)
        need(raw and len(raw) == 4, 'missing or malformed numeric PiPL property')
        return int.from_bytes(raw, 'big')

    entry = string(b'ma64')
    need(re.fullmatch('[A-Za-z_][A-Za-z_0-9]{0,126}', entry), 'invalid arm64 entry name')
    major, minor = divmod(word(b'eSVR'), 65536)
    need(major == 13 and minor <= 29, 'unsupported effect specification for SDK 25.6')
    flags, flags2 = word(b'eGLO'), word(b'eGL2')
    # AE_Effect.h, SDK 25.6. These declarations are not runtime evidence.
    declared = dict(wide_time=bool(flags & 2), deep_color=bool(flags & (1 << 25)),
                    smart_render=bool(flags2 & (1 << 10)), float_color=bool(flags2 & (1 << 12)),
                    threaded_rendering=bool(flags2 & (1 << 27)))
    return dict(name=string(b'name'), match=string(b'eMNA'), entry=entry, flags=flags, flags2=flags2,
                eVER=word(b'eVER'), spec_major=major, spec_minor=minor, declared=declared,
                pipl_sha256=hashlib.sha256(data).hexdigest())


def _stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mode, info.st_mtime_ns, info.st_ctime_ns)


def _snapshot(root):
    entries = {}
    total = 0

    def walk(folder, depth):
        nonlocal total
        need(depth <= 16, 'bundle nesting exceeds limit')
        info = folder.lstat()
        need(stat.S_ISDIR(info.st_mode), 'invalid directory')
        entries[folder] = _stamp(info)
        for path in folder.iterdir():
            need(len(entries) < 4096, 'bundle inventory exceeds limit')
            need(path.name.isprintable(), 'invalid bundle file name')
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                walk(path, depth + 1)
            else:
                need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'unsupported bundle entry')
                total += info.st_size
                need(info.st_size <= 256 << 20 and total <= 512 << 20, 'bundle size exceeds limit')
                entries[path] = _stamp(info)

    walk(root, 0)
    return entries


def _read(path, snapshot):
    flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW_ANY', os.O_NOFOLLOW)
    with os.fdopen(os.open(path, flags), 'rb') as stream:
        expected = snapshot[path]
        need(_stamp(os.fstat(stream.fileno())) == expected, 'bundle changed before read')
        raw = stream.read(expected[2] + 1)
        need(len(raw) == expected[2] and _stamp(os.fstat(stream.fileno())) == expected, 'bundle changed during read')
        return raw


def _exports(module, entry):
    def run(*args):
        result = subprocess.run([*args, str(module)], capture_output=True, timeout=20)
        need(result.returncode == 0 and not result.stderr, 'arm64 image inspection failed')
        return result.stdout.decode('utf-8', errors='replace')

    lines = run('/usr/bin/dwarfdump', '--arch=arm64', '--uuid').splitlines()
    uuid = re.fullmatch(r'UUID: ([a-fA-F0-9-]{36}) \(arm64\) .+', lines[0]) if len(lines) == 1 else None
    uid = uuid[1].lower().replace('-', '') if uuid else ''
    need(len(uid) == 32 and uid != '0' * 32, 'missing or ambiguous arm64 UUID')
    exports = re.findall(r'^[0-9a-fA-F]+ T _([^\s]+)$', run('/usr/bin/nm', '-arch', 'arm64', '-gU'), re.M)
    need(exports.count(entry) == 1, 'PiPL entry is not an exported arm64 function')
    return dict(uuid=uid, dynamic_metadata='PluginDataEntryFunction2' in exports)


def inspect_bundle(path):
    bundle = Path(path).absolute()
    need(bundle.suffix == '.plugin' and bundle.resolve(strict=True) == bundle, 'expected canonical .plugin path')
    snapshot = _snapshot(bundle)
    contents = bundle / 'Contents'
    plist = contents / 'Info.plist'
    need(plist in snapshot and stat.S_ISREG(snapshot[plist][3]) and snapshot[plist][2] <= 1 << 20,
         'missing or oversized Info.plist')
    raw = _read(plist, snapshot)
    try:
        info = plistlib.loads(raw)
    except (plistlib.InvalidFileException, ExpatError, OverflowError) as exc:
        raise ValueError('invalid Info.plist') from exc
    need(isinstance(info, dict) and info.get('CFBundlePackageType') == 'eFKT', 'not an AE effect bundle')
    stem = text(info.get('CFBundleExecutable', bundle.stem))
    need(stem not in ('.', '..') and '/' not in stem, 'invalid bundle executable')
    module = contents / 'MacOS' / stem
    resource = contents / 'Resources' / (stem + '.rsrc')
    paths = sorted(p for p, stamp in snapshot.items() if stat.S_ISREG(stamp[3]))
    need(module in paths and snapshot[module][3] & 0o111 and [p for p in paths if p.parent == module.parent] == [module],
         'missing or ambiguous bundle executable')
    need([p for p in paths if p.suffix.lower() == '.rsrc'] == [resource]
         and snapshot[resource][2] <= 16 << 20, 'missing or ambiguous resource file')
    data = _read(resource, snapshot)
    result = parse_pipl(read_resource(data))
    # SDK examples can omit both CFBundle version fields. Decode PF_VERSION
    # according to AE_Effect.h, preserving stage and build in the raw eVER.
    ver = result['eVER']
    major = ((ver >> 19) & 7) + (((ver >> 26) & 15) << 3)
    effect_version = f'{major}.{(ver >> 15) & 15}.{(ver >> 11) & 15}'
    source = next((key for key in ('CFBundleShortVersionString', 'CFBundleVersion') if key in info), 'eVER')
    version = text(info[source]) if source != 'eVER' else effect_version
    result.update(version_source=source, effect_version=effect_version)
    files = {}
    for item in paths:
        payload = raw if item == plist else data if item == resource else _read(item, snapshot)
        files[item.relative_to(bundle).as_posix()] = hashlib.sha256(payload).hexdigest()
    result.update(_exports(module, result['entry']))
    need(_snapshot(bundle) == snapshot, 'bundle changed during inspection')
    result.update(version=version, bundle=str(bundle), module=str(module), resource=str(resource),
                  sha256=files[module.relative_to(bundle).as_posix()], files=files, runtime='NOT_RUN')
    return result


def discover(root):
    """Inspect direct candidates only. Never choose between duplicate match names."""
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), 'expected canonical directory')
    effects, rejected = [], []
    for index, path in enumerate(root.iterdir()):
        need(index < 4096, 'directory exceeds discovery limit')
        if path.suffix != '.plugin':
            continue
        need(len(effects) + len(rejected) < 128, 'too many candidates')
        try:
            effects.append(inspect_bundle(path))
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            rejected.append(dict(bundle=str(path), reason=str(exc)))
    unique = []
    for item in effects:
        if sum(other['match'] == item['match'] for other in effects) == 1:
            unique.append(item)
        else:
            rejected.append(dict(bundle=item['bundle'], reason='duplicate effect match name'))
    return dict(effects=sorted(unique, key=lambda item: item['bundle']),
                rejected=sorted(rejected, key=lambda item: item['bundle']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    args = parser.parse_args()
    try:
        report = inspect_bundle(args.path) if args.path.suffix == '.plugin' else discover(args.path)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
