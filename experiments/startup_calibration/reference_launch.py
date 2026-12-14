"""Supervise isolated references. No AE operation at import or packaging time."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'binding_probe')]
import run_once as ops
import reference
from reference import live, need, job_states, evidence

BRIEFING = """Программа временно установит маркер и наблюдатель, затем запустит After Effects 2025.
В новом пустом проекте программа создаст одну композицию и выполнит три задания Render Queue.
Не открывайте файлы и не меняйте проект. Дождитесь сообщения о проверке.
Штатно закройте только тестовый AE. При сомнении ничего не закрывайте."""


def package(out, record, digest):
    """The command pins the Python helpers before any import. Preserve this clean checkout."""
    stage = out / 'pair'
    stage.mkdir(mode=0o700)
    for item in record['bundles']:
        shutil.copytree(out / item['bundle'], stage / item['bundle'])
    scripts = ['startup_calibration/' + name + '.py' for name in
               ('reference_launch', 'reference', 'run', 'png_frame', 'oracle', 'identity', 'match_receipt')]
    scripts += ['binding_probe/run_once.py', 'binding_probe/verify.py', 'binding_probe/preflight.py',
                'ordinary_discovery/run_no_scan_directory_probe.py']
    if 'skeleton' in record:
        scripts.append('marker_bridge/skeleton.py')
    if 'generic' in record:
        scripts += ['marker_bridge/generic.py', 'marker_bridge/discovery.py',
                    'marker_bridge/classes.py', 'marker_bridge/GenericClassRules.def',
                    'marker_bridge/GenericClassDefaults.json']
    if 'scene_pair' in record:
        scripts += ['marker_bridge/scene_pair.py', 'startup_calibration/paired_launch.py']
    if 'scene_profile' in record or 'slotset' in record or 'scene_pair' in record:
        scripts.append('startup_calibration/scene_oracle.py')
    if record.get('generic_project'):
        scripts.append('startup_calibration/project_panel.py')
    if record.get('generic') == 'universal':
        scripts.append('startup_calibration/native_baseline.py')
    if record.get('compatibility') == 'native-motion':
        scripts += ['marker_bridge/discovery.py', 'marker_bridge/generic.py']
    if 'simplest' in record or record.get('generic') == 'opacity':
        scripts.append('marker_bridge/simplest.py')
    pins = ''.join(f'{record["source"]["tracked_sha256"]["experiments/" + name]}  experiments/{name}\n'
                   for name in scripts)
    command = out / 'RUN_ONCE.command'
    with command.open('x') as stream:
        stream.write('#!/bin/zsh -f\nset -eu\ncd -- ' + shlex.quote(str(live.ROOT)) +
                     "\n/usr/bin/shasum -a 256 -c <<'PINS'\n" + pins + 'PINS\nexec ' +
                     shlex.quote(sys.executable) + ' -IBS experiments/startup_calibration/reference_launch.py ' +
                     shlex.quote(str(out)) + ' ' + digest + ' "$@"\n')
    command.chmod(0o700)
    print('command_sha256=' + ops.sha(command))


def project_binding(session, restart):
    # Enumeration, loading our verified code, and AE calling registration are separate facts.
    try:
        bridge = session['project_bridge']
        owner = session['owned_process']
        if (bridge['build'] != session['build'] or bridge['pid'] != str(owner['pid'])
                or bridge['birth'] != str(live.birth(owner)) or bridge['key'] != str(session['installed_key'])
                or not re.fullmatch('[0-9a-f]{64}', bridge['sha256'])):
            return False
        observed = session['registration'] == 'PASS' and session['registration_callback'] == 'OBSERVED'
        if bridge['mode'] == 'RESIDENT':
            return observed
        return (restart and bridge['mode'] == 'LOADED' and (observed or (
            session['registration'] == 'LISTED' and session['registration_callback'] == 'NOT_OBSERVED')))
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


def completed_project(session, application):
    return (isinstance(session, dict) and project_binding(session, application == 'RESTORED')
            and session.get('application') == application and session.get('registration_scope') == 'BRIDGE_ONLY'
            and type(session.get('exit_code')) is int and session['exit_code'] == 0
            and session.get('absence') is True and 'error' not in session
            and isinstance(session.get('frames'), dict) and session['frames'].get('pixel_status') == 'PASS'
            and isinstance(session.get('project_sha256'), str)
            and re.fullmatch('[0-9a-f]{64}', session['project_sha256']) is not None
            and session['project_sha256'] != '0' * 64)


def new_process(first, second):
    return (first['executable'] == second['executable'] and first['pid'] != second['pid']
            and live.birth(second) > live.birth(first) > 0)


def project_status(report):
    try:
        first, second = report['project_sessions']
        return (completed_project(first, 'PASS') and completed_project(second, 'RESTORED')
                and first['build'] == second['build']
                and first['project_bridge']['sha256'] == second['project_bridge']['sha256']
                and first['project_sha256'] == second['project_sha256']
                and new_process(first['owned_process'], second['owned_process'])
                and report.get('missing_guest') == 'REFUSED')
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


TEMPORAL_STATES = {'OFF_A', 'OFF_B', 'A', 'B', 'CHANGE', 'RESTORE'}
UNIVERSAL_PINS = ('generic_engine_sha256', 'slot_sha256', 'observer_sha256', 'pipl_sha256')


def different_guests(first, second):
    return (first['sha256'] != second['sha256'] and
            (first['flags'], first['flags2']) != (second['flags'], second['flags2']))


def temporal_jobs(frames):
    profile = frames.get('scene_profile')
    if profile is None:
        return 'scene_profile' not in frames and set(frames.get('jobs', {})) == TEMPORAL_STATES
    return profile in ('retime', 'glow') and set(frames.get('jobs', {})) == set(job_states(
        dict(scene_profile=profile, compatibility='native-motion')))


def slot_pins(record):
    return [{key: row[key] for key in ('flags', 'flags2', 'match', 'sha256', 'pipl_sha256')}
            for row in record['slotset']]


def selected_slot(session):
    index, slots = session['generic_slot_index'], session['slot_pins']
    guest = session['generic_guest']
    kit = generic_package()
    profiles = kit.catalog_pairs(session)
    return (type(index) is int and index == kit.slot_index(guest['flags'], guest['flags2'], session)
            and len(slots) == len(profiles)
            and all((row['flags'], row['flags2']) == pair for row, pair in zip(slots, profiles))
            and all(len({row[key] for row in slots}) == len(slots) for key in ('match', 'sha256', 'pipl_sha256'))
            and slots[index]['sha256'] == session['slot_sha256']
            and slots[index]['pipl_sha256'] == session['pipl_sha256'])


def universal_complete(session):
    frames = session['frames']
    return (session['registration_scope'] == 'BRIDGE_ONLY' and session['registration'] == 'PASS'
            and session['generic_scene'] == 'universal' and session['generic_runtime'] is True
            and session['selection'] in ('MANUAL', 'DIAGNOSTIC')
            and session['application'] == 'PASS' and frames['pixel_status'] == 'PASS'
            and frames['scope'] == 'BRIDGE_TEMPORAL' and frames['native_comparison'] == 'PASS'
            and frames['native_report_sha256'] == session['native_reference_sha256']
            and temporal_jobs(frames)
            and (selected_slot(session) if 'scene_profile' in frames else
                 not {'slot_pins', 'generic_slot_index'}.intersection(session))
            and all(re.fullmatch('[0-9a-f]{64}', session[key]) for key in (*UNIVERSAL_PINS, 'native_reference_sha256'))
            and type(session['exit_code']) is int and session['exit_code'] == 0
            and session['absence'] is True and 'error' not in session)


def universal_status(report):
    try:
        first, second = report['universal_sessions']
        return (report['archive_verified'] is True and universal_complete(first) and universal_complete(second)
                and first['build'] == second['build'] == report['build'] and first['selection'] == second['selection']
                and ((first['slot_pins'] == second['slot_pins']
                      and first['generic_slot_index'] != second['generic_slot_index']
                      and {first['frames']['scene_profile'], second['frames']['scene_profile']} == {'glow', 'retime'}
                      and all(first[k] == second[k] for k in ('generic_engine_sha256', 'observer_sha256')))
                     if 'slot_pins' in first or 'slot_pins' in second
                     else all(first[k] == second[k] for k in UNIVERSAL_PINS))
                and first['native_reference_sha256'] != second['native_reference_sha256']
                and different_guests(first['generic_guest'], second['generic_guest'])
                and new_process(first['owned_process'], second['owned_process']))
    except (TypeError, KeyError, ValueError):
        return False


def archive_universal(first):
    """Preserve both the first receipt tree and the exact private copy without reusing either."""
    ops.check_absent()
    control, root = ops.OUT / 'control', ops.OUT / 'private'
    stage = ops.OUT / 'generic-stage'
    ops.private_directory(stage, empty=True)
    kit = generic_package()
    spec = first['generic_guest']
    bundle = root / Path(first['generic_source']).name
    need(str(bundle) == spec['bundle'] and set(root.iterdir()) == {bundle}
         and kit.inventory(bundle) == first['generic_inventory'] and kit.selection(bundle, root) == spec,
         'Изменилась первая копия эффекта')
    # The empty staging folder becomes the archive, keeping the private root inode unchanged.
    ops.transfer(bundle, stage / bundle.name, ops.fingerprint(bundle))
    destination = ops.OUT / 'first-private'
    archive = ops.OUT / 'first-control'
    pins = {'first-control': ops.fingerprint(control), 'first-private': ops.fingerprint(stage)}
    ops.transfer(stage, destination, pins['first-private'])
    ops.transfer(control, archive, pins['first-control'])
    control.mkdir(mode=0o700)
    need(kit.inventory(destination / bundle.name) == first['generic_inventory']
         and kit.selection(destination / bundle.name, root) == spec, 'Изменился архив эффекта')
    return pins


def run_universal(report, first, second, references):
    record = manifest()
    need(record.get('generic') == 'universal' and record.get('generic_runtime') is True
         and len(references) == 2 and references[0][1] != references[1][1], 'Нужны два разных эталона')
    sessions = report['universal_sessions'] = []
    for index, source in enumerate((first, second)):
        prior = sessions[0] if index else None
        ops.check_absent()
        ops.installed()
        ops.environment(staged=True)
        live.verify_sources(record)
        verify_pair(ops.MEDIA / ops.BUNDLE)
        need(record == manifest(), 'Манифест изменился')
        session = dict(build=record['run_id'])
        sessions.append(session)
        print('Сеанс', index + 1, 'из 2.', flush=True)
        selection = {'runtime_bundle' if record['generic_auto'] else 'runtime_folder': source}
        run_host(session, **selection, prior=prior, native_reference=references[index])
        need(universal_complete(session), 'Эталон или результат сеанса не подтверждён')
        if not index:
            pins = archive_universal(session)
    ops.check_absent()
    need(all(ops.fingerprint(ops.OUT / name) == pin for name, pin in pins.items()),
         'Изменился архив первого сеанса')
    report.update(archive_verified=True, archive_pins=pins)
    need(universal_status(report), 'Проверка общего комплекта не пройдена')
    report.update(exit_code=0, absence=True)


DIAGNOSTIC = 'DIAGNOSTIC_VISIBLE_CROSS'


def final_status(report):
    diagnostic = False
    if 'pick_render' in report:
        success = pick_status(report)
    elif 'scene_pair' in report:
        diagnostic = pair_status(report, diagnostic=True)
        success = diagnostic or pair_status(report)
    elif 'panel' in report:
        panel = report.get('panel')
        success = (isinstance(panel, dict) and isinstance(panel.get('applied'), dict)
                   and panel['applied'].get('comp_id') == '1' and panel['applied'].get('layer_id') in ('15', '17')
                   and panel.get('callback') in ('OBSERVED', 'NOT_OBSERVED')
                   and set(panel.get('registry', {})) == {'before', 'connected', 'after'}
                   and panel['applied'].get('sha256') == panel.get('guest', {}).get('sha256')
                   and re.fullmatch('[a-f0-9]{64}', panel['applied'].get('sha256', ''))
                   and report.get('selection') == 'MANUAL' and report.get('registration_scope') == 'BRIDGE_ONLY'
                   and report.get('application') == 'APPLY_ONLY' and report.get('render') == 'NOT_RUN'
                   and 'frames' not in report and 'generic' not in report
                   and 'generic_engine_sha256' not in report and 'project_sessions' not in report
                   and 'universal_sessions' not in report)
    elif 'universal_sessions' in report:
        success = universal_status(report)
    elif 'project_sessions' in report:
        success = project_status(report)
    elif 'simplest_absence' in report:
        success = (report.get('application') == report.get('render') == 'NOT_RUN' and 'frames' not in report
                   and report.get('registration_scope') == 'BRIDGE_ONLY'
                   and isinstance(report['simplest_absence'], dict)
                   and report['simplest_absence'].get('status') == 'PASS')
    else:
        success = (report.get('application') == 'PASS' and isinstance(report.get('frames'), dict)
                   and report['frames'].get('pixel_status') == 'PASS')
    if 'generic' in report or 'generic_engine_sha256' in report:
        success = (success and report.get('registration_scope') == 'BRIDGE_ONLY'
                   and report.get('selection') in ('DIAGNOSTIC', 'MANUAL')
                   and isinstance(report.get('generic'), dict) and 'after' in report['generic']
                   and re.fullmatch('[a-f0-9]{64}', report.get('generic_engine_sha256', ''))
                   and (report.get('pick_render') is True or report['frames'].get('native_comparison') == 'PASS'))
    elif 'motion' in report or report.get('compatibility') == 'native-motion':
        success = (success and report.get('compatibility') == 'native-motion'
                   and report.get('registration_scope') == 'NATIVE' and report.get('license') == 'UNKNOWN'
                   and isinstance(report.get('motion'), dict) and set(report['motion']) == {'before', 'after', 'saved'}
                   and report['frames'].get('scope') == 'NATIVE_TEMPORAL'
                   and temporal_jobs(report['frames']))
    elif 'rsmb' in report or 'bridge_refusal' in report or report.get('compatibility') == 'rsmb':
        success = (success and report.get('compatibility') == 'rsmb'
                   and report.get('registration_scope') == 'NATIVE' and report.get('license') == 'UNKNOWN'
                   and report.get('bridge_refusal') == 'PIPL_RSMB_REFUSAL=PASS'
                   and isinstance(report.get('rsmb'), dict) and set(report['rsmb']) == {'before', 'after', 'saved'}
                   and set(report['frames'].get('jobs', {})) == {'OFF_A', 'OFF_B', 'A', 'B'})
    elif 'compatibility' in report:
        success = (success and report['compatibility'] == 'pipl' and report.get('registration_scope') == 'BRIDGE_ONLY'
                   and report.get('bridge') and set(report['frames'].get('jobs', {})) == {'A', 'B', 'OFF'})
    if 'isolated_glow' in report and 'scene_pair' not in report:
        success = success and isolated_status(report)
    if 'hot' in report:
        success = (success and report.get('hot_refusals') == dict(replaced='REFUSED', incompatible='REFUSED')
                   and report.get('registration_scope') == 'BRIDGE_ONLY' and report.get('hot_restored') is True)
    if (success and ('project_sessions' in report or 'universal_sessions' in report or report.get('registration') == 'PASS')
            and type(report.get('exit_code')) is int and report['exit_code'] == 0
            and report.get('absence') is True and report.get('cleanup') == 'RESTORED'
            and report.get('recovery_only') is False and 'error' not in report and 'cleanup_error' not in report):
        return DIAGNOSTIC if diagnostic else 'PASS'
    return 'NOT_VERIFIED'


def generic_package():
    return live.load('generic_kit', live.ROOT / 'experiments/marker_bridge/generic.py')


def compatibility_mode(record):
    if 'class_catalog' in record:
        need(record.get('pick_render') is True, 'Набор классов разрешён только для выбора с рендером')
    if 'pick_render' in record:
        need(record['pick_render'] is True and record.get('generic_auto') is False and 'slotset' in record
             and record.get('generic') == 'universal'
             and not {'scene_pair', 'isolated_glow', 'generic_project', 'native_baselines'}.intersection(record),
             'Нужна сборка для ручного выбора с рендером')
    if 'isolated_glow' in record:
        need(record['isolated_glow'] is True and record.get('scene_pair', True) is True
             and record.get('generic_auto') is True and 'slotset' in record and record.get('generic') == 'universal',
             'Неверный профиль изоляции')
    if 'generic_project' in record:
        need(record['generic_project'] is True and record.get('generic') == 'universal'
             and record.get('generic_auto') is False and 'native_baselines' not in record
             and record['offline_tests']['generic_project_host'] == 'GENERIC_PROJECT_HOST=PASS\n',
             'Неверная сборка панели')
    if 'generic_runtime' in record:
        need(record['generic_runtime'] is True and 'generic' in record, 'Неверный режим выбора')
    if record.get('generic') == 'universal':
        need(record.get('generic_runtime') is True, 'Нужен выбор после запуска')
    if 'generic' in record or 'generic_guest' in record:
        need(record.get('generic') in ('motion', 'opacity', 'universal') and ('generic_guest' in record or record.get('generic_runtime'))
             and not {'rsmb_guest', 'compatibility', 'bridge_marker', 'simplest', 'skeleton'}.intersection(record),
             'Неверный профиль универсального моста')
    if 'compatibility' not in record:
        need(not {'rsmb_guest', 'motion_guest'}.intersection(record), 'Не указан режим проверки движения')
        return None
    mode = record['compatibility']
    need(mode in ('pipl', 'rsmb', 'native-motion') and ('motion_guest' in record) == (mode == 'native-motion')
         and 'simplest' not in record and 'skeleton' not in record
         and ('bridge_marker' in record) == (mode == 'pipl') and ('rsmb_guest' in record) == (mode == 'rsmb'),
         'Неверное сочетание профилей совместимости')
    return mode


def manifest():
    path = ops.OUT / 'manifest.json'
    ops.private_directory(ops.OUT)
    need(ops.sha(path) == ops.MANIFEST_SHA, 'Изменился манифест')
    record = json.loads(ops.read(path), object_pairs_hook=ops.unique)
    compatibility_mode(record)
    version = 557057 if record.get('skeleton') == 'native' else 0x8001
    if record.get('generic') == 'universal':
        need(record['offline_tests']['generic_capability_matrix'] == 'GENERIC_CAPABILITY_MATRIX=PASS\n',
             'Не подтверждена проверка совместимости слота')
    if 'simplest' in record:
        need(record['simplest'] in ('native', 'bridge', 'absence', 'hot', 'project') and 'skeleton' not in record and 'bridge_marker' not in record,
             'Неверный режим Simplest')
        version = live.SIMPLEST_VERSION if record['simplest'] == 'native' else 0x8001
    need(record.get('reference_queue') is True and re.fullmatch('[0-9a-f]{32}', record['run_id'])
         and record['marker_version'] == version
         and not any(record.get(k) for k in
         ('resource_only_marker', 'registration_route_discriminator', 'leased_match', 'trace_identity',
          'guarded_idle', 'snapshot_match', 'terminal_reader')), 'Неизвестная сборка')
    return record


def verify_pair(folder, installed=False, bound=None):
    record = manifest()
    if bound is not None:
        need(installed and record.get('generic_runtime') and bound.get('generic_runtime')
             and record['build_id'] == bound['build_id'] and record['bundles'] == bound['bundles'],
             'Другой сеанс выбора')
        live.verify_generic(bound, ops.OUT, installed=True)
    elif 'generic' in record:
        live.verify_generic(record, ops.OUT, installed=installed)
    if 'bridge_marker' in record:
        live.verify_guest(record, ops.OUT)
    if 'skeleton' in record:
        live.verify_skeleton(record, ops.OUT)
    ops.private_directory(folder)
    need(set(folder.iterdir()) == {folder / b['bundle'] for b in record['bundles']}, 'Изменился состав пары')
    if 'simplest' in record:
        live.verify_simplest(record, ops.OUT, installed=installed)
        kit = live.simplest_package()
        if record['simplest'] == 'native':
            kit.verify_bundle(folder / kit.BUNDLE)
        else:
            need(not os.path.lexists(folder / kit.BUNDLE), 'Simplest не должен входить в устанавливаемую пару')
    for item in record['bundles']:
        bundle = folder / item['bundle']
        need(live.common.bundle_hashes(bundle) == item['files'], 'Изменился модуль')
        ops.signed(bundle)


def bind(out, digest):
    ops.OUT, ops.MANIFEST_SHA = out, digest
    ops.BUILD = manifest()['run_id']
    ops.WORK = Path.home() / 'Library/Application Support' / ('AEHL-reference-' + ops.BUILD)
    ops.BUNDLE = 'AEHLStartupCalibration-' + ops.BUILD[:12]
    ops.copies = lambda: {ops.MEDIA / ops.BUNDLE: out / 'pair'}
    ops.artifact = lambda: verify_pair(out / 'pair')
    ops.run_host = run_project if manifest().get('simplest') == 'project' else run_host


def configure(out, digest):
    bind(out, digest)
    original = ops.prepare

    def prepare():
        pins = original()
        record, _, install = live.prepare(out / 'manifest.json', digest)
        need(record == manifest() and install == ops.MEDIA / ops.BUNDLE, 'Другой путь установки')
        if record.get('simplest') in ('bridge', 'hot'):
            live.simplest_package().native_frames(record['sdk_files'], reference)
        return pins
    ops.prepare = prepare
    if manifest().get('simplest') == 'hot':
        recover_originals = ops.recover

        def recover():
            recover_originals()
            ops.check_absent()
            live.simplest_package().restore_hot(manifest(), out, ops.rename_exclusive)
        ops.recover = recover


def signed32(value):
    return bool(re.fullmatch(r'0|-?[1-9][0-9]{0,9}', value)) and -(2**31) <= int(value) < 2**31


def render_diagnostic(record, control, key):
    """Optional last callback, never a substitute for successful queue evidence."""
    if record.get('simplest') not in ('bridge', 'hot'):
        return ''
    stages = ('NotCalled', 'Busy', 'Disconnected', 'OutData', 'InData', 'Iterate', 'AppId', 'ParamCount',
              'Params', 'Output', 'InputType', 'SliderType', 'Origin', 'Extent', 'Opacity',
              'InputWorld', 'OutputWorld', 'Overlap', 'Services', 'InputFormat', 'OutputFormat',
              'NewWorld', 'ScratchWorld', 'ScratchOverlap', 'ScratchFormat', 'Guest', 'Dispose',
              'Release', 'Exception', 'Published')
    numbers = ('error', 'detail', 'calls', 'completed', 'params', 'input_type', 'slider_type', 'input_flags',
               'output_flags', 'scratch_flags', 'left', 'top', 'right', 'bottom')
    try:
        state = None
        for job in job_states(record):
            path = control / ('started-' + job)
            if not os.path.lexists(path):
                break
            if ops.read(path, 64) != (record['run_id'] + '-' + job + '\n').encode():
                return ''
            state = job
        if not state:
            return ''
        detail = live.fields(ops.read(control / ('diagnostic-' + state), 1024), 'AEHL-SIMPLEST-RENDER-1')
        if (set(detail) != {'build', 'key', 'state', 'stage', *numbers}
                or detail['build'] != record['build_id'] or detail['key'] != key or detail['state'] != state
                or detail['stage'] not in stages or not all(signed32(detail[name]) for name in numbers)
                or not 0 <= int(detail['completed']) <= int(detail['calls'])):
            return ''
        return (' last_render={state} render_stage={stage} error={error} detail={detail}'
                ' calls={calls} completed={completed}').format(**detail)
    except (OSError, ValueError, RuntimeError):
        return ''


def refusal_message(record, control):
    """Only expose fixed queue tokens and bounded numeric observations."""
    stages = ('scope', 'gain', 'disable', 'queue-add', 'settings', 'templates', 'before-render',
              'render', 'after-render', 'remove', 'after-remove')
    reasons = ('deadline', 'gain', 'project', 'revision', 'queue', 'items', 'fixture', 'effect', 'solid',
               'transform', 'output-not-empty', 'template-count', 'template-name', 'template-settings',
               'template-budget', 'png-template-unavailable', 'settings-readback', 'output-changed',
               'not-done', 'queue-changed', 'script-exception')
    if 'simplest' in record:
        stages += ('scene', 'opacity')
        reasons += ('opacity',)
    base = {'status', 'stage', 'reason', 'inventory_complete', 'templates', 'selected_template'}
    trace = ('revision_before', 'revision_pre_render', 'revision_post_render', 'revision_post_remove')
    invalid = 'Некорректный ответ очереди'
    for state in job_states(record):
        need(ops.read(control / ('started-' + state), 64) == (record['run_id'] + '-' + state + '\n').encode(),
             'Другая заявка очереди')
        queue = live.fields(ops.read(control / ('response-' + state), 4095), 'AEHL-CAL-QUEUE-1')
        if queue.get('status') == 'DONE':
            need(queue.get('state') == state, invalid)
            continue
        stage, reason = queue.get('stage'), queue.get('reason')
        need(queue.get('status') == 'REFUSED' and stage in stages and reason in reasons and
             queue.get('inventory_complete') in ('YES', 'NO'), invalid)
        message = f'REFUSED {state} stage={stage} reason={reason}'
        if set(queue) == base:  # Earlier observers did not emit revision observations.
            return message
        if (record.get('simplest') in ('bridge', 'hot') and reason == 'script-exception'
                and set(queue) == base.union({'script_error', 'script_line'})):
            for field in ('script_error', 'script_line'):
                need(queue[field] == 'UNAVAILABLE' or signed32(queue[field]), invalid)
                message += f' {field}={queue[field]}'
            return message
        need(reason == 'revision' and set(queue) == base.union(trace), invalid)
        for key in trace:
            value = queue[key]
            need((key != 'revision_before' and value in ('INVALID', 'NOT_READ')) or
                 (re.fullmatch('[1-9][0-9]{0,15}', value) and int(value) < 2**53), invalid)
            message += f' {key}={value}'
        return message
    raise ValueError('Очередь не подтвердила завершение')


def generic_failure(record, control, result):
    """Expose only bounded stage labels and numbers from the same diagnostic build."""
    stage = result.get('stage', '')
    message = 'Остановка универсального моста, этап ' + (
        stage if re.fullmatch('[a-zA-Z0-9_-]{1,96}', stage) else 'UNKNOWN')
    for leaf, schema, fields in (
            ('generic-failure', 'AEHL-GENERIC-FAILURE-1', ('phase', 'global', 'parameters', 'sequences',
                'renders', 'pre_renders', 'smart_renders', 'failures', 'error', 'command', 'query_enter',
                'query_exit', 'pre_enter', 'pre_exit', 'query_error', 'pre_error', 'dispatch_error')),
            ('marker-startup', 'AEHL-CAL-MARKER-STARTUP-1', ('global_setup_calls', 'parameter_setup_calls'))):
        try:
            info = live.fields(ops.read(control / leaf, 4096), schema)
            if info.get('build') != record['build_id']:
                continue
            for key in fields:
                if re.fullmatch('-?[0-9]{1,20}', info.get(key, '')):
                    message += ' ' + key + '=' + info[key]
            if info.get('dispatch_stage') in ('NONE', 'QUERY_ENTER', 'QUERY_EXIT', 'PRE_ENTER', 'PRE_EXIT'):
                message += ' dispatch_stage=' + info['dispatch_stage']
        except (OSError, ValueError, RuntimeError):
            pass
    for state in job_states(record):
        try:
            reply = live.fields(ops.read(control / ('response-' + state), 4096), 'AEHL-CAL-QUEUE-1')
        except (OSError, ValueError, RuntimeError):
            continue
        if reply.get('status') != 'REFUSED' or reply.get('stage') != 'render':
            continue
        reason = reply.get('reason')
        if reason not in ('queue-render-exception', 'script-exception'):
            continue
        message += ' job=' + state + ' reason=' + reason
        for key, pattern in (
                ('error_line', r'NA|[1-9][0-9]{0,6}'),
                ('error_name', 'Error|TypeError|RangeError|ReferenceError|SyntaxError|NA'),
                ('error_reason', 'CANCELLED|MEMORY|OUTPUT|SETTINGS|RENDER|UNKNOWN'),
                ('error_ae_code', r'NA|[0-9]{1,5}::[0-9]{1,5}')):
            if re.fullmatch(pattern, reply.get(key, '')):
                message += ' ' + key + '=' + reply[key]
        number = reply.get('error_number', '')
        if number == 'NA' or signed32(number):
            message += ' error_number=' + number
        break
    return message


def verify_cleanup(record, control, observed):
    raw = ops.read(control / 'result', 4096)
    result = live.fields(raw, 'AEHL-CAL-RESULT-2')
    need(result.get('build') == record['build_id'], 'Другая сборка наблюдателя')
    if 'generic' in record and (result.get('status') != 'LISTED_APPLIED_QUEUE_EXPORTED'
                                or result.get('cleanup_safe') != 'YES'):
        raise ValueError(generic_failure(record, control, result))
    # The observer short-circuits CleanupSafe when QueueControl fails.
    if result.get('cleanup_safe') == 'NO':
        key = result.get('key', '')
        need(re.fullmatch('[1-9][0-9]{0,9}', key) and int(key) < 2**31 and
             result == dict(build=record['build_id'], status='PARTIAL_UNKNOWN', stage='queue-control',
                            key=key, cleanup='PASS', cleanup_safe='NO', render='NOT_RUN_OR_UNKNOWN'),
             'Наблюдатель не подтвердил безопасное завершение')
        try:
            if record.get('simplest') in ('bridge', 'hot') and os.path.lexists(control / 'simplest-refusal'):
                detail = live.fields(ops.read(control / 'simplest-refusal', 512), 'AEHL-SIMPLEST-REFUSAL-1')
                need(set(detail) == {'build', 'key', 'phase', 'reason', 'code'}
                     and detail['build'] == record['build_id'] and detail['key'] == key
                     and detail['phase'] in ('BEFORE_SAVE', 'SAVE', 'AFTER_SAVE', 'BLANK',
                                             'OPEN', 'AFTER_OPEN', 'REOPEN_RENDER', 'QUEUE',
                                             'CALIBRATION', 'APPLY', 'A', 'B', 'REOPEN', 'OFF')
                     and re.fullmatch('[a-z][a-z-]{0,31}', detail['reason'])
                     and signed32(detail['code']), 'Неверный ответ наблюдателя')
                message = 'REFUSED Simplest phase={phase} reason={reason} code={code}'.format(**detail)
                if detail['phase'] == 'QUEUE':
                    try:
                        message += ' ' + refusal_message(record, control)
                    except (OSError, ValueError, RuntimeError):
                        pass  # A failed script may not have produced a receipt.
            else:
                message = refusal_message(record, control)
        except (OSError, ValueError, RuntimeError):
            raise ValueError('Очередь не подтвердила завершение') from None
        raise ValueError(message + render_diagnostic(record, control, key))
    cleanup = control / 'cleanup-safe'
    live.cleanup_proof(ops.read(cleanup, 1024), record, observed, time.time() - cleanup.stat().st_mtime, raw)


def queue_request(record, observed, deadline):
    profile = compatibility_mode(record)
    if record.get('pick_render'):
        mode = b' OWNED-GENERIC-PICK-RENDER '
    elif 'generic' in record:
        mode = (' OWNED-GENERIC-' + record.get('scene_profile', record['generic']).upper() + ' ').encode('ascii')
    elif profile == 'native-motion':
        mode = (' OWNED-NATIVE-' + record.get('scene_profile', 'motion').upper() + ' ').encode('ascii')
    elif profile:
        mode = b' OWNED-PIPL-BRIDGE ' if profile == 'pipl' else b' OWNED-RSMB-MOTION '
    elif 'simplest' in record:
        need(record['simplest'] in ('native', 'bridge', 'absence', 'hot') and 'skeleton' not in record and 'bridge_marker' not in record,
             'Неверный режим Simplest')
        if record['simplest'] == 'absence':
            return live.request(record, observed, deadline, observation_mode=True).replace(
                b' OWNED-STARTUP-REGISTRY-OBSERVATION ', b' OWNED-SIMPLEST-ABSENCE ')
        mode = (' OWNED-SIMPLEST-' + record['simplest'].upper() + ' ').encode('ascii')
    elif 'skeleton' in record:
        mode = {'native': b' OWNED-GAIN-NATIVE ', 'bridge': b' OWNED-GAIN-BRIDGE '}[record['skeleton']]
    else:
        mode = b' OWNED-BRIDGE-QUEUE ' if 'bridge_marker' in record else b' OWNED-REFERENCE-QUEUE '
    return live.request(record, observed, deadline, queue_mode=True).replace(b' OWNED-STARTUP-QUEUE-CONTROL ', mode)


def hot_request(record, request, action):
    kit = live.simplest_package()
    need(action in ('INSTALLED', 'CONNECT') and request.count(b' OWNED-SIMPLEST-HOT ') == 1
         and request.endswith(b'\n'), 'Неверный запрос Simplest')
    pin = record['simplest_source'][kit.BINARY]
    suffix = f" {pin['dev']} {pin['ino']} {kit.FILES[kit.BINARY]}\n".encode('ascii')
    return request[:-1].replace(b' OWNED-SIMPLEST-HOT ', f' OWNED-SIMPLEST-{action} '.encode('ascii')) + suffix


def hot_refusals(record, control, create):
    kit = live.simplest_package()
    original = ops.OUT / 'private' / kit.BUNDLE
    replacement = ops.OUT / 'replacement' / kit.BUNDLE
    incompatible = ops.OUT / 'incompatible' / kit.BUNDLE
    if create:
        replacement.parent.mkdir(mode=0o700)
        shutil.copytree(original, replacement)
        # Same outer name, different signed effect. Never stage either control under private.
        incompatible.parent.mkdir(mode=0o700)
        shutil.copytree(ops.OUT / 'pair' / record['bundles'][0]['bundle'], incompatible)
    pins = kit.hot_identity(replacement)
    need(pins[kit.BINARY] != record['simplest_source'][kit.BINARY], 'Копия должна иметь другой inode')
    need(live.common.bundle_hashes(incompatible) == record['bundles'][0]['files'], 'Изменился контрольный эффект')
    ops.signed(incompatible)
    refusals = {}
    for label, candidate, reason in (('replaced', replacement, 'guest source replaced'),
                                     ('incompatible', incompatible, 'incompatible bundle')):
        try:
            kit.select_hot(record, candidate)
        except ValueError as exc:
            need(str(exc) == 'unexpected Simplest ' + reason, 'Другая причина отказа')
            refusals[label] = 'REFUSED'
        else:
            raise ValueError('Проверка приняла неподходящий эффект')
    proof = json.dumps(dict(build=record['build_id'], replaced=pins,
                            incompatible=record['bundles'][0]['binary_sha256'], results=refusals),
                       sort_keys=True).encode()
    if create:
        live.write(control / 'refusals.json', proof)
    need(ops.read(control / 'refusals.json', 4096) == proof, 'Изменился журнал отказов')
    return refusals


def checked_evidence(record, control, observed, baseline=None, request=None):
    if record.get('simplest') == 'hot':
        need(baseline and request and ops.read(control / 'request', 1024) == request
             and all(ops.read(control / ('hot-' + action.lower()), 1024) == hot_request(record, request, action)
                     for action in ('INSTALLED', 'CONNECT')), 'Изменился запрос подключения')
        checked = evidence(record, control, observed, baseline)
        need('hot' in checked, 'Не подтверждена установка в работающем AE')
        checked['hot_refusals'] = hot_refusals(record, control, False)
    else:
        checked = evidence(record, control, observed)
    profile = compatibility_mode(record)
    if 'generic' in record:
        need(request and ops.read(control / 'request', 1024) == request and baseline
             and generic_package().verify(record, ops.OUT, installed=True) == baseline
             and checked.get('registration_scope') == 'BRIDGE_ONLY' and 'generic' in checked,
             'Изменился модуль или запрос универсального моста')
        if record.get('generic_runtime'):
            deadline = int(request.split()[4])
            digest = runtime_proof(record, control, observed, deadline)
            need(request == queue_request(record, observed, deadline)[:-1] + b' ' + digest.encode('ascii') + b'\n',
                 'Изменилось подтверждение выбора')
            checked.update(generic_runtime=True, generic_descriptor_sha256=digest,
                           generic_source=record['generic_source'], generic_guest=record['generic_guest'],
                           generic_capture=record['offline_tests']['generic_capture'])
        checked.update(generic_engine_sha256=record['generic_engine_sha256'],
                       generic_inventory=baseline, generic_scene=record['generic'])
        if record['generic'] == 'universal':
            if 'slotset' in record:
                checked.update(slot_pins=slot_pins(record), generic_slot_index=record['generic_slot_index'])
            checked.update(slot_sha256=record['config']['calibration_marker_sha256'] if 'slotset' in record
                           else record['bundles'][0]['binary_sha256'],
                           observer_sha256=record['bundles'][1]['binary_sha256'],
                           pipl_sha256=record['resource_pipl_identity']['pipl_sha256'])
            if 'class_catalog' in record:
                checked['class_catalog'] = record['class_catalog']
            if record.get('pick_render'):
                checked.update(pick_render=True, generic_catalog_sha256=record['generic_catalog_sha256'],
                               generic_catalog_root=record['generic_catalog_root'])
            else:
                checked['native_reference_sha256'] = record['native_reference_sha256']
    if profile:
        checked['compatibility'] = profile
    if profile == 'native-motion':
        live.verify_native_motion(record, ops.OUT)
        need(request and ops.read(control / 'request', 1024) == request
             and checked.get('registration_scope') == 'NATIVE' and checked.get('motion'),
             'Не подтверждён штатный запуск эффекта')
        checked['motion_guest'] = record['motion_guest']
        checked['license'] = 'UNKNOWN'
    if profile == 'rsmb':
        live.verify_rsmb(record, ops.OUT)
        need(request and ops.read(control / 'request', 1024) == request
             and checked.get('registration_scope') == 'NATIVE' and checked.get('rsmb'),
             'Не подтверждён штатный запуск RSMB')
        checked['bridge_refusal'] = record['offline_tests']['rsmb_refusal'].strip()
    elif profile == 'pipl':
        need(request and ops.read(control / 'request', 1024) == request
             and checked.get('registration_scope') == 'BRIDGE_ONLY',
             'Не подтверждён запуск PiPL через мост')
    if record.get('simplest') in ('bridge', 'hot'):
        need(not os.path.lexists(control / 'simplest-refusal'), 'Наблюдатель отклонил проверку Simplest')
        kit = live.simplest_package()
        native = kit.native_frames(record['sdk_files'], reference)
        for state, job in checked['frames']['jobs'].items():
            expected = native['B' if state == 'REOPEN' else state]
            need(kit.digest(expected) == job['rgba_sha256'], 'Эталон Simplest не совпал с кадром ' + state)
    return checked


class MultipleHosts(ValueError):
    pass


def project_owner(pid):
    owners = live.processes()
    if len(owners) > 1:
        raise MultipleHosts('Запущено несколько процессов AE. Запрос отклонён.')
    need(owners == [pid], 'Не подтверждён процесс AE')
    ops.only_host(pid)


def check_two_hosts(record, args):
    """Exercise the actual refusal without staging, sending, opening or terminating anything."""
    need(record.get('simplest') == 'project' and len(args) == 4
         and all(re.fullmatch('[1-9][0-9]{0,19}', item) for item in args),
         'Укажите PID и время запуска каждого тестового процесса в микросекундах')
    first, birth1, second, birth2 = map(int, args)
    need(first != second and birth1 != birth2, 'Нужны два разных процесса')
    alternate = '/Applications/Adobe After Effects 2026/Adobe After Effects 2026.app/Contents/MacOS/After Effects'
    hashes = {str(live.HOST): live.HOST_SHA,
              alternate: '17ebb322b2163e7515358934e4c26c8ad16e3a594081a7402650ccafe4f6c52a'}

    def inventory():
        need(live.processes() == sorted((first, second))
             and ops.preflight.process_state('aerender') == 'ABSENT', 'Список процессов отличается')
        pair = [ops.process_identity(pid) for pid in (first, second)]
        need([p['pid'] for p in pair] == [first, second] and [live.birth(p) for p in pair] == [birth1, birth2]
             and pair[0]['executable'] == str(live.HOST), 'Изменился тестовый процесс')
        for path in {p['executable'] for p in pair}:
            need(path in hashes and live.common.sha_trusted_binary(Path(path)) == hashes[path],
                 'Неизвестная версия AE')
        return pair

    pair = inventory()
    try:
        project_owner(first)
    except MultipleHosts:
        need(inventory() == pair, 'Процессы изменились при проверке')
        proof = dict(build=record['build_id'], processes=pair, admission='REFUSED', published=False)
        live.write(ops.OUT / 'two-hosts.json', json.dumps(proof, indent=2).encode())
        print(json.dumps(proof, ensure_ascii=False))
        return
    raise ValueError('Проверка пропустила второй процесс')


def project_request(record, observed, deadline, prior):
    need(record.get('simplest') == 'project' and 'bridge_marker' not in record and 'skeleton' not in record
         and record['config']['calibration_guest_sha256'] == live.SIMPLEST_SHA, 'Неверная версия Simplest')
    pin = record['simplest_source'][live.simplest_package().BINARY]
    need(all(type(pin[k]) is int and pin[k] > 0 for k in ('dev', 'ino')), 'Неверный идентификатор файла')
    mode, digest = 'PROJECT', '0' * 64
    if prior is not None:
        mode, digest = 'RESTART', prior['project_sha256']
        need(new_process(prior['owned_process'], observed) and re.fullmatch('[0-9a-f]{64}', digest)
             and digest != '0' * 64, 'Не подтверждён новый процесс или проект')
    raw = live.request(record, observed, deadline, queue_mode=True)
    prefix = raw[:-1].replace(b' OWNED-STARTUP-QUEUE-CONTROL ', f' OWNED-SIMPLEST-{mode} '.encode('ascii'))
    return prefix + f" {pin['dev']} {pin['ino']} {live.SIMPLEST_SHA} {digest}\n".encode('ascii')


def project_copy(control, prior):
    path = control / 'Project.aep'
    data = ops.read(path, 8 * 1024 * 1024)
    need(data and hashlib.sha256(data).hexdigest() == prior['project_sha256'], 'Изменилась копия проекта')
    return data


def archive_project(prior):
    ops.check_absent()
    control, archive = ops.OUT / 'control', ops.OUT / 'first-control'
    ops.private_directory(control)
    data = project_copy(control, prior)
    pin = ops.fingerprint(control)
    ops.rename_exclusive(control, archive)
    need(ops.fingerprint(archive) == pin, 'Изменился первый журнал')
    control.mkdir(mode=0o700)
    live.write(control / 'Project.aep', data)
    need(project_copy(control, prior) == project_copy(archive, prior), 'Проекты различаются')
    return pin


def check_missing_version(record):
    # A separate empty target must fail the same guest admission used before publication.
    kit = live.simplest_package()
    missing = ops.OUT / 'missing-version'
    missing.mkdir(mode=0o700)
    try:
        kit.project_source(record, missing)
    except ValueError as exc:
        need(str(exc) == 'unexpected Simplest project guest inventory', 'Другая причина отказа')
        ops.record('missing-version.json', dict(build=record['build_id'], path=str(missing),
                                                expected=live.SIMPLEST_SHA, admission='REFUSED', published=False))
    else:
        raise ValueError('Не отклонена отсутствующая версия')


def project_session(record, prior):
    control = ops.OUT / 'control'
    ops.private_directory(control)
    need(set(control.iterdir()) == ({control / 'Project.aep'} if prior else set()), 'Журнал занят')
    if prior:
        project_copy(control, prior)
    else:
        check_missing_version(record)
    for state in reference.project_states(prior):
        (control / ('queue-' + state)).mkdir(mode=0o700)
    ops.installed()
    ops.environment(staged=True)
    live.verify_sources(record)
    print('Второй сеанс. Нажмите Connect.' if prior else 'Первый сеанс. Нажмите Connect, затем Apply.', flush=True)
    child, observed, check_host, wait_for = launch_host(record, control)
    deadline = int(time.time()) + 590
    stop = time.monotonic() + 590
    request = project_request(record, observed, deadline, prior)
    mode = b'RESTART' if prior else b'PROJECT'
    connect = request.replace(b' OWNED-SIMPLEST-' + mode + b' ', b' OWNED-SIMPLEST-CONNECT ')
    ops.record('restart-intent.json' if prior else 'intent.json',
               dict(build=record['build_id'], process=observed, deadline=deadline,
                    request_sha256=hashlib.sha256(request).hexdigest()))
    check_host()
    live.publish(control, request)
    wait_for('project-ready', stop)
    baseline = reference.project_ready(record, control, observed, prior)
    ops.installed()
    verify_pair(ops.MEDIA / ops.BUNDLE)
    if prior:
        project_copy(control, prior)
    check_host()
    need(ops.read(control / 'request', 512) == ops.read(control / 'project-ready', 512) == request
         and time.time() < deadline and time.monotonic() < stop and not os.path.lexists(control / 'result'),
         'Истёк срок или изменился запрос подключения')
    live.publish(control, connect, 'project-connect')
    wait_for('result', stop)
    need(time.time() < deadline and time.monotonic() < stop, 'Истёк срок. Не повторяйте запрос.')
    verify_cleanup(record, control, observed)

    def checked_session():
        need(ops.read(control / 'request', 512) == ops.read(control / 'project-ready', 512) == request
             and ops.read(control / 'project-connect', 512) == connect, 'Изменились запросы проекта')
        ops.installed()
        verify_pair(ops.MEDIA / ops.BUNDLE)
        return reference.project_evidence(record, control, observed, prior, baseline)

    checked = checked_session()
    check_host()
    proof = json.dumps(checked, indent=2).encode()
    live.write(control / 'checked.json', proof)
    print('Кадры проверены. Штатно закройте только тестовый AE с Project.aep. PID', child.pid, flush=True)
    code = child.wait()
    ops.check_absent()
    need(code == 0 and checked_session() == checked and ops.read(control / 'checked.json') == proof,
         'Нештатный выход или изменился результат')
    return dict(checked, exit_code=code, absence=True)


def run_project(report):
    record = manifest()
    need(record.get('simplest') == 'project', 'Неверный профиль')
    sessions = report['project_sessions'] = []
    first = project_session(record, None)
    sessions.append(first)
    report['missing_guest'] = 'REFUSED'
    need(completed_project(first, 'PASS') and first['build'] == record['build_id'], 'Первый сеанс не подтверждён')
    pin = archive_project(first)
    second = project_session(record, first)
    sessions.append(second)
    need(project_status(report) and ops.fingerprint(ops.OUT / 'first-control') == pin, 'Проверка перезапуска не пройдена')
    report.update(exit_code=0, absence=True)


def isolation_prefix(bundle):
    if isinstance(bundle, tuple):
        need(1 <= len(bundle) <= 32 and tuple(sorted(set(bundle))) == bundle
             and all(isinstance(p, Path) for p in bundle),
             'Нужен список уникальных пакетов')
        rules = ''.join(isolation_prefix(path)[-1].splitlines(keepends=True)[-1] for path in bundle)
        return ['/usr/bin/sandbox-exec', '-p', '(version 1)\n(allow default)\n' + rules]
    need(isinstance(bundle, Path) and bundle.is_absolute() and bundle.suffix == '.plugin'
         and bundle.is_dir() and bundle.resolve(strict=True) == bundle and str(bundle).isprintable()
         and bundle.parent != Path('/') and not any(p.startswith('.') for p in bundle.parts),
         'Некорректный путь изоляции')
    policy = '(version 1)\n(allow default)\n(deny file-read* (subpath ' + json.dumps(str(bundle), ensure_ascii=False) + '))\n'
    return ['/usr/bin/sandbox-exec', '-p', policy]


def isolation_check(record, sources):
    """Exercise the exact profile without loading or copying either module."""
    single = record.get('isolated_glow') is True and 'scene_pair' not in record
    allowed = [record['config']['calibration_marker_module']] if single else []
    denied = []
    for profile in (('glow',) if single else PROFILES):
        source = sources[profile]
        guest = generic_package().selection(source, source.parent)
        reference.scene_oracle().verify_source(profile, guest)
        (denied if profile == 'glow' else allowed).append(guest['module'])
    folder = sources['glow']
    prefix = isolation_prefix(folder)
    allowed.extend((str(ops.preflight.HOST), record['config']['calibration_module']))
    denied.append(str(folder / 'Contents/Info.plist'))
    probe = """
