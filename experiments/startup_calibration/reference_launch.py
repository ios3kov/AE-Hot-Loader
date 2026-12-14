"""Supervise a single reference. No AE operation at import or packaging time."""
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time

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
    if 'simplest' in record:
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


def final_status(report):
    if 'simplest_absence' in report:
        success = (report.get('application') == report.get('render') == 'NOT_RUN' and 'frames' not in report
                   and report.get('registration_scope') == 'BRIDGE_ONLY'
                   and isinstance(report['simplest_absence'], dict)
                   and report['simplest_absence'].get('status') == 'PASS')
    else:
        success = (report.get('application') == 'PASS' and isinstance(report.get('frames'), dict)
                   and report['frames'].get('pixel_status') == 'PASS')
    if 'hot' in report:
        success = (success and report.get('hot_refusals') == dict(replaced='REFUSED', incompatible='REFUSED')
                   and report.get('registration_scope') == 'BRIDGE_ONLY' and report.get('hot_restored') is True)
    if (success and report.get('registration') == 'PASS'
            and type(report.get('exit_code')) is int and report['exit_code'] == 0
            and report.get('absence') is True and report.get('cleanup') == 'RESTORED'
            and report.get('recovery_only') is False and 'error' not in report and 'cleanup_error' not in report):
        return 'PASS'
    return 'NOT_VERIFIED'


def manifest():
    path = ops.OUT / 'manifest.json'
    ops.private_directory(ops.OUT)
    need(ops.sha(path) == ops.MANIFEST_SHA, 'Изменился манифест')
    record = json.loads(ops.read(path), object_pairs_hook=ops.unique)
    version = 557057 if record.get('skeleton') == 'native' else 0x8001
    if 'simplest' in record:
        need(record['simplest'] in ('native', 'bridge', 'absence', 'hot') and 'skeleton' not in record and 'bridge_marker' not in record,
             'Неверный режим Simplest')
        version = live.SIMPLEST_VERSION if record['simplest'] == 'native' else 0x8001
    need(record.get('reference_queue') is True and re.fullmatch('[0-9a-f]{32}', record['run_id'])
         and record['marker_version'] == version
         and not any(record.get(k) for k in
         ('resource_only_marker', 'registration_route_discriminator', 'leased_match', 'trace_identity',
          'guarded_idle', 'snapshot_match', 'terminal_reader')), 'Неизвестная сборка')
    return record


def verify_pair(folder, installed=False):
    record = manifest()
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
    ops.run_host = run_host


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


def verify_cleanup(record, control, observed):
    raw = ops.read(control / 'result', 4096)
    result = live.fields(raw, 'AEHL-CAL-RESULT-2')
    need(result.get('build') == record['build_id'], 'Другая сборка наблюдателя')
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
    if 'simplest' in record:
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
    if record.get('simplest') in ('bridge', 'hot'):
        need(not os.path.lexists(control / 'simplest-refusal'), 'Наблюдатель отклонил проверку Simplest')
        kit = live.simplest_package()
        native = kit.native_frames(record['sdk_files'], reference)
        for state, job in checked['frames']['jobs'].items():
            expected = native['B' if state == 'REOPEN' else state]
            need(kit.digest(expected) == job['rgba_sha256'], 'Эталон Simplest не совпал с кадром ' + state)
    return checked


def run_host(report):
    record = manifest()
    control = ops.OUT / 'control'
    ops.private_directory(control, empty=True)
    for state in job_states(record):
        (control / ('queue-' + state)).mkdir(mode=0o700)
    env = {k: v for k, v in os.environ.items() if not k.startswith(('AEHL_', 'AE_HOT_LOADER_'))}
    env['AEHL_STARTUP_CALIBRATION_TOKEN'] = record['token']
    print('Запускаю отдельный AE. Не меняйте проект.', flush=True)
    hot = record.get('simplest') == 'hot'
    if hot or record.get('simplest') == 'absence':
        verify_pair(ops.MEDIA / ops.BUNDLE)
    ops.check_absent()
    child = subprocess.Popen([str(ops.preflight.HOST)], env=env, cwd=ops.WORK, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    observed = ops.process_identity(child.pid)
    need(observed['pid'] == child.pid and observed['executable'] == str(ops.preflight.HOST),
         'Другой процесс AE')

    def check_host():
        ops.only_host(child.pid)
        need(child.poll() is None and ops.process_identity(child.pid) == observed, 'Процесс изменился')

    def wait_for(name, stop):
        while not (control / name).exists():
            if name.startswith('hot-') and os.path.lexists(control / 'result'):
                raise ValueError('Наблюдатель завершил проверку до подтверждения. Не повторяйте запрос.')
            need(child.poll() is None and time.monotonic() < stop, 'Нет ответа AE. Не повторяйте запуск.')
            time.sleep(0.1)
        check_host()

    wait_for('ready', time.monotonic() + 180)
    live.ready_identity(ops.read(control / 'ready', 512), record, observed)
    ops.installed()
    verify_pair(ops.MEDIA / ops.BUNDLE)
    deadline = int(time.time()) + 110
    stop = time.monotonic() + 120
    bridge = 'bridge_marker' in record
    request = queue_request(record, observed, deadline)
    ops.record('intent.json', dict(build=record['build_id'], process=observed, deadline=deadline))
    check_host()
    live.publish(control, request)
    baseline = None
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
    live.write(control / 'checked.json', json.dumps(checked, indent=2).encode())
    if record.get('simplest') == 'absence':
        print('AE зарегистрировал мост. Simplest отсутствует в папке, реестре и памяти. PID', child.pid, flush=True)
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
    if hot:
        ops.check_absent()
        kit.restore_hot(record, ops.OUT, ops.rename_exclusive)
        report['hot_restored'] = True


if __name__ == '__main__':
    try:
        configure(Path(sys.argv.pop(1)), sys.argv.pop(1))
        briefing = BRIEFING
        record = manifest()
        mode = record.get('skeleton')
        if record.get('simplest') == 'absence':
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
            briefing += '\nПосле запуска AE мост загрузит частную копию маркера 7666.'
        raise SystemExit(ops.main(briefing, final_status, lambda: verify_pair(ops.MEDIA / ops.BUNDLE)))
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
