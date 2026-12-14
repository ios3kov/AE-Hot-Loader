"""Route a runtime selection to a signed slot. No guest code runs in Python."""
from functools import lru_cache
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
           'universal': (0x06400013, 0x08BA1489)}

# AE_Effect.h allows PF_Cmd_QUERY_DYNAMIC_FLAGS to update this dependency.
# Keep the shell conservative and admit only reviewed, complete guest pairs.
# Add future pairs explicitly alongside generic_effect::Supports and its tests.
DEPENDS_ON_UNREFERENCED_MASKS = 1 << 19
SMART_PROFILES = (
    CLASSES['universal'],
    (CLASSES['universal'][0], CLASSES['universal'][1] & ~DEPENDS_ON_UNREFERENCED_MASKS),
)


def compatible(flags, flags2):
    """Admit a guest to the common Smart Render slot, before loading code."""
    return type(flags) is int and type(flags2) is int and (flags, flags2) in SMART_PROFILES


# Stable indices shared by the observer and the launcher's pinned manifest.
# The second and third slots require exact PiPLs. Only the first has an
# independently reviewed exception for the dynamic mask dependency.
SLOTSET = (CLASSES['universal'], (0x06400013, 0x08B01489), (0x02008254, 0x08F0148F))


@lru_cache(maxsize=1)
def class_policy():
    spec = importlib.util.spec_from_file_location('class_policy', Path(__file__).with_name('classes.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_catalog(path=None):
    return class_policy().load_catalog(path)


def catalog_pairs(record):
    if record is None or 'class_catalog' not in record:
        return SLOTSET
    return class_policy().pairs(record['class_catalog'])


def slot_match(run, index):
    need(type(index) is int and 0 <= index < 8192, 'invalid slot number')
    return 'AEHL.' + 'GHI'[index] + '.' + run[:24] if index < 3 else f'AEHL.J{index:04d}.' + run[:20]


def slot_index(flags, flags2, record=None):
    """Select by contract, never by file name or brand. Only slot zero permits an alias."""
    need(type(flags) is int and type(flags2) is int, 'invalid PiPL words')
    slots = catalog_pairs(record)
    if compatible(flags, flags2):
        return 0
    if (flags, flags2) in slots:
        return slots.index((flags, flags2))
    if record is not None and 'class_catalog' in record:
        policy = class_policy()
        code = policy.rejection(flags, flags2) or 'CLASS_NOT_INSTALLED'
        raise ValueError(policy.reason(flags, flags2, code))
    raise ValueError(f'Generic slot: missing or ambiguous slot contract [0x{flags:08x}/0x{flags2:08x}]')


def _resource(slot):
    return dict(status='PASS', match=slot['match'], pipl_sha256=slot['pipl_sha256'])


def _slotset_record(record):
    """Check all routes and the active view, even when serializing a descriptor."""
    slots, bundles, config = record['slotset'], record['bundles'], record['config']
    pairs = catalog_pairs(record)
    if 'class_catalog' in record:
        need(record.get('pick_render') is True and set(map(tuple, load_catalog())).issubset(pairs),
             'missing default classes or unexpected catalog scope')
    run = record['run_id']
    need(record['generic'] == 'universal' and record.get('generic_runtime') is True
         and not {'generic_project', 'native_baselines', 'motion_guest'}.intersection(record)
         and isinstance(slots, list) and len(slots) == len(pairs)
         and isinstance(bundles, list) and len(bundles) == len(slots) + 1,
         'invalid multi-slot scope')
    observer = 'AEHLCalibration' + run[:12]
    install = Path(config['calibration_module']).parents[3]
    need(bundles[1]['bundle'] == observer + '.plugin'
         and config['calibration_module'] == str(install / bundles[1]['bundle'] / 'Contents/MacOS' / observer),
         'observer identity differs')
    for index, slot in enumerate(slots):
        suffix = str(index) if index else ''
        stem = 'AEHLMarker' + run[:12] + suffix
        artifact = bundles[index + 1 if index else 0]
        binary = 'Contents/MacOS/' + stem
        need(slot['bundle'] == artifact and artifact['bundle'] == stem + '.plugin'
             and slot['module'] == str(install / artifact['bundle'] / binary)
             and slot['name'] == 'AEHL Slot ' + run[:12] + suffix
             and slot['match'] == slot_match(run, index)
             and slot['sha256'] == artifact['binary_sha256'] == artifact['files'][binary]
             and all(re.fullmatch('[a-f0-9]{64}', slot[k]) for k in ('sha256', 'pipl_sha256'))
             and type(slot['flags']) is int and type(slot['flags2']) is int
             and (slot['flags'], slot['flags2']) == pairs[index], 'slot manifest differs')
    need(all(len({s[field] for s in slots}) == len(slots) for field in ('sha256', 'pipl_sha256')),
         'duplicate slot image or resource')
    index = 0
    if 'generic_guest' in record:
        guest = record['generic_guest']
        index = slot_index(guest['flags'], guest['flags2'], record)
        need(type(record.get('generic_slot_index')) is int and record['generic_slot_index'] == index
             and all(guest['match'] != s['match'] and guest['sha256'] != s['sha256'] for s in slots),
             'guest collides with slot or selects the wrong contract')
    else:
        need('generic_slot_index' not in record, 'slot selected before ready')
    if 'pick_render' in record:
        need(record['pick_render'] is True and record.get('generic_auto') is False
             and not {'scene_pair', 'pair_profile', 'isolated_glow', 'native_reference', 'native_reference_sha256',
                      'scene_records', 'second_guest'}.intersection(record)
             and (record.get('scene_profile') == 'pick' if 'generic_guest' in record
                  else not {'scene_profile', 'generic_catalog_sha256', 'generic_browse', 'initial_absence',
                            'generic_catalog_root', 'external_folder', 'catalog_identity'}.intersection(record)), 'invalid manual render scope')
    elif 'scene_profile' in record:
        need(index in (1, 2) and record['scene_profile'] == ('retime' if index == 1 else 'glow'),
             'reference scene does not match selected slot')
    slot = slots[index]
    need(record['match_name'] == record['resource_match_name'] == config['calibration_match'] == slot['match']
         and config['calibration_name'] == slot['name']
         and config['calibration_marker_module'] == slot['module']
         and config['calibration_marker_sha256'] == slot['sha256']
         and record['resource_pipl_identity'] == _resource(slot), 'active slot identity differs')
    return pairs[index]


def verify_slotset(record, base, installed=False):
    """Verify the same engine, every compiled slot and the selected guest."""
    need(('generic_guest' in record) == installed, 'unexpected slot binding phase')
    inventory = verify(record, base, installed)
    need(type(record['seed']) is int and record['seed'] == int(record['run_id'][:6], 16)
         and record['offline_tests'].get('generic_class_matrix') == 'GENERIC_CLASS_MATRIX=PASS\n'
         and record['offline_tests']['generic_capability_matrix'] == 'GENERIC_CAPABILITY_MATRIX=PASS\n',
         'missing slot capability checks')

    def macros(command):
        return [v for v in command if v.startswith('-DAEHL_')]

    shared = ['-DAEHL_BUILD_ID=' + json.dumps(record['build_id']), '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u']
    mode = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_GENERIC_BRIDGE=1',
            '-DAEHL_GENERIC_UNIVERSAL=1', '-DAEHL_GENERIC_SLOTSET=1']
    catalog = 'class_catalog' in record
    if catalog:
        mode.append('-DAEHL_CLASS_CATALOG=1')
        profiles = base / 'GenericProfiles.inc'
        expected = ''.join(f'AEHL_PROFILE({i}, 0x{first:08x}U, 0x{second:08x}U)\n'
                           for i, (first, second) in enumerate(catalog_pairs(record))).encode('ascii')
        need(profiles.resolve(strict=True) == profiles and profiles.is_file() and
             profiles.stat().st_size == len(expected) and profiles.read_bytes() == expected,
             'compiled class definitions differ')
    engine = str(base / 'GenericBridge.o')
    command = record['generic_engine_command']
    engine_mode = mode[:2][::-1] + mode[2:] + (['-DAEHL_CATALOG_ENGINE=1'] if catalog else [])
    need(command[-2:] == ['-o', engine] and macros(command) == engine_mode,
         'slot engine configuration differs')
    extra = ['-DAEHL_SCENE_PAIR=1'] if record.get('scene_pair') is True else []
    absence = []
    if 'isolated_glow' in record:
        need(record['isolated_glow'] is True and record.get('generic_auto') is True
             and (record.get('scene_pair') is True or ('scene_pair' not in record and
                  ('generic_guest' not in record or record.get('generic_slot_index') == 2))),
             'invalid absence profile')
        absence = ['-DAEHL_REQUIRE_ABSENCE=1']
    if 'pick_render' in record:
        absence = ['-DAEHL_REQUIRE_ABSENCE=1', '-DAEHL_PICK_RENDER=1']
    observer = record['bundles'][1]
    need(observer['build_id'] == record['build_id'] and macros(observer['command']) ==
         shared + mode + ['-DAEHL_RSMB_MOTION=1', '-DAEHL_GENERIC_RUNTIME=1'] + extra + absence, 'observer mode differs')
    for slot in record['slotset']:
        item = slot['bundle']
        identity = ['-DAEHL_MARKER_NAME=' + json.dumps(slot['name']), '-DAEHL_MARKER_MATCH=' + json.dumps(slot['match'])]
        flags = ['-DAEHL_GENERIC_FLAGS=' + str(slot['flags']) + 'u',
                 '-DAEHL_GENERIC_FLAGS2=' + str(slot['flags2']) + 'u', '-DAEHL_GENERIC_VERSION=0x8001']
        need(item['build_id'] == record['build_id'] and item['command'].count(engine) == 1
             and macros(item['command']) == shared + identity + mode + flags + extra, 'slot build differs')
        bundle = base / item['bundle']
        relative = 'Contents/Resources/' + bundle.stem + '.rsrc'
        resource = bundle / relative
        need(resource.resolve(strict=True) == resource and resource.is_file() and resource.stat().st_size <= 16 << 20,
             'invalid slot resource')
        raw = resource.read_bytes()
        meta = _discovery.parse_pipl(_discovery.read_resource(raw))
        need(hashlib.sha256(raw).hexdigest() == item['files'][relative] and meta['entry'] == 'EffectMain'
             and meta['eVER'] == record['marker_version']
             and all(meta[k] == slot[k] for k in ('match', 'name', 'flags', 'flags2', 'pipl_sha256')),
             'slot PiPL differs')
    return inventory


GUEST_CONFIG = ('module', 'sha256', 'version', 'match')


def prepare_runtime(out, scene, automatic, class_catalog=None):
    """Build a single-use slot without accessing or embedding any guest."""
    need(scene in CLASSES and type(automatic) is bool, 'invalid runtime class')
    profile = {}
    flags, flags2 = CLASSES[scene]
    if class_catalog is not None:
        need(scene == 'universal' and not automatic, 'catalog requires manual universal runtime')
        flags, flags2 = class_policy().pairs(class_catalog)[0]
        profile['class_catalog'] = class_catalog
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
                generic_flags2=flags2, generic_directory=private_identity(root), **profile)


