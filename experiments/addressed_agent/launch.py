"""Single-use diagnostic kit. Reuse the frozen probe's installation and recovery transaction."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'binding_probe'))
import run_once as ops
from run_once import require, read, sha


def copies():
    kit = ops.OUT / 'kit'
    return {ops.MEDIA / ops.BUNDLE: kit / 'AEHotLoaderAgent.plugin',
            ops.PANELS / ops.PANEL: kit / 'AE Hot Loader.jsx'}


def manifest():
    ops.private_directory(ops.OUT)
    path = ops.OUT / 'manifest.json'
    require(sha(path) == ops.MANIFEST_SHA, 'Изменился манифест')
    return json.loads(read(path), object_pairs_hook=ops.unique)


def artifact():
    spec = manifest()
    require(not os.path.lexists(ops.OUT / 'run'), 'Комплект уже использован')
    if 'selected_reference' in spec:
        selected = ops.OUT / 'selected-reference'
        require(spec.get('selected_root') == str(selected), 'Изменился путь к эталону')
        ops.private_directory(selected)
    files = {}
    for path in ops.OUT.rglob('*'):
        ops.no_links(path)
        if not path.is_dir() and path not in (ops.OUT / 'manifest.json', ops.OUT / 'RUN_ONCE.command'):
            files[str(path.relative_to(ops.OUT))] = sha(path)
    require(files == spec['files'], 'Изменился комплект')
    ops.signed(ops.OUT / 'kit/AEHotLoaderAgent.plugin')


def loaded(pid):
    module = ops.MEDIA / ops.BUNDLE / 'Contents/MacOS/AEHotLoaderAgent'
    result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-d', 'txt',
                             '-Ffn', str(module)], text=True, capture_output=True, timeout=10)
    require(result.returncode == 0 and not result.stderr and
            result.stdout.splitlines() == ['p' + str(pid), 'ftxt', 'n' + str(module)],
            'Не удалось подтвердить загрузку ' + str(module))


def verify_completion(spec, owner, result):
    require(owner.endswith('\n') and owner.count('\n') == 1, 'Некорректный владелец')
    request, _, response = result.partition('|')
    expected = owner
    if 'selected_reference' in spec:
        expected = owner[:-1] + '|' + spec['selected_reference'] + '\n'
    require(response == expected and re.fullmatch('[0-9]{13}-1-[0-9]{1,12}', request),
            'Чужой ответ или повторная заявка')
    return request


def run_host(report):
    spec = manifest()
    control = ops.OUT / 'run'
    control.mkdir(mode=0o700)
    ops.private_directory(control, empty=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(('AEHL_', 'AE_HOT_LOADER_'))}
    env['AEHL_DIAGNOSTIC_EVIDENCE'] = str(control)
    print('Не открывайте проекты. Дождитесь проверки агента.', flush=True)
    ops.check_absent()
    child = subprocess.Popen([str(ops.preflight.HOST)], env=env, cwd=ops.WORK, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pid = child.pid
    identity = ops.process_identity(pid)
    require(identity['pid'] == pid and identity['executable'] == str(ops.preflight.HOST),
            'Другой исполняемый файл')
    seconds, micros = map(int, identity['start'].split('.'))
    require(seconds > 0 and 0 <= micros < 1000000, 'Нет времени запуска AE')
    birth = seconds * 1000000 + micros
    owner_path = control / 'owner.txt'
    result_path = control / 'completed.txt'
    deadline = time.monotonic() + 120
    while not owner_path.exists():
        require(child.poll() is None and time.monotonic() < deadline, 'Нет ответа агента')
        time.sleep(0.2)
    owner = read(owner_path, 400).decode('ascii')
    suffix = f":{ops.BUILD}:{spec['commit']}:true:aarch64-apple-darwin:0.1.0:diagnostics-only-v1\n"
    require(re.fullmatch(f'{pid}:{birth}:(?!0{{32}}:)[0-9a-f]{{32}}' + re.escape(suffix), owner),
            'Другой агент или сеанс')
    bridge = Path.home() / 'Library/Application Support/AE Hot Loader/bridge'
    claim = bridge / f'diagnostic-{pid}-{birth}.owner'

    def check_owner():
        ops.private_directory(control)
        require(read(owner_path, 400) == read(claim, 400) == owner.encode() and
                not os.path.lexists(claim.with_suffix('.conflict')), 'Конфликт агентов')

    def check_live():
        ops.only_host(pid)
        loaded(pid)
        ops.installed()
        check_owner()
        require(child.poll() is None and ops.process_identity(pid) == identity, 'Процесс изменился')

    check_live()
    require(set(control.iterdir()) == {owner_path}, 'Неожиданный результат до открытия панели')
    started = time.time_ns() // 1000000
    ready = dict(pid=pid, panel=ops.PANEL, owner=owner[:-1], started_ms=started, timeout_seconds=300)
    report.update(ready, module_loaded=True)
    ops.record('owner.json', ready)
    temporary = control / 'ready.tmp'
    with temporary.open('x') as stream:
        json.dump(ready, stream)
    ops.rename_exclusive(temporary, control / 'ready.json')
    print('Проверен тестовый AE с PID', pid, flush=True)
    print('В пустом тестовом AE откройте Window → ' + ops.PANEL + ' и нажмите Diagnostics один раз.')
    print('Срок — пять минут. При наличии пользовательской работы остановитесь.', flush=True)
    deadline = time.monotonic() + 300
    while not result_path.exists() and child.poll() is None and time.monotonic() < deadline:
        time.sleep(0.2)
    if child.poll() is None:
        check_live()
        print('Штатно закройте только пустой тестовый AE. Дождитесь восстановления.', flush=True)
    report['exit_code'] = child.wait()
    ops.check_absent()
    require(report['exit_code'] == 0, 'Нештатный выход AE')
    ops.installed()
    check_owner()
    require(set(control.iterdir()) == {owner_path, control / 'ready.json', result_path} and
            json.loads(read(control / 'ready.json')) == ready, 'Неполный результат проверки')
    result = read(result_path, 512).decode('ascii')
    request = verify_completion(spec, owner, result)
    clicked = int(request[:13])
    finished = result_path.stat().st_mtime_ns // 1000000
    require(started <= clicked <= started + 300000 and clicked <= finished < clicked + 30000,
            'Устаревшая заявка')
    report.update(visibility='DIAGNOSTIC_CONFIRMED', request_id=request)
    if 'selected_reference' in spec:
        report.update(selected_reference=spec['selected_reference'], registration='NOT_RUN')


def configure(out, digest):
    # In this isolated interpreter only, supply the diagnostic kit and host
    # adapter to the original supervisor. Its frozen source stays unchanged.
    ops.OUT, ops.MANIFEST_SHA = out, digest
    spec = manifest()
    require(re.fullmatch('[0-9a-f]{32}', spec['build_id']) and
            re.fullmatch('[0-9a-f]{40}', spec['commit']), 'Недопустимый номер сборки')
    ops.BUILD = spec['build_id']
    ops.WORK = Path.home() / 'Library/Application Support' / ('AEHL-diagnostic-' + ops.BUILD)
    ops.BUNDLE = 'AEHLDiagnostics-' + ops.BUILD[:12] + '.plugin'
    ops.PANEL = 'AEHL Diagnostics ' + ops.BUILD[:12] + '.jsx'
    ops.copies, ops.artifact, ops.run_host = copies, artifact, run_host


if __name__ == '__main__':
    try:
        configure(Path(__file__).resolve().parents[2], sys.argv.pop(1))
        raise SystemExit(ops.main())
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
