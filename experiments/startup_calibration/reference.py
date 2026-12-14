"""Offline interpretation of normal-startup reference jobs."""
import hashlib
import importlib.util
import os
import json
from pathlib import Path
import re


def _live():
    spec = importlib.util.spec_from_file_location('reference_io', Path(__file__).with_name('run.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


live = _live()
need = live.need
STATES = ('A', 'B', 'OFF')


def number(value):
    need(isinstance(value, str) and re.fullmatch('0|[1-9][0-9]{0,19}', value) and
         int(value) < 2**64, 'invalid counter or revision')
    return int(value)


def scene_oracle():
    return live.load('scene_oracle', Path(__file__).with_name('scene_oracle.py'))


def scene_layout(record):
    if 'scene_profile' not in record:
        return None
    layouts = scene_oracle().FRAMES
    profile = record['scene_profile']
    need((profile == 'pick') == (record.get('pick_render') is True)
         and profile in layouts and (record.get('compatibility') == 'native-motion' or
         ('slotset' in record and record.get('generic') == 'universal')), 'invalid scene profile')
    return layouts[profile]


def native_mode(record):
    return (' OWNED-NATIVE-' + record.get('scene_profile', 'motion').upper() + ' ').encode('ascii')


def job_states(record):
    if 'scene_profile' in record:
        return tuple(scene_layout(record))
    if record.get('compatibility') == 'native-motion' or record.get('generic') == 'universal':
        return ('OFF_A', 'OFF_B', 'A', 'B', 'CHANGE', 'RESTORE')
    if record.get('compatibility') == 'rsmb' or record.get('generic') == 'motion':
        return ('OFF_A', 'OFF_B', 'A', 'B')
    if record.get('simplest') == 'absence':
        return ()
    if record.get('skeleton') == 'bridge' or record.get('simplest') in ('bridge', 'hot'):
        return ('A', 'B', 'REOPEN', 'OFF')
    return STATES


def verify_frames(record, key, frames):
    need('skeleton' not in record and 'simplest' not in record and 'rsmb_guest' not in record
         and ('compatibility' not in record or record['compatibility'] == 'pipl' and 'bridge_marker' in record),
         'unexpected marker profile')
    return _verify_frames(record, key, frames, None)


def verify_gain_frames(record, key, frames):
    mode = record.get('skeleton')
    need(mode in ('native', 'bridge') and 'bridge_marker' not in record and 'simplest' not in record,
         'unexpected Gain profile')
    return _verify_frames(record, key, frames, mode)


def verify_simplest_frames(record, key, frames):
    mode = record.get('simplest')
    need(mode in ('native', 'bridge', 'hot') and 'bridge_marker' not in record and 'skeleton' not in record,
         'unexpected Simplest profile')
    checked = _verify_frames(record, key, frames, mode)
    if mode in ('bridge', 'hot'):
        kit = live.simplest_package()
        need(record['run_id'] != kit.NATIVE, 'native reference cannot double as a bridge run')
        for state, job in checked['jobs'].items():
            expected = kit.RGBA['B' if state == 'REOPEN' else state]
            need(job['rgba_sha256'] == expected, 'Simplest native reference differs in ' + state)
        checked.update(native_run_id=kit.NATIVE, native_manifest_sha256=kit.MANIFEST,
                       native_report_sha256=kit.REPORT)
    return checked


def _verify_frames(record, key, frames, mode):
    """No claim here about process exit, restoration or ownership of the writer."""
    run = record.get('run_id')
    need(isinstance(run, str) and re.fullmatch('[0-9a-f]{32}', run) and
         re.fullmatch('[0-9a-f]{40}:' + run, record.get('build_id', '')) and
         type(record.get('seed')) is int and
         record['seed'] == int((live.bridge_identity(record)[0] if 'bridge_marker' in record else run)[:6], 16) and
         type(key) is int and 0 < key < 2**31 and set(frames) == set(job_states(record)),
         'invalid build, effect key or job inventory')
    simplest = 'simplest' in record or mode == 'opacity'
    results = {}
    last_count = 0 if simplest and mode in ('bridge', 'hot', 'opacity') else None
    last_revision = None
    for state in job_states(record):
        meta, response, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(response, 'AEHL-CAL-QUEUE-1')
        fixed = dict(build=record['build_id'], key=str(key), state=state, request=run + '-' + state,
                     working_space='NONE')
        settings = {}
        if simplest:
            settings = dict(opacity='20' if state == 'A' else '60', scene='FULL' if state == 'A' else 'SHIFT16')
        elif mode:
            settings = dict(gain='20' if state == 'A' else '60')
        fixed.update(settings)
        need(set(metadata) == set(fixed) | {'counter_before', 'counter_after', 'revision_before', 'revision'}
             and fixed.items() <= metadata.items(), 'job provenance differs')
        start, end = number(metadata['revision_before']), number(metadata['revision'])
        need(0 < start <= end < 2**53 and
             (state == 'REOPEN' or last_revision is None or start == last_revision),
             'discontinuous project history')
        last_revision = end
        if mode == 'native':
            need(metadata['counter_before'] == metadata['counter_after'] == 'NA',
                 'native sample has no counter')
        else:
            before, after = number(metadata['counter_before']), number(metadata['counter_after'])
            if simplest:
                need(after != 2**64 - 1, 'disconnected Simplest bridge')
            need((last_count is None or last_count == before) and
                 (before == after if state == 'OFF' else before < after), 'unexpected marker counter')
            last_count = after
        frame_time = {'A': '1/24', 'B': '2/24', 'REOPEN': '3/24', 'OFF': '2/24'}[state]
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence',
                        channels='RGB + Alpha' if simplest else 'RGB',
                        width='64', height='48', time=frame_time, duration='1/24',
                        revision=str(end), state=state, effect='OFF' if state == 'OFF' else 'ON')
        expected.update(settings)
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'} and
             expected.items() <= queue.items(), 'queue receipt mismatch')
        live.queue_templates(queue, rgb_only=not simplest, rgba_only=simplest)
        rgba, decoded = live.png.decode(image)
        need(decoded['source_channels'] == (4 if simplest else 3),
             'RGBA8 output required' if simplest else 'RGB8 output required')
        if simplest:
            # The black solid shifts 16 pixels right in B and stays there through reopen and OFF.
            shift = 0 if state == 'A' else 16
            alpha = {'A': 51, 'B': 153, 'REOPEN': 153, 'OFF': 255}[state]
            row = bytes(4 * shift) + bytes((0, 0, 0, alpha)) * (64 - shift)
            need(rgba == row * 48, 'unexpected Simplest RGBA pixels in ' + state)
        elif state == 'OFF':
            need(rgba == bytes((0, 0, 0, 255)) * (64 * 48), 'disabled effect is not black')
        elif mode:
            channel = 51 if state == 'A' else 153
            need(rgba == bytes((channel, channel, channel, 255)) * (64 * 48), 'unexpected Gain pixels')
        else:
            comparison = live.oracle.compare(rgba, 64, 48, record['seed'], 'RGBA8', state=state)
            need(comparison['differing_channels'] == 0, 'unexpected marker pixels')
        results[state] = dict(metadata=metadata, queue=queue, differing_channels=0,
                              png_sha256=hashlib.sha256(image).hexdigest())
        if mode:
            results[state]['rgba_sha256'] = hashlib.sha256(rgba).hexdigest()
        if simplest:
            results[state]['source_channels'] = decoded['source_channels']
    return dict(pixel_status='PASS', jobs=results)


def verify_bridge(record, key, observed, names, before, after):
    """Require the same SDK registry, one bridge and an exact, unregistered guest."""
    prior = live.fields(before, 'AEHL-BRIDGE-1')
    final = live.fields(after, 'AEHL-BRIDGE-1')
    digest = prior.get('registry_sha256', '')
    guest, build, match, sha = live.bridge_identity(record)
    need('bridge_marker' in record and record.get('seed') == int(guest[:6], 16)
         and record.get('match_name') == 'AEHL.B.' + record['run_id'][:24]
         and type(key) is int and 0 < key < 2**31 and names.get('installed_key') == key
         and names.get('terminal') == 'EXPLICIT_NONE' and 1 <= names['count'] <= 8192
         and re.fullmatch('[0-9a-f]{64}', digest), 'invalid bridge inventory')
    common = dict(build=record['build_id'], key=str(key), pid=str(observed['pid']), birth=str(live.birth(observed)),
                  count=str(names['count']), traversed=str(names['count']), terminal='EXPLICIT_NONE',
                  registry_sha256=digest, bridge_matches='1', guest_matches='0', guest_build=build,
                  guest_match_hex=match.encode().hex(), guest_sha256=sha)
    need(prior == dict(common, connected='NO', guest_image='ABSENT'), 'guest absence not confirmed')
    need(final == dict(common, connected='YES', guest_image='EXACT_OWN_RESIDENT_IMAGE',
                       registration_started='0', registration_completed='0', callback_address='0', context_ready='0',
                       global_setup_calls='1', parameter_setup_calls='1',
                       metadata_entry_present='0' if record.get('compatibility') == 'pipl' else '1'),
         'guest image, setup or registration differs')
    return dict(before=prior, after=final, status='PASS')


def verify_reopen(record, key, observed, jobs, raw, aep):
    simplest = 'simplest' in record
    bridge = record['simplest'] in ('bridge', 'hot') if simplest else record.get('skeleton') == 'bridge'
    need('bridge_marker' not in record and simplest != ('skeleton' in record) and bridge,
         'unexpected project reopen profile')
    reopened = live.fields(raw, 'AEHL-SIMPLEST-REOPEN-1' if simplest else 'AEHL-GAIN-REOPEN-1')
    settings = dict(opacity='60', scene='SHIFT16') if simplest else dict(gain='60')
    need(0 < len(aep) <= 8 * 1024 * 1024
         and reopened == dict(build=record['build_id'], key=str(key), pid=str(observed['pid']),
                              birth=str(live.birth(observed)), project_sha256=hashlib.sha256(aep).hexdigest(),
                              blank='YES', revision_before=jobs['B']['metadata']['revision'],
                              revision_after=jobs['REOPEN']['metadata']['revision_before'], **settings),
         'saved project, effect settings or reopen history differ')
    return reopened


