"""One owned normal-startup/public-SDK apply/frame calibration. No private calls or late-add.

Execution is explicit. Refuses any existing AE/aerender, changed artifact, replay
or unsafe cleanup. Never stops another process or deletes a project/preferences.
"""
import argparse
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
HOST = Path('/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/MacOS/After Effects')
HOST_SHA = '464ad678ca19ba78478e2989c42f42bea3fd95e51c9180c1556c53c973457df6'
PLUGIN_ROOT = Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore'
SIMPLEST_MATCH = 'ADBE Simplest'
SIMPLEST_VERSION = 524288
SIMPLEST_SHA = '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b'


RSMB_GUEST = dict(module=str(PLUGIN_ROOT / 'RSMB6AE/RSMB64.plugin/Contents/MacOS/RSMB64'),
                  sha256='2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2',
                  version='6.4.1', match='Smart Motion Blur 3.x')


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


common = load('startup_live_io', ROOT / 'experiments/ordinary_discovery/run_no_scan_directory_probe.py')
oracle = load('startup_live_oracle', Path(__file__).with_name('oracle.py'))
identity = load('startup_live_identity', Path(__file__).with_name('identity.py'))
png = load('startup_live_png', Path(__file__).with_name('png_frame.py'))
match_receipt = load('startup_match_receipt', Path(__file__).with_name('match_receipt.py'))


def need(value, reason):
    if not value:
        raise ValueError(reason)


def fields(data, schema):
    rows = data.decode('ascii').splitlines()
    need(rows and rows[0] == schema, 'wrong record schema')
    result = {}
    for row in rows[1:]:
        need('=' in row, 'malformed record'); key, value = row.split('=', 1)
        need(key and key not in result, 'duplicate record field'); result[key] = value
    return result


def write(path, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())


