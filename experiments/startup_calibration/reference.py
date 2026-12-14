"""Offline interpretation of the three distinct normal-startup jobs."""
import hashlib
import importlib.util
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


def job_states(record):
    return ('A', 'B', 'REOPEN', 'OFF') if record.get('skeleton') == 'bridge' else STATES


def verify_frames(record, key, frames):
    need('skeleton' not in record, 'use the Gain verifier')
    return _verify_frames(record, key, frames, None)


def verify_gain_frames(record, key, frames):
    mode = record.get('skeleton')
    need(mode in ('native', 'bridge') and 'bridge_marker' not in record, 'unexpected Gain profile')
    return _verify_frames(record, key, frames, mode)


def _verify_frames(record, key, frames, mode):
    """No claim here about process exit, restoration or ownership of the writer."""
    run = record.get('run_id')
    need(isinstance(run, str) and re.fullmatch('[0-9a-f]{32}', run) and
         re.fullmatch('[0-9a-f]{40}:' + run, record.get('build_id', '')) and
         type(record.get('seed')) is int and
         record['seed'] == (live.GUEST_SEED if 'bridge_marker' in record else int(run[:6], 16)) and
         type(key) is int and 0 < key < 2**31 and set(frames) == set(job_states(record)),
         'invalid build, effect key or job inventory')
    results = {}
    last_count = last_revision = None
    for state in job_states(record):
        meta, response, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(response, 'AEHL-CAL-QUEUE-1')
        fixed = dict(build=record['build_id'], key=str(key), state=state, request=run + '-' + state,
                     working_space='NONE')
        if mode:
            fixed['gain'] = '20' if state == 'A' else '60'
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
            need((last_count is None or last_count == before) and
                 (before == after if state == 'OFF' else before < after), 'unexpected marker counter')
            last_count = after
        frame_time = {'A': '1/24', 'B': '2/24', 'REOPEN': '3/24', 'OFF': '2/24'}[state]
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB',
                        width='64', height='48', time=frame_time, duration='1/24',
                        revision=str(end), state=state, effect='OFF' if state == 'OFF' else 'ON')
        if mode:
            expected['gain'] = fixed['gain']
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'} and
             expected.items() <= queue.items(), 'queue receipt mismatch')
        live.queue_templates(queue, rgb_only=True)
        rgba, decoded = live.png.decode(image)
        need(decoded['source_channels'] == 3, 'RGB8 output required')
        if state == 'OFF':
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
    return dict(pixel_status='PASS', jobs=results)


def verify_bridge(record, key, observed, names, before, after):
    """Require the same SDK registry, one bridge and an exact, unregistered guest."""
    prior = live.fields(before, 'AEHL-BRIDGE-1')
    final = live.fields(after, 'AEHL-BRIDGE-1')
    digest = prior.get('registry_sha256', '')
    need('bridge_marker' in record and record.get('seed') == live.GUEST_SEED
         and record.get('match_name') == 'AEHL.B.' + record['run_id'][:24]
         and type(key) is int and 0 < key < 2**31 and names.get('installed_key') == key
         and names.get('terminal') == 'EXPLICIT_NONE' and 1 <= names['count'] <= 8192
         and re.fullmatch('[0-9a-f]{64}', digest), 'invalid bridge inventory')
    common = dict(build=record['build_id'], key=str(key), pid=str(observed['pid']), birth=str(live.birth(observed)),
                  count=str(names['count']), traversed=str(names['count']), terminal='EXPLICIT_NONE',
                  registry_sha256=digest, bridge_matches='1', guest_matches='0', guest_build=live.GUEST_BUILD,
                  guest_match_hex=live.GUEST_MATCH.encode().hex(), guest_sha256=live.GUEST_SHA)
    need(prior == dict(common, connected='NO', guest_image='ABSENT'), 'guest absence not confirmed')
    need(final == dict(common, connected='YES', guest_image='EXACT_OWN_RESIDENT_IMAGE',
                       registration_started='0', registration_completed='0', callback_address='0', context_ready='0',
                       global_setup_calls='1', parameter_setup_calls='1', metadata_entry_present='1'),
         'guest image, setup or registration differs')
    return dict(before=prior, after=final, status='PASS')