def verify_gain_registry(record, key, observed, names, before, after):
    need('simplest' not in record, 'unexpected Gain profile')
    return _verify_registry(record, key, observed, names, before, after, record['skeleton'], 'AEHL-GAIN-1')


def verify_simplest_registry(record, key, observed, names, before, after):
    package = live.simplest_package()
    mode = record.get('simplest')
    bridge = mode in ('bridge', 'hot', 'project')
    need(mode in ('native', 'bridge', 'hot', 'project') and 'bridge_marker' not in record and 'skeleton' not in record
         and record.get('match_name') == ('AEHL.O.' + record['run_id'][:24] if bridge else live.SIMPLEST_MATCH)
         and type(record.get('marker_version')) is int
         and record['marker_version'] == (0x8001 if bridge else live.SIMPLEST_VERSION)
         and record.get('simplest_guest') == dict(bundle=package.BUNDLE, files=package.FILES)
         and record.get('config', {}).get('calibration_guest_sha256') == live.SIMPLEST_SHA,
         'unexpected Simplest identity')
    return _verify_registry(record, key, observed, names, before, after, 'bridge' if bridge else mode, 'AEHL-SIMPLEST-1')


def _verify_registry(record, key, observed, names, before, after, mode, schema):
    prior = live.fields(before, schema)
    final = live.fields(after, schema)
    digest = prior.get('registry_sha256', '')
    need(mode in ('native', 'bridge') and type(key) is int and 0 < key < 2**31
         and type(names.get('installed_key')) is int and names['installed_key'] == key
         and names.get('terminal') == 'EXPLICIT_NONE' and type(names.get('count')) is int
         and 1 <= names['count'] <= 8192 and re.fullmatch('[0-9a-f]{64}', digest), 'invalid ' + schema + ' registry')
    common = dict(build=record['build_id'], mode=mode, key=str(key), pid=str(observed['pid']),
                  birth=str(live.birth(observed)), count=str(names['count']), traversed=str(names['count']),
                  terminal='EXPLICIT_NONE', registry_sha256=digest, target_matches='1',
                  guest_matches='0' if mode == 'bridge' else '1',
                  guest_sha256=record['config']['calibration_guest_sha256'])
    need(prior == dict(common, phase='BEFORE', guest_image='ABSENT' if mode == 'bridge' else 'NOT_REQUIRED')
         and final == dict(common, phase='AFTER', guest_image='EXACT_OWN_RESIDENT_IMAGE'),
         schema + ' registry or loaded guest differs')
    return dict(before=prior, after=final, status='PASS')


def verify_absence(record, key, observed, names, before):
    kit = live.simplest_package()
    config = record['config']
    module = Path(config['calibration_guest_module'])
    directory = record['simplest_directory']
    prior = live.fields(before, 'AEHL-SIMPLEST-1')
    digest = prior.get('registry_sha256', '')
    need(record.get('simplest') == 'absence' and 'skeleton' not in record and 'bridge_marker' not in record
         and record['match_name'] == 'AEHL.O.' + record['run_id'][:24]
         and record['marker_version'] == 0x8001 and record['simplest_guest'] == dict(bundle=kit.BUNDLE, files=kit.FILES)
         and config['calibration_guest_sha256'] == live.SIMPLEST_SHA
         and module.is_absolute() and module.parts[-5:] == ('private', kit.BUNDLE, *Path(kit.BINARY).parts)
         and set(directory) == {'dev', 'ino'} and all(type(v) is int and v > 0 for v in directory.values()),
         'unexpected absence profile')
    need(type(key) is int and 0 < key < 2**31 and type(names.get('installed_key')) is int
         and names['installed_key'] == key and names.get('terminal') == 'EXPLICIT_NONE'
         and type(names.get('count')) is int and 1 <= names['count'] <= 8192
         and re.fullmatch('[0-9a-f]{64}', digest), 'invalid absence registry')
    need(prior == dict(build=record['build_id'], mode='absence', phase='BEFORE', key=str(key),
                       pid=str(observed['pid']), birth=str(live.birth(observed)), count=str(names['count']),
                       traversed=str(names['count']), terminal='EXPLICIT_NONE', registry_sha256=digest,
                       target_matches='1', guest_matches='0', guest_sha256=live.SIMPLEST_SHA, guest_uuid=kit.UUID,
                       guest_image='ABSENT', guest_file='ABSENT', guest_module_hex=str(module).encode().hex(),
                       directory_dev=str(directory['dev']), directory_ino=str(directory['ino'])),
         'Simplest startup observation differs')
    return dict(status='PASS', before=prior)


def _startup(record, raw, initial):
    startup = live.fields(raw, 'AEHL-CAL-MARKER-STARTUP-1')
    need(dict(build=record['build_id'], binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
              metadata_entry_present='1', context_ready='1', last_callback_result='0',
              registration_match_hex=record['match_name'].encode().hex(),
              registration_name_hex=record['config']['calibration_name'].encode().hex()).items() <= startup.items()
         and number(startup.get('registration_started')) == number(startup.get('registration_completed')) > 0
         and min(number(startup.get('global_setup_calls')),
                 number(startup.get('parameter_setup_calls'))) >= (0 if initial else 1),
         'Dynamic registration or setup not confirmed')
    return startup


_HOT_PHASES = {'READY': 'hot-ready', 'SELECTED': 'hot-selected',
               'ACCEPTED': 'hot-accepted', 'REPEAT_REFUSED': 'hot-repeat'}


def _phase(record, control, baseline, phase):
    observed = baseline['owned_process']
    payload = live.fields(live.common.read(control / _HOT_PHASES[phase], 4096), 'AEHL-SIMPLEST-HOT-1')
    need(payload == dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                         key=str(baseline['installed_key']), revision=str(baseline['enumeration']['revision']),
                         phase=phase), 'unexpected Simplest phase ' + phase)
    return payload


def _baseline(record, control, observed):
    need(record.get('simplest') == 'hot', 'unexpected hot profile')

    def read(name):
        return live.common.read(control / name, 4096)

    raw = read('simplest-absent')
    prior = live.fields(raw, 'AEHL-SIMPLEST-1')
    key = number(prior.get('key'))
    names = live.verify_names(record, prior, [read('names-' + str(i)) for i in range(3)])
    absence = verify_absence(dict(record, simplest='absence'), key, observed, names, raw)
    baseline = dict(startup=_startup(record, read('marker-absent'), True), enumeration=names,
                    simplest_absence=absence, installed_key=key, owned_process=dict(observed))
    baseline['ready'] = _phase(record, control, baseline, 'READY')
    return baseline


def _before_connect(record, control, selected):
    permitted = {'hot-ready', 'simplest-absent'}
    if selected:
        permitted.update(('hot-selected', 'hot-installed'))
    for path in control.iterdir():
        name = path.name
        if name.startswith('queue-') and name[6:] in job_states(record):
            live.common.private_directory(path, empty=True)
            continue
        need(name in permitted or (
            name not in ('begin', 'consumed', 'Simplest.aep', 'color-engine', 'color-adjusted', 'color-diagnostic',
                         'frame.argb', 'result', 'cleanup-safe', 'marker-startup')
            and not name.startswith(('hot-', 'simplest-', 'queue-', 'diagnostic-', 'render-',
                                     'metadata-', 'started-', 'response-'))),
            'premature Simplest activity: ' + name)


def hot_ready(record, control, observed):
    baseline = _baseline(record, control, observed)
    _before_connect(record, control, False)
    return baseline


def hot_phase(record, control, baseline, phase):
    need(phase == 'SELECTED' and _baseline(record, control, baseline['owned_process']) == baseline,
         'Simplest startup evidence changed')
    _before_connect(record, control, True)
    return _phase(record, control, baseline, phase)


