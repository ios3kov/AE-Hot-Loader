"""One runtime selection and one signed slot. No guest code runs in Python."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess

_spec = importlib.util.spec_from_file_location('effect_discovery', Path(__file__).with_name('discovery.py'))
_discovery = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_discovery)
inspect_bundle = _discovery.inspect_bundle


def need(ok, message):
    if not ok:
        raise ValueError('Generic slot: ' + message)


def private_identity(folder):
    info = folder.lstat()
    need(folder.resolve(strict=True) == folder and stat.S_ISDIR(info.st_mode)
         and info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700, 'private directory')
    return dict(dev=info.st_dev, ino=info.st_ino)


def selection(source, root):
    need(source.is_absolute() and source.resolve(strict=True) == source and source.suffix == '.plugin',
         'expected a canonical effect bundle')
    spec = inspect_bundle(source)
    attrs = subprocess.check_output(['/usr/bin/xattr', '-r', source], timeout=15)
    need(b'com.apple.quarantine' not in attrs, 'quarantined bundle')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', source], check=True, capture_output=True, timeout=20)
    need(1 <= len(spec['files']) <= 256, 'unsupported inventory')
    for key in ('bundle', 'module', 'resource'):
        spec[key] = str(root / source.name / Path(spec[key]).relative_to(source))
    return spec


def prepare(source, out, scene, automatic):
    root = out / 'private'
    root.mkdir(mode=0o700)
    spec = selection(source, root)
    # Only the observer has access to selected file paths.
    def quote(value):
        need(isinstance(value, str) and value and not any(ord(c) < 32 for c in value), 'invalid descriptor text')
        return json.dumps(value, ensure_ascii=False)
    files = ',\n'.join('{' + quote(name) + ',' + quote(digest) + '}' for name, digest in sorted(spec['files'].items()))
    fields = [str(root), source.name] + [spec[k] for k in ('entry', 'sha256', 'uuid', 'version', 'match', 'name')]
    values = [quote(v) for v in fields] + [str(spec[k]) + 'u' for k in ('flags', 'flags2', 'eVER')]
    values += ['generic_files', str(len(spec['files'])) + 'u']
    with (out / 'GenericConfig.hpp').open('x', encoding='utf-8') as stream:
        stream.write('#pragma once\n#include "GenericState.hpp"\n'
                     'static constexpr generic_effect::File generic_files[]{\n' + files + '};\n'
                     'static constexpr generic_effect::Selection generic_selection{\n' + ',\n'.join(values) + '};\n'
                     'static constexpr int generic_sdk_param_count = ' + str({'motion': 14, 'opacity': 2}[scene]) + ';\n'
                     'static constexpr int generic_parameter_count = ' + str({'motion': 14, 'opacity': 1}[scene]) + ';\n'
                     'static constexpr const char* generic_original = ' + quote(str(source)) + ';\n'
                     'static constexpr bool generic_auto = ' + json.dumps(automatic) + ';\n')
    return dict(generic=scene, generic_auto=automatic, generic_guest=spec, generic_source=str(source),
                generic_directory=private_identity(root))


def verify(record, out, installed=False):
    root = out / 'private'
    source = Path(record['generic_source'])
    spec = record['generic_guest']
    config = record['config']
    run = record['run_id']
    need(record['generic'] in ('motion', 'opacity') and type(record['generic_auto']) is bool
         and record.get('reference_queue') is True and record.get('explicit_terminal') is True
         and not {'compatibility', 'bridge_marker', 'skeleton', 'simplest', 'rsmb_guest'}.intersection(record)
         and record['marker_version'] == 0x8001
         and config['calibration_match'] == record['match_name'] == record['resource_match_name'] == 'AEHL.G.' + run[:24]
         and config['calibration_name'] == 'AEHL Slot ' + run[:12]
         and config['calibration_build'] == record['build_id'] and config['calibration_token'] == record['token']
         and all(config['calibration_guest_' + k] == spec[k] for k in ('module', 'sha256', 'version', 'match')),
         'profile mismatch')
    need(record['offline_tests'].get('generic_capture') == 'GENERIC_CAPTURE=PASS\n',
         'offline class check missing')
    engine = out / 'GenericBridge.o'
    need(engine.resolve(strict=True) == engine and hashlib.sha256(engine.read_bytes()).hexdigest() ==
         record['generic_engine_sha256'], 'different forwarding engine')
    need(private_identity(root) == record['generic_directory'] and selection(source, root) == spec,
         'source or destination changed')
    bundle = root / source.name
    need(set(root.iterdir()) == ({bundle} if installed else set()), 'unexpected private inventory')
    if installed:
        need(selection(bundle, root) == spec, 'copy differs from source')
        return inventory(bundle)


def inventory(bundle):
    result = {}
    for path in [bundle, *sorted(bundle.rglob('*'))]:
        info = path.lstat()
        need(stat.S_ISDIR(info.st_mode) or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1),
             'invalid private entry')
        need(info.st_uid == os.getuid() and not info.st_mode & 0o077, 'unsafe private permissions')
        result[str(path.relative_to(bundle))] = [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]
    return result


def copy_bundle(source, spec, work):
    work.mkdir(mode=0o700)
    target = work / source.name
    target.mkdir(mode=0o700)
    for rel, expected in spec['files'].items():
        parts = Path(rel).parts
        need(parts and parts[0] == 'Contents' and '..' not in parts, 'unsafe path')
        src = source / rel
        dst = target / rel
        need(src.resolve(strict=True) == src, 'link in source')
        for directory in reversed(dst.relative_to(target).parents):
            (target / directory).mkdir(exist_ok=True, mode=0o700)
        digest = hashlib.sha256()
        with os.fdopen(os.open(src, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as reader, dst.open('xb') as writer:
            info = os.fstat(reader.fileno())
            need(stat.S_ISREG(info.st_mode) and 0 <= info.st_size <= 256 * 1024 * 1024, 'invalid source file')
            remaining = info.st_size
            while remaining:
                data = reader.read(min(1024 * 1024, remaining))
                need(data, 'source truncated')
                digest.update(data)
                writer.write(data)
                remaining -= len(data)
            need(not reader.read(1) and digest.hexdigest() == expected, 'source changed during copy')
            os.fchmod(writer.fileno(), 0o500 if rel == Path(spec['module']).relative_to(spec['bundle']).as_posix() else 0o400)
    return target


def install(record, out, rename_exclusive):
    """Publish a reverified guest after AE reports ready."""
    verify(record, out)
    source = Path(record['generic_source'])
    work = out / 'generic-stage'
    spec = record['generic_guest']
    target = copy_bundle(source, spec, work)
    root = out / 'private'
    need(selection(target, root) == spec, 'staged package mismatch')
    pinned = inventory(target)
    verify(record, out)
    rename_exclusive(target, root / source.name)
    need(verify(record, out, installed=True) == pinned, 'different published copy')
    return pinned
