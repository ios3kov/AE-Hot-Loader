"""Two fixed validation fixtures in one host, independent per-scene routing and storage."""
import importlib.util
import json
import os
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PROFILES = ('retime', 'glow')
FIELDS = ('module', 'match', 'version', 'sha256', 'entry', 'uuid', 'flags', 'flags2')


def _load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kit = _load(HERE / 'generic.py')
oracle = _load(HERE.parent / 'startup_calibration/scene_oracle.py')
need = kit.need


def prepare_runtime(out):
    """Generate one observer config with no guest identity or selected version."""
    profile = kit.prepare_runtime(out, 'universal', True)
    directories = {}
    for scene in PROFILES:
        root = out / scene / 'private'
        root.parent.mkdir(mode=0o700)
        if scene == 'retime':
            (out / 'private').rename(root)
        else:
            root.mkdir(mode=0o700)
        directories[scene] = kit.private_identity(root)
    del profile['generic_directory']
    return dict(profile, scene_pair=True, generic_directories=directories)


def _scope(record, out):
    run = record['run_id']
    config = record['config']
    need(record.get('scene_pair') is True and 'scene_profile' not in record and 'pair_profile' not in record
         and re.fullmatch('[0-9a-f]{32}', run) and record['build_id'] == record['source']['commit'] + ':' + run
         and record['build_id'] == config['calibration_build'] and config['calibration_token'] == record['token']
         and config['calibration_control'] == str(out / 'control') and type(record['seed']) is int
         and record['seed'] == int(run[:6], 16) and record['marker_version'] == 0x8001
         and all(record.get(k) is True for k in ('reference_queue', 'explicit_terminal', 'recorded_match'))
         and all(record.get(k) is False for k in ('resource_only_marker', 'registration_route_discriminator',
             'leased_match', 'snapshot_match', 'selected_match', 'terminal_reader', 'trace_identity', 'guarded_idle'))
         and not {'simplest', 'skeleton', 'generic_project', 'bridge_marker', 'rsmb_guest',
                  'generic_guest', 'generic_source', 'generic_slot_index'}.intersection(record)
         and not os.path.lexists(out / 'private'), 'paired manifest scope differs')
    if 'isolated_glow' in record:
        need(record['isolated_glow'] is True and 'generic' in record, 'invalid isolated bridge profile')
    if 'generic' in record:
        need(record['generic'] == 'universal' and record.get('generic_auto') is True and 'slotset' in record
             and not {'compatibility', 'motion_guest', 'second_guest', 'generic_directory'}.intersection(record)
             and set(record['generic_directories']) == set(PROFILES), 'paired routing scope differs')
        for profile in PROFILES:
            kit.private_identity(out / profile)
            need(kit.private_identity(out / profile / 'private') == record['generic_directories'][profile],
                 'paired private folder changed')
    else:
        need(record.get('compatibility') == 'native-motion' and 'slotset' not in record
             and all(not os.path.lexists(out / p / 'private') for p in PROFILES), 'invalid paired native scope')


def _scene(record, out, profile):
    child = dict(record, pair_profile=profile, config=dict(record['config']),
                 offline_tests=dict(record['offline_tests']))
    child.pop('scene_records', None)
    child['config']['calibration_control'] = str(out / 'control' / profile)
    if 'generic' in record:
        child['generic_directory'] = record['generic_directories'][profile]
    else:
        guest = record['motion_guest'] if profile == 'retime' else record['second_guest']
        prefix = 'calibration_guest_' if profile == 'retime' else 'calibration_second_'
        need(all(record['config'][prefix + k] == guest[k] and type(record['config'][prefix + k]) is type(guest[k])
                 for k in FIELDS), 'native scene metadata differs')
        child.update(motion_guest=guest, scene_profile=profile)
        child['config'].update({'calibration_guest_' + k: guest[k] for k in FIELDS})
    return child