import os, sys
for path in sys.argv[1:4]:
    with open(path, 'rb') as stream:
        if len(stream.read(4)) != 4:
            sys.exit(1)
for path in sys.argv[4:6]:
    try:
        with open(path, 'rb') as stream:
            stream.read(1)
    except PermissionError:
        continue
    sys.exit(1)
try:
    with os.scandir(sys.argv[6]):
        sys.exit(1)
except PermissionError:
    print('ISOLATED')
"""
    result = subprocess.run([*prefix, sys.executable, '-IBS', '-c', probe, *allowed, *denied,
                             str(folder / 'Contents/Resources')], capture_output=True, stdin=subprocess.DEVNULL,
                            timeout=15)
    need(result.returncode == 0 and result.stdout == b'ISOLATED\n' and not result.stderr,
         'Не подтверждена изоляция оригинала. AE не запущен.')
    return hashlib.sha256(prefix[-1].encode()).hexdigest()


def pick_isolation(record, candidates):
    prefix = isolation_prefix(tuple(sorted(candidates)))
    allowed = [str(ops.preflight.HOST), record['config']['calibration_module']]
    allowed.extend(slot['module'] for slot in record['slotset'])
    denied = []
    for path, guest in candidates.items():
        binary = path / Path(guest['module']).relative_to(guest['bundle'])
        denied.extend((str(binary), str(path / 'Contents/Info.plist')))
    probe = """