def evidence(record, control, observed, baseline=None):
    def read(name):
        return live.common.read(control / name, 4096)

    raw = read('result')
    cleanup = read('cleanup-safe')
    live.cleanup_identity(cleanup, record, observed, raw)
    result = live.fields(raw, 'AEHL-CAL-RESULT-2')
    if 'generic' in record:
        return _generic_evidence(record, control, observed, result, cleanup)
    if record.get('compatibility') in ('rsmb', 'native-motion'):
        return _rsmb_evidence(record, control, observed, result, cleanup)
    key = number(result.get('key'))
    simplest = 'simplest' in record
    mode = record['simplest'] if simplest else record.get('skeleton')
    absence = simplest and mode == 'absence'
    if absence:
        live.observation_complete(record, raw)
        need(set(result) == {'build', 'key', 'status', 'stage', 'render', 'apply', 'cleanup', 'cleanup_safe'},
             'unexpected observation fields')
    else:
        need(result == dict(build=record['build_id'], key=str(key), status='LISTED_APPLIED_QUEUE_EXPORTED',
                            stage='queue-control', render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS',
                            cleanup_safe='YES'), 'incomplete queue operation')
    startup = None
    if mode != 'native':
        startup = _startup(record, read('marker-startup'), absence)
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    if absence:
        need(cleanup.decode('ascii').splitlines()[-1] == str(names['revision'])
             and not any(p.name in ('begin', 'consumed', 'Simplest.aep', 'color-engine', 'frame.argb')
                         or p.name.startswith(('queue-', 'diagnostic-', 'render-'))
                         or (p.name.startswith('simplest-') and p.name != 'simplest-before')
                         for p in control.iterdir()), 'unexpected project or queue activity')
        baseline = verify_absence(record, key, observed, names, read('simplest-before'))
        return dict(registration='PASS', registration_scope='BRIDGE_ONLY', application='NOT_RUN',
                    render='NOT_RUN', installed_key=key, owned_process=observed, enumeration=names,
                    startup=startup, simplest_absence=baseline)
    bridge = 'bridge_marker' in record
    identity = None
    if not mode:
        identity = live.fields(read('marker-identity'), 'AEHL-MARKER-IDENTITY-1')
        need(identity.get('build') == (live.bridge_identity(record)[1] if bridge else record['build_id'])
             and number(identity.get('seed')) == record['seed']
             and read('effect-version') == b'32769\n' and record['marker_version'] == 0x8001,
             'marker identity or version differs')
    need(read('begin') == (record['build_id'] + '\n').encode()
         and read('color-engine') == b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n'
         and read('color-adjusted') == b'AEHL-CAL-COLOR-1\n', 'operation or color route differs')
    frames = {}
    for state in job_states(record):
        folder = control / ('queue-' + state)
        live.common.private_directory(folder)
        frame = 1 if state == 'A' else 3 if state == 'REOPEN' else 2
        image = folder / f'control{frame:05}.png'
        need(set(folder.iterdir()) == {image} and
             read('started-' + state) == (record['run_id'] + '-' + state + '\n').encode(),
             'unexpected output or missing request')
        frames[state] = (read('metadata-' + state), read('response-' + state), live.common.read(image, live.png.MAX_FILE))
    if simplest:
        comparison = verify_simplest_frames(record, key, frames)
    elif mode:
        comparison = verify_gain_frames(record, key, frames)
    else:
        comparison = verify_frames(record, key, frames)
    first = comparison['jobs']['A']['metadata']
    last = comparison['jobs']['OFF']['metadata']
    need((mode or number(identity.get('render_calls')) == number(first['counter_before'])) and
         names['revision'] < number(first['revision_before']) and
         cleanup.decode('ascii').splitlines()[-1] == last['revision'],
         'project or counter continuity not established')
    checked = dict(registration='PASS', application='PASS', marker=identity, startup=startup,
                   installed_key=key, frames=comparison, owned_process=observed)
    if bridge:
        checked['bridge'] = verify_bridge(record, key, observed, names, read('bridge-before'), read('bridge-after'))
        checked['registration_scope'] = 'BRIDGE_ONLY'
    if mode:
        profile = 'simplest' if simplest else 'gain'
        verify_registry = verify_simplest_registry if simplest else verify_gain_registry
        checked['registration_scope'] = 'BRIDGE_ONLY' if mode in ('bridge', 'hot') else 'NATIVE'
        checked[profile] = verify_registry(record, key, observed, names, read(profile + '-before'), read(profile + '-after'))
        if mode in ('bridge', 'hot'):
            project = control / ('Simplest.aep' if simplest else 'Gain.aep')
            objects = live.fields(read(profile + '-objects'), 'AEHL-' + profile.upper() + '-OBJECTS-1')
            initial = objects.get('before', '')
            need(re.fullmatch(r'-?[1-9][0-9]{0,9}(/-?[1-9][0-9]{0,9}){2}', initial)
                 and objects == dict(before=initial, after=initial, key=str(key),
                                     path_hex=str(project).encode().hex()),
                 'project path, object IDs or effect key changed')
            if simplest:
                ids = initial.split('/')
                need(ids[0] != ids[1] and all(0 < int(value) < 2**31 for value in ids),
                     'invalid Simplest project object IDs')
            checked['objects'] = objects
            checked['reopen'] = verify_reopen(record, key, observed, comparison['jobs'], read(profile + '-reopen'),
                                              live.common.read(project, 8 * 1024 * 1024))
    if simplest and mode == 'hot':
        need(_baseline(record, control, observed) == baseline and baseline['enumeration'] == names
             and not os.path.lexists(control / 'simplest-refusal'), 'Simplest startup evidence changed')
        prior = baseline['simplest_absence']['before']
        need(prior['registry_sha256'] == checked['simplest']['before']['registry_sha256']
             and baseline['startup']['registration_completed'] == startup['registration_completed'],
             'Simplest registry or bridge registration changed')
        checked['hot'] = dict(baseline=baseline, selected=_phase(record, control, baseline, 'SELECTED'),
                              accepted=_phase(record, control, baseline, 'ACCEPTED'),
                              repeat=_phase(record, control, baseline, 'REPEAT_REFUSED'))
    if 'terminal' in names:
        checked['enumeration'] = names
    return checked


# Each frame has a distinct queue time, even when the expected pixels coincide.
# Frame number, effect state, opacity and red channel under the black foreground.
_PROJECT = {
    'BEFORE': (1, 'NONE', 'NA', 0),
    'AFTER': (2, 'NONE', 'NA', 0),
    'A': (3, 'ON', '20', 204),
    'OFF': (4, 'OFF', '20', 0),
    'B': (5, 'ON', '60', 102),
    'RESTART': (6, 'ON', '60', 102),
}
_OBJECTS = ('comp_id', 'target_id', 'background_id')


def project_states(prior):
    return tuple(_PROJECT)[:-1] if prior is None else ('RESTART',)


def _project_frames(record, key, frames, states):
    run = record.get('run_id')
    need(record.get('simplest') == 'project' and not {'bridge_marker', 'skeleton'}.intersection(record)
         and isinstance(run, str) and re.fullmatch('[0-9a-f]{32}', run)
         and re.fullmatch('[0-9a-f]{40}:' + run, record.get('build_id', ''))
         and type(record.get('seed')) is int and record['seed'] == int(run[:6], 16)
         and type(key) is int and 0 < key < 2**31 and set(frames) == set(states),
         'invalid project profile or job inventory')
    previous, counter, objects = None, 0, None
    jobs = {}
    for state in states:
        frame, effect, opacity, red = _PROJECT[state]
        meta, response, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(response, 'AEHL-CAL-QUEUE-1')
        settings = dict(state=state, opacity=opacity, scene='SHIFT16_RED')
        fixed = dict(build=record['build_id'], key=str(key), request=run + '-' + state,
                     working_space='NONE', **settings)
        need(set(metadata) == set(fixed) | {'counter_before', 'counter_after', 'revision_before', 'revision'}
             and fixed.items() <= metadata.items(), 'project job provenance differs: ' + state)
        start, end = number(metadata['revision_before']), number(metadata['revision'])
        # The SDK opens the project before the first queue job in each process.
        need(0 < start <= end < 2**53 and (previous is None or previous == start),
             'project history differs: ' + state)
        previous = end
        if state == 'BEFORE':
            need(metadata['counter_before'] == metadata['counter_after'] == 'NA', 'premature bridge connection')
        else:
            after = number(metadata['counter_after'])
            need(number(metadata['counter_before']) == counter and after < 2**64 - 1
                 and (after > counter if effect == 'ON' else after == counter),
                 'project render counter differs: ' + state)
            counter = after
        current = {name: queue.get(name) for name in _OBJECTS}
        need(all(0 < number(value) < 2**31 for value in current.values())
             and current['target_id'] != current['background_id'] and (objects is None or current == objects),
             'project objects differ: ' + state)
        objects = current
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB + Alpha',
                        width='64', height='48', time=f'{frame}/24', duration='1/24', revision=str(end),
                        effect=effect, **settings, **objects)
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'}
             and expected.items() <= queue.items(), 'project queue differs: ' + state)
        live.queue_templates(queue, rgba_only=True)
        rgba, decoded = live.png.decode(image)
        row = bytes((255, 0, 0, 255)) * 16 + bytes((red, 0, 0, 255)) * 48
        need(decoded['source_channels'] == 4 and rgba == row * 48, 'unexpected project pixels: ' + state)
        jobs[state] = dict(metadata=metadata, queue=queue, differing_channels=0, source_channels=4,
                           png_sha256=hashlib.sha256(image).hexdigest(), rgba_sha256=hashlib.sha256(rgba).hexdigest())
    return dict(pixel_status='PASS', jobs=jobs, objects=objects)


def verify_project_frames(record, key, frames, prior=None):
    checked = _project_frames(record, key, frames, project_states(prior))
    if prior is not None:
        need(checked['objects'] == prior['objects']
             and checked['jobs']['RESTART']['rgba_sha256'] == prior['frames']['jobs']['B']['rgba_sha256'],
             'restarted scene or frame differs')
    return checked


def _project_jobs(record, control, states):
    jobs = {}
    for state in states:
        folder = control / ('queue-' + state)
        live.common.private_directory(folder)
        image = folder / f'control{_PROJECT[state][0]:05}.png'
        need(set(folder.iterdir()) == {image} and live.common.read(control / ('started-' + state), 128)
             == (record['run_id'] + '-' + state + '\n').encode(), 'missing project job or unexpected output')
        jobs[state] = (live.common.read(control / ('metadata-' + state), 4096),
                       live.common.read(control / ('response-' + state), 4096),
                       live.common.read(image, live.png.MAX_FILE))
    return jobs


def _project_sha(control, filename='Project.aep'):
    data = live.common.read(control / filename, 8 * 1024 * 1024)
    need(data, 'empty saved project')
    return hashlib.sha256(data).hexdigest()


def _project_owner(record, baseline):
    observed = baseline['owned_process']
    return dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                key=str(baseline['installed_key']))


def _project_open(record, baseline, raw, digest, job, restart):
    opened = live.fields(raw, 'AEHL-PROJECT-OPEN-1')
    blank = number(opened.get('revision_before'))
    # The first process creates a fresh blank after saving Input.aep. Only
    # the second process opens the copy directly from its enumerated blank.
    need(0 < blank < 2**53 and (not restart or blank == baseline['enumeration']['revision'])
         and opened == dict(_project_owner(record, baseline), project_sha256=digest,
                            revision_before=str(blank), revision_after=job['metadata']['revision_before']),
         'project open identity, hash or revision differs')
    return opened


def _project_startup(record, raw, deferred):
    startup = live.fields(raw, 'AEHL-CAL-MARKER-STARTUP-1')
    if not deferred or startup.get('registration_started') != '0':
        return _startup(record, raw, False), 'OBSERVED'

    # A listed bridge loaded on demand need not receive another registration
    # callback. Do not infer a callback from the configured display name.
    expected = dict(build=record['build_id'], binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
                    metadata_entry_present='1', context_ready='0', last_callback_result='0',
                    registration_match_hex=record['match_name'].encode().hex(),
                    registration_name_hex=record['config']['calibration_name'].encode().hex(),
                    registration_started='0', registration_completed='0', callback_address='0',
                    registration_on_main='0', host_name_status='0', host_version_status='0',
                    host_name_hex='', host_version_hex='')
    need(expected.items() <= startup.items() and number(startup.get('global_setup_calls')) > 0
         and number(startup.get('parameter_setup_calls')) >= 0, 'invalid deferred bridge startup')
    return startup, 'NOT_OBSERVED'