def verify_reopen(record, key, observed, jobs, raw, aep):
    reopened = live.fields(raw, 'AEHL-GAIN-REOPEN-1')
    need(record.get('skeleton') == 'bridge' and 0 < len(aep) <= 8 * 1024 * 1024
         and reopened == dict(build=record['build_id'], key=str(key), pid=str(observed['pid']),
                              birth=str(live.birth(observed)), project_sha256=hashlib.sha256(aep).hexdigest(),
                              blank='YES', gain='60', revision_before=jobs['B']['metadata']['revision'],
                              revision_after=jobs['REOPEN']['metadata']['revision_before']),
         'saved project, Gain or reopen history differs')
    return reopened


def verify_gain_registry(record, key, observed, names, before, after):
    mode = record['skeleton']
    prior = live.fields(before, 'AEHL-GAIN-1')
    final = live.fields(after, 'AEHL-GAIN-1')
    digest = prior.get('registry_sha256', '')
    need(mode in ('native', 'bridge') and names.get('installed_key') == key
         and names.get('terminal') == 'EXPLICIT_NONE' and 1 <= names['count'] <= 8192
         and re.fullmatch('[0-9a-f]{64}', digest), 'invalid Gain registry')
    common = dict(build=record['build_id'], mode=mode, key=str(key), pid=str(observed['pid']),
                  birth=str(live.birth(observed)), count=str(names['count']), traversed=str(names['count']),
                  terminal='EXPLICIT_NONE', registry_sha256=digest, target_matches='1',
                  guest_matches='0' if mode == 'bridge' else '1',
                  guest_sha256=record['config']['calibration_guest_sha256'])
    need(prior == dict(common, phase='BEFORE', guest_image='ABSENT' if mode == 'bridge' else 'NOT_REQUIRED')
         and final == dict(common, phase='AFTER', guest_image='EXACT_OWN_RESIDENT_IMAGE'),
         'Gain registry or loaded guest differs')
    return dict(before=prior, after=final, status='PASS')


def evidence(record, control, observed):
    def read(name):
        return live.common.read(control / name, 4096)

    raw = read('result')
    cleanup = read('cleanup-safe')
    live.cleanup_identity(cleanup, record, observed, raw)
    result = live.fields(raw, 'AEHL-CAL-RESULT-2')
    key = number(result.get('key'))
    need(result == dict(build=record['build_id'], key=str(key), status='LISTED_APPLIED_QUEUE_EXPORTED',
                        stage='queue-control', render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS',
                        cleanup_safe='YES'), 'incomplete queue operation')
    mode = record.get('skeleton')
    startup = None
    if mode != 'native':
        startup = live.fields(read('marker-startup'), 'AEHL-CAL-MARKER-STARTUP-1')
        need(dict(build=record['build_id'], binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
                  metadata_entry_present='1', context_ready='1', last_callback_result='0',
                  registration_match_hex=record['match_name'].encode().hex(),
                  registration_name_hex=record['config']['calibration_name'].encode().hex()).items() <= startup.items()
             and number(startup.get('registration_started')) == number(startup.get('registration_completed')) > 0
             and number(startup.get('global_setup_calls')) > 0 and number(startup.get('parameter_setup_calls')) > 0,
             'Dynamic registration or setup not confirmed')
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    bridge = 'bridge_marker' in record
    identity = None
    if not mode:
        identity = live.fields(read('marker-identity'), 'AEHL-MARKER-IDENTITY-1')
        need(identity.get('build') == (live.GUEST_BUILD if bridge else record['build_id'])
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
    comparison = (verify_gain_frames if mode else verify_frames)(record, key, frames)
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
        checked['registration_scope'] = 'BRIDGE_ONLY' if mode == 'bridge' else 'NATIVE'
        checked['gain'] = verify_gain_registry(record, key, observed, names, read('gain-before'), read('gain-after'))
        if mode == 'bridge':
            objects = live.fields(read('gain-objects'), 'AEHL-GAIN-OBJECTS-1')
            initial = objects.get('before', '')
            need(re.fullmatch(r'-?[1-9][0-9]{0,9}(/-?[1-9][0-9]{0,9}){2}', initial)
                 and objects == dict(before=initial, after=initial, key=str(key),
                                     path_hex=str(control / 'Gain.aep').encode().hex()),
                 'project path, object IDs or effect key changed')
            checked['objects'] = objects
            checked['reopen'] = verify_reopen(record, key, observed, comparison['jobs'], read('gain-reopen'),
                                              live.common.read(control / 'Gain.aep', 8 * 1024 * 1024))
    if 'terminal' in names:
        checked['enumeration'] = names
    return checked