import sys
n = int(sys.argv[1]) + 2
for path in sys.argv[2:n]:
    with open(path, 'rb') as stream:
        if len(stream.read(4)) != 4:
            sys.exit(1)
for path in sys.argv[n:]:
    try:
        with open(path, 'rb') as stream:
            stream.read(1)
    except PermissionError:
        continue
    sys.exit(1)
print('ISOLATED')
"""
    result = subprocess.run([*prefix, sys.executable, '-IBS', '-c', probe, str(len(allowed)), *allowed, *denied],
                            capture_output=True, stdin=subprocess.DEVNULL, timeout=15)
    need(result.returncode == 0 and result.stdout == b'ISOLATED\n' and not result.stderr,
         'Не подтверждена изоляция пакетов. AE не запущен.')
    return hashlib.sha256(prefix[-1].encode()).hexdigest()


def host_after_exec(child, prefix):
    end = time.monotonic() + 15
    observed = ops.process_identity(child.pid)
    start = observed['start']
    while True:
        need(child.poll() is None and observed['pid'] == child.pid and observed['start'] == start,
             'Процесс запуска изменился')
        if observed['executable'] == str(ops.preflight.HOST):
            return observed
        need(prefix and observed['executable'] == prefix[0] and time.monotonic() < end,
             'Не подтверждён переход к проверенному AE')
        time.sleep(0.02)
        observed = ops.process_identity(child.pid)


def launch_host(record, control, isolated_bundle=None):
    need((record.get('isolated_glow', False) or record.get('pick_render', False)) is (isolated_bundle is not None), 'Неверный профиль изоляции')
    prefix = isolation_prefix(isolated_bundle) if isolated_bundle is not None else []
    env = {k: v for k, v in os.environ.items() if not k.startswith(('AEHL_', 'AE_HOT_LOADER_'))}
    env['AEHL_STARTUP_CALIBRATION_TOKEN'] = record['token']
    print('Запускаю отдельный AE. Не меняйте проект вне тестового окна.', flush=True)
    if record.get('simplest') in ('hot', 'absence', 'project'):
        verify_pair(ops.MEDIA / ops.BUNDLE)
    ops.check_absent()
    child = subprocess.Popen([*prefix, str(ops.preflight.HOST)], env=env, cwd=ops.WORK, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    observed = host_after_exec(child, prefix)

    def check_host():
        if record.get('simplest') == 'project':
            project_owner(child.pid)
        else:
            ops.only_host(child.pid)
        need(child.poll() is None and ops.process_identity(child.pid) == observed, 'Процесс изменился')

    def wait_for(name, stop):
        while not (control / name).exists():
            if name.startswith(('hot-', 'project-', 'generic-', 'panel-', 'absence-', 'pick-')) and os.path.lexists(control / 'result'):
                failure = live.fields(ops.read(control / 'result', 4096), 'AEHL-CAL-RESULT-2')
                stage = failure.get('stage', '')
                need(failure.get('build') == record['build_id'] and re.fullmatch('[a-zA-Z0-9_-]{1,96}', stage),
                     'Нет подтверждения от наблюдателя. Не повторяйте запрос.')
                raise ValueError(f'Наблюдатель остановился на этапе {stage}. Не повторяйте запрос.')
            need(child.poll() is None and time.monotonic() < stop, 'Нет ответа AE. Не повторяйте запуск.')
            time.sleep(0.1)
        check_host()

    wait_for('ready', time.monotonic() + 180)
    live.ready_identity(ops.read(control / 'ready', 512), record, observed)
    ops.installed()
    verify_pair(ops.MEDIA / ops.BUNDLE)
    return child, observed, check_host, wait_for


def check_runtime_folder(folder):
    need(folder.is_absolute() and folder.parent != folder
         and folder.resolve(strict=True) == folder and folder.is_dir() and folder.suffix != '.plugin',
         'Укажите отдельную папку эффектов без ссылок')


def runtime_catalog(record, folder, check_host, allow_empty=False):
    """Inspect direct children only. Recheck the pick-render isolation list after ready."""
    need(not record['generic_auto'], 'Папка доступна только для ручного выбора')
    check_runtime_folder(folder)
    candidates = {}
    kit = generic_package()
    with os.scandir(folder) as entries:
        for count, item in enumerate(entries, 1):
            need(count <= 4096, 'Слишком много файлов. Укажите меньшую папку')
            if item.name.startswith('.') or not item.name.endswith('.plugin') or not item.is_dir(follow_symlinks=False):
                continue
            check_host()
            path = Path(item.path)
            try:
                selection = kit.bind_runtime(record, ops.OUT, path)
                if 'slotset' in record and not record.get('pick_render') and selection['generic_slot_index'] not in (1, 2):
                    continue
                guest = selection['generic_guest']
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                if record.get('pick_render'):
                    # Preserve the reason, but don't print untrusted paths as terminal control codes.
                    print(f'Пропуск {item.name!r}. {str(exc)[:256]!r}', flush=True)
                continue
            candidates[path] = guest
            need(len(candidates) <= 32, 'Больше 32 подходящих эффектов. Укажите меньшую папку')
    need(candidates or allow_empty and record.get('generic_project') is True, 'В папке нет проверенных эффектов для этого класса')
    return candidates


def runtime_pick(record, observed, deadline):
    request = live.request(record, observed, deadline, queue_mode=True).replace(
        b' OWNED-STARTUP-QUEUE-CONTROL ', b' OWNED-GENERIC-PICK ')
    if 'generic_catalog_sha256' in record:
        request = request[:-1] + b' ' + record['generic_catalog_sha256'].encode('ascii') + b'\n'
    return request


def verify_pick(record, control, observed, deadline):
    catalog = control / 'generic-catalog'
    if 'generic_catalog_sha256' in record:
        need(not record['generic_auto'] and
             hashlib.sha256(ops.read(catalog, 65568)).hexdigest() == record['generic_catalog_sha256'],
             'Изменился список эффектов')
    else:
        need(not os.path.lexists(catalog), 'Неожиданный список эффектов')
    if record['generic_auto']:
        need(not any(os.path.lexists(control / leaf) for leaf in ('generic-pick', 'generic-choice')),
             'Лишний запрос выбора')
    else:
        need(ops.read(control / 'generic-pick', 1024) == runtime_pick(record, observed, deadline)
             and ops.read(control / 'generic-choice', 4096) == (record['generic_source'] + '\n').encode('utf-8'),
             'Изменился выбор эффекта')


def runtime_proof(record, control, observed, deadline):
    verify_pick(record, control, observed, deadline)
    descriptor = generic_package().descriptor(record, observed, deadline)
    need(ops.read(control / 'generic-candidate', 600 * 1024) == descriptor,
         'Изменилось описание эффекта')
    return hashlib.sha256(descriptor).hexdigest()


def inspect_runtime(record, kit):
    """Run the pinned capture-only verifier in a child before publishing a guest."""
    test = ops.OUT / 'generic_capture-test'
    need(ops.sha(test) == record['generic_capture_sha256'], 'Изменился проверяющий модуль')
    item = (record['slotset'][record['generic_slot_index']]['bundle'] if 'slotset' in record
            else record['bundles'][0])
    bundle = ops.OUT / 'pair' / item['bundle']
    slot = bundle / 'Contents/MacOS' / bundle.stem
    need(ops.sha(slot) == item['binary_sha256'], 'Изменился мост')
    spec = record['generic_guest']
    with tempfile.TemporaryDirectory(prefix='aehl-inspect-') as temp:
        root = Path(temp).resolve() / 'private'
        copy = kit.copy_bundle(Path(record['generic_source']), spec, root)
        pinned_root = kit.private_root(record, ops.OUT) if 'pair_profile' in record else ops.OUT / 'private'
        need(kit.selection(copy, pinned_root) == spec, 'Проверочная копия отличается')
        module = copy / Path(spec['module']).relative_to(spec['bundle'])
        fields = [str(spec[k]) for k in ('entry', 'sha256', 'uuid', 'version', 'match', 'name',
                                          'flags', 'flags2', 'eVER')]
        need(not any('=' in key for key in spec['files']), 'Неоднозначное имя файла')
        args = [str(test), str(slot), str(module), str(root), copy.name, *fields, 'unused',
                'dynamic' if spec['dynamic_metadata'] else 'pipl', 'inspect',
                *(f'{key}={digest}' for key, digest in sorted(spec['files'].items()))]
        result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=20, check=True,
                                env={k: v for k, v in os.environ.items() if not k.startswith('DYLD_')})
        need(result.stdout == b'GENERIC_CAPTURE=PASS\n' and not result.stderr
             and ops.sha(test) == record['generic_capture_sha256'] and ops.sha(slot) == item['binary_sha256'],
             'Проверка класса эффекта не пройдена')
        record['offline_tests']['generic_capture'] = result.stdout.decode('ascii')


def runtime_selection(record, source, control, observed, deadline, stop, guard, wait_for, candidates=None,
                      external=None):
    guard()
    if record['generic_auto']:
        need(candidates is None and source is not None, 'Не указан файл для диагностики')
    else:
        need(source is None, 'Нужен выбор в панели')
        pick_record = record
        if candidates is not None:
            need(1 <= len(candidates) <= 32, 'Недопустимый размер списка')
            data = ''.join(str(path).encode('ascii').hex() + '\n' for path in sorted(candidates)).encode('ascii')
            pick_record = dict(record, generic_catalog_sha256=hashlib.sha256(data).hexdigest())
            guard()
            live.publish(control, data, 'generic-catalog')
            guard()
        live.publish(control, runtime_pick(pick_record, observed, deadline), 'generic-pick')
        wait_for('generic-choice', stop)
        raw = ops.read(control / 'generic-choice', 4096)
        need(raw.endswith(b'\n') and raw.count(b'\n') == 1, 'Нет однозначного выбора')
        path = raw[:-1].decode('utf-8', 'strict')
        source = Path(path)
        need(str(source) == path and path.isprintable(), 'Недопустимый путь')
        if candidates is not None:
            need(source in candidates or record.get('pick_render') is True, 'Нет такого эффекта в списке')
            verify_pick(dict(pick_record, generic_source=path), control, observed, deadline)
    guard()
    kit = generic_package()
    try:
        bound = kit.bind_runtime(record, ops.OUT, source)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        if record.get('pick_render'):
            raise ValueError(f'Пакет {source.name!r} не подключён. {str(exc)[:256]!r}') from exc
        raise
    if candidates is not None:
        if record.get('pick_render'):
            bound['generic_catalog_root'] = str(next(iter(candidates)).parent)
            if source not in candidates:
                bound['generic_browse'] = True
        if source in candidates:
            need(bound['generic_guest'] == candidates[source], 'Эффект изменился после выбора папки')
        bound['generic_catalog_sha256'] = pick_record['generic_catalog_sha256']
    if record.get('isolated_glow') or record.get('pick_render'):
        bound['scene_profile'] = 'pick' if record.get('pick_render') else 'glow'
        request = reference.absence_request(bound, observed, deadline)
        if 'class_catalog' in record:
            guest = bound['generic_guest']
            print(f"Выбран слот {bound['generic_slot_index']}. "
                  f"PiPL 0x{guest['flags']:08x}/0x{guest['flags2']:08x}.", flush=True)
        if external is not None:
            bound.update(external_folder=True, catalog_identity=external['identity'])
            policy = isolation_prefix(external['originals'])[-1]
        else:
            policy = isolation_prefix(tuple(sorted(candidates)) if record.get('pick_render') else source)[-1]
        ops.record('absence-intent.json', dict(build=record['build_id'], process=observed, deadline=deadline,
                   policy_sha256=hashlib.sha256(policy.encode()).hexdigest(),
                   request_sha256=hashlib.sha256(request).hexdigest()))
        need(not os.path.lexists(control / 'absence-proof'), 'Преждевременная квитанция отсутствия')
        guard()
        live.publish(control, request, 'absence-request')
        wait_for('absence-proof', stop)
        guard()
        bound['initial_absence'] = reference.absence_proof(bound, control, observed, deadline)
        ops.private_directory(ops.OUT / 'private', empty=True)
    inspect_runtime(bound, kit)
    verify_pick(bound, control, observed, deadline)
    need(manifest() == record, 'Изменился манифест до установки')
    guard()
    return bound


def run_host(report, runtime_bundle=None, runtime_folder=None, prior=None, native_reference=None, catalog=None, external=None):
    record = manifest()
    control = ops.OUT / 'control'
    ops.private_directory(control, empty=True)
    queue = record
    isolated = record.get('isolated_glow') is True
    pick = record.get('pick_render') is True
    if pick:
        need(runtime_bundle is prior is native_reference is None and catalog and runtime_folder is not None
             and (external is not None or all(p.parent == runtime_folder for p in catalog)), 'Нужен выбор в проверенной папке')
        queue = dict(record, scene_profile='pick')
    elif isolated:
        need(runtime_bundle is not None and runtime_folder is None and prior is None and 'scene_pair' not in record,
             'Нужен отдельный сеанс S_Glow')
        queue = dict(record, scene_profile='glow')
    elif 'slotset' in record:
        output, pin = native_reference
        native, _ = reference.native_reference(dict(record, native_reference=output, native_reference_sha256=pin))
        queue = dict(record, scene_profile=native['scene_profile'])
    for state in job_states(queue):
        (control / ('queue-' + state)).mkdir(mode=0o700)
    hot = record.get('simplest') == 'hot'
    if pick:
        report.update(pick_render=True, isolation_policy_sha256=pick_isolation(record, catalog))
        if external:
            check_empty_choices(runtime_folder, external['identity'])
            report['choice_origin'] = dict(folder=str(runtime_folder), identity=external['identity'],
                originals={str(p): spec['sha256'] for p, spec in catalog.items()},
                empty_before_launch_ns=time.time_ns(), staged=external['stage'])
            ops.record('choices-before.json', report['choice_origin'])
        child, observed, check_host, wait_for = launch_host(record, control, isolated_bundle=tuple(sorted(catalog)))
    elif isolated:
        policy = isolation_check(record, {'glow': runtime_bundle})
        report.update(isolated_glow=True, isolation_policy_sha256=policy)
        child, observed, check_host, wait_for = launch_host(record, control, isolated_bundle=runtime_bundle)
    else:
        child, observed, check_host, wait_for = launch_host(record, control)
    if prior is not None:
        need(new_process(prior['owned_process'], observed), 'Нужен новый процесс для второго эффекта')
    baseline = None
    runtime = record.get('generic_runtime') is True
    if runtime:
        budget = 110 if record['generic_auto'] and not isolated else 590
        deadline = int(time.time()) + budget
        stop = time.monotonic() + budget + 10

        def runtime_guard():
            ops.installed()
            check_host()
            need(time.time() < deadline and time.monotonic() < stop
                 and not any(os.path.lexists(control / name) for name in ('result', 'request')),
                 'Сеанс истёк или запрос уже отправлен')

        if external:
            candidates = reload_choices(record, runtime_folder, catalog, external, report, control,
                                        observed, deadline, stop, runtime_guard, wait_for)
        else:
            candidates = runtime_catalog(record, runtime_folder, check_host) if runtime_folder is not None else None
            if pick:
                need(candidates == catalog, 'После запуска AE изменился список проверенных пакетов')
        record = runtime_selection(record, runtime_bundle, control, observed, deadline, stop,
                                   runtime_guard, wait_for, candidates, **({'external': external} if external else {}))
    if pick:
        need(record['scene_profile'] == 'pick'
             and reference.absence_proof(record, control, observed, deadline) == record['initial_absence'],
             'Изменилось подтверждение отсутствия')
        runtime_guard()
    elif record.get('generic') == 'universal':
        if 'slotset' in record:
            record['scene_profile'] = queue['scene_profile']
            need(record['generic_slot_index'] in (1, 2), 'Выберите эффект проверяемого класса')
        record['native_reference'], record['native_reference_sha256'] = native_reference
        if prior is not None:
            need(different_guests(prior['generic_guest'], record['generic_guest']), 'Нужен другой эффект с другими флагами')
        _, previous = reference.native_reference(record)
        if isolated:
            need(new_process(previous['owned_process'], observed), 'Нужен отдельный процесс для проверки')
            need(reference.absence_proof(record, control, observed, deadline) == record['initial_absence'],
                 'Изменилось подтверждение отсутствия')
        runtime_guard()
    if 'generic' in record:
        check_host()
        baseline = generic_package().install(record, ops.OUT, ops.rename_exclusive)
        check_host()
        ops.installed()
        verify_pair(ops.MEDIA / ops.BUNDLE, installed=True, bound=record if runtime else None)
    if not runtime:
        deadline = int(time.time()) + 110
        stop = time.monotonic() + 120
    bridge = 'bridge_marker' in record
    if record.get('compatibility') == 'native-motion':
        live.verify_native_motion(record, ops.OUT)
    if record.get('compatibility') == 'rsmb':
        live.verify_rsmb(record, ops.OUT)
    request = queue_request(record, observed, deadline)
    if runtime:
        runtime_guard()
        data = generic_package().descriptor(record, observed, deadline)
        runtime_guard()
        live.publish(control, data, 'generic-candidate')
        digest = runtime_proof(record, control, observed, deadline)
        request = request[:-1] + b' ' + digest.encode('ascii') + b'\n'
        runtime_guard()
    ops.record('second-intent.json' if prior else 'intent.json',
               dict(build=record['build_id'], process=observed, deadline=deadline))
    if runtime:
        if isolated or pick:
            need(reference.absence_proof(record, control, observed, deadline) == record['initial_absence'],
                 'Изменилось подтверждение отсутствия')
        need(runtime_proof(record, control, observed, deadline) == digest
             and generic_package().verify(record, ops.OUT, installed=True) == baseline,
             'Изменились файл или выбор перед отправкой')
        runtime_guard()
    else:
        check_host()
    live.publish(control, request)
    if hot:
        def guard():
            check_host()
            need(time.monotonic() < stop and time.time() < deadline and ops.read(control / 'request', 1024) == request
                 and not os.path.lexists(control / 'result'), 'Сеанс истёк или запрос изменился')

        wait_for('hot-ready', stop)
        baseline = reference.hot_ready(record, control, observed)
        kit = live.simplest_package()
        ops.installed()
        verify_pair(ops.MEDIA / ops.BUNDLE)
        guard()
        kit.install_hot(record, ops.OUT, ops.rename_exclusive)
        hot_refusals(record, control, True)
        for action in ('INSTALLED', 'CONNECT'):
            if action == 'CONNECT':
                wait_for('hot-selected', stop)
            ops.installed()
            verify_pair(ops.MEDIA / ops.BUNDLE, installed=True)
            if action == 'CONNECT':
                need(ops.read(control / 'hot-installed', 1024) == hot_request(record, request, 'INSTALLED'),
                     'Изменился запрос установки')
                reference.hot_phase(record, control, baseline, 'SELECTED')
            else:
                need(reference.hot_ready(record, control, observed) == baseline, 'Изменился стартовый отчёт')
            guard()
            live.publish(control, hot_request(record, request, action), 'hot-' + action.lower())
    wait_for('result', stop)
    need(time.monotonic() < stop and time.time() < deadline and ops.read(control / 'request') == request,
         'Истёк срок или изменилась заявка')
    verify_cleanup(record, control, observed)
    checked = checked_evidence(record, control, observed, baseline, request)
    if bridge:
        live.verify_guest(record, ops.OUT)
    if 'skeleton' in record:
        live.verify_skeleton(record, ops.OUT)
    if 'simplest' in record:
        verify_pair(ops.MEDIA / ops.BUNDLE, installed=hot)
    ops.installed()
    check_host()
    report.update(checked)
    if external:
        verify_choices(report, control)
    if isolated or pick:
        need(report.get('absence_proof') == record['initial_absence']
             and (pick_status(report) if pick else isolated_status(report)),
             'Не подтверждён изолированный запуск')
    live.write(control / 'checked.json', json.dumps(checked, indent=2).encode())
    if record.get('simplest') == 'absence':
        print('AE зарегистрировал мост. Simplest отсутствует в папке, реестре и памяти. PID', child.pid, flush=True)
    elif record.get('compatibility') == 'native-motion' or record.get('generic') == 'universal':
        print('Проверено кадров', len(job_states(record)), '. Убедитесь, что открыт только тестовый проект Motion.aep. PID', child.pid, flush=True)
    elif record.get('compatibility') == 'rsmb' or record.get('generic') == 'motion':
        print('Проверены два кадра движения и два контрольных кадра. PID', child.pid, flush=True)
        print('Убедитесь, что открыт только тестовый проект Motion.aep.')
    else:
        print('Проверены A, B и выключенный эффект. PID', child.pid, flush=True)
        print('Проверьте, что открыта только тестовая композиция', record['config']['calibration_fixture'])
    if record.get('skeleton') == 'bridge':
        print('Проверены Gain=60 после повторного открытия и последний кадр с выключенным эффектом.')
        print('Если открыт только тестовый проект Gain.aep, при выходе не сохраняйте последнее отключение эффекта.')
    if record.get('simplest') in ('bridge', 'hot'):
        print('После открытия Simplest.aep слой сохранил сдвиг на 16 пикселей и Opacity 60.')
        print('Все четыре кадра совпали с эталоном RGBA.')
        print('Если открыт только тестовый проект Simplest.aep, при выходе не сохраняйте последнее отключение эффекта.')
    print('Штатно закройте только тестовый AE. При сомнении ничего не закрывайте.', flush=True)
    report['exit_code'] = child.wait()
    ops.check_absent()
    report['absence'] = True
    if bridge:
        live.verify_guest(record, ops.OUT)
    if 'skeleton' in record:
        live.verify_skeleton(record, ops.OUT)
    if 'simplest' in record:
        verify_pair(ops.MEDIA / ops.BUNDLE, installed=hot)
    ops.installed()
    need(report['exit_code'] == 0 and checked_evidence(record, control, observed, baseline, request) == checked,
         'Нештатный выход или изменились результаты')
    if external:
        verify_choices(report, control)
    if hot:
        ops.check_absent()
        kit.restore_hot(record, ops.OUT, ops.rename_exclusive)
        report['hot_restored'] = True


PROFILES = ('retime', 'glow')


def pair_status(report, *, diagnostic=False):
    expected = DIAGNOSTIC if diagnostic else 'PASS'
    try:
        scenes = report['scene_pair']
        scope = report['registration_scope']
        if (scope not in ('NATIVE', 'BRIDGE_ONLY') or set(scenes) != set(PROFILES)
                or report['registration'] != 'PASS' or report.get('reference', expected) != expected):
            return False
        if 'isolated_glow' in report:
            proof = scenes['glow']['absence_proof']
            if (report['isolated_glow'] is not True or scope != 'BRIDGE_ONLY'
                    or not re.fullmatch('[a-f0-9]{64}', report['isolation_policy_sha256'])
                    or proof['image'] != 'ABSENT' or proof['guest_matches'] != '0'
                    or proof['pid'] != str(report['owned_process']['pid'])
                    or proof['birth'] != str(live.birth(report['owned_process']))
                    or proof['uuid'] != scenes['glow']['generic_guest']['uuid']):
                return False
        elif 'absence_proof' in scenes['glow'] or 'isolation_policy_sha256' in report:
            return False
        guests, references = [], set()
        for index, profile in enumerate(PROFILES, 1):
            scene = scenes[profile]
            frames = scene['frames']
            cross = diagnostic and profile == 'retime'
            comparison = 'EXACT_RGBA_WITH_VISIBLE_CROSS' if cross else 'PASS'
            if (scene['registration_scope'] != scope or scene['registration'] != 'PASS'
                    or scene['application'] != 'PASS' or scene['owned_process'] != report['owned_process']
                    or frames['scene_profile'] != profile or frames['pixel_status'] != (DIAGNOSTIC if cross else 'PASS')
                    or (frames.get('watermark') != 'VISIBLE_ORANGE_CROSS' if cross else 'watermark' in frames)
                    or not temporal_jobs(frames)):
                return False
            if scope == 'BRIDGE_ONLY':
                if (frames['scope'] != 'BRIDGE_TEMPORAL' or frames['native_comparison'] != comparison
                        or frames['native_run_id'] == report['build']
                        or not re.fullmatch('[a-f0-9]{32}', frames['native_run_id'])
                        or not re.fullmatch('[a-f0-9]{64}', frames['native_report_sha256'])
                        or type(scene['generic_slot_index']) is not int or scene['generic_slot_index'] != index):
                    return False
                references.add((frames['native_run_id'], frames['native_report_sha256']))
                guests.append(scene['generic_guest'])
            else:
                if (scene['compatibility'] != 'native-motion' or frames['scope'] != 'NATIVE_TEMPORAL'
                        or 'generic_slot_index' in scene or 'generic_guest' in scene):
                    return False
                guests.append(scene['motion_guest'])
        return different_guests(*guests) and len(references) == int(scope == 'BRIDGE_ONLY')
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


def pair_request(record, observed, deadline, candidates):
    generic = 'generic' in record
    need(set(candidates) == (set(PROFILES) if generic else set()), 'Неполный набор описаний')
    mode = b' OWNED-GENERIC-PAIR ' if generic else b' OWNED-NATIVE-PAIR '
    raw = live.request(record, observed, deadline, queue_mode=True)
    prefix = raw.replace(b' OWNED-STARTUP-QUEUE-CONTROL ', mode)[:-1]
    for profile in PROFILES if generic else ():
        prefix += b' ' + hashlib.sha256(candidates[profile]).hexdigest().encode('ascii')
    return prefix + b'\n'


def pair_failure(record, control):
    raw = live.fields(ops.read(control / 'result', 4096), 'AEHL-CAL-RESULT-2')
    stage = raw.get('stage', '')
    if raw.get('build') != record['build_id'] or not re.fullmatch('[a-zA-Z0-9_-]{1,96}', stage):
        return 'Неподтверждённый отказ'
    message = 'Наблюдатель остановился на этапе ' + stage
    for profile in PROFILES:
        scene, folder = record['scene_records'][profile], control / profile
        if 'generic' in record and os.path.lexists(folder / 'generic-failure'):
            message += ' ' + profile + ' ' + generic_failure(scene, folder, raw)
        for state in job_states(scene):
            path = folder / ('response-' + state)
            if not os.path.lexists(path):
                continue
            info = live.fields(ops.read(path, 4096), 'AEHL-CAL-QUEUE-1')
            if info.get('status') != 'REFUSED':
                continue
            message += ' ' + profile + '/' + state
            for key in ('stage', 'reason', 'controls_diagnostic', 'error_number', 'error_line', 'error_ae_code'):
                value = info.get(key, '')
                if value and value.isascii() and value.isprintable():
                    message += ' ' + key + '=' + value[:3000]
    return message


def run_pair(report, sources=None, native_reference=None):
    raw = manifest()
    record = raw
    kit = live.pair_kit()
    control = ops.OUT / 'control'
    generic = 'generic' in raw
    need(record.get('scene_pair') is True and generic == (sources is not None) == (native_reference is not None),
         'Неверный профиль двух сцен')
    ops.private_directory(control, empty=True)
    for profile in PROFILES:
        folder = control / profile
        folder.mkdir(mode=0o700)
        for job in job_states(dict(scene_profile=profile, compatibility='native-motion')):
            (folder / ('queue-' + job)).mkdir(mode=0o700)
    isolated = record.get('isolated_glow') is True
    if isolated:
        need(generic and record['generic_auto'] is True, 'Изоляция доступна только при проверке моста')
        report.update(isolated_glow=True, isolation_policy_sha256=isolation_check(record, sources))
        child, observed, check_host, wait_for = launch_host(record, control, isolated_bundle=sources['glow'])
    else:
        child, observed, check_host, wait_for = launch_host(record, control)
    deadline = int(time.time()) + 590
    stop = time.monotonic() + 590

    def guard():
        check_host()
        need(time.time() < deadline and time.monotonic() < stop, 'Истёк срок проверки')
        need(not any(os.path.lexists(control / name) for name in ('result', 'request')), 'Сеанс уже завершён или занят')

    candidates = {}
    proof = None

    def verify_absence():
        if isolated:
            need(reference.absence_proof(record, control, observed, deadline) == proof, 'Изменился исходный реестр')

    if generic:
        record = kit.bind_pair(raw, ops.OUT, sources)
        record['native_reference'], record['native_reference_sha256'] = native_reference
        if isolated:
            request = reference.absence_request(record, observed, deadline)
            ops.record('absence-intent.json', dict(build=record['build_id'], process=observed, deadline=deadline,
                       policy_sha256=report['isolation_policy_sha256'], request_sha256=hashlib.sha256(request).hexdigest()))
            need(not os.path.lexists(control / 'absence-proof'), 'Преждевременная квитанция отсутствия')
            ops.installed()
            guard()
            live.publish(control, request, 'absence-request')
            wait_for('absence-proof', stop)
            guard()
            proof = reference.absence_proof(record, control, observed, deadline)
            for profile in PROFILES:
                ops.private_directory(ops.OUT / profile / 'private', empty=True)
        for profile in PROFILES:
            scene = record['scene_records'][profile]
            inspect_runtime(scene, generic_package())
            guard()
        _, prior = reference.pair_reference(record)
        need(new_process(prior['owned_process'], observed), 'Требуется новый процесс')
        ops.installed()
        guard()
        verify_absence()
        installed = kit.install_pair(record, ops.OUT, ops.rename_exclusive)
        verify_pair(ops.MEDIA / ops.BUNDLE, installed=True, bound=record)
        for profile in PROFILES:
            scene = record['scene_records'][profile]
            candidates[profile] = generic_package().descriptor(scene, observed, deadline)
            guard()
            live.publish(control / profile, candidates[profile], 'generic-candidate')

    def verify():
        need(manifest() == raw, 'Изменился манифест')
        verify_absence()
        inventory = kit.verify_pair(record, ops.OUT, installed=generic)
        if generic:
            need(inventory == installed, 'Изменились установленные копии')
        for profile, data in candidates.items():
            need(ops.read(control / profile / 'generic-candidate', len(data)) == data,
                 'Изменился выбор эффекта')
        ops.installed()

    request = pair_request(record, observed, deadline, candidates)
    ops.record('intent.json', dict(build=record['build_id'], process=observed, deadline=deadline,
                                   request_sha256=hashlib.sha256(request).hexdigest()))
    verify()
    guard()
    live.publish(control, request)
    proofs = {}

    def wait(path):
        while not os.path.lexists(path):
            if os.path.lexists(control / 'result') and not os.path.lexists(path):
                raise ValueError(pair_failure(record, control))
            need(child.poll() is None and time.monotonic() < stop, 'Нет ответа AE')
            time.sleep(0.05)
        need(time.monotonic() < stop and time.time() < deadline, 'Срок проверки истёк')

    for profile in PROFILES:
        path = control / profile / 'cleanup-safe'
        wait(path)
        proof = ops.read(path, 1024)
        age = time.time() - path.stat().st_mtime
        check_host()
        wait(path.parent / 'result')
        result = ops.read(path.parent / 'result', 4096)
        live.cleanup_proof(proof, record['scene_records'][profile], observed, age, result)
        proofs[path] = proof
        proofs[path.parent / 'result'] = result
    wait(control / 'result')
    need(ops.read(control / 'result', 4096) == result, 'Нет общего результата проверки')
    check_host()
    verify()
    proofs[control / 'request'] = request
    need(all(ops.read(path, len(data)) == data for path, data in proofs.items()), 'Квитанции изменились')
    checked = reference.pair_evidence(record, control, observed)
    report.update(scene_pair=checked, registration='PASS', registration_scope='BRIDGE_ONLY' if generic else 'NATIVE',
                  owned_process=observed)
    if pair_status(report, diagnostic=True):
        print('Twixtor показывает оранжевый крест. Результат только для диагностики.', flush=True)
    else:
        need(pair_status(report), 'Не подтверждены оба проекта')
    check_host()
    live.write(control / 'checked.json', json.dumps(checked, indent=2).encode())
    inventory = ops.fingerprint(control)
    print('Оба проекта сохранены и проверены. Штатно закройте только тестовый AE. PID', child.pid, flush=True)
    report['exit_code'] = child.wait()
    ops.check_absent()
    verify()
    need(report['exit_code'] == 0 and inventory == ops.fingerprint(control)
         and reference.pair_evidence(record, control, observed) == checked, 'Изменились результаты двух сцен')
    report['absence'] = True


def fixture():
    return live.load('glow_reference', HERE / 'native_baseline.py')


def pick_status(report):
    try:
        frames = report['frames']
        count = frames['different_pixels']
        hashes = [frames['jobs'][name]['rgba_sha256'] for name in ('OFF', 'ON', 'REPEAT')]
        proof = report['absence_proof']
        return (report['pick_render'] is True and report['selection'] == 'MANUAL'
                and report['registration_scope'] == 'BRIDGE_ONLY'
                and report['application'] == report['registration'] == 'PASS'
                and not {'isolated_glow', 'scene_pair', 'native_reference_sha256'}.intersection(report)
                and selected_slot(report) and report['generic_capture'] == 'GENERIC_CAPTURE=PASS\n'
                and all(re.fullmatch('[a-f0-9]{64}', report[key]) for key in
                        ('isolation_policy_sha256', 'generic_catalog_sha256', 'generic_engine_sha256'))
                and frames['scope'] == 'BRIDGE_PICK_RENDER' and frames['scene_profile'] == 'pick'
                and frames['native_comparison'] == 'NOT_RUN' and frames['license'] == 'UNKNOWN'
                and frames['pixel_status'] == 'PASS' and frames['visual_change'] is True
                and frames['repeat_identical'] is True and frames['render_only'] is True
                and all(re.fullmatch('[0-9a-f]{64}', digest) for digest in hashes)
                and hashes[0] != hashes[1] == hashes[2]
                and all(proof[key] == str(report['generic_guest'][key]) for key in ('flags', 'flags2'))
                and type(count) is int and 0 < count <= 128 * 96 and set(frames['jobs']) == {'OFF', 'ON', 'REPEAT'}
                and absent_registry(report))
    except (TypeError, KeyError, ValueError, AttributeError, IndexError):
        return False


def check_empty_choices(folder, identity):
    need(generic_package().private_identity(folder) == identity and not any(folder.iterdir()),
         'Нужна пустая личная папка для выбора эффекта')


def stage_choices(record, folder, catalog, identity, guard):
    """Publish verified diagnostic copies only after the launcher's ready barrier."""
    kit = generic_package()
    root = kit.private_root(record, ops.OUT)
    check_empty_choices(folder, identity)
    copies = {}
    for index, (source, guest) in enumerate(catalog.items()):
        guard()
        need(kit.selection(source, root) == guest, 'Изменился исходный пакет')
        target = kit.copy_bundle(source, guest, ops.OUT / ('choice-stage-' + str(index)))
        need(kit.selection(target, root) == guest, 'Не совпала проверочная копия')
        inventory = kit.inventory(target)
        destination = folder / source.name
        guard()
        need(kit.private_identity(folder) == identity and set(folder.iterdir()) == set(copies),
             'Папка выбора изменилась')
        ops.rename_exclusive(target, destination)
        need(kit.inventory(destination) == inventory and kit.selection(destination, root) == guest
             and kit.selection(source, root) == guest, 'После публикации пакет изменился')
        copies[destination] = guest
    guard()
    return copies