def publish(control, data, leaf='request'):
    limits = {'absence-request': 2048, 'generic-pick': 1024, 'pick-reload': 1024,
              'generic-candidate': 600 * 1024, 'generic-catalog': 32 * 2049}
    if re.fullmatch(r'panel-(?:ack|catalog)-(?:[1-9]|[12][0-9]|3[0-2])', leaf):
        limits[leaf] = 1024 if leaf.startswith('panel-ack-') else 96 * 1024
    need(leaf in ('request', 'hot-installed', 'hot-connect', 'project-connect') or leaf in limits,
         'invalid request name')
    if leaf in limits:
        limit = limits[leaf]
        need(isinstance(data, bytes) and 0 < len(data) <= limit, 'invalid runtime selection size')
    common.private_directory(control)
    temporary = control / ('request-pending-' + uuid.uuid4().hex)
    write(temporary, data)
    library = ctypes.CDLL('/usr/lib/libSystem.B.dylib', use_errno=True)
    library.renamex_np.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
    library.renamex_np.restype = ctypes.c_int
    # Same reviewed RENAME_EXCL protocol, now with the calibration's leaf name.
    need(library.renamex_np(os.fsencode(temporary), os.fsencode(control / leaf), 4) == 0,
         'exclusive publication failed; outcome unknown; do not retry')
    fd = os.open(control, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def processes():
    result = []
    for name in ('After Effects', 'aerender'):
        command = subprocess.run(['/usr/bin/pgrep', '-x', name], capture_output=True, text=True, timeout=10)
        need(command.returncode in (0, 1) and not command.stderr, 'process inventory unavailable')
        result.extend(int(value) for value in command.stdout.split())
    return sorted(set(result))


def birth(identity):
    seconds, micros = identity['start'].split('.')
    return int(seconds) * 1_000_000 + int(micros)


def log_budget(live):
    need(sum(p.stat().st_size for p in (live / "host-stdout.log", live / "host-stderr.log") if p.exists()) <=
         8 * 1024 * 1024, "owned host log budget exceeded")


def cleanup_proof(raw, record, observed, age, raw_result):
    need(0 <= age <= 2, "missing or stale owned-project proof")
    cleanup_identity(raw, record, observed, raw_result)


def cleanup_identity(raw, record, observed, raw_result):
    rows = raw.decode("ascii").splitlines()
    need(rows[:4] == ["AEHL-CAL-CLEANUP-1", "build=" + record["build_id"],
         "pid=" + str(observed["pid"]), "birth=" + str(birth(observed))], "cleanup proof differs")
    need(len(rows) == 6 and rows[4] == "AEHL-CAL-OWNED-1" and rows[5].isdigit(),
         "missing owned-project proof")
    result = fields(raw_result, "AEHL-CAL-RESULT-2")
    need(result.get("build") == record["build_id"] and result.get("cleanup") == "PASS" and
         result.get("cleanup_safe") == "YES", "SDK resources not confirmed released")


def preserve_owned_host(child, control, record, observed):
    """A resource/project proof never authorizes SIGTERM as an application quit.

    Preserve the live process for manual close until a normal AE quit protocol
    has its own target evidence. This function sends no signal or Apple event.
    """
    if not child:
        return 'NOT RUN'
    if child.poll() is not None:
        return 'OWNED HOST EXITED: normal exit not certified'
    if observed and (control / 'cleanup-safe').exists():
        cleanup_proof(common.read(control / 'cleanup-safe', 1024), record, observed,
            time.time() - (control / 'cleanup-safe').stat().st_mtime,
            common.read(control / 'result', 4096))
        need(common.process_identity(child.pid) == observed and processes() == [child.pid],
             'cleanup process changed')
        return 'MANUAL CLOSE REQUIRED: owned-project proof PASS; no signal sent'
    return 'BLOCKED: no safe current owned-project proof; host preserved'


def ready_identity(raw, record, observed):
    ready = fields(raw, 'AEHL-CAL-READY-1')
    need(ready == {'build': record['build_id'], 'pid': str(observed['pid']), 'birth': str(birth(observed))},
         'ready identity differs from owned process/build')
    return ready


def request(record, observed, deadline, queue_mode=False, observation_mode=False):
    need(type(deadline) is int and deadline > 0, 'invalid deadline')
    need(not (queue_mode and observation_mode), 'request modes are mutually exclusive')
    need(not record.get('registration_route_discriminator', False) or observation_mode,
         'route discriminator permits read-only observation only')
    observer = record['bundles'][1]['binary_sha256']
    return ('AEHL-CAL-REQUEST-2 ' + record['token'] + ' ' + str(observed['pid']) + ' ' +
            str(birth(observed)) + ' ' + str(deadline) +
            (' OWNED-STARTUP-REGISTRY-OBSERVATION ' if observation_mode else
             ' OWNED-STARTUP-QUEUE-CONTROL ' if queue_mode else ' OWNED-STARTUP-APPLY-RENDER ') + observer + '\n').encode('ascii')


def observation_complete(record, raw_result):
    result = fields(raw_result, 'AEHL-CAL-RESULT-2')
    need(result.get('build') == record['build_id'], 'observation build differs')
    need(result.get('status') == 'LISTED_OBSERVED',
         'native observation refused/incomplete: status=' + result.get('status', 'UNKNOWN') +
         '; stage=' + result.get('stage', 'UNKNOWN'))
    need(result.get('build') == record['build_id'] and result.get('status') == 'LISTED_OBSERVED' and
         result.get('cleanup') == 'PASS' and result.get('cleanup_safe') == 'YES' and
         result.get('render') == result.get('apply') == 'NOT_RUN' and
         result.get('stage') == 'registry-observation', 'read-only observation incomplete')
    return result


def verify_observation(record, raw_result, samples):
    result = observation_complete(record, raw_result)
    return verify_names(record, result, samples)


def verify_names(record, result, samples):
    need(len(samples) == 3, 'three bounded samples required')
    # Historical builds initialized the terminal output to NONE. Their receipts
    # cannot establish that the host actually wrote it.
    explicit = 'explicit_terminal' in record
    if explicit:
        need(record['explicit_terminal'] is True and record.get('reference_queue') is True,
             'invalid reference terminal policy')
    selected = []
    metadata_selected = []
    resource_selected = []
    for index, raw in enumerate(samples):
        s = fields(raw, 'AEHL-CAL-NAMES-1')
        if explicit:
            need(s.get('terminal') == 'EXPLICIT_NONE', 'explicit enumeration end not confirmed')
        need(s.get('build') == record['build_id'] and s.get('sample') == str(index) and
             s.get('complete') == 'YES' and s.get('stage') == 'name-observation-complete',
             'name sample incomplete or wrong identity')
        count, revision = int(s['count']), int(s['revision'])
        need(1 <= count <= 8192 and int(s['traversed']) == count and revision > 0 and
             1 <= int(s['own_observations']) <= 16, 'observation bounds differ')
        if 'bridge_marker' in record or 'skeleton' in record or 'simplest' in record or 'compatibility' in record or 'generic' in record:
            need(explicit and s['own_observations'] == '1', 'expected exactly one reference effect')
        matches = []
        resources = []
        for own in range(int(s['own_observations'])):
            def decode(field):
                value = s[field]
                need(0 < len(value) <= 1024 and len(value) % 2 == 0 and
                     set(value) <= set('0123456789abcdef'), 'invalid bounded name encoding')
                text = bytes.fromhex(value).decode('utf-8', 'strict')
                need('\0' not in text, 'embedded name terminator')
                return text
            name, match = decode(f'own_{own}_name_hex'), decode(f'own_{own}_match_hex')
            if match == record['match_name']:
                need(name == record['config']['calibration_name'], 'own display name differs')
                matches.append(int(s[f'own_{own}_key']))
            if record.get('registration_route_discriminator', False) and match == record['resource_match_name']:
                need(name == record['config']['calibration_name'], 'resource display name differs')
                resources.append(int(s[f'own_{own}_key']))
        need(len(resources) <= 1 and all(0 < key < 2**31 for key in resources),
             'resource installed key invalid/duplicate')
        resource_selected.append(tuple(resources))
        contrast = record.get('registration_route_discriminator', False)
        need(len(matches) <= 1 and all(key != 0 for key in matches) and
             s.get('exact') == str(len(matches)), 'own installed key/exact count invalid/duplicate')
        need(matches or (contrast and resources), 'own installed key absent')
        metadata_selected.append(tuple(matches))
        selected.append(((matches or resources)[0], count, revision))
    need(len(set(selected)) == 1 and str(selected[0][0]) == result.get('key'), 'key/count/project changed')
    need(len(set(resource_selected)) == 1, 'resource key changed between samples')
    need(len(set(metadata_selected)) == 1, 'metadata key changed between samples')
    answer = {'installed_key': selected[0][0], 'count': selected[0][1], 'revision': selected[0][2],
              'scope': 'read-only normal-startup enumeration; internal record/owner/late-add NOT PROVED'}
    if explicit:
        answer['terminal'] = 'EXPLICIT_NONE'
    if record.get('registration_route_discriminator', False):
        resource = resource_selected[0]
        metadata = metadata_selected[0]
        need(not (resource and metadata) or resource[0] != metadata[0], 'distinct names share an installed key')
        answer.update(metadata_key=metadata[0] if metadata else None,
                      resource_key=resource[0] if resource else None,
                      route_observation='BOTH_NAMES_LISTED' if metadata and resource else
                      'METADATA_NAME_LISTED_RESOURCE_NAME_ABSENT' if metadata else
                      'RESOURCE_NAME_LISTED_METADATA_NAME_ABSENT')
    if record.get('resource_only_marker', False):
        need(answer.get('metadata_key') is None and answer.get('resource_key') is not None,
             'resource-only candidate requires resource key only')
    return answer


def verify_resource_only_marker(record, raw):
    s = fields(raw, 'AEHL-CAL-MARKER-STARTUP-1')
    need(s.get('build') == record['build_id'] and s.get('binding') == 'EXACT_OWN_RESIDENT_IMAGE',
         'resource-only resident marker identity missing')
    for field in ('registration_started', 'registration_completed', 'last_callback_result',
                  'callback_address', 'registration_on_main', 'metadata_entry_present', 'context_ready',
                  'host_name_status', 'host_version_status'):
        need(s.get(field) == '0', 'resource-only unexpected metadata activity: ' + field)
    need(s.get('host_name_hex') == s.get('host_version_hex') == '', 'resource-only context unexpectedly present')
    return {'metadata_entry': 'ABSENT', 'registration': 'ZERO', 'resident_binding': 'EXACT_OWN_RESIDENT_IMAGE'}


def native_complete(record, raw_result):
    result = fields(raw_result, 'AEHL-CAL-RESULT-2')
    need(result.get('build') == record['build_id'], 'native result build differs')
    need(result.get('status') == 'LISTED_APPLIED_FRAME_CAPTURED',
         'native refused or incomplete: status=' + result.get('status', 'UNKNOWN') +
         '; stage=' + result.get('stage', 'UNKNOWN') + '; no frame requested/accepted')
    return result


def verify_capture(record, raw_result, raw_metadata, pixels):
    result = native_complete(record, raw_result)
    need(result.get('build') == record['build_id'] and result.get('status') == 'LISTED_APPLIED_FRAME_CAPTURED' and
         result.get('cleanup') == 'PASS' and result.get('cleanup_safe') == 'YES' and
         int(result.get('key', '0')) != 0 and result.get('render') == 'CAPTURED_PIXEL_CHECK_PENDING',
         'native operation not confirmed complete')
    metadata = fields(raw_metadata, 'AEHL-CAL-FRAME-1')
    expected = {'build': record['build_id'], 'width': '64', 'height': '48', 'order': 'ARGB8',
                'stride': '256', 'world_type': '8', 'time': '1/24', 'working_space': 'NONE'}
    need(all(metadata.get(k) == v for k, v in expected.items()), 'frame provenance/shape differs')
    need(256 <= int(metadata['source_rowbytes']) <= 65536 and
         0 <= int(metadata['counter_before']) < int(metadata['counter_after']), 'no new marker render confirmed')
    comparison = oracle.compare(pixels, 64, 48, record['seed'], stride=256)
    need(comparison['pixel_status'] == 'PASS', 'frame differs from independent oracle')
    return {'installed_key': int(result['key']), 'metadata': metadata, 'pixels': comparison,
            'scope': 'verified transport/pixel assertions; real host provenance additionally requires owned launch/process/artifact checks'}


def queue_templates(queue, *, rgb_only=False, rgba_only=False):
    from urllib.parse import unquote_to_bytes
    def decode(value):
        need(len(value) <= 1152, 'template field too large')
        raw = unquote_to_bytes(value)
        text = raw.decode('utf-8', 'strict')
        # Reject malformed/noncanonical escapes; host emits encodeURIComponent.
        from urllib.parse import quote
        need(quote(text, safe="~!*'()-._") == value and 0 < len(text) <= 128, 'invalid template encoding')
        return text
    encoded = queue.get('templates', '')
    need(queue.get('inventory_complete') == 'YES' and len(encoded) <= 2600 and encoded.endswith(';'),
         'incomplete output template inventory')
    rows = encoded[:-1].split(';')
    need(1 <= len(rows) <= 64, 'invalid template count')
    inventory = []
    for row in rows:
        parts = row.split(':'); need(len(parts) == 3, 'invalid template record')
        inventory.append(tuple(decode(v) for v in parts))
    names = [v[0] for v in inventory]; need(len(set(names)) == len(names), 'duplicate template names')
    selected = decode(queue.get('selected_template', ''))
    if rgba_only:
        need(not rgb_only, 'conflicting output channel requirements')
        eligible = [v for v in inventory if v == ('_HIDDEN X-Factor 8', 'PNG Sequence', 'RGB + Alpha')]
    else:
        channels = ('RGB',) if rgb_only else ('RGB', 'RGB + Alpha')
        eligible = [v for v in inventory if v[1] == 'PNG Sequence' and v[2] in channels]
    need(eligible and eligible[0][0] == selected and eligible[0][2] == queue.get('channels'),
         'selected template differs from observed PNG format')
    return {'selected': selected, 'inventory': inventory}


def verify_queue(record, raw_result, raw_metadata, raw_queue, image):
    result = fields(raw_result, 'AEHL-CAL-RESULT-2')
    metadata = fields(raw_metadata, 'AEHL-CAL-QUEUE-FRAME-1')
    queue = fields(raw_queue, 'AEHL-CAL-QUEUE-1')
    need(result.get('build') == metadata.get('build') == record['build_id'] and
         result.get('status') == 'LISTED_APPLIED_QUEUE_EXPORTED' and
         result.get('render') == 'QUEUE_PIXEL_CHECK_PENDING' and
         result.get('cleanup') == 'PASS' and result.get('cleanup_safe') == 'YES', 'queue native operation incomplete')
    need(int(result.get('key', '0')) != 0 and result['key'] == metadata.get('key') and
         0 <= int(metadata['counter_before']) < int(metadata['counter_after']) and
         metadata.get('working_space') == 'NONE', 'queue marker provenance differs')
    need(queue.get('status') == 'DONE' and queue.get('format') == 'PNG Sequence' and
         queue.get('width') == '64' and queue.get('height') == '48' and
         queue.get('time') == queue.get('duration') == '1/24', 'queue export scope differs')
    need(queue.get('revision') == metadata.get('revision') and
         queue.get('revision', '').isdigit() and int(queue['revision']) > 0, 'queue project revision differs')
    templates = queue_templates(queue)
    pixels, decoded = png.decode(image)
    need(queue.get('channels') == ('RGB' if decoded['source_channels'] == 3 else 'RGB + Alpha'),
         'export channels differ from PNG bytes')
    comparison = oracle.compare(pixels, 64, 48, record['seed'], order='RGBA8')
    need(comparison['pixel_status'] == 'PASS', 'queue pixels differ from independent oracle')
    return {'installed_key': int(result['key']), 'metadata': metadata, 'queue': queue,
            'templates': templates, 'png': decoded, 'pixels': comparison, 'png_sha256': hashlib.sha256(image).hexdigest(),
            'scope': 'startup-only queue control; no async receipt or late-registration proof'}


# Default bridge profile: the previously verified, unchanged 7666 fixture.
GUEST_RUN = '7666fbbb5bc649d4bf87db9f53b8a738'
GUEST_BUILD = '29a037f123d62e91a382f337b24fe689bfb9a298:' + GUEST_RUN
GUEST_MATCH = identity.marker_match(GUEST_RUN)
GUEST_SEED = int(GUEST_RUN[:6], 16)
GUEST_STEM = 'AEHLMarker' + GUEST_RUN[:12]
GUEST_SHA = '81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b'
GUEST_FILES = {
    'Contents/Info.plist': 'f6393f71d9cf791ace9006a9d0b1a52b7135a9f48a021050e48091c5e3586245',
    'Contents/MacOS/' + GUEST_STEM: GUEST_SHA,
    'Contents/Resources/' + GUEST_STEM + '.rsrc': 'e24ea0c61846527990b04927c07e3f01aecfb9105e980e50c2e6ab7be030ec52',
    'Contents/_CodeSignature/CodeResources': '485ea30c8b5e394ce4cc01f274ec4ee5f1f901a65f89ba966b6ed2021d957ca6',
}


def bridge_identity(record):
    if 'compatibility' not in record:
        return GUEST_RUN, GUEST_BUILD, GUEST_MATCH, GUEST_SHA
    config = record.get('config', {})
    build = config.get('calibration_guest_build', '')
    sha = config.get('calibration_guest_sha256', '')
    need(record['compatibility'] == 'pipl' and 'bridge_marker' in record
         and not {'simplest', 'skeleton', 'rsmb_guest'}.intersection(record)
         and re.fullmatch('[0-9a-f]{40}:[0-9a-f]{32}', build)
         and build[:41] == record['build_id'][:41] and build[41:53] != record['run_id'][:12]
         and re.fullmatch('[0-9a-f]{64}', sha) and sha not in (GUEST_SHA, '0' * 64),
         'invalid PiPL guest identity')
    guest = build[41:]
    match = identity.marker_match(guest)
    need(config.get('calibration_guest_match') == match, 'invalid PiPL guest match')
    return guest, build, match, sha


def _compatibility_flags(record, profile):
    need(record.get('compatibility') == profile and record.get('reference_queue') is True
         and record.get('explicit_terminal') is True and record.get('recorded_match') is True
         and not {'simplest', 'skeleton'}.intersection(record)
         and all(record.get(k) is False for k in ('resource_only_marker', 'registration_route_discriminator',
             'leased_match', 'snapshot_match', 'selected_match', 'terminal_reader', 'trace_identity', 'guarded_idle')),
         'unexpected compatibility profile')
    config = record['config']
    flags = ['-DAEHL_BUILD_ID=' + json.dumps(record['build_id']), '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u']
    marker = ['-DAEHL_MARKER_NAME=' + json.dumps(config['calibration_name']),
              '-DAEHL_MARKER_MATCH=' + json.dumps(record['match_name'])]
    mode = ['-DAEHL_REFERENCE_QUEUE=1'] + (['-DAEHL_PIPL_BRIDGE=1', '-DAEHL_MARKER_BRIDGE=1']
                                          if profile == 'pipl' else ['-DAEHL_RSMB_MOTION=1'])
    if profile == 'native-motion':
        mode.append('-DAEHL_NATIVE_MOTION=1')
        if 'scene_profile' in record:
            need(record['scene_profile'] in ('retime', 'glow'), 'unknown native scene')
            mode.append('-DAEHL_SCENE_' + record['scene_profile'].upper() + '=1')
    first, second = record['bundles']
    for item, expected in ((first, flags + marker + mode), (second, flags + mode)):
        need(item['build_id'] == record['build_id']
             and [v for v in item['command'] if v.startswith('-DAEHL_')] == expected,
             'compatibility build flags differ')


def rsmb_identity(record):
    need(record.get('compatibility') == 'rsmb' and not {'simplest', 'skeleton', 'bridge_marker'}.intersection(record)
         and record.get('rsmb_guest') == RSMB_GUEST
         and all(record.get('config', {}).get('calibration_guest_' + k) == v for k, v in RSMB_GUEST.items()),
         'unexpected RSMB identity')


def verify_rsmb(record, base):
    rsmb_identity(record)
    _compatibility_flags(record, 'rsmb')
    run, config = record['run_id'], record['config']
    need(type(record['seed']) is int and record['seed'] == int(run[:6], 16)
         and record['match_name'] == config['calibration_match'] == identity.marker_match(run)
         and config['calibration_name'] == 'AEHL Marker ' + run[:12] and record['marker_version'] == 0x8001
         and record['build_id'] == config['calibration_build'] and config['calibration_token'] == record['token']
         and record['offline_tests'].get('rsmb_refusal') == 'PIPL_RSMB_REFUSAL=PASS\n'
         and not os.path.lexists(base / 'private'), 'RSMB control profile differs')
    # This is the existing native installation, never a private bridge input.
    binary = Path(RSMB_GUEST['module'])
    need(common.sha(binary) == RSMB_GUEST['sha256'], 'installed RSMB changed')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(binary.parents[2])],
                   check=True, capture_output=True, timeout=30)
    need(common.sha(binary) == RSMB_GUEST['sha256'], 'RSMB changed during verification')