def _native(record, out):
    config, run, guest = record['config'], record['run_id'], record['motion_guest']
    need(record['compatibility'] == 'native-motion' and len(record['bundles']) == 2
         and record['match_name'] == config['calibration_match'] == 'AEHL.M.' + run[:24]
         and config['calibration_name'] == 'AEHL Marker ' + run[:12]
         and all(config['calibration_guest_' + k] == guest[k] for k in FIELDS), 'native identity changed')
    mode = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_RSMB_MOTION=1', '-DAEHL_NATIVE_MOTION=1', '-DAEHL_SCENE_PAIR=1']
    shared = ['-DAEHL_BUILD_ID=' + json.dumps(record['build_id']), '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u']
    marker = ['-DAEHL_MARKER_NAME=' + json.dumps(config['calibration_name']),
              '-DAEHL_MARKER_MATCH=' + json.dumps(record['match_name'])]
    for item, expected in zip(record['bundles'], (shared + marker + mode, shared + mode)):
        need(item['build_id'] == record['build_id'] and
             [v for v in item['command'] if v.startswith('-DAEHL_')] == expected, 'native pair build differs')
    source = Path(guest['bundle'])
    oracle.verify_source(record['scene_profile'], guest)
    need(kit.selection(source, source.parent) == guest, 'native scene source changed')


def verify_scene(record, out, installed=False):
    profile = record['pair_profile']
    need(record.get('scene_pair') is True and profile in PROFILES and 'scene_records' not in record
         and record['config']['calibration_control'] == str(out / 'control' / profile),
         'invalid paired scene')
    if 'generic' in record:
        if installed:
            need(record['scene_profile'] == profile, 'wrong guest scene')
            oracle.verify_source(profile, dict(record['generic_guest'], bundle=record['generic_source']))
        return kit.verify_slotset(record, out, installed)
    need(record['scene_profile'] == profile, 'wrong native scene')
    _native(record, out)


def prepare_pair(record, out):
    """Build reproducible child views without serializing any recursive references."""
    _scope(record, out)
    result = dict(record, scene_records={p: _scene(record, out, p) for p in PROFILES})
    verify_pair(result, out)
    return result


def bind_pair(record, out, sources):
    need('generic' in record and set(sources) == set(PROFILES) and 'scene_records' not in record,
         'unexpected paired selection')
    result = prepare_pair(record, out)
    for profile, child in result['scene_records'].items():
        bound = kit.bind_runtime(child, out, sources[profile])
        need(bound['generic_slot_index'] == PROFILES.index(profile) + 1, 'wrong paired guest')
        oracle.verify_source(profile, dict(bound['generic_guest'], bundle=bound['generic_source']))
        result['scene_records'][profile] = dict(bound, scene_profile=profile)
    return result


def verify_pair(record, out, installed=False):
    _scope(record, out)
    is_bridge = 'generic' in record
    views = record.get('scene_records')
    if views is None:
        need(is_bridge and not installed, 'paired views missing')
    else:
        need(set(views) == set(PROFILES), 'incomplete scene set')
    inventories = {}
    for profile in PROFILES:
        initial = _scene(record, out, profile)
        item = views[profile] if views is not None else initial
        if is_bridge and installed:
            keys = ('build_id', 'run_id', 'token', 'slotset', 'bundles', 'generic_directories',
                    'generic_engine_sha256', 'generic_capture_sha256', 'source', 'sdk_files')
            need(initial.get('isolated_glow') is item.get('isolated_glow')
                 and all(initial[k] == item[k] for k in keys) and item['pair_profile'] == profile,
                 'foreign paired guest')
        else:
            need(item == initial, 'modified scene view')
        inventories[profile] = verify_scene(item, out, installed)
    if installed and is_bridge:
        return inventories


def install_pair(record, out, rename_exclusive):
    """No descriptor may be published until both selected copies are reverified."""
    _scope(record, out)
    children = record['scene_records']
    need(set(children) == set(PROFILES), 'expected two scenes')
    for profile in PROFILES:
        child = children[profile]
        need(child['pair_profile'] == child['scene_profile'] == profile, 'swapped scene')
        kit.verify(child, out)
        oracle.verify_source(profile, dict(child['generic_guest'], bundle=child['generic_source']))
    pinned = {p: kit.install(children[p], out, rename_exclusive) for p in PROFILES}
    need(verify_pair(record, out, installed=True) == pinned, 'published pair changed')
    return pinned