def reload_choices(record, folder, catalog, external, report, control, observed, deadline, stop, guard, wait_for):
    guard()
    identity = external['identity']
    check_empty_choices(folder, identity)
    ready = control / 'ready'
    proof = dict(process=observed, ready_sha256=ops.sha(ready), ready_ns=ready.stat().st_mtime_ns,
                 empty_after_ready_ns=time.time_ns(), identity=identity)
    need(report['choice_origin']['empty_before_launch_ns'] <= proof['ready_ns'] <= proof['empty_after_ready_ns'],
         'Нарушен порядок появления файлов')
    ops.record('choices-ready.json', proof)
    report['choice_ready'] = proof
    expected = stage_choices(record, folder, catalog, identity, guard) if external['stage'] else None
    data = runtime_pick(record, observed, deadline).replace(b' OWNED-GENERIC-PICK ', b' OWNED-GENERIC-RELOAD ')
    guard()
    need(not os.path.lexists(control / 'pick-refreshed'), 'Преждевременное обновление списка')
    live.publish(control, data, 'pick-reload')
    wait_for('pick-refreshed', stop)
    guard()
    need(ops.read(control / 'pick-refreshed', 1024) == ops.read(control / 'pick-reload', 1024) == data,
         'Изменился запрос обновления')
    candidates = runtime_catalog(record, folder, guard)
    need(generic_package().private_identity(folder) == identity and (expected is None or candidates == expected),
         'Содержимое папки изменилось')
    published = dict(process=observed, refreshed_ns=time.time_ns(), reload_sha256=hashlib.sha256(data).hexdigest(),
                     candidates={str(p): guest['sha256'] for p, guest in candidates.items()})
    ops.record('choices-refreshed.json', published)
    report['choice_refreshed'] = published
    return candidates


