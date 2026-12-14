"""One runtime selection and one signed slot. No guest code runs in Python."""
import hashlib
import importlib.util
import json
import os
import re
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


# The registered shell's PiPL flags are fixed at startup. These are scene
# capabilities, not package identities.
CLASSES = {'motion': (0x06400013, 0x08B21489), 'opacity': (0x02000440, 0x08800000),
           'universal': (0x06408257, 0x08B8148F)}

# AE_Effect.h, PF_Cmd_QUERY_DYNAMIC_FLAGS. Only these bits can change on
# query. The slot does not support every dynamic capability in the SDK.
QUERY_BITS = (0x00080406, 0x001800C6)
# Deep color, sequence flattening, query, group collapse, Smart Render,
# float color, GUID dependencies, flattened sequence data and MFR.
SMART_REQUIRED = (0x02000010, 0x08A01409)
# The shell over-declares time, mask and camera dependencies. The guest
# may additionally track time automatically or set the unused AE13.5 bit.
SETUP_EXTRAS = (0, (1 << 17) | (1 << 22))


def compatible(flags, flags2):
    """Admit a guest to the common Smart Render slot, before loading code."""
    for value, required, shell, extra, dynamic in zip(
            (flags, flags2), SMART_REQUIRED, CLASSES['universal'], SETUP_EXTRAS, QUERY_BITS):
        if type(value) is not int or value & required != required:
            return False
        setup = value & ~dynamic
        query = value & dynamic
        if setup & ~(shell | extra) or query & ~shell:
            return False
    # AUTOMATIC_WIDE_TIME_INPUT requires WIDE_TIME_INPUT even on Smart FX.
    return not (flags2 & (1 << 17)) or bool(flags & (1 << 1))


GUEST_CONFIG = ('module', 'sha256', 'version', 'match')


def prepare_runtime(out, scene, automatic):
    """Build a single-use slot without accessing or embedding any guest."""
    need(scene in CLASSES and type(automatic) is bool, 'invalid runtime class')
    flags, flags2 = CLASSES[scene]
    sdk_count, ui_count = {'motion': (14, 14), 'opacity': (2, 1), 'universal': (-1, -1)}[scene]
    root = out / 'private'
    root.mkdir(mode=0o700)
    with (out / 'GenericConfig.hpp').open('x', encoding='ascii') as stream:
        stream.write('#pragma once\n#include "GenericState.hpp"\n'
                     f'static constexpr unsigned generic_flags = {flags}u;\n'
                     f'static constexpr unsigned generic_flags2 = {flags2}u;\n'
                     f'static constexpr int generic_sdk_param_count = {sdk_count};\n'
                     f'static constexpr int generic_parameter_count = {ui_count};\n'
                     'static constexpr bool generic_auto = ' + json.dumps(automatic) + ';\n')
    return dict(generic=scene, generic_runtime=True, generic_auto=automatic, generic_flags=flags,
                generic_flags2=flags2, generic_directory=private_identity(root))


def _runtime_class(record):
    scene = record.get('generic')
    need(record.get('generic_runtime') is True and scene in CLASSES and
         type(record.get('generic_flags')) is int and type(record.get('generic_flags2')) is int
         and (record['generic_flags'], record['generic_flags2']) == CLASSES[scene], 'runtime class differs')
    return CLASSES[scene]


def _ascii(value, limit):
    need(isinstance(value, str) and 0 < len(value) <= limit and value.isascii() and value.isprintable(),
         'unsupported descriptor text')
    return value.encode('ascii').hex()


def _source_path(record, out, source):
    need(isinstance(source, Path) and source.is_absolute() and source.resolve(strict=True) == source
         and source.suffix == '.plugin' and not source.name.startswith('.'), 'invalid source bundle')
    install = Path(record['config']['calibration_module']).parents[3]
    need(out not in source.parents and source not in out.parents and install not in source.parents and
         source != install and source != out, 'source overlaps staging or temporary installation')
    for path in (source, out / 'private' / source.name):
        _ascii(str(path), 1024)
        need('%' not in str(path) and '\\' not in str(path) and '/.' not in str(path), 'unsafe selection path')