def pair_kit():
    return load('scene_pair_kit', ROOT / 'experiments/marker_bridge/scene_pair.py')


def verify_native_motion(record, base):
    if 'pair_profile' in record:
        return pair_kit().verify_scene(record, base, installed=False)
    if 'scene_pair' in record:
        return pair_kit().verify_pair(record, base, installed=False)
    _compatibility_flags(record, 'native-motion')
    run, config, guest = record['run_id'], record['config'], record['motion_guest']
    need(not {'generic', 'rsmb_guest', 'bridge_marker'}.intersection(record)
         and re.fullmatch('[0-9a-f]{32}', run) and record['build_id'] == record['source']['commit'] + ':' + run
         and type(record['seed']) is int and record['seed'] == int(run[:6], 16)
         and record['match_name'] == config['calibration_match'] == identity.marker_match(run)
         and config['calibration_name'] == 'AEHL Marker ' + run[:12] and record['marker_version'] == 0x8001
         and record['build_id'] == config['calibration_build'] and config['calibration_token'] == record['token']
         and all(config.get('calibration_guest_' + k) == guest[k]
                 for k in ('module', 'match', 'sha256', 'version', 'uuid', 'entry'))
         and not os.path.lexists(base / 'private'), 'native motion control profile differs')
    source = Path(guest['bundle'])
    if 'scene_profile' in record:
        profile = record['scene_profile']
        scenes = load('native_scene_check', Path(__file__).with_name('scene_oracle.py'))
        scenes.verify_source(profile, guest)
        need(all(type(config.get('calibration_guest_' + k)) is int and config['calibration_guest_' + k] == guest[k]
                 for k in ('flags', 'flags2')), 'scene capability mismatch')
    else:
        need(PLUGIN_ROOT in source.parents, 'unexpected motion source location')
    need(source.resolve(strict=True) == source and generic_package().selection(source, source.parent) == guest,
         'installed motion effect changed')