def verify_choices(report, control):
    """Recheck the three external catalog checkpoints and their session binding."""
    origin, ready, refreshed = (report[key] for key in ('choice_origin', 'choice_ready', 'choice_refreshed'))
    for name, expected in (('before', origin), ('ready', ready), ('refreshed', refreshed)):
        need(json.loads(ops.read(ops.WORK / ('choices-' + name + '.json')), object_pairs_hook=ops.unique) == expected,
             'Изменился журнал появления пакетов')
    runtime = report['generic']['runtime']
    folder = Path(origin['folder'])
    need(origin['identity'] == ready['identity'] == runtime['catalog_identity']
         and ready['ready_sha256'] == ops.sha(control / 'ready')
         and runtime['catalog_root'] == str(folder) and runtime['external_folder'] is True
         and runtime['reload_sha256'] == refreshed['reload_sha256']
         and ready['process'] == refreshed['process'] == report['owned_process']
         and origin['empty_before_launch_ns'] <= ready['ready_ns'] <= ready['empty_after_ready_ns']
         <= refreshed['refreshed_ns'], 'Нарушена последовательность выбора')
    if not runtime['external_choice']:
        need(refreshed['candidates'][report['generic_source']] == report['generic_guest']['sha256'],
             'Выбранный файл изменился')
    if origin['staged']:
        need({str(folder / Path(path).name): digest for path, digest in origin['originals'].items()}
             == refreshed['candidates'], 'Опубликованы другие пакеты')