def _candidate(record):
    slot = _runtime_class(record)
    guest = record['generic_guest']
    source = Path(record['generic_source'])
    need(source.is_absolute() and source.suffix == '.plugin' and not source.name.startswith('.')
         and not any(c in str(source) for c in ('%', '\\', '/.')), 'invalid descriptor source')
    flags = (guest['flags'], guest['flags2'])
    need(type(guest['flags']) is int and type(guest['flags2']) is int
         and (compatible(*flags) if record['generic'] == 'universal' else flags == slot)
         and guest['match'] != record['match_name'],
         'incompatible slot flags or match')
    need(type(guest['eVER']) is int and 0 <= guest['eVER'] < 2**32
         and re.fullmatch('[A-Za-z_][A-Za-z_0-9]{0,126}', guest['entry'])
         and re.fullmatch('[0-9a-f]{32}', guest['uuid']) and guest['uuid'] != '0' * 32
         and re.fullmatch('[0-9a-f]{64}', guest['sha256']), 'invalid guest metadata')
    bundle = Path(guest['bundle'])
    binary = Path(guest['module'])
    need(source.name == bundle.name and binary.parent == bundle / 'Contents/MacOS'
         and guest['files'].get('Contents/MacOS/' + binary.name) == guest['sha256']
         and 1 <= len(guest['files']) <= 256, 'invalid guest inventory')
    lines = [_ascii(str(source), 1024), _ascii(source.name, 255), guest['entry'], guest['sha256'], guest['uuid'],
             _ascii(guest['version'], 64), _ascii(guest['match'], 127), _ascii(guest['name'], 128),
             str(flags[0]), str(flags[1]), str(guest['eVER']), str(len(guest['files']))]
    for name, digest in sorted(guest['files'].items()):
        need(name.startswith('Contents/') and not {'', '.', '..'}.intersection(name.split('/'))
             and not any(c in name for c in ('=', '%', '\\')) and re.fullmatch('[0-9a-f]{64}', digest),
             'invalid descriptor file')
        lines.append(_ascii(name, 1024) + ':' + digest)
    return lines


def descriptor(record, observed, deadline):
    """Canonical LF record bound to the exact slot, host process and request."""
    build, token = record['build_id'], record['token']
    pid, start = observed['pid'], observed['start']
    need(re.fullmatch('[0-9a-f]{40}:[0-9a-f]{32}', build) and build[41:] == record['run_id']
         and re.fullmatch('[0-9a-f]{32}', token) and type(pid) is int and 0 < pid < 2**31
         and re.fullmatch(r'[1-9][0-9]{0,12}\.[0-9]{1,6}', start)
         and type(deadline) is int and 0 < deadline < 2**63, 'invalid runtime request')
    seconds, micros = start.split('.')
    birth = str(int(seconds) * 1_000_000 + int(micros))
    lines = ['AEHL-GENERIC-SELECTION-1', build, token, str(pid), birth, str(deadline)] + _candidate(record)
    raw = ('\n'.join(lines) + '\n').encode('ascii')
    need(len(raw) <= 600 * 1024, 'descriptor too large')
    return raw


def bind_runtime(record, out, source):
    """Validate a new selection after ready, preserving the original manifest."""
    need('generic_guest' not in record and 'generic_source' not in record, 'slot already selected')
    _runtime_class(record)
    verify(record, out)
    _source_path(record, out, source)
    spec = selection(source, out / 'private')
    config = dict(record['config'], **{'calibration_guest_' + k: spec[k] for k in GUEST_CONFIG})
    bound = dict(record, generic_guest=spec, generic_source=str(source), config=config,
                 offline_tests=dict(record['offline_tests']))
    _candidate(bound)
    return bound


def verify(record, out, installed=False):
    root = out / 'private'
    config = record['config']
    run = record['run_id']
    need((record['generic'] in ('motion', 'opacity') or
          (record['generic'] == 'universal' and record.get('generic_runtime') is True))
         and type(record['generic_auto']) is bool
         and record.get('reference_queue') is True and record.get('explicit_terminal') is True
         and not {'compatibility', 'bridge_marker', 'skeleton', 'simplest', 'rsmb_guest'}.intersection(record)
         and record['marker_version'] == 0x8001
         and config['calibration_match'] == record['match_name'] == record['resource_match_name'] == 'AEHL.G.' + run[:24]
         and config['calibration_name'] == 'AEHL Slot ' + run[:12]
         and config['calibration_build'] == record['build_id'] and config['calibration_token'] == record['token'],
         'profile mismatch')
    engine = out / 'GenericBridge.o'
    need(engine.resolve(strict=True) == engine and hashlib.sha256(engine.read_bytes()).hexdigest() ==
         record['generic_engine_sha256'], 'different forwarding engine')
    need(private_identity(root) == record['generic_directory'], 'destination changed')
    if 'generic_runtime' in record:
        _runtime_class(record)
        capture = out / 'generic_capture-test'
        need(capture.resolve(strict=True) == capture and capture.is_file() and
             hashlib.sha256(capture.read_bytes()).hexdigest() == record['generic_capture_sha256'],
             'different runtime capture binary')
        if 'generic_guest' not in record:
            need('generic_source' not in record and not installed and not any(root.iterdir())
                 and not any(k.startswith('calibration_guest_') for k in config)
                 and record['offline_tests'].get('generic_capture') == 'PENDING', 'unexpected preselection')
            return
        _source_path(record, out, Path(record['generic_source']))
        _candidate(record)
    source = Path(record['generic_source'])
    spec = record['generic_guest']
    need(all(config['calibration_guest_' + k] == spec[k] for k in GUEST_CONFIG)
         and record['offline_tests'].get('generic_capture') == 'GENERIC_CAPTURE=PASS\n',
         'selection or class check differs')
    need(selection(source, root) == spec, 'source changed')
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