def verify_guest(record, base):
    guest, build, guest_match, sha = bridge_identity(record)
    stem = 'AEHLMarker' + guest[:12]
    private = base / 'private'
    bundle = private / (stem + '.plugin')
    binary = bundle / 'Contents/MacOS' / stem
    files = GUEST_FILES
    if record.get('compatibility') == 'pipl':
        _compatibility_flags(record, 'pipl')
        files = record['bridge_marker']['files']
        need(set(files) == {path.replace(GUEST_STEM, stem) for path in GUEST_FILES}
             and files['Contents/MacOS/' + stem] == sha, 'PiPL guest inventory differs')
    run = record['run_id']
    match = 'AEHL.B.' + run[:24]
    config = record['config']
    need(record['bridge_marker'] == dict(bundle=bundle.name, files=files)
         and record.get('reference_queue') is True and record.get('explicit_terminal') is True
         and record.get('marker_version') == 0x8001 and run[:12] != guest[:12]
         and record['build_id'] == config['calibration_build'] and config['calibration_token'] == record['token']
         and type(record['seed']) is int and record['seed'] == int(guest[:6], 16)
         and record['match_name'] == config['calibration_match'] == match
         and record['resource_match_name'] == record['resource_pipl_identity']['match'] == match
         and record['resource_pipl_identity']['status'] == 'PASS'
         and config['calibration_name'] == 'AEHL Bridge ' + run[:12]
         and config['calibration_guest_build'] == build and config['calibration_guest_match'] == guest_match
         and config['calibration_guest_sha256'] == sha and config['calibration_guest_module'] == str(binary),
         'bridge or guest identity differs')
    common.private_directory(private)
    need(binary.resolve(strict=True) == binary and PLUGIN_ROOT not in binary.parents and
         set(private.iterdir()) == {bundle} and common.bundle_hashes(bundle) == files,
         'private guest changed')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(bundle)], check=True, capture_output=True, timeout=30)
    if record.get('compatibility') == 'pipl':
        exports = subprocess.run(['/usr/bin/nm', '-arch', 'arm64', '-gU', str(binary)], check=True,
                                 capture_output=True, text=True, timeout=30).stdout
        need({line.split()[-1] for line in exports.splitlines()} ==
             {'_EffectMain', '_AEHL_MarkerBuildIdentity', '_AEHL_MarkerStartupState'},
             'PiPL guest exports differ')