def prepare_pick(record, args):
    need(len(args) >= 2 and args[0] == '--runtime-folder' and all(a.isascii() and a.isprintable() for a in args)
         and record.get('pick_render') is True, 'Укажите --runtime-folder ПАПКА')
    folder = Path(args[1])
    check_runtime_folder(folder)
    external = None
    action = ''
    if len(args) == 2:
        candidates = runtime_catalog(record, folder, lambda: None)
    else:
        stage = args[-1] == '--stage-choices'
        pairs = args[2:-1] if stage else args[2:]
        need(2 <= len(pairs) <= 64 and len(pairs) % 2 == 0
             and all(k == '--isolate-bundle' for k in pairs[::2]), 'Укажите --isolate-bundle ПУТЬ')
        sources = tuple(sorted(map(Path, pairs[1::2])))
        isolation_prefix(sources)
        kit = generic_package()
        identity = kit.private_identity(folder)
        check_empty_choices(folder, identity)
        need(folder not in ops.OUT.parents and ops.OUT not in folder.parents and folder != ops.OUT
             and not any(parent.suffix == '.plugin' or parent.name in ('MediaCore', 'Plug-ins')
                         for parent in (folder, *folder.parents)),
             'Создайте отдельную папку вне установки и сборки')
        if stage:
            need(len({p.name.casefold() for p in sources}) == len(sources)
                 and folder.stat().st_dev == ops.OUT.stat().st_dev,
                 'Нужны разные имена пакетов и папка на том же диске')
        candidates = {p: kit.bind_runtime(record, ops.OUT, p)['generic_guest'] for p in sources}
        external = dict(originals=sources, identity=identity, stage=stage)
        action = ('После готовности AE программа поместит копии в ' if stage else
                  'После готовности AE поместите пакеты в ') + str(folder) + '\nНажмите Reload Plugins. '
    isolation_prefix(tuple(sorted(candidates)))
    ops.run_host = lambda report: run_host(report, runtime_folder=folder, catalog=candidates, external=external)
    return (f"Программа временно установит наблюдатель и слоты моста для {len(record['slotset'])} классов PiPL."
            '\nТестовый процесс AE не сможет читать следующие пакеты\n'
            + '\n'.join(map(str, sorted(candidates))) + '\n' + action +
            'Выберите эффект в панели или укажите другой файл .plugin после запуска.'
            '\nПрограмма проверит отсутствие эффекта, затем подготовит копию. Подтвердите подключение в панели.'
            '\nAE сохранит тестовый Motion.aep. Проверим изменение кадра и повторяемость без сравнения со штатным эффектом.'
            '\nНе меняйте проект. Дождитесь результата и штатно закройте тестовый AE.')