def _runtime_class(record):
    scene = record.get('generic')
    expected = _slotset_record(record) if 'slotset' in record else CLASSES.get(scene)
    need(('slotset' in record or 'generic_slot_index' not in record)
         and record.get('generic_runtime') is True and scene in CLASSES and
         type(record.get('generic_flags')) is int and type(record.get('generic_flags2')) is int
         and (record['generic_flags'], record['generic_flags2']) == expected, 'runtime class differs')
    return expected


def _ascii(value, limit):
    need(isinstance(value, str) and 0 < len(value) <= limit and value.isascii() and value.isprintable(),
         'unsupported descriptor text')
    return value.encode('ascii').hex()


def private_root(record, out):
    if 'scene_pair' not in record:
        need('pair_profile' not in record, 'unexpected pair profile')
        return out / 'private'
    profile = record.get('pair_profile')
    need(record['scene_pair'] is True and profile in ('retime', 'glow') and 'slotset' in record
         and record.get('generic_auto') is True and record.get('scene_profile', profile) == profile
         and record['generic_directory'] == record['generic_directories'][profile], 'wrong paired scene')
    return out / profile / 'private'


def _source_path(record, out, source):
    need(isinstance(source, Path) and source.is_absolute() and source.resolve(strict=True) == source
         and source.suffix == '.plugin' and not source.name.startswith('.'), 'invalid source bundle')
    install = Path(record['config']['calibration_module']).parents[3]
    need(out not in source.parents and source not in out.parents and install not in source.parents and
         source != install and source != out, 'source overlaps staging or temporary installation')
    for path in (source, private_root(record, out) / source.name):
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
         and (compatible(*flags) if record['generic'] == 'universal' and slot == SLOTSET[0] else flags == slot)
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
    need(record.get('generic_runtime') is True, 'expected runtime slot')
    verify(record, out)
    _source_path(record, out, source)
    spec = selection(source, private_root(record, out))
    config = dict(record['config'], **{'calibration_guest_' + k: spec[k] for k in GUEST_CONFIG})
    bound = dict(record, generic_guest=spec, generic_source=str(source), config=config,
                 offline_tests=dict(record['offline_tests']))
    if 'slotset' in record:
        index = slot_index(spec['flags'], spec['flags2'], record)
        slot = record['slotset'][index]
        config.update(calibration_match=slot['match'], calibration_name=slot['name'],
                      calibration_marker_module=slot['module'], calibration_marker_sha256=slot['sha256'])
        bound.update(generic_slot_index=index, generic_flags=slot['flags'], generic_flags2=slot['flags2'],
                     match_name=slot['match'], resource_match_name=slot['match'], resource_pipl_identity=_resource(slot))
    if record.get('pick_render'):
        bound['scene_profile'] = 'pick'
    _candidate(bound)
    return bound