def verify_bridge_frames(checks, seed=GUEST_SEED):
    lines = checks.get('bridge', '').splitlines()
    need([line for line in lines if line.startswith('SEED=')] == ['SEED=' + str(seed)],
         'offline bridge seed differs')
    digests = []
    for state in ('A', 'B'):
        prefix = 'FRAME_' + state + '='
        frames = [line[len(prefix):] for line in lines if line.startswith(prefix)]
        need(len(frames) == 1, 'offline bridge frame absent or repeated')
        frame = oracle.compare(bytes.fromhex(frames[0]), 64, 48, seed, stride=272, state=state)
        need(frame['pixel_status'] == 'PASS', 'offline guest pixels differ')
        digests.append(f"frame {state}: {frame['packed_sha256']}")
    need(checks.get('bridge_oracle', '').splitlines() == digests, 'offline guest oracle differs')


def generic_package():
    return load('generic_kit', ROOT / 'experiments/marker_bridge/generic.py')


def verify_generic(record, base, installed=False):
    if 'pick_render' in record:
        need(record['pick_render'] is True and 'slotset' in record and 'scene_pair' not in record
             and 'pair_profile' not in record, 'invalid manual render manifest')
        return generic_package().verify_slotset(record, base, installed=installed)
    if 'pair_profile' in record:
        return pair_kit().verify_scene(record, base, installed=installed)
    if 'scene_pair' in record:
        return pair_kit().verify_pair(record, base, installed=installed)
    if 'slotset' in record:
        if installed:
            profile = record.get('scene_profile')
            need(profile in ('glow', 'retime') and record.get('generic_slot_index') ==
                 (1 if profile == 'retime' else 2), 'selected slot and scene differ')
        return generic_package().verify_slotset(record, base, installed=installed)
    need('scene_profile' not in record and 'generic_slot_index' not in record, 'unexpected scene selection')
    run, config = record['run_id'], record['config']
    need(record.get('generic') in ('motion', 'opacity', 'universal') and type(record.get('generic_auto')) is bool
         and not {'motion_guest', 'compatibility', 'rsmb_guest', 'simplest', 'skeleton', 'bridge_marker'}.intersection(record)
         and record['match_name'] == config['calibration_match'] == 'AEHL.G.' + run[:24]
         and config['calibration_name'] == 'AEHL Slot ' + run[:12]
         and record['marker_version'] == 0x8001
         and record['reference_queue'] is True and record['explicit_terminal'] is True
         and record['build_id'] == config['calibration_build'] and config['calibration_token'] == record['token']
         and type(record['seed']) is int and record['seed'] == int(run[:6], 16),
         'invalid generic reference scope')
    runtime = record.get('generic_runtime', False)
    universal = record['generic'] == 'universal'
    need(type(runtime) is bool and (runtime or not universal), 'invalid slot selection mode')
    if runtime:
        need(all(type(record.get(k)) is int and 0 <= record[k] <= 0xffffffff
                 for k in ('generic_flags', 'generic_flags2')), 'invalid runtime capabilities')
        values = (record['generic_flags'], record['generic_flags2'])
        if installed:
            actual = (record['generic_guest']['flags'], record['generic_guest']['flags2'])
            need(generic_package().compatible(*actual) if universal else values == actual,
                 'selected effect does not match the slot')
        else:
            need(not {'generic_guest', 'generic_source'}.intersection(record)
                 and not any(k.startswith('calibration_guest_') for k in config),
                 'unbound slot already contains a selection')
    else:
        need(not {'generic_flags', 'generic_flags2'}.intersection(record), 'runtime flags on a fixed slot')
        values = (record['generic_guest']['flags'], record['generic_guest']['flags2'])
    marker, observer = record['bundles']
    shared = ['-DAEHL_BUILD_ID=' + json.dumps(record['build_id']), '-DAEHL_MARKER_SEED=' + str(record['seed']) + 'u']
    mode = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_GENERIC_BRIDGE=1']
    slot = ['-DAEHL_MARKER_NAME=' + json.dumps(config['calibration_name']),
            '-DAEHL_MARKER_MATCH=' + json.dumps(record['match_name'])]
    flags = ['-DAEHL_GENERIC_FLAGS=' + str(values[0]) + 'u',
             '-DAEHL_GENERIC_FLAGS2=' + str(values[1]) + 'u', '-DAEHL_GENERIC_VERSION=0x8001']
    engine_mode = mode[::-1]
    if universal:
        mode.append('-DAEHL_GENERIC_UNIVERSAL=1')
        engine_mode.append('-DAEHL_GENERIC_UNIVERSAL=1')
    scene = '-DAEHL_SIMPLEST=1' if record['generic'] == 'opacity' else '-DAEHL_RSMB_MOTION=1'
    observer_mode = shared + mode + [scene]
    if runtime:
        observer_mode.append('-DAEHL_GENERIC_RUNTIME=1')
    if 'generic_project' in record:
        need(record['generic_project'] is True and universal and not record['generic_auto']
             and config['calibration_fixture'] == 'AEHL Calibration cacc3aa1416c'
             and 'native_baselines' not in record, 'invalid panel profile')
        observer_mode.append('-DAEHL_GENERIC_PROJECT=1')
    for item, expected in ((marker, shared + slot + mode + flags), (observer, observer_mode)):
        need(item['build_id'] == record['build_id']
             and [v for v in item['command'] if v.startswith('-DAEHL_')] == expected,
             'generic slot and scene flags differ')
    engine = str(base / 'GenericBridge.o')
    need(marker['command'].count(engine) == 1 and record['generic_engine_command'][-2:] == ['-o', engine]
         and [v for v in record['generic_engine_command'] if v.startswith('-DAEHL_')] == engine_mode,
         'unexpected generic forwarding engine')
    generic_package().verify(record, base, installed=installed)


def simplest_package():
    return load('simplest_kit', ROOT / 'experiments/marker_bridge/simplest.py')


def verify_simplest(record, base, installed=False):
    config = record['config']
    run = record['run_id']
    bridge = record.get('simplest') in ('bridge', 'absence', 'hot', 'project')
    match = 'AEHL.O.' + run[:24] if bridge else SIMPLEST_MATCH
    need(record.get('simplest') in ('native', 'bridge', 'absence', 'hot', 'project') and 'bridge_marker' not in record and 'skeleton' not in record and
         record.get('explicit_terminal') is True and record.get('reference_queue') is True and
         record.get('marker_version') == (0x8001 if bridge else SIMPLEST_VERSION) and
         type(record['seed']) is int and record['seed'] == int(run[:6], 16) and
         record['match_name'] == config['calibration_match'] == match and
         config['calibration_name'] == ('AEHL Opacity ' + run[:12] if bridge else 'Simplest') and
         config['calibration_guest_match'] == SIMPLEST_MATCH and config['calibration_build'] == record['build_id'] and
         config['calibration_token'] == record['token'] and config['calibration_guest_sha256'] == SIMPLEST_SHA,
         'invalid Simplest profile')
    simplest_package().verify_simplest(record, base, installed=installed)