def absent_registry(report):
    proof = report['absence_proof']
    guest = report['generic_guest']
    owner = report['owned_process']
    return (proof['image'] == 'ABSENT' and proof['guest_matches'] == '0'
                and proof['uuid'] == guest['uuid'] and proof['match_hex'] == guest['match'].encode().hex()
                and proof['pid'] == str(owner['pid']) and proof['birth'] == str(live.birth(owner))
                and all(proof[k] == report['generic'][stage][k] for stage in ('before', 'connected', 'after')
                        for k in ('registry_sha256', 'count', 'traversed', 'terminal', 'guest_matches')))


def isolated_status(report):
    try:
        frames = report['frames']
        baseline = fixture()
        return (report['isolated_glow'] is True and report['selection'] == 'DIAGNOSTIC'
                and report['generic_slot_index'] == 2 and selected_slot(report)
                and report['generic_capture'] == 'GENERIC_CAPTURE=PASS\n'
                and re.fullmatch('[a-f0-9]{64}', report['isolation_policy_sha256']) is not None
                and report['native_reference_sha256'] == frames['native_report_sha256'] == baseline.FIXTURE_REPORT_SHA
                and frames['native_run_id'] == baseline.FIXTURE_RUN and frames['scene_profile'] == 'glow'
                and frames['scope'] == 'BRIDGE_TEMPORAL' and temporal_jobs(frames)
                and absent_registry(report))
    except (TypeError, KeyError, ValueError, AttributeError):
        return False