def _project_baseline(record, control, observed, prior):
    def read(name):
        return live.common.read(control / name, 4096)

    need(record.get('simplest') == 'project', 'unexpected project profile')
    live.common.private_directory(control)
    request = read('request')
    mode = 'PROJECT' if prior is None else 'RESTART'
    guest = record['simplest_source']['Contents/MacOS/Simplest']
    digest = '0' * 64
    if prior is not None:
        digest = _project_sha(control)
        first = prior['owned_process']
        need(prior['build'] == record['build_id'] and prior['project_sha256'] == digest
             and prior['application'] == 'PASS' and prior['registration_scope'] == 'BRIDGE_ONLY'
             and prior['registration'] == 'PASS' and prior['registration_callback'] == 'OBSERVED'
             and prior['project_bridge']['mode'] == 'RESIDENT'
             and prior['project_bridge']['sha256'] == record['config']['calibration_marker_sha256']
             and prior['frames']['pixel_status'] == 'PASS' and set(prior['frames']['jobs']) == set(project_states(None))
             and first['pid'] != observed['pid'] and first['executable'] == observed['executable']
             and 0 < live.birth(first) < live.birth(observed),
             'project restart requires a new session and the original project')
    fields = request.decode('ascii').split()
    need(len(fields) == 11 and number(fields[4]) > 0 and request == read('project-ready') == (
        f"AEHL-CAL-REQUEST-2 {record['token']} {observed['pid']} {live.birth(observed)} {fields[4]} "
        f"OWNED-SIMPLEST-{mode} {record['bundles'][1]['binary_sha256']} {guest['dev']} {guest['ino']} "
        f"{live.SIMPLEST_SHA} {digest}\n").encode('ascii'), 'project request or readiness differs')
    samples = [read('names-' + str(i)) for i in range(3)]
    key = number(live.fields(samples[0], 'AEHL-CAL-NAMES-1').get('own_0_key'))
    names = live.verify_names(record, dict(key=str(key)), samples)
    need(0 < key < 2**31 and read('consumed') == read('begin') == (record['build_id'] + '\n').encode()
         and read('color-engine') == b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n', 'invalid project operation')
    baseline = dict(installed_key=key, enumeration=names, owned_process=dict(observed),
                    request_sha256=hashlib.sha256(request).hexdigest())
    if prior is None:
        need(read('color-adjusted') == b'AEHL-CAL-COLOR-1\n'
             and read('project-negatives') == b'CANCEL|CLOSE|TIMEOUT', 'missing project controls')
        before = _project_frames(record, key, _project_jobs(record, control, ('BEFORE',)), ('BEFORE',))
        digest = _project_sha(control, 'Input.aep')
        opened = _project_open(record, baseline, read('project-open'), digest, before['jobs']['BEFORE'], False)
        baseline.update(before=before, negatives='CANCEL|CLOSE|TIMEOUT', input_sha256=digest, project_open=opened)
    else:
        need(not any(os.path.lexists(control / leaf) for leaf in ('Input.aep', 'project-negatives', 'color-adjusted')),
             'unexpected first-session evidence in restart')
    return baseline


def project_ready(record, control, observed, prior):
    baseline = _project_baseline(record, control, observed, prior)
    allowed = {'queue-BEFORE', 'metadata-BEFORE', 'response-BEFORE', 'started-BEFORE'} if prior is None else set()
    for state in project_states(prior):
        if state != 'BEFORE':
            folder = control / ('queue-' + state)
            live.common.private_directory(folder, empty=True)
            allowed.add(folder.name)
    need(not any((p.name not in allowed and p.name.startswith(('queue-', 'metadata-', 'response-', 'started-',
                                                              'diagnostic-', 'simplest-', 'render-')))
                 or p.name in ('project-connect', 'project-bridge', 'project-final', 'result', 'cleanup-safe')
                 or (prior is not None and p.name == 'project-open')
                 or (prior is None and p.name == 'Project.aep') for p in control.iterdir()),
         'project operation already started')
    return baseline


def project_evidence(record, control, observed, prior, baseline):
    def read(name):
        return live.common.read(control / name, 4096)

    need(_project_baseline(record, control, observed, prior) == baseline, 'project baseline changed')
    states = project_states(prior)
    mode = b'PROJECT' if prior is None else b'RESTART'
    need(read('project-connect') == read('request').replace(b'OWNED-SIMPLEST-' + mode, b'OWNED-SIMPLEST-CONNECT')
         and not os.path.lexists(control / 'simplest-refusal'), 'project connection differs')
    for prefix in ('queue-', 'started-', 'metadata-', 'response-'):
        need({p.name for p in control.iterdir() if p.name.startswith(prefix)}
             == {prefix + state for state in states}, 'unexpected project jobs')
    raw, cleanup = read('result'), read('cleanup-safe')
    live.cleanup_identity(cleanup, record, observed, raw)
    key = baseline['installed_key']
    need(live.fields(raw, 'AEHL-CAL-RESULT-2') == dict(
        build=record['build_id'], key=str(key), status='LISTED_APPLIED_QUEUE_EXPORTED',
        stage='project', render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS', cleanup_safe='YES'),
        'incomplete project operation')
    bridge = live.fields(read('project-bridge'), 'AEHL-PROJECT-BRIDGE-1')
    sha = record['config']['calibration_marker_sha256']
    deferred = prior is not None and bridge.get('mode') == 'LOADED'
    need(re.fullmatch('[0-9a-f]{64}', sha) and bridge == dict(_project_owner(record, baseline),
         sha256=sha, mode='LOADED' if deferred else 'RESIDENT'), 'project bridge identity or mode differs')
    startup, callback = _project_startup(record, read('marker-startup'), deferred)
    registry = verify_simplest_registry(record, key, observed, baseline['enumeration'],
                                        read('simplest-before'), read('simplest-after'))
    frames = verify_project_frames(record, key, _project_jobs(record, control, states), prior)
    digest = _project_sha(control)
    final = live.fields(read('project-final'), 'AEHL-PROJECT-1')
    revision = frames['jobs'][states[-1]]['metadata']['revision']
    need(final == dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                       key=str(key), project_sha256=digest, revision=revision)
         and cleanup.decode('ascii').splitlines()[-1] == revision, 'saved project or final revision differs')
    if prior is None:
        need(frames['jobs']['BEFORE'] == baseline['before']['jobs']['BEFORE'], 'control frame changed')
        need(digest != baseline['input_sha256'], 'saved copy still contains the input project')
        opened = baseline['project_open']
    else:
        need(digest == prior['project_sha256'], 'reopened project changed')
        opened = _project_open(record, baseline, read('project-open'), digest, frames['jobs']['RESTART'], True)
    return dict(build=record['build_id'], registration='PASS' if callback == 'OBSERVED' else 'LISTED',
                registration_scope='BRIDGE_ONLY', registration_callback=callback,
                project_open=opened, project_bridge=bridge,
                application='PASS' if prior is None else 'RESTORED', installed_key=key, frames=frames,
                owned_process=dict(observed), enumeration=baseline['enumeration'], startup=startup,
                simplest=registry, project_sha256=digest, objects=frames['objects'], final=final,
                negatives=baseline.get('negatives'), input_sha256=baseline.get('input_sha256'))


_MOTION_IDS = ('comp_id', 'target_id', 'source_id', 'square_id', 'background_id')


def _motion_pixels(rgba, state, frame):
    """Control geometry is exact. Motion is a smoke check, not a reference kernel."""
    left = 8 + 4 * frame
    right = left + 32
    black, white = bytes((0, 0, 0, 255)), bytes((255, 255, 255, 255))
    row = black * left + white * 32 + black * (128 - right)
    control = black * (32 * 128) + row * 32 + black * (32 * 128)
    if state.startswith('OFF_'):
        need(rgba == control, 'RSMB control pixels differ: ' + state)
        return dict(differing_pixels=0, outside_band_pixels=0)
    need(rgba[3::4] == bytes([255]) * (128 * 96), 'RSMB changed opacity: ' + state)
    # Both moving vertical edges must have intermediate grey in the same
    # rows. Noise, a single stripe or an overall exposure shift is insufficient.
    paired = changed = background = interior = 0
    edges = [set(), set()]
    for y in range(96):
        grey = set()
        for x in range(128):
            offset = 4 * (y * 128 + x)
            pixel = rgba[offset:offset + 4]
            if pixel == control[offset:offset + 4]:
                continue
            changed += 1
            if 32 <= y < 64 and min(abs(x - left), abs(x - right)) <= 6:
                r, g, b, _ = pixel
                if 0 < r == g == b < 255:
                    edge = int(x >= left + 16)
                    grey.add(edge)
                    edges[edge].add(offset)
            elif control[offset] == 255:
                interior += 1
            else:
                background += 1
        paired += len(grey) == 2
    # Outside the two 13-pixel bands retain at least 95% of each region.
    need(paired >= 8 and interior * 20 <= 19 * 32 and background * 20 <= 128 * 96 - 45 * 32,
         f'RSMB motion differs in {state}: paired={paired}, interior={interior}, background={background}')
    return dict(differing_pixels=changed, paired_edge_rows=paired, outside_band_pixels=background + interior,
                background_changes=background, interior_changes=interior, edges=edges)


def verify_rsmb_frames(record, key, frames):
    live.rsmb_identity(record)
    return _motion_frames(record, key, frames, live.RSMB_GUEST, 14)


def _motion_frames(record, key, frames, guest, params):
    run = record['run_id']
    states = job_states(record)
    temporal = 'CHANGE' in states
    need(re.fullmatch('[0-9a-f]{32}', run) and re.fullmatch('[0-9a-f]{40}:' + run, record['build_id'])
         and type(record['seed']) is int and record['seed'] == int(run[:6], 16)
         and type(key) is int and 0 < key < 2**31 and set(frames) == set(states),
         'invalid RSMB build, key or job inventory')
    previous, objects = None, None
    jobs, active = {}, {}
    last_count = 0
    for state in states:
        meta, response, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(response, 'AEHL-CAL-QUEUE-1')
        start, end = number(metadata.get('revision_before')), number(metadata.get('revision'))
        before = after = 'NA'
        enabled = not state.startswith('OFF_')
        if record.get('generic') in ('motion', 'universal'):
            before, after = metadata.get('counter_before'), metadata.get('counter_after')
            delta = number(after) - last_count
            # Restoring the original neighbours can legitimately hit AE's cache.
            need(number(before) == last_count and
                 (delta >= int(state != 'RESTORE') if enabled else delta == 0),
                 'motion counter differs: ' + state)
            last_count = number(after)
        need(0 < start <= end < 2**53 and (previous is None or previous == start)
             and metadata == dict(build=record['build_id'], key=str(key), state=state, request=run + '-' + state,
                                  working_space='NONE', counter_before=before, counter_after=after,
                                  revision_before=str(start), revision=str(end)), 'RSMB provenance differs: ' + state)
        previous = end
        current = {name: queue.get(name) for name in _MOTION_IDS}
        need(all(0 < number(value) < 2**31 for value in current.values())
             and current['comp_id'] != current['source_id']
             and len({current[k] for k in ('target_id', 'square_id', 'background_id')}) == 3
             and (objects is None or current == objects), 'RSMB scene identity differs')
        objects = current
        frame = 4 if state.endswith('A') else 12
        if state == 'A' and temporal and params is None:
            params = number(queue.get('parameters'))
            need(1 <= params <= 1024 and (guest['sha256'] != live.RSMB_GUEST['sha256'] or params == 14),
                 'invalid observed property count')
        if state in ('CHANGE', 'RESTORE'):
            need(end > start, 'neighbour revision unchanged')
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB + Alpha',
                        width='128', height='96', time=f'{frame}/24', duration='1/24', revision=str(end),
                        scene='SQUARE8' if state == 'CHANGE' else 'SQUARE4', state=state, version=guest['version'], sha256=guest['sha256'],
                        effect='ON' if enabled else 'NONE', parameters=str(params) if enabled else '0', **objects)
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'}
             and expected.items() <= queue.items(), 'RSMB queue differs: ' + state)
        live.queue_templates(queue, rgba_only=True)
        rgba, decoded = live.png.decode_motion(image)
        need(decoded['source_channels'] == 4, 'RSMB requires RGBA8')
        stats = _motion_pixels(rgba, state, frame)
        if enabled:
            active[state] = (rgba, stats.pop('edges'))
        jobs[state] = dict(metadata=metadata, queue=queue, source_channels=4, png_sha256=hashlib.sha256(image).hexdigest(),
                           rgba_sha256=hashlib.sha256(rgba).hexdigest(), **stats)
    # The outer edges (x=24 and x=88) do not overlap either position of
    # the other square. Exclude a fixed grey overlay at those positions.
    for state, other, edge in (('A', 'B', 0), ('B', 'A', 1)):
        rows = {i // (128 * 4) for i in active[state][1][edge] if active[other][0][i:i + 4] == bytes((0, 0, 0, 255))}
        need(len(rows) >= 8, 'RSMB edge does not move: ' + state)
        jobs[state]['moving_edge_rows'] = len(rows)
    if temporal:
        need(active['B'][0] == active['RESTORE'][0] and active['B'][0] != active['CHANGE'][0],
             'changing and restoring neighbours did not change and restore the output')
    need(len({j['rgba_sha256'] for j in jobs.values()}) == (5 if temporal else 4), 'repeated RSMB frame')
    scope = 'NATIVE_TEMPORAL' if temporal else 'NATIVE_MOTION_SMOKE'
    return dict(pixel_status='PASS', jobs=jobs, objects=objects, scope=scope, license='UNKNOWN')


def _rsmb_evidence(record, control, observed, result, cleanup, *, paired=False):
    """RSMB was applied by AE. The separately registered marker is a control."""
    def read(name):
        return live.common.read(control / name, 4096)

    temporal = record['compatibility'] == 'native-motion'
    if paired:
        need(temporal and scene_layout(record), 'missing native scene')
        guest = record['motion_guest']
        scene_oracle().verify_source(record['scene_profile'], guest)
    elif temporal:
        live.verify_native_motion(record, control.parent)
        guest = record['motion_guest']
        request = read('request')
        fields = request.split(b' ')
        need(len(fields) == 7 and request == live.request(record, observed, number(fields[4].decode('ascii')),
             queue_mode=True).replace(b' OWNED-STARTUP-QUEUE-CONTROL ', native_mode(record)),
             'unexpected native motion request')
    else:
        live.rsmb_identity(record)
        guest = live.RSMB_GUEST
    live.common.private_directory(control)
    consumed = live.common.read(control.parent / 'consumed', 4096) if paired else read('consumed')
    marker = number(result.get('key'))
    build = record['build_id']
    need(0 < marker < 2**31 and result == dict(build=build, key=str(marker), status='LISTED_APPLIED_QUEUE_EXPORTED',
         stage='rsmb-motion', render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS', cleanup_safe='YES')
         and consumed == read('begin') == (build + '\n').encode()
         and read('color-engine') == b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n'
         and read('color-adjusted') == b'AEHL-CAL-COLOR-1\n', 'incomplete RSMB operation')
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    startup = _startup(record, read('marker-startup'), True)
    before = live.fields(read('rsmb-before'), 'AEHL-RSMB-1')
    after = live.fields(read('rsmb-after'), 'AEHL-RSMB-1')
    key = number(before.get('key'))
    owner = dict(build=build, pid=str(observed['pid']), birth=str(live.birth(observed)), key=str(key))
    digest = before.get('registry_sha256', '')
    registry = dict(owner, count=str(names['count']), traversed=str(names['count']), terminal='EXPLICIT_NONE',
                    registry_sha256=digest, match_hex=guest['match'].encode().hex(),
                    sha256=guest['sha256'], version=guest['version'])
    resident = dict(registry, image='EXACT_RESIDENT_IMAGE')
    need(key != marker and 0 < key < 2**31 and names['count'] >= 2 and re.fullmatch('[0-9a-f]{64}', digest)
         and before in (resident, dict(registry, image='ABSENT')) and after == resident,
         'RSMB registry or image differs')
    frames = {}
    for prefix in ('queue-', 'started-', 'metadata-', 'response-'):
        need({p.name for p in control.iterdir() if p.name.startswith(prefix)}
             == {prefix + state for state in job_states(record)}, 'unexpected RSMB jobs')
    layout = scene_layout(record)
    for state in job_states(record):
        folder = control / ('queue-' + state)
        live.common.private_directory(folder)
        frame = layout[state] if layout else (4 if state.endswith('A') else 12)
        image = folder / f'control{frame:05}.png'
        need(set(folder.iterdir()) == {image} and read('started-' + state) ==
             (record['run_id'] + '-' + state + '\n').encode(), 'unexpected RSMB output or request')
        frames[state] = (read('metadata-' + state), read('response-' + state), live.common.read(image, live.png.MAX_FILE))
    if layout:
        checked, _ = scene_oracle().verify(record['scene_profile'], record, key, frames, guest, live, bridge=False)
        checked.update(scope='NATIVE_TEMPORAL', scene_profile=record['scene_profile'])
    else:
        checked = _motion_frames(record, key, frames, guest, None) if temporal else verify_rsmb_frames(record, key, frames)
    saved = live.fields(read('rsmb-saved'), 'AEHL-RSMB-SAVED-1')
    revision = cleanup.decode('ascii').splitlines()[-1]
    last = checked['jobs'][job_states(record)[-1]]['metadata']['revision']
    need(number(checked['jobs'][job_states(record)[0]]['metadata']['revision_before']) >= names['revision']
         and number(last) <= number(revision) < 2**53 and saved == dict(owner, revision_before=last,
             revision=revision, project_sha256=_project_sha(control, 'Motion.aep')), 'RSMB project history differs')
    return dict(registration='PASS', registration_scope='NATIVE', application='PASS', installed_key=key,
                startup=startup, owned_process=dict(observed), enumeration=names, frames=checked,
                license='UNKNOWN', **{'motion' if temporal else 'rsmb': dict(before=before, after=after, saved=saved)})


# Native RGBA8 pins for this comparison only. Discovery and forwarding are independent.
_MOTION_NATIVE = '93d94f67a71448c9a65cad2c6a8e3b9e'
_MOTION_DIGESTS = {
    'OFF_A': '9631a0d66e3fdb4d09a62e58b80c788cded0d7ca0f7725f33a832659287d3371',
    'OFF_B': '32f1a856b70186dcd3caade5a6f416d04ae326a3161d4496e7516edf2d666208',
    'A': '945ba603bb6200a5bddafb614c87ca1ae92ea8960e472a19c5302f32216ec252',
    'B': '056ff2fd823db71696ace2f54959dc39b2095a2944cb1b995294ebcea1b6b7f3',
}


def _legacy_render(record):
    return ('class_catalog' in record and record.get('pick_render') is True
            and not record['generic_guest']['flags2'] & (1 << 10))


def verify_generic_registry(record, names, observed, read, panel_index=None):
    panel = panel_index is not None
    need(panel == (record.get('generic_project') is True) and
         (not panel or type(panel_index) is int and 0 <= panel_index < 32), 'invalid panel selection')
    spec = record['generic_guest']
    records = {step: live.fields(read('generic-' + step), 'AEHL-GENERIC-1')
               for step in ('before', 'connected', 'after')}
    prior = records['before']
    digest = prior.get('registry_sha256', '')
    matches = prior.get('guest_matches')
    pick = record.get('pick_render') is True
    if pick or (record.get('isolated_glow') and record.get('scene_profile') == 'glow'):
        need(matches == '0', 'selected guest already listed')
    need(re.fullmatch('[0-9a-f]{64}', digest) and matches in ('0', '1') and (record['generic'] in ('motion', 'universal') or matches == '0')
         and names['terminal'] == 'EXPLICIT_NONE' and 0 < names['installed_key'] < 2**31
         and names['count'] > int(matches)
         and read('generic-selection') == (f'CONNECT|{panel_index if panel else 0}|' + spec['sha256'] + '\n').encode('ascii'),
         'invalid selected effect or registry')
    fixed = dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                 key=str(names['installed_key']), count=str(names['count']), traversed=str(names['count']),
                 terminal='EXPLICIT_NONE', registry_sha256=digest, guest_matches=matches,
                 sha256=spec['sha256'], uuid=spec['uuid'], entry=spec['entry'], match_hex=spec['match'].encode().hex(),
                 failures='0', error='0', command='0')
    counters = ('global', 'parameters', 'sequences', 'renders', 'smart_renders', 'pre_renders')
    idle = dict.fromkeys(counters + ('params', 'flags', 'flags2', 'effect_version'), '0')
    need(prior == dict(fixed, image='ABSENT', phase='0', **idle)
         and records['connected'] == dict(fixed, image='EXACT_RESIDENT_IMAGE', phase='2', **idle),
         'guest identity, absence or initial counters differ')
    final = records['after']
    counts = {k: number(final.get(k)) for k in counters}
    # PF_OutData.num_params and JSX numProperties are independent observations.
    # Do not infer a fixed offset for the input layer from the JSX property count.
    if record['generic'] == 'universal':
        params = number(final.get('params'))
        need(1 <= params <= 1024 and (spec['sha256'] != live.RSMB_GUEST['sha256'] or params == 14),
             'unexpected SDK parameter count')
    else:
        params = {'motion': 14, 'opacity': 2}[record['generic']]
    expected = dict(fixed, image='EXACT_RESIDENT_IMAGE', phase='2', params=str(params),
                    flags=str(spec['flags']), flags2=str(spec['flags2']), effect_version=str(spec['eVER']))
    minimum = 0 if panel else (1 if pick else 2)
    smart = 1 if pick else {'glow': 2, 'retime': 7}.get(record.get('scene_profile'), 3)
    if _legacy_render(record):
        need(counts['renders'] > 0 and counts['smart_renders'] == counts['pre_renders'] == 0,
             'legacy render callbacks differ')
        smart = 0
    need(set(final) == set(expected) | set(counters) and expected.items() <= final.items()
         and min(counts[k] for k in ('global', 'parameters', 'sequences')) >= 1
         and minimum <= counts['renders'] + counts['smart_renders'] < 2**64
         and counts['pre_renders'] >= counts['smart_renders']
         and (panel or record['generic'] != 'universal' or counts['smart_renders'] >= smart),
         'guest lifecycle differs')
    return records


def verify_runtime_selection(record, control, observed):
    """Reconstruct both requests from the same process, deadline and signed slot."""
    raw = live.common.read(control / 'request', 1024)
    fields = raw.split(b' ')
    need(len(fields) == 8 and re.fullmatch(rb'[1-9][0-9]{0,15}', fields[4]),
         'invalid runtime request')
    deadline = int(fields[4])
    request = live.request(record, observed, deadline, queue_mode=True)
    mode = b' OWNED-STARTUP-QUEUE-CONTROL '
    pick, choice = control / 'generic-pick', control / 'generic-choice'
    catalog = control / 'generic-catalog'
    details = {}
    manual = record.get('pick_render') is True
    refresh = (control / 'pick-reload', control / 'pick-refreshed')
    if 'external_folder' in record:
        expected = request.replace(mode, b' OWNED-GENERIC-RELOAD ')
        root = Path(record['generic_catalog_root'])
        need(manual and record['external_folder'] is True
             and control.parent != root and control.parent not in root.parents
             and record['catalog_identity'] == live.generic_package().private_identity(root)
             and all(live.common.read(path, 1024) == expected for path in refresh),
             'missing or stale folder refresh')
        details.update(external_folder=True, catalog_identity=record['catalog_identity'],
                       reload_sha256=hashlib.sha256(expected).hexdigest())
    else:
        need('catalog_identity' not in record and not any(os.path.lexists(path) for path in refresh),
             'unexpected folder refresh')
    if manual:
        live.ready_identity(live.common.read(control / 'ready', 512), record, observed)
        need(record['generic_auto'] is False and record.get('scene_profile') == 'pick'
             and os.path.lexists(catalog), 'missing manual render selection')
    if record['generic_auto']:
        need(not any(os.path.lexists(path) for path in (pick, choice, catalog)),
             'unexpected manual selection in diagnostic mode')
    else:
        expected = request.replace(mode, b' OWNED-GENERIC-PICK ')
        if os.path.lexists(catalog):
            data = live.common.read(catalog, 32 * 2049)
            entries = data.split(b'\n')[:-1]
            need(data.endswith(b'\n') and 1 <= len(entries) <= 32 and entries == sorted(set(entries)),
                 'invalid runtime catalog order or size')
            paths = []
            parent = Path(record['generic_catalog_root']) if manual else Path(record['generic_source']).parent
            for entry in entries:
                need(re.fullmatch(rb'(?:[a-f0-9]{2}){1,1024}', entry), 'invalid catalog path encoding')
                path = bytes.fromhex(entry.decode('ascii')).decode('ascii')
                need(path.isprintable() and re.fullmatch(r'/.+/[^/]+\.plugin', path) and
                     not any(mark in path for mark in ('//', '/.', '%', '\\')) and
                     Path(path).parent == parent, 'invalid runtime catalog path')
                paths.append(path)
            sha = hashlib.sha256(data).hexdigest()
            if manual:
                outside = record['generic_source'] not in paths
                need(sha == record.get('generic_catalog_sha256') and
                     (record.get('generic_browse') is True if outside else 'generic_browse' not in record),
                     'catalog or external choice differs')
                details.update(catalog_root=str(parent), external_choice=outside)
            else:
                need(record['generic_source'] in paths, 'selection outside runtime catalog')
            details.update(catalog_sha256=sha, catalog_count=len(paths))
            expected = expected[:-1] + b' ' + sha.encode('ascii') + b'\n'
        need(live.common.read(pick, 1024) == expected
             and live.common.read(choice, 1025) == (record['generic_source'] + '\n').encode('ascii'),
             'runtime picker and verified source differ')
    descriptor = live.common.read(control / 'generic-candidate', 600 * 1024)
    digest = hashlib.sha256(descriptor).hexdigest()
    profile = 'PICK-RENDER' if manual else record.get('scene_profile', record['generic']).upper()
    final_mode = (' OWNED-GENERIC-' + profile + ' ').encode('ascii')
    need(descriptor == live.generic_package().descriptor(record, observed, deadline)
         and raw == request.replace(mode, final_mode)[:-1] + b' ' + digest.encode('ascii') + b'\n',
         'runtime descriptor, request or session changed')
    return dict(descriptor_sha256=digest, source=record['generic_source'], deadline=deadline, **details)


def verify_dispatch(build, final, raw, *, glow=False, pick=False, legacy=False):
    """Each completed pre-render must correspond to a successful guest callback."""
    receipt = live.fields(raw, 'AEHL-GENERIC-DISPATCH-1')
    query, pre = number(receipt.get('query_enter')), number(receipt.get('pre_enter'))
    stage = receipt.get('stage')
    if legacy:
        need(pick and not glow and pre == 0 and stage == ('QUERY_EXIT' if query else 'NONE'),
             'unexpected legacy dispatch')
    else:
        need(stage in ('QUERY_EXIT', 'PRE_EXIT') and (stage != 'QUERY_EXIT' or query > 0)
             and pre >= (1 if pick else 2 if glow else 3), 'incomplete or failed universal dispatch')
    need(pre == number(final.get('pre_renders'))
         and receipt == dict(build=build, query_enter=str(query), query_exit=str(query), query_error='0',
                             pre_enter=str(pre), pre_exit=str(pre), pre_error='0', stage=stage, error='0'),
         'incomplete or failed universal dispatch')
    return receipt


def _generic_evidence(record, control, observed, result, cleanup, *, pair=None):
    def read(name):
        return live.common.read(control / name, 4096)

    live.common.private_directory(control)
    if pair is None:
        live.verify_generic(record, control.parent, installed=True)
        consumed = read('consumed')
    else:
        consumed = live.common.read(control.parent / 'consumed', 4096)
    spec, build = record['generic_guest'], record['build_id']
    temporal = record['generic'] == 'universal'
    motion = temporal or record['generic'] == 'motion'
    key = number(result.get('key'))
    need(read('generic-started') == (build + '\n').encode()
         and result == dict(build=build, key=str(key), status='LISTED_APPLIED_QUEUE_EXPORTED',
                        stage='rsmb-motion' if motion else 'queue-control', render='QUEUE_PIXEL_CHECK_PENDING',
                        cleanup='PASS', cleanup_safe='YES')
         and consumed == read('begin') == (build + '\n').encode()
         and read('color-engine') == b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n'
         and read('color-adjusted') == b'AEHL-CAL-COLOR-1\n', 'incomplete slot operation')
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    registry = verify_generic_registry(record, names, observed, read)
    pick = record.get('pick_render') is True
    if pick:
        need(pair is None and record.get('scene_profile') == 'pick' and temporal,
             'unexpected manual render scope')
    need(not os.path.lexists(control / 'generic-failure'), 'unexpected failure receipt on successful slot')
    if temporal:
        registry['dispatch'] = verify_dispatch(build, registry['after'], read('generic-dispatch'),
                                               glow=record.get('scene_profile') == 'glow', pick=pick,
                                               legacy=_legacy_render(record))
        if 'slotset' in record:
            index = record['generic_slot_index']
            selected = record['slotset'][index]
            receipt = live.fields(read('slotset-selected'), 'AEHL-SLOTSET-1')
            need(receipt == dict(build=build, key=str(key), pid=str(observed['pid']), birth=str(live.birth(observed)),
                                 slot=str(index), match_hex=selected['match'].encode().hex(), sha256=selected['sha256'],
                                 flags=str(selected['flags']), flags2=str(selected['flags2'])), 'wrong registered slot')
            registry['selected_slot'] = receipt
        slot = live.fields(read('generic-slot'), 'AEHL-GENERIC-SLOT-1')
        binding = slot.get('binding')
        need(binding in ('RESIDENT', 'LOADED') and slot == dict(build=build, key=str(key), pid=str(observed['pid']),
             birth=str(live.birth(observed)), binding=binding, sha256=record['config']['calibration_marker_sha256']),
             'invalid universal shell binding')
        startup, callback = _project_startup(record, read('marker-startup'), binding == 'LOADED')
        need(number(startup['parameter_setup_calls']) > 0, 'slot parameters not established')
        registry.update(slot=slot, registration_callback=callback)
    else:
        startup = _startup(record, read('marker-startup'), True)
    if pair is not None:
        registry['runtime'] = pair['selection']
    elif record.get('generic_runtime'):
        registry['runtime'] = verify_runtime_selection(record, control, observed)
    else:
        need(not any(os.path.lexists(control / leaf) for leaf in
                 ('generic-candidate', 'generic-pick', 'generic-choice', 'generic-catalog')),
             'unexpected runtime selection for a fixed slot')
    layout = scene_layout(record)
    states, frames = job_states(record), {}
    for prefix in ('queue-', 'started-', 'metadata-', 'response-'):
        need({p.name for p in control.iterdir() if p.name.startswith(prefix)} == {prefix + s for s in states},
             'unexpected slot jobs')
    for state in states:
        folder = control / ('queue-' + state)
        live.common.private_directory(folder)
        if layout:
            frame = layout[state]
        else:
            frame = (4 if state.endswith('A') else 12) if motion else (1 if state == 'A' else 2)
        image = folder / f'control{frame:05}.png'
        need(set(folder.iterdir()) == {image} and read('started-' + state) ==
             (record['run_id'] + '-' + state + '\n').encode(), 'unexpected slot output or request')
        frames[state] = (read('metadata-' + state), read('response-' + state), live.common.read(image, live.png.MAX_FILE))
    revision = cleanup.decode('ascii').splitlines()[-1]
    scene_pixels = None
    if motion:
        if layout:
            checked, scene_pixels = scene_oracle().verify(record['scene_profile'], record, key, frames, spec,
                                                           live, bridge=True)
            checked['scene_profile'] = record['scene_profile']
        else:
            checked = _motion_frames(record, key, frames, spec, None if temporal else 14)
        checked['scope'] = 'BRIDGE_TEMPORAL' if temporal else 'BRIDGE_MOTION'
        final = registry['after']
        last_job = checked['jobs'][states[-1]]['metadata']
        need(number(last_job['counter_after']) ==
             number(final['renders']) + number(final['smart_renders']), 'motion render counters changed')
        saved = live.fields(read('rsmb-saved'), 'AEHL-RSMB-SAVED-1')
        last = last_job['revision']
        need(number(last) <= number(revision) < 2**53 and saved == dict(
            build=build, pid=str(observed['pid']), birth=str(live.birth(observed)), key=str(key),
            revision_before=last, revision=revision, project_sha256=_project_sha(control, 'Motion.aep')),
            'saved motion project differs')
        registry['saved'] = saved
        native_run, native_sha, pixels = _MOTION_NATIVE, live.RSMB_GUEST['sha256'], _MOTION_DIGESTS
    else:
        checked = _verify_frames(record, key, frames, 'opacity')
        last = checked['jobs']['OFF']['metadata']
        final = registry['after']
        need(revision == last['revision'] and number(last['counter_after']) ==
             number(final['renders']) + number(final['smart_renders']), 'opacity project or counters changed')
        kit = live.simplest_package()
        native_run, native_sha, pixels = kit.NATIVE, live.SIMPLEST_SHA, kit.RGBA
    need(number(checked['jobs'][states[0]]['metadata']['revision_before']) >= names['revision'],
         'slot project revision regressed')
    if pick:
        checked.update(scope='BRIDGE_PICK_RENDER', native_comparison='NOT_RUN')
    elif temporal:
        if pair is None:
            compare_native_motion(record, observed, checked, scene_pixels)
        else:
            _compare_frames(record, observed, checked, scene_pixels, pair['native'], pair['report'], pair['control'])
    elif spec['sha256'] == native_sha:
        need(record['run_id'] != native_run and
             {s: job['rgba_sha256'] for s, job in checked['jobs'].items()} == pixels,
             'bridge output differs from the native RGBA reference')
        checked.update(native_run_id=native_run, native_comparison='PASS')
    else:
        checked.update(native_comparison='NOT_RUN')
    summary = dict(registration='PASS', registration_scope='BRIDGE_ONLY', application='PASS', installed_key=key,
                   startup=startup, owned_process=dict(observed), enumeration=names, frames=checked,
                   generic=registry, selection='DIAGNOSTIC' if record['generic_auto'] else 'MANUAL')
    if pick:
        proof = absence_proof(record, control, observed, registry['runtime']['deadline'])
        need(proof == record['initial_absence'], 'manual render absence changed')
        _check_absence_registry(proof, registry, selected=True)
        summary['absence_proof'] = proof
        if registry['runtime']['external_choice']:
            summary['generic_browse'] = True
    if pair is None and record.get('isolated_glow'):
        _pair_absence(record, control, observed, {'glow': summary}, registry['runtime']['deadline'])
    return summary


def _native_receipts(record, paired, *, fixture=False):
    """Replay the separate, restored native run before admitting a comparison."""
    out = Path(record['native_reference'])
    need(out.parent == live.ROOT / 'build-ae-hot-loader' and re.fullmatch('startup-calibration-[a-f0-9]{32}', out.name),
         'invalid native output location')
    live.common.private_directory(out)
    control = out / 'control'
    manifest = live.common.read(out / 'manifest.json', 4 * 1024 * 1024)
    native = json.loads(manifest)
    run = native['run_id']
    need(out.name == 'startup-calibration-' + run and run != record['run_id']
         and native.get('compatibility') == 'native-motion' and 'generic' not in native
         and native['source']['clean'] is True and record['source']['clean'] is True
         and native['sdk_files'] == record['sdk_files'] and native['config']['calibration_control'] == str(control)
         and native['config']['calibration_executable'] == str(live.HOST), 'native source, SDK or process scope differs')
    baseline = live.load('native_baseline', Path(__file__).with_name('native_baseline.py'))
    if fixture:
        need(paired and native.get('scene_pair') is True, 'paired fixture required')
        baseline.verify_fixture(record, native, manifest, out, live.common)
    elif paired:
        need(native.get('scene_pair') is True and record.get('scene_pair') is True and
             native['source'] == record['source'], 'paired native source mismatch')
    elif 'slotset' in record:
        need(native.get('scene_profile') in ('retime', 'glow') and
             ('scene_profile' not in record or record['scene_profile'] == native['scene_profile'])
             and ('generic_guest' not in record or 'scene_profile' in record), 'native scene mismatch')
    else:
        need('scene_profile' not in native, 'unexpected scene-specific baseline')
    if not fixture:
        need(baseline.verify(record, native, manifest) is True, 'native baseline not verified')
    if 'native_baselines' in record:
        baseline.verify_artifacts(native, out, live.common)
    work = Path.home() / 'Library/Application Support' / ('AEHL-reference-' + run)
    live.common.private_directory(work)
    reports = list(work.glob('report-*.json'))
    need(len(reports) == 1, 'expected one completed native run')
    raw = live.common.read(reports[0], (4 if paired else 1) * 1024 * 1024)
    need(hashlib.sha256(raw).hexdigest() == record['native_reference_sha256'], 'native report digest differs')
    report = json.loads(raw)
    need(report['build'] == run and report['manifest_sha256'] == hashlib.sha256(manifest).hexdigest()
         and (report['reference'] == 'PASS' or (paired and report['reference'] == scene_oracle().DIAGNOSTIC))
         and report['cleanup'] == 'RESTORED' and report['absence'] is True
         and type(report['exit_code']) is int and report['exit_code'] == 0 and report['recovery_only'] is False
         and 'error' not in report and report['registration_scope'] == 'NATIVE', 'incomplete native run')
    owner = report['owned_process']
    intent = json.loads(live.common.read(work / 'intent.json', 4096))
    need(intent['build'] == native['build_id'] and intent['process'] == owner and owner['executable'] == str(live.HOST)
         and type(owner['pid']) is int and owner['pid'] > 0, 'native process mismatch')
    live.ready_identity(live.common.read(control / 'ready', 512), native, owner)
    request = live.request(native, owner, intent['deadline'], queue_mode=True)
    mode = b' OWNED-NATIVE-PAIR ' if paired else native_mode(native)
    need(live.common.read(control / 'request', 1024) ==
         request.replace(b' OWNED-STARTUP-QUEUE-CONTROL ', mode), 'native intent changed')
    if paired:
        need(intent.get('request_sha256') == hashlib.sha256(live.common.read(control / 'request', 1024)).hexdigest(),
             'native pair request digest differs')
    return native, report, control


def _match_native_guest(record, native):
    guest = native['motion_guest']
    if 'generic_guest' in record:
        chosen = record['generic_guest']
        paths = ('bundle', 'module', 'resource')
        expected = {k: str(Path(chosen['bundle']) / Path(guest[k]).relative_to(guest['bundle'])) for k in paths}
        need(record['generic_source'] == guest['bundle'] and chosen == dict(guest, **expected),
             'native effect and selected bundle differ')
    return guest


def native_reference(record):
    if 'isolated_glow' in record:
        native, report = _replay_pair(record, fixture=True)
        _match_native_guest(record, native['scene_records']['glow'])
        frames = report['scene_pair']['glow']['frames']
        need(len(frames['jobs']) == 3 and len(report['scene_pair']['retime']['frames']['jobs']) == 11,
             'incomplete paired capture')
        return native, dict(report, frames=frames)
    native, report, control = _native_receipts(record, False)
    guest = _match_native_guest(record, native)
    owner = report['owned_process']
    checked = evidence(native, control, owner)
    checked.update(compatibility='native-motion', motion_guest=guest)
    need(checked == json.loads(live.common.read(control / 'checked.json', 1024 * 1024))
         and checked.items() <= report.items(), 'native receipts or rendered frames changed')
    return native, report


def compare_native_motion(record, observed, checked, scene_pixels=None):
    native, report = native_reference(record)
    control = Path(record['native_reference']) / 'control'
    if record.get('isolated_glow'):
        control = control / 'glow'
    _compare_frames(record, observed, checked, scene_pixels, native, report, control)


def _compare_frames(record, observed, checked, scene_pixels, native, report, control):
    prior = report['owned_process']
    need(observed['pid'] != prior['pid'] and observed['executable'] == prior['executable']
         and 0 < live.birth(prior) < live.birth(observed), 'comparison requires an earlier independent process')
    jobs = checked['jobs']
    baseline = report['frames']['jobs']
    need(set(jobs) == set(baseline) == set(job_states(record)), 'temporal job inventory differs')
    if 'scene_profile' in record:
        profile = record['scene_profile']
        original = {}
        oracle = scene_oracle()
        for state, frame in scene_layout(record).items():
            png = live.common.read(control / ('queue-' + state) / f'control{frame:05}.png', live.png.MAX_FILE)
            need(hashlib.sha256(png).hexdigest() == baseline[state]['png_sha256'], 'native PNG changed: ' + state)
            original[state], _ = live.png._decode(png, *oracle.SIZES[profile])
        checked.update(oracle.compare(profile, (report['frames'], original), (checked, scene_pixels)))
    for state, job in jobs.items():
        expected = baseline[state]
        need(job['rgba_sha256'] == expected['rgba_sha256'] and
             all(job['queue'][k] == expected['queue'][k] for k in
                 ('time', 'scene', 'state', 'effect', 'parameters', 'version', 'sha256')),
             'native temporal comparison failed: ' + state)
    checked.update(native_run_id=native['run_id'], native_report_sha256=record['native_reference_sha256'],
                   native_commit=native['source']['commit'], native_manifest_sha256=report['manifest_sha256'],
                   native_comparison=checked['native_comparison'] if 'scene_profile' in record else 'PASS')


_PROFILES = ('retime', 'glow')


def pair_reference(record):
    """Re-read and verify the native pair before selection and again before comparing pixels."""
    return _replay_pair(record, fixture=False)


def _replay_pair(record, *, fixture):
    native, report, control = _native_receipts(record, True, fixture=fixture)
    checked = pair_evidence(native, control, report['owned_process'])
    need(report['reference'] == checked['retime']['frames']['pixel_status']
         and checked['glow']['frames']['pixel_status'] == 'PASS'
         and report['registration'] == 'PASS' and report['scene_pair'] == checked ==
         json.loads(live.common.read(control / 'checked.json', 1024 * 1024)), 'native pair evidence changed')
    for profile, child in record.get('scene_records', {}).items():
        need(profile in checked, 'unexpected paired selection')
        _match_native_guest(child, native['scene_records'][profile])
    return native, report


def _absence_identity(record):
    pick = record.get('pick_render') is True
    need(record.get('generic') == 'universal' and (pick or record.get('isolated_glow') is True),
         'unexpected absence scope')
    if pick:
        need(record.get('generic_auto') is False and record.get('scene_profile') == 'pick'
             and 'slotset' in record and 'scene_pair' not in record and 'isolated_glow' not in record,
             'unexpected manual choice scope')
        scene = record
    elif record.get('scene_pair') is True:
        scene = record['scene_records']['glow']
    else:
        need('scene_pair' not in record and record.get('scene_profile') == 'glow'
             and record.get('generic_slot_index') == 2 and 'slotset' in record, 'unexpected single guest')
        scene = record
    guest, source = scene['generic_guest'], scene['generic_source']
    basename = Path(guest['module']).name
    need(Path(source).is_absolute() and source.endswith('.plugin')
         and re.fullmatch('[ -~]{1,255}', basename) and not basename.startswith('.')
         and '%' not in basename and chr(92) not in basename
         and re.fullmatch('[ -~]{1,127}', guest['match'])
         and re.fullmatch('[a-f0-9]{32}', guest['uuid']) and guest['uuid'] != '0' * 32,
         'invalid isolated guest identity')
    identity = dict(match_hex=guest['match'].encode().hex(), basename_hex=basename.encode().hex(),
                    uuid=guest['uuid'], source_sha256=hashlib.sha256(source.encode()).hexdigest())
    if pick:
        index = live.generic_package().slot_index(guest['flags'], guest['flags2'], record)
        need(type(record.get('generic_slot_index')) is int and record['generic_slot_index'] == index,
             'absence probe targets a different slot')
        identity.update(flags=str(guest['flags']), flags2=str(guest['flags2']))
    return identity


def absence_request(record, observed, deadline):
    prefix = live.request(record, observed, deadline, queue_mode=True)
    payload = ' '.join(_absence_identity(record).values()).encode('ascii')
    return prefix.replace(b' OWNED-STARTUP-QUEUE-CONTROL ', b' OWNED-GENERIC-ABSENCE ')[:-1] + b' ' + payload + b'\n'


def absence_proof(record, control, observed, deadline):
    """Validate the host's complete registry and image check before staging guest files."""
    need(live.common.read(control / 'absence-request', 2048) == absence_request(record, observed, deadline),
         'isolated guest probe request differs')
    raw = live.common.read(control / 'absence-proof', 2048)
    need(raw.endswith(b'\n') and b'\r' not in raw, 'invalid absence record framing')
    proof = live.fields(raw, 'AEHL-ABSENCE-1')
    count = number(proof.get('count'))
    identity = _absence_identity(record)
    if record.get('pick_render'):
        identity['slot'] = str(record['generic_slot_index'])
    digest = proof.get('registry_sha256', '')
    need(0 < count <= 8192 and re.fullmatch('[a-f0-9]{64}', digest) and digest != '0' * 64
         and proof == dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                           registry_sha256=digest, count=str(count), traversed=str(count),
                           terminal='EXPLICIT_NONE', guest_matches='0', image='ABSENT', **identity),
         'guest absence before staging not established')
    return proof


