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


def verify_frames(record, key, frames):
    """No claim here about process exit, restoration or ownership of the writer."""
    run = record.get('run_id')
    need(isinstance(run, str) and re.fullmatch('[0-9a-f]{32}', run) and
         re.fullmatch('[0-9a-f]{40}:' + run, record.get('build_id', '')) and
         type(record.get('seed')) is int and
         record['seed'] == (live.GUEST_SEED if 'bridge_marker' in record else int(run[:6], 16)) and
         type(key) is int and 0 < key < 2**31 and set(frames) == set(STATES),
         'invalid build, effect key or job inventory')
    results = {}
    last_count = last_revision = None
    for state in STATES:
        meta, response, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(response, 'AEHL-CAL-QUEUE-1')
        fixed = dict(build=record['build_id'], key=str(key), state=state, request=run + '-' + state,
                     working_space='NONE')
        need(set(metadata) == set(fixed) | {'counter_before', 'counter_after', 'revision_before', 'revision'}
             and fixed.items() <= metadata.items(), 'job provenance differs')
        before, after, start, end = (number(metadata[k]) for k in
                                      ('counter_before', 'counter_after', 'revision_before', 'revision'))
        need(0 < start <= end < 2**53 and (last_revision is None or start == last_revision),
             'discontinuous project history')
        need((last_count is None or last_count == before) and
             (before == after if state == 'OFF' else before < after), 'unexpected marker counter')
        last_count, last_revision = after, end
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB',
                        width='64', height='48', time='1/24' if state == 'A' else '2/24', duration='1/24',
                        revision=str(end), state=state, effect='OFF' if state == 'OFF' else 'ON')
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'} and
             expected.items() <= queue.items(), 'queue receipt mismatch')
        live.queue_templates(queue, rgb_only=True)
        rgba, decoded = live.png.decode(image)
        need(decoded['source_channels'] == 3, 'RGB8 output required')
        if state == 'OFF':
            need(rgba == bytes((0, 0, 0, 255)) * (64 * 48), 'disabled effect is not black')
        else:
            comparison = live.oracle.compare(rgba, 64, 48, record['seed'], 'RGBA8', state=state)
            need(comparison['differing_channels'] == 0, 'unexpected marker pixels')
        results[state] = dict(metadata=metadata, queue=queue, differing_channels=0,
                              png_sha256=hashlib.sha256(image).hexdigest())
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


def evidence(record, control, observed):
    def read(name):
        return live.common.read(control / name, 4096)

    raw = read('result')
    result = live.fields(raw, 'AEHL-CAL-RESULT-2')
    key = number(result.get('key'))
    need(result == dict(build=record['build_id'], key=str(key), status='LISTED_APPLIED_QUEUE_EXPORTED',
                        stage='queue-control', render='QUEUE_PIXEL_CHECK_PENDING', cleanup='PASS',
                        cleanup_safe='YES'), 'incomplete queue operation')
    startup = live.fields(read('marker-startup'), 'AEHL-CAL-MARKER-STARTUP-1')
    need(dict(build=record['build_id'], binding='EXACT_OWN_RESIDENT_IMAGE', arguments_equal_config='YES',
              metadata_entry_present='1', context_ready='1', last_callback_result='0',
              registration_match_hex=record['match_name'].encode().hex(),
              registration_name_hex=record['config']['calibration_name'].encode().hex()).items() <= startup.items()
         and number(startup.get('registration_started')) == number(startup.get('registration_completed')) > 0
         and number(startup.get('global_setup_calls')) > 0 and number(startup.get('parameter_setup_calls')) > 0,
         'Dynamic registration or setup not confirmed')
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    identity = live.fields(read('marker-identity'), 'AEHL-MARKER-IDENTITY-1')
    bridge = 'bridge_marker' in record
    need(identity.get('build') == (live.GUEST_BUILD if bridge else record['build_id'])
         and number(identity.get('seed')) == record['seed']
         and read('effect-version') == b'32769\n' and record['marker_version'] == 0x8001
         and read('begin') == (record['build_id'] + '\n').encode()
         and read('color-engine') == b'AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n'
         and read('color-adjusted') == b'AEHL-CAL-COLOR-1\n', 'marker, version or color route differs')
    frames = {}
    for state in STATES:
        folder = control / ('queue-' + state)
        live.common.private_directory(folder)
        image = folder / ('control00001.png' if state == 'A' else 'control00002.png')
        need(set(folder.iterdir()) == {image} and
             read('started-' + state) == (record['run_id'] + '-' + state + '\n').encode(),
             'unexpected output or missing request')
        frames[state] = (read('metadata-' + state), read('response-' + state), live.common.read(image, live.png.MAX_FILE))
    comparison = verify_frames(record, key, frames)
    first = comparison['jobs']['A']['metadata']
    last = comparison['jobs']['OFF']['metadata']
    need(number(identity.get('render_calls')) == number(first['counter_before']) and
         names['revision'] < number(first['revision_before']) and
         read('cleanup-safe').decode('ascii').splitlines()[-1] == last['revision'],
         'project or counter continuity not established')
    checked = dict(registration='PASS', application='PASS', marker=identity, startup=startup,
                   installed_key=key, frames=comparison, owned_process=observed)
    if bridge:
        checked['bridge'] = verify_bridge(record, key, observed, names, read('bridge-before'), read('bridge-after'))
        checked['registration_scope'] = 'BRIDGE_ONLY'
    if 'terminal' in names:
        checked['enumeration'] = names
    return checked