def prepare_single(record, args):
    need(not args and record.get('isolated_glow') is True and 'scene_pair' not in record
         and record['generic_auto'] is True and 'slotset' in record, 'Нужен отдельный профиль изоляции')
    baseline = fixture()
    output = str(live.ROOT / 'build-ae-hot-loader' / ('startup-calibration-' + baseline.FIXTURE_RUN))
    pin = baseline.FIXTURE_REPORT_SHA
    native, _ = reference.native_reference(dict(record, scene_profile='glow', native_reference=output,
                                                native_reference_sha256=pin))
    guest = native['second_guest']
    reference.scene_oracle().verify_source('glow', guest)
    source = Path(guest['bundle'])
    ops.run_host = lambda report: run_host(report, runtime_bundle=source, native_reference=(output, pin))
    return ('Один запуск AE. Процесс не сможет читать исходный пакет ' + str(source)
            + '\nПосле проверки реестра и памяти мост подключит отдельную копию S_Glow. SHA-256 ' + guest['sha256']
            + '\nПрограмма сохранит тестовый Motion.aep и сверит три кадра с проверенным эталоном '
            + baseline.FIXTURE_RUN + '.\nНе меняйте проект. Дождитесь результата и штатно закройте тестовый AE.')


def prepare_scene_pair(record, args):
    need(record.get('scene_pair') is True, 'Нужен комплект для двух сцен')
    briefing = ('Один процесс AE создаст и сохранит два тестовых проекта по очереди. '
                'Не меняйте проект. Дождитесь сообщения о проверке.')
    if 'generic' not in record:
        need(not args and record['compatibility'] == 'native-motion', 'Неожиданные аргументы эталона')
        ops.run_host = run_pair
        return briefing + '\nAE штатно применит оба эффекта.'
    need(record['generic_auto'] is True and len(args) == 7 and args[0] == '--runtime-bundle'
         and args[3] == '--native-reference' and args[5] == '--native-reference-sha256'
         and all(arg.isprintable() for arg in args) and re.fullmatch('[0-9a-f]{64}', args[6])
         and Path(args[4]).is_absolute(), 'Укажите два пакета, путь к эталону и SHA-256 отчёта')
    sources = dict(zip(PROFILES, map(Path, args[1:3])))
    native, _ = reference.pair_reference(dict(record, native_reference=args[4], native_reference_sha256=args[6]))
    for profile, source in sources.items():
        guest = native['scene_records'][profile]['motion_guest']
        need(str(source) == guest['bundle'] and source.is_absolute() and source.resolve(strict=True) == source,
             'Не совпал исходный пакет')
        briefing += f"\n{profile} — {source} · {guest['sha256']}"
    ops.run_host = lambda report: run_pair(report, sources, (args[4], args[6]))
    if record.get('isolated_glow'):
        briefing += '\nТестовый AE получит запрет чтения исходного пакета S_Glow. Остальные процессы сохранят доступ.'
    return briefing + '\nМост автоматически подключит проверенные копии обоих эффектов.'


pair_arguments = prepare_scene_pair


def panel_arguments(args):
    need(len(args) == 4 and args[0] == '--runtime-folder' and args[2] == '--test-project'
         and all(a.isprintable() and a.isascii() for a in args),
         'Укажите --runtime-folder ПАПКА --test-project ПУТЬ_К_INPUT.AEP')
    folder, source = Path(args[1]), Path(args[3])
    check_runtime_folder(folder)
    need(source.is_absolute() and source.resolve(strict=True) == source and source.name == 'Input.aep'
         and ops.OUT not in source.parents, 'Нужен исходный тестовый проект шага 5')
    panel = live.load('project_panel', HERE / 'project_panel.py')
    panel.project_data(ops, source)
    ops.run_host = lambda report: panel.run(sys.modules[__name__], report, folder, source)
    return ('Программа временно установит мост и наблюдатель. AE откроет отдельную копию проекта из ' + str(source) +
            '\nНажмите Reload Plugins. Программа проверит эффекты в папке ' + str(folder) +
            '\nВыберите эффект и нажмите Connect. Выделите один слой и нажмите Apply to Selected Layer.'
            '\nДождитесь проверки. Не открывайте другие проекты. Программа не сохранит и не закроет проект автоматически.')


def universal_arguments(record, args):
    option = '--runtime-bundle' if record['generic_auto'] else '--runtime-folder'
    need(len(args) == 9 and args[0] == option and args[3] == '--native-reference'
         and args[6] == '--native-reference-sha256' and all(arg.isprintable() for arg in args),
         f'Нужны {option} ПУТЬ1 ПУТЬ2 --native-reference КАТАЛОГ1 КАТАЛОГ2 --native-reference-sha256 SHA1 SHA2')
    sources = [Path(value) for value in args[1:3]]
    for source in sources:
        if record['generic_auto']:
            need(source.is_absolute() and source.suffix == '.plugin', 'Укажите полный путь к пакету')
        else:
            check_runtime_folder(source)
    references = list(zip(args[4:6], args[7:9]))
    guests, profiles = [], []
    for output, pin in references:
        need(Path(output).is_absolute() and re.fullmatch('[0-9a-f]{64}', pin), 'Некорректная ссылка на эталон')
        native, _ = reference.native_reference(dict(record, native_reference=output, native_reference_sha256=pin))
        guests.append(native['motion_guest'])
        if 'slotset' in record:
            profiles.append(native['scene_profile'])
    if 'slotset' in record:
        kit = generic_package()
        need(set(profiles) == {'glow', 'retime'} and
             {kit.slot_index(g['flags'], g['flags2']) for g in guests} == {1, 2}, 'Нужны два класса и две сцены')
        if record['generic_auto']:
            need(all(str(src) == g['bundle'] for src, g in zip(sources, guests)), 'Не совпали пути эталонов')
    need(different_guests(*guests), 'Нужны разные эффекты с разными флагами')
    ops.run_host = lambda report: run_universal(report, *sources, references)
    briefing = '\nДва отдельных запуска AE. После первого выхода программа сама запустит второй сеанс.'
    for index, (source, guest) in enumerate(zip(sources, guests), 1):
        briefing += f"\n{index}. {source} — {guest['name']} {guest['version']} · {guest['sha256']}"
    if record['generic_auto']:
        return briefing + '\nПрограмма автоматически проверит оба указанных пакета.'
    return briefing + '\nВ каждом сеансе выберите указанный эффект и нажмите Connect.'


if __name__ == '__main__':
    try:
        configure(Path(sys.argv.pop(1)), sys.argv.pop(1))
        briefing = BRIEFING
        record = manifest()
        mode = record.get('skeleton')
        if sys.argv[1:2] == ['--check-two-hosts']:
            check_two_hosts(record, sys.argv[2:])
            raise SystemExit(0)
        if record.get('simplest') == 'project':
            briefing = ('Программа временно установит мост и наблюдатель. Она запустит два тестовых сеанса AE по очереди.\n'
                        'В первом сеансе программа откроет проект с двумя слоями. Нажмите Connect, затем Apply.\n'
                        'После проверки штатно закройте тестовый AE. Во втором сеансе нажмите Connect для проверки копии Project.aep.\n'
                        'Если после перезапуска мост отсутствует в памяти, наблюдатель загрузит проверенный мост из тестовой папки.\n'
                        'На каждое действие есть 180 секунд. Не открывайте другие проекты. Перед закрытием каждого сеанса дождитесь инструкции.')
        elif record.get('simplest') == 'absence':
            briefing = ('Программа временно установит мост и наблюдатель, затем запустит After Effects 2025.\n'
                        'Она проверит отсутствие Simplest в целевой папке, реестре и памяти.\n'
                        'Не открывайте файлы и не меняйте проект. Дождитесь сообщения о проверке.')
        elif 'simplest' in record:
            bridge = record['simplest'] in ('bridge', 'hot')
            briefing = BRIEFING.replace('маркер', 'мост для Simplest' if bridge else 'Simplest')
            briefing += '\nПрограмма сравнит прозрачность при Opacity 20, Opacity 60 и отключённом эффекте.'
            if bridge:
                briefing = briefing.replace('три задания', 'четыре задания')
                if record['simplest'] == 'bridge':
                    briefing += '\nПосле запуска AE мост загрузит отдельную копию Simplest.'
                briefing += '\nПрограмма сохранит и повторно откроет только тестовый проект Simplest.aep.'
            if record['simplest'] == 'hot':
                briefing += '\nПосле запуска программа перенесёт Simplest в тестовую папку.'
                briefing += '\nВ окне AE нажмите Reload Plugins. Проверьте Simplest и нажмите Connect.'
                briefing += '\nПосле выхода программа вернёт Simplest обратно.'
        if mode:
            briefing = BRIEFING.replace('маркер', 'Skeleton' if mode == 'native' else 'мост для Skeleton')
            if mode == 'bridge':
                briefing = briefing.replace('три задания', 'четыре задания')
                briefing += '\nПрограмма сохранит и повторно откроет только тестовый проект Gain.aep.'
        if 'bridge_marker' in record:
            briefing = briefing.replace('маркер и наблюдатель', 'мост и наблюдатель')
            guest = 'PiPL-only' if record.get('compatibility') == 'pipl' else '7666'
            briefing += '\nПосле запуска AE мост загрузит частную копию маркера ' + guest + '.'
        if record.get('scene_pair'):
            if sys.argv[1:] != ['--recover']:
                briefing = prepare_scene_pair(record, sys.argv[1:])
                del sys.argv[1:]
        elif record.get('pick_render'):
            if sys.argv[1:] != ['--recover']:
                briefing = prepare_pick(record, sys.argv[1:])
                del sys.argv[1:]
        elif record.get('isolated_glow'):
            if sys.argv[1:] != ['--recover']:
                briefing = prepare_single(record, sys.argv[1:])
                del sys.argv[1:]
        elif record.get('generic_project'):
            if sys.argv[1:] != ['--recover']:
                briefing = panel_arguments(sys.argv[1:])
                del sys.argv[1:]
        elif 'generic' in record:
            briefing = BRIEFING.replace('маркер и наблюдатель', 'универсальный мост и наблюдатель')
            if record['generic'] == 'universal':
                briefing = briefing.replace('одну композицию', 'две композиции').replace('три задания', 'шесть заданий')
                if 'slotset' in record:
                    briefing = briefing.replace('универсальный мост', 'три слота моста').replace('шесть заданий', 'задания по эталону')
                briefing += '\nВ каждом сеансе программа сохранит тестовый проект Motion.aep.'
            elif record['generic'] == 'motion':
                briefing = briefing.replace('одну композицию', 'две композиции').replace('три задания', 'четыре задания')
                briefing += '\nПрограмма сохранит тестовый проект Motion.aep.'
            briefing += '\nПосле запуска AE программа проверит и скопирует эффект в отдельную папку.'
            if record.get('generic_runtime'):
                if record['generic'] == 'universal':
                    if sys.argv[1:] != ['--recover']:
                        briefing += universal_arguments(record, sys.argv[1:])
                        del sys.argv[1:]
                elif record['generic_auto'] and sys.argv[1:] != ['--recover']:
                    need(len(sys.argv) == 3 and sys.argv[1] == '--runtime-bundle'
                         and Path(sys.argv[2]).is_absolute() and sys.argv[2].isprintable(),
                         'Укажите --runtime-bundle и полный путь к тестовому эффекту')
                    runtime_bundle = Path(sys.argv[2])
                    del sys.argv[1:]
                    ops.run_host = lambda report: run_host(report, runtime_bundle)
                    briefing += '\nДиагностический выбор — ' + str(runtime_bundle)
                elif not record['generic_auto']:
                    if sys.argv[1:2] == ['--runtime-folder']:
                        need(len(sys.argv) == 3 and sys.argv[2].isascii() and sys.argv[2].isprintable(),
                             'Укажите --runtime-folder и полный путь к папке эффектов')
                        folder = Path(sys.argv[2])
                        check_runtime_folder(folder)
                        del sys.argv[1:]
                        ops.run_host = lambda report: run_host(report, runtime_folder=folder)
                        briefing += '\nПрограмма проверит только эффекты в папке ' + str(folder)
                    briefing += '\nВыберите файл в панели. Сверьте эффект и нажмите Connect.'
            else:
                briefing += '\nИсточник — ' + record['generic_source'] + '\nSHA-256 — ' + record['generic_guest']['sha256']
                briefing += ('\nПрограмма автоматически выберет этот эффект для проверки.' if record['generic_auto'] else
                             '\nВ панели нажмите Reload Plugins. Сверьте эффект и нажмите Connect.')
        if record.get('compatibility') == 'native-motion' and not record.get('scene_pair'):
            briefing = BRIEFING.replace('одну композицию', 'две композиции').replace('три задания', 'шесть заданий')
            if 'scene_profile' in record:
                briefing = briefing.replace('шесть заданий', str(len(job_states(record))) + ' задания')
            briefing += '\nAE штатно применит ' + record['motion_guest']['bundle'] + ' и сохранит тестовый проект Motion.aep.'
        if record.get('compatibility') == 'rsmb':
            briefing = briefing.replace('одну композицию', 'две композиции').replace('три задания', 'четыре задания')
            briefing += '\nAE применит установленный RSMB 6.4.1 к движущемуся объекту. Программа сохранит тестовый проект Motion.aep.'
        raise SystemExit(ops.main(briefing, final_status, lambda: verify_pair(ops.MEDIA / ops.BUNDLE)))
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