def _check_absence_registry(proof, registry, *, selected):
    keys = ('registry_sha256', 'count', 'traversed', 'terminal', 'build', 'pid', 'birth')
    if selected:
        keys += ('match_hex', 'uuid', 'guest_matches')
    for stage in ('before', 'connected', 'after'):
        need(all(proof[key] == registry[stage][key] for key in keys),
             'registry or selected guest changed after absence probe')


def _pair_absence(record, control, observed, checked, deadline):
    proof = absence_proof(record, control, observed, deadline)
    for profile in (_PROFILES if record.get('scene_pair') else ('glow',)):
        _check_absence_registry(proof, checked[profile]['generic'], selected=profile == 'glow')
    checked['glow']['absence_proof'] = proof


def _pair_request(record, control, observed, bridge):
    raw = live.common.read(control / 'request', 1024)
    fields = raw.split(b' ')
    need(len(fields) == (9 if bridge else 7), 'unexpected pair request')
    deadline = number(fields[4].decode('ascii'))
    mode = b' OWNED-GENERIC-PAIR ' if bridge else b' OWNED-NATIVE-PAIR '
    request = live.request(record, observed, deadline, queue_mode=True).replace(b' OWNED-STARTUP-QUEUE-CONTROL ', mode)
    selections = {}
    if bridge:
        for profile in _PROFILES:
            child = record['scene_records'][profile]
            folder = control / profile
            live.common.private_directory(folder)
            candidate = live.common.read(folder / 'generic-candidate', 600 * 1024)
            need(candidate == live.generic_package().descriptor(child, observed, deadline) and
                 not any(os.path.lexists(folder / x) for x in ('generic-pick', 'generic-choice', 'generic-catalog')),
                 'paired candidate changed')
            digest = hashlib.sha256(candidate).hexdigest()
            request = request[:-1] + b' ' + digest.encode('ascii') + b'\n'
            selections[profile] = dict(source=child['generic_source'], descriptor_sha256=digest, deadline=deadline)
    need(raw == request, 'paired request differs')
    return selections