def verify(record, out, installed=False):
    root = private_root(record, out)
    config = record['config']
    run = record['run_id']
    if 'slotset' in record:
        need(record.get('generic_runtime') is True, 'expected runtime slots')
    else:
        need(not {'pick_render', 'class_catalog', 'generic_slot_index'}.intersection(record)
             and config['calibration_match'] == record['match_name'] == record['resource_match_name'] == 'AEHL.G.' + run[:24]
             and config['calibration_name'] == 'AEHL Slot ' + run[:12], 'profile identity mismatch')
    need((record['generic'] in ('motion', 'opacity') or
          (record['generic'] == 'universal' and record.get('generic_runtime') is True))
         and type(record['generic_auto']) is bool
         and record.get('reference_queue') is True and record.get('explicit_terminal') is True
         and not {'compatibility', 'bridge_marker', 'skeleton', 'simplest', 'rsmb_guest'}.intersection(record)
         and record['marker_version'] == 0x8001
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
    root = private_root(record, out)
    work = root.parent / 'generic-stage'
    spec = record['generic_guest']
    target = copy_bundle(source, spec, work)
    need(selection(target, root) == spec, 'staged package mismatch')
    pinned = inventory(target)
    verify(record, out)
    rename_exclusive(target, root / source.name)
    need(verify(record, out, installed=True) == pinned, 'different published copy')
    return pinned