def verify_skeleton(record, base):
    need(record.get('skeleton') in ('native', 'bridge') and 'bridge_marker' not in record and
         record.get('explicit_terminal') is True and record.get('reference_queue') is True,
         'invalid Skeleton profile')
    mode = record['skeleton']
    run = record['run_id']
    config = record['config']
    expected = 'ADBE Skeleton' if mode == 'native' else 'AEHL.S.' + run[:24]
    need(record['match_name'] == config['calibration_match'] == expected and
         config['calibration_name'] == ('Skeleton' if mode == 'native' else 'AEHL Gain ' + run[:12]) and
         config['calibration_guest_match'] == 'ADBE Skeleton' and
         config['calibration_build'] == record['build_id'] and config['calibration_token'] == record['token'] and
         record['marker_version'] == (557057 if mode == 'native' else 0x8001),
         'Skeleton configuration differs')
    package = load('gain_kit', ROOT / 'experiments/marker_bridge/skeleton.py')
    package.verify_skeleton(record, base)


def prepare(manifest, expected_hash):
    raw = common.read(manifest, 24 * 1024 * 1024)
    need(hashlib.sha256(raw).hexdigest() == expected_hash, 'manifest hash changed')
    record = json.loads(raw); base = manifest.parent
    need(record.get("terminal_reader", False) is False, "terminal reader requires a separately admitted observer; normal runner refuses")
    need(type(record.get('snapshot_match', False)) is bool, 'snapshot Match mode invalid')
    need(type(record.get('selected_match',False)) is bool and
         (not record.get('selected_match') or record.get('snapshot_match') is True), 'selected Match profile invalid')
    if record.get('snapshot_match'):
        need(record.get('leased_match') is True and record.get('snapshot_manifest') and
             'snapshot_decoder' in record.get('offline_tests', {}) and
             'snapshot_self_copy' in record.get('offline_tests', {}) and
             'snapshot_context' in record.get('offline_tests', {}) and
             'snapshot_region' in record.get('offline_tests', {}) and
             (not record.get('selected_match') or 'snapshot_selection' in record.get('offline_tests', {})), 'snapshot preparation missing')
        need(hashlib.sha256(common.read(base / 'MatchSnapshotConfig.hpp',32768)).hexdigest()==
             record['snapshot_manifest']['header_sha256'], 'snapshot generated header changed')
    need(type(record.get('leased_match', False)) is bool, 'leased Match mode invalid')
    if record.get('leased_match'):
        need(record.get('recorded_match') and not record.get('trace_identity') and
             not record.get('registration_route_discriminator'), 'leased Match mode incompatible')
        need('leased_provider' in record.get('offline_tests', {}), 'provider lease control missing')
        lease_profile = load('lease_profile', ROOT / 'experiments/module_lease/collect.py')
        lease_profile.provider_profile(lease_profile.PROVIDER.read_bytes())
    need(type(record.get('recorded_match', False)) is bool, 'recorded Match mode invalid')
    if record.get('recorded_match'):
        need('recorded_match' in record.get('offline_tests', {}), 'recorded Match native check missing')
    need(record['schema'] == 'AEHL-STARTUP-CALIBRATION-1' and record['source']['clean'] is True and
         record['observer_host_binding'] == 'PROSPECTIVE_ONLY_NOT_AUTHORIZATION' and
         record['install'] == record['AE_load'] == record['AE_render'] == record['late_registration'] == 'NOT RUN',
         'wrong candidate scope')
    run = record['run_id']; need(len(run) == 32 and set(run) <= set('0123456789abcdef'), 'invalid run identity')
    need(len(record['token']) == 32 and set(record['token']) <= set('0123456789abcdef'), 'invalid activation token')
    need(record['build_id'] == record['source']['commit'] + ':' + run, 'candidate build differs')
    bridge = 'bridge_marker' in record
    skeleton = 'skeleton' in record
    simplest = 'simplest' in record
    generic = 'generic' in record
    need('scene_profile' not in record or record.get('compatibility') == 'native-motion',
         'unexpected scene in manifest')
    if 'class_catalog' in record:
        need(generic and record.get('pick_render') is True and 'slotset' in record, 'invalid class catalog')
    if generic or 'slotset' in record or 'pick_render' in record or any(k.startswith('generic_') for k in record):
        verify_generic(record, base)
    elif record.get('compatibility') == 'native-motion' or 'motion_guest' in record:
        verify_native_motion(record, base)
    elif 'compatibility' in record or 'rsmb_guest' in record:
        need(record.get('compatibility') == ('pipl' if bridge else 'rsmb'), 'unknown compatibility mode')
        if bridge:
            verify_guest(record, base)
        else:
            verify_rsmb(record, base)
    elif simplest:
        verify_simplest(record, base)
    elif skeleton:
        verify_skeleton(record, base)
    elif bridge:
        verify_guest(record, base)
    else:
        need(record['match_name'] == identity.marker_match(run) and record['seed'] == int(run[:6], 16),
             'candidate identity differs')
    route = record.get('registration_route_discriminator', False)
    resource_only = record.get('resource_only_marker', False)
    need(type(resource_only) is bool and (not resource_only or route is True),
         'resource-only marker requires explicit route discriminator')
    need(type(route) is bool and record.get('resource_match_name', record['match_name']) ==
         (record['match_name'] if (bridge or skeleton or simplest or generic) and not route else identity.resource_match(run, route)),
         'resource route identity differs')
    need(not route or record.get('trace_identity') is False, 'route discriminator cannot mix debugger trace')
    if route:
        proof = record.get('resource_pipl_identity', {})
        need(proof.get('status') == 'PASS' and proof.get('match') == record['resource_match_name'] and
             isinstance(proof.get('pipl_sha256'), str) and len(proof['pipl_sha256']) == 64 and
             set(proof['pipl_sha256']) <= set('0123456789abcdef'), 'compiled resource identity missing')
    common.no_links(HOST); common.no_links(PLUGIN_ROOT)
    need(common.sha_trusted_binary(HOST) == HOST_SHA, 'AE binary changed')
    install = PLUGIN_ROOT / ('AEHLStartupCalibration-' + run[:12])
    observer = 'AEHLCalibration' + run[:12]
    marker = 'Skeleton' if record.get('skeleton') == 'native' else 'AEHLMarker' + run[:12]
    if record.get('simplest') == 'native':
        marker = 'Simplest'
    expected = [marker + '.plugin', observer + '.plugin']
    if 'slotset' in record:
        expected.extend(marker + str(i) + '.plugin' for i in range(1, len(generic_package().catalog_pairs(record))))
    need([b['bundle'] for b in record['bundles']] == expected, 'unexpected bundle inventory')
    need(record['config']['calibration_executable'] == str(HOST) and
         record['config']['calibration_module'] == str(install / (observer + '.plugin') / 'Contents/MacOS' / observer) and
         record['config']['calibration_marker_module'] == str(install / (marker + '.plugin') / 'Contents/MacOS' / marker) and
         record['config']['calibration_marker_sha256'] == record['bundles'][0]['binary_sha256'] and
         record['config']['calibration_control'] == str(base / 'control'), 'prospective scope differs')
    common.private_directory(base); common.private_directory(base / 'control', empty=True)
    need(not install.exists() and not install.is_symlink() and not (base / 'live').exists(), 'replay or occupied destination')
    checks = record['offline_tests']
    if bridge:
        verify_bridge_frames(checks, record['seed'])
    elif not (skeleton or simplest or generic):
        for key, result in oracle.check_adapter(checks.get('adapter', ''), record['seed']).items():
            need(checks.get(key) == result, 'marker offline pixel evidence differs')
    need(record['offline_tests']['frame'].startswith('PASS:21 SDK async frame cases') and
         record['offline_tests']['backend'].startswith('PASS:13 SDK-backend cases') and
         record['offline_tests'].get('request', '').startswith('PASS:14 owned request refusals; 5 owned SDK-acquisition cases;') and
         record['offline_tests']['inert'].startswith('PASS: 3 inert cases'), 'mandatory offline checks missing')
    for item in record['bundles']:
        bundle = base / item['bundle']; need(common.bundle_hashes(bundle) == item['files'], 'candidate bundle changed')
        binary = bundle / 'Contents/MacOS' / bundle.stem
        need(common.sha(binary) == item['binary_sha256'], 'signed executable changed')
        subprocess.run(['codesign', '--verify', '--strict', str(bundle)], check=True, capture_output=True, timeout=30)
        if resource_only and item is record['bundles'][0]:
            exports = subprocess.run(['nm', '-arch', 'arm64', '-gU', str(binary)], check=True,
                                     capture_output=True, text=True, timeout=30).stdout
            need({line.split()[-1] for line in exports.splitlines()} ==
                 {'_EffectMain', '_AEHL_MarkerBuildIdentity', '_AEHL_MarkerStartupState'},
                 'resource-only exported ABI differs')
    verify_sources(record)
    return record, base, install