def _pair_transition(record, control, observed, checked, bridge):
    first, second = checked['retime'], checked['glow']
    mode = 'generic' if bridge else 'motion'
    saved = first[mode]['saved']
    transition = live.fields(live.common.read(control / 'pair-transition', 4096), 'AEHL-PAIR-TRANSITION-1')
    need(transition == dict(build=record['build_id'], pid=str(observed['pid']), birth=str(live.birth(observed)),
                            project_sha256=saved['project_sha256'], revision_before=saved['revision'],
                            revision_after=str(second['enumeration']['revision']))
         and first['installed_key'] != second['installed_key']
         and first['enumeration']['count'] == second['enumeration']['count']
         and saved['project_sha256'] != second[mode]['saved']['project_sha256']
         and live.common.read(control / 'result', 4096) == live.common.read(control / 'glow/result', 4096),
         'paired project transition differs')
    if not bridge:
        need(first['enumeration']['installed_key'] == second['enumeration']['installed_key'],
             'native marker changed between projects')
    second['transition'] = transition


def pair_evidence(record, control, observed):
    """Verify both projects in one process, with a distinct key, receipt and pixel test for each effect."""
    live.common.private_directory(control)
    need(record.get('scene_pair') is True and set(record['scene_records']) == set(_PROFILES)
         and record['config']['calibration_control'] == str(control), 'paired manifest differs')
    live.ready_identity(live.common.read(control / 'ready', 512), record, observed)
    bridge = 'generic' in record
    if bridge:
        live.verify_generic(record, control.parent, installed=True)
        native, report = pair_reference(record)
    else:
        live.verify_native_motion(record, control.parent)
    selections = _pair_request(record, control, observed, bridge)
    checked = {}
    for index, profile in enumerate(_PROFILES, 1):
        child = record['scene_records'][profile]
        folder = control / profile
        live.common.private_directory(folder)
        need(child['scene_profile'] == profile and child['config']['calibration_control'] == str(folder)
             and all(child[k] == record[k] for k in ('run_id', 'build_id', 'token', 'seed')),
             'scene identity or location differs')
        raw = live.common.read(folder / 'result', 4096)
        cleanup = live.common.read(folder / 'cleanup-safe', 4096)
        live.cleanup_identity(cleanup, child, observed, raw)
        result = live.fields(raw, 'AEHL-CAL-RESULT-2')
        if bridge:
            need(child['generic_slot_index'] == index and child['generic'] == 'universal'
                 and child['generic_runtime'] is True and 'generic_guest' in child, 'incorrect scene slot')
            pair = dict(native=native, report=dict(report, frames=report['scene_pair'][profile]['frames']),
                        control=Path(record['native_reference']) / 'control' / profile, selection=selections[profile])
            scene = dict(child, native_reference_sha256=record['native_reference_sha256'])
            summary = _generic_evidence(scene, folder, observed, result, cleanup, pair=pair)
            summary.update(generic_slot_index=index, generic_guest=child['generic_guest'])
        else:
            summary = _rsmb_evidence(child, folder, observed, result, cleanup, paired=True)
            summary.update(compatibility='native-motion', motion_guest=child['motion_guest'])
        checked[profile] = summary
    _pair_transition(record, control, observed, checked, bridge)
    if 'isolated_glow' in record:
        need(bridge and record['isolated_glow'] is True, 'invalid isolated bridge')
        _pair_absence(record, control, observed, checked, selections['glow']['deadline'])
    else:
        need(not any(os.path.lexists(control / leaf) for leaf in ('absence-request', 'absence-proof')),
             'unexpected absence probe')
    return checked