def verify_sources(record):
    # Current code must match the exact tested/build source; documentation-only follow-up is allowed.
    for name, digest in record['source']['tracked_sha256'].items():
        path = Path(name); need(not path.is_absolute() and '..' not in path.parts, 'invalid source path')
        if path.suffix != '.md':
            need(common.sha(ROOT / path) == digest, 'live controller/source differs from built source')


def run(manifest, digest, execute, queue_mode=False, observation_mode=False):
    need(execute, 'explicit owned-startup execution authority required')
    need(not (queue_mode and observation_mode), 'execution modes are mutually exclusive')
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'wrong execution platform')
    record, base, install = prepare(manifest, digest)
    need(not record.get('reference_queue'), 'reference kit requires RUN_ONCE.command')
    need(not record.get("leased_match") or observation_mode, "leased candidate requires read-only observation")
    need(not record.get('registration_route_discriminator', False) or observation_mode,
         'route discriminator permits read-only observation only')
    need(not processes(), 'AE/aerender already running; preserve user session')
    if queue_mode:
        (base / 'control' / 'queue-output').mkdir(mode=0o700)
    live = base / 'live'; live.mkdir(mode=0o700)
    before = {p.name: (p.lstat().st_ino, p.lstat().st_mtime_ns, p.lstat().st_mode) for p in PLUGIN_ROOT.iterdir()}
    report = {'schema': 'AEHL-STARTUP-LIVE-1', 'build_id': record['build_id'], 'source': record['source']['commit'],
              'scope': 'one owned startup/read-only registry provenance observation' if observation_mode else
                       'one owned startup/apply/script Render Queue control' if queue_mode else
                       'one owned normal startup/public-SDK apply/asynchronous frame', 'result': 'UNKNOWN',
              'installation': 'NOT RUN', 'launch': 'NOT RUN', 'publication': 'NOT SENT', 'cleanup': 'NOT RUN',
              'late_registration': 'NOT RUN', 'private_calls': 'NOT RUN', 'user_authority':
              'user authorized bounded recorded Match decoding and one read-only AE run' if
              observation_mode and record.get('recorded_match') else
              'user authorized the fourteen-step conditional reader/publication packet' if observation_mode else
              'user authorized the ten-step separate control-render packet' if queue_mode else
              'user said делай after the proposed separate controlled AE startup/apply/frame run'}
    child = None; observed = None
    try:
        write(live / 'plugin-entry-baseline.json', json.dumps(before, sort_keys=True).encode())
        install.mkdir(mode=0o700)
        for item in record['bundles']:
            shutil.copytree(base / item['bundle'], install / item['bundle'], symlinks=True)
            need(common.bundle_hashes(install / item['bundle']) == item['files'], 'installed bytes differ')
            subprocess.run(['codesign', '--verify', '--strict', str(install / item['bundle'])],
                           check=True, capture_output=True, timeout=30)
        report['installation'] = 'PASS: exact two unique bundles, no replacement'
        write(live / 'attempt.json', json.dumps(report, indent=2).encode())
        need(not processes() and common.sha_trusted_binary(HOST) == HOST_SHA, 'host changed or a session opened before launch')
        env = {k: v for k, v in os.environ.items() if not k.startswith(('AEHL_', 'AE_HOT_LOADER_'))}
        env['AEHL_STARTUP_CALIBRATION_TOKEN'] = record['token']
        with (live / 'host-stdout.log').open('xb') as stdout, (live / 'host-stderr.log').open('xb') as stderr:
            os.chmod(stdout.name, 0o600); os.chmod(stderr.name, 0o600)
            child = subprocess.Popen([str(HOST)], cwd=live, env=env, stdout=stdout, stderr=stderr, start_new_session=True)
        report['launch'] = 'STARTED'; report['pid'] = child.pid
        stop = time.monotonic() + 180
        control = base / 'control'
        while not (control / 'ready').exists():
            need(child.poll() is None, 'owned host exited before ready')
            need(time.monotonic() < stop, 'startup timed out; preserve unknown host state')
            log_budget(live); time.sleep(0.2)
        observed = common.process_identity(child.pid)
        need(observed['executable'] == str(HOST) and processes() == [child.pid], 'owned host identity/exclusivity differs')
        ready_identity(common.read(control / 'ready', 512), record, observed)
        for item in record['bundles']:
            need(common.bundle_hashes(install / item['bundle']) == item['files'], 'loaded candidate files changed')
        report['owned_process'] = observed; report['launch'] = 'PASS: exact owned PID/birth/executable/ready'
        write(live / 'launch.json', json.dumps({'owned_process': observed, 'build_id': record['build_id']}, indent=2).encode())
        # Independent monotonic operation budget begins before publication and is never reset.
        stop = time.monotonic() + 120
        need(common.process_identity(child.pid) == observed and processes() == [child.pid], 'process changed before publication')
        report['publication'] = 'OUTCOME UNKNOWN'  # before entering atomic publication
        data = request(record, observed, int(time.time()) + 110, queue_mode, observation_mode)
        write(live / 'publication-intent.json', json.dumps({'build_id': record['build_id'],
              'request_sha256': hashlib.sha256(data).hexdigest(), 'outcome': 'UNKNOWN UNTIL JOURNAL'}, indent=2).encode())
        publish(control, data)
        report['publication'] = 'SENT ONCE'
        while not (control / 'result').exists():
            need(child.poll() is None, 'owned host exited during operation')
            need(time.monotonic() < stop, 'operation timed out; no retry or assumed rollback')
            log_budget(live); time.sleep(0.1)
        need(time.monotonic() < stop and common.process_identity(child.pid) == observed, 'late result or changed process')
        raw_result = common.read(control / 'result', 4096)
        report['native_result'] = fields(raw_result, 'AEHL-CAL-RESULT-2')
        if observation_mode:
            observation_complete(record, raw_result) # Refusal takes precedence over absent later samples.
            need(not any((control / leaf).exists() for leaf in ('begin', 'render-started', 'queue-output', 'frame.argb')),
                 'read-only request unexpectedly entered mutation/render')
            comparison = verify_observation(record, raw_result,
                [common.read(control / f'names-{i}', 8192) for i in range(3)])
            if record.get('recorded_match') is True:
                suite = fields(common.read(control / 'suite', 4096), 'AEHL-CAL-SUITE-1')
                need(suite.get('name') == 'AEGP Effect Suite' and suite.get('version') == '5',
                     'recorded Match suite differs')
                comparison['recorded_match'] = match_receipt.verify(record['build_id'],
                    observed['pid'], birth(observed), int(suite['table']),
                    *(common.read(control / leaf,4096) for leaf in
                      ('lookup-key','lookup-begin','lookup-end','lookup-provider')),
                    lease=tuple(common.read(control / leaf,4096) for leaf in ('lease-begin','lease-end'))
                    if record.get('leased_match') else None,
                    selection=(common.read(control/'lookup-selection',4096),record['match_name'].encode())
                    if record.get('selected_match') else None)
                if record.get('snapshot_match'):
                    decoder=load('snapshot_receipt',ROOT/'experiments/match_snapshot/receipt.py')
                    call_common=match_receipt.COMMON
                    begin=match_receipt.fields(common.read(control/'lookup-begin',4096),'AEHL-CAL-MATCH-CALL-1',
                        call_common|{'phase','function_hex','address','attribution','loaded_uuid','mapping_continuity','monotonic_ms'})
                    end=match_receipt.fields(common.read(control/'lookup-end',4096),'AEHL-CAL-MATCH-CALL-1',
                        call_common|{'phase','error','reentry','output_valid','match_hex','monotonic_ms'})
                    comparison['snapshot_match']=decoder.verify(record,
                        *(common.read(control/leaf,32768) for leaf in
                          ('snapshot-open','snapshot-pre','snapshot-post','snapshot-close')),begin,end,
                        selected=match_receipt.verify_selection(common.read(control/'lookup-selection',4096),
                            record['match_name'].encode(),
                            match_receipt.fields(common.read(control/'lookup-key',4096),'AEHL-CAL-MATCH-KEY-1',
                                {'build','pid','birth','table','input','key','error','monotonic_ms'}),begin,end)
                        if record.get('selected_match') else None)
            if record.get('resource_only_marker', False):
                comparison['marker_witness'] = verify_resource_only_marker(record,
                    common.read(control / 'marker-startup', 8192))
        elif queue_mode:
            need(report['native_result'].get('status') == 'LISTED_APPLIED_QUEUE_EXPORTED',
                 'queue control refused/incomplete; no exported pixels accepted')
            output = control / 'queue-output'; common.private_directory(output)
            files = list(output.iterdir())
            need(len(files) == 1 and files[0].name.startswith('control') and files[0].suffix == '.png',
                 'expected exactly one owned PNG output')
            comparison = verify_queue(record, raw_result, common.read(control / 'queue-metadata', 4096),
                common.read(control / 'queue-result', 4096), common.read(files[0], png.MAX_FILE))
        else:
            native_complete(record, raw_result)  # refuse before opening nonexistent frame files
            comparison = verify_capture(record, raw_result,
                common.read(control / 'frame-metadata', 4096), common.read(control / 'frame.argb', 64 * 48 * 4))
        need(time.monotonic() < stop, 'verification exceeded original operation budget')
        report.update(comparison); report['result'] = 'PASS'
        report['host_provenance'] = 'OWNED AE READ-ONLY STARTUP' if observation_mode else \
            'OWNED AE STARTUP/APPLY/SCRIPT RENDER QUEUE' if queue_mode else 'OWNED AE SDK STARTUP/APPLY/ASYNC FRAME'
    except Exception as error:
        report['result'] = 'FAIL_OR_UNKNOWN'; report['reason'] = str(error)
    finally:
        # SIGTERM can enter AE crash handling; never use it as a normal quit.
        # A live owned host is preserved for manual closure, even with fresh proof.
        try:
            control = base / 'control'
            report['cleanup'] = preserve_owned_host(child, control, record, observed)
        except Exception as error:
            report['cleanup'] = 'BLOCKED_OR_UNKNOWN: ' + str(error)
        # An exit/proof failure must not skip independent installation checks.
        try:
            if not processes() and install.exists():
                need(set(p.name for p in install.iterdir()) == {b['bundle'] for b in record['bundles']}, 'installation scope changed')
                for item in record['bundles']:
                    need(common.bundle_hashes(install / item['bundle']) == item['files'], 'retirement bytes changed')
                shutil.move(str(install), str(live / 'retired-installation'))
                report['installation_retirement'] = 'OWNED UNIQUE DIRECTORY RETAINED OUTSIDE PLUGIN DISCOVERY'
            after = {p.name: (p.lstat().st_ino, p.lstat().st_mtime_ns, p.lstat().st_mode)
                     for p in PLUGIN_ROOT.iterdir() if p != install}
            need(after == before, 'original plugin entries changed; no further cleanup')
            report['other_plugin_entries'] = 'UNCHANGED'
        except Exception as error:
            report['installation_cleanup'] = 'BLOCKED_OR_UNKNOWN: ' + str(error)
        write(live / 'result.json', json.dumps(report, indent=2).encode())
    print(json.dumps({'result': report['result'], 'cleanup': report['cleanup'], 'report': str(live / 'result.json')}))
    # A frame PASS is separate from manual closure and its supplemental receipt.
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True); parser.add_argument('--sha256', required=True)
    parser.add_argument('--execute-owned-startup', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--control-render-queue', action='store_true', help='separate one-frame PNG control; never invokes async receipt capture')
    mode.add_argument('--observe-registry', action='store_true', help='read-only startup enumeration/provider metadata; no Apply or render')
    args = parser.parse_args()
    return run(args.manifest.resolve(strict=True), args.sha256, args.execute_owned_startup,
               args.control_render_queue, args.observe_registry)


if __name__ == '__main__':
    raise SystemExit(main())
