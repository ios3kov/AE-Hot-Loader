"""Single-use diagnostic kit. Reuse the frozen probe's installation and recovery transaction."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'binding_probe'))
import run_once as ops
from run_once import require, read, sha

MARKER_ID = '7666fbbb5bc649d4bf87db9f53b8a738'
MARKER = 'AEHLMarker' + MARKER_ID[:12]
CONTENTS = MARKER + '.plugin/Contents/'
MARKER_FILES = {
    CONTENTS + 'Info.plist': 627,
    CONTENTS + '_CodeSignature/CodeResources': 2476,
    CONTENTS + 'MacOS/' + MARKER: 55168,
    CONTENTS + 'Resources/' + MARKER + '.rsrc': 642,
}


def copies():
    kit = ops.OUT / 'kit'
    return {ops.MEDIA / ops.BUNDLE: kit / 'AEHotLoaderAgent.plugin',
            ops.PANELS / ops.PANEL: kit / 'AE Hot Loader.jsx'}


def manifest():
    ops.private_directory(ops.OUT)
    path = ops.OUT / 'manifest.json'
    raw = read(path)
    require(hashlib.sha256(raw).hexdigest() == ops.MANIFEST_SHA, 'Изменился манифест')
    return json.loads(raw, object_pairs_hook=ops.unique)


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


def selected_files(spec):
    """Recheck only the four pinned data files, never enumerate the host's files."""
    root = ops.OUT / 'selected-reference'
    require(str(root) == spec.get('selected_root'), 'Изменился путь к эталону')
    ops.private_directory(root)
    prefix = root.name + '/'
    pins = {key[len(prefix):]: value for key, value in spec['files'].items() if key.startswith(prefix)}
    require(pins.keys() == MARKER_FILES.keys(), 'Другой состав эталона')
    binary = pins[CONTENTS + 'MacOS/' + MARKER]
    resource = pins[CONTENTS + 'Resources/' + MARKER + '.rsrc']
    require(spec['selected_reference'] ==
            f'LOCAL_SNAPSHOT_READY:{MARKER_ID}:4:58913:{binary}:{resource}:NOT_RUN',
            'Другая квитанция эталона')
    files = {}
    for name, size in MARKER_FILES.items():
        path = root / name
        ops.no_links(path)
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600 and
                    info.st_uid == os.getuid() and info.st_nlink == 1 and info.st_size == size,
                    'Изменились свойства файла эталона')
            digest = hashlib.sha256(stream.read(size + 1)).hexdigest()
            current = path.lstat()
            require(digest == pins[name] and os.path.samestat(info, current) and
                    info.st_ctime_ns == current.st_ctime_ns, 'Изменился файл эталона')
            files[path] = dict(name=name, device=info.st_dev, inode=info.st_ino, size=size,
                               sha256=digest, ctime_ns=info.st_ctime_ns)
    return files


def parse_selected_fds(raw, pid, files):
    # Darwin -F0 terminates each field with NUL and each record with a newline.
    # No descriptor filter: a txt/mem mapping, alias or extra FD must fail.
    require(len(raw) <= 32768, 'Слишком длинный список файлов эталона')
    rows = raw.split(b'\0\n')
    require(len(files) == 4 and len(rows) == 6 and
            rows[0] == f'p{pid}'.encode() and rows[-1] == b'', 'Неполный список файлов эталона')
    pending = {os.fsencode(path): info for path, info in files.items()}
    seen = set()
    result = []
    for row in rows[1:-1]:
        fields = row.split(b'\0')
        require(len(fields) == 7 and re.fullmatch(rb'f(0|[1-9][0-9]{0,8})', fields[0])
                and fields[1:3] == [b'ar', b'tREG'] and fields[6].startswith(b'n'),
                'Ожидались только обычные файлы эталона для чтения')
        fd = int(fields[0][1:])
        info = pending.pop(fields[6][1:], None)
        require(info is not None and fd not in seen and fields[3:6] == [
            f"D{info['device']:#x}".encode(), f"s{info['size']}".encode(), f"i{info['inode']}".encode()
        ], 'Другой объект или повторный дескриптор эталона')
        seen.add(fd)
        result.append(dict(info, fd=fd, access='r'))
    return sorted(result, key=lambda item: item['name'])


def sample_selected(spec, identity):
    pid = identity['pid']
    require(type(pid) is int and pid > 0 and ops.process_identity(pid) == identity, 'Другой процесс')
    files = selected_files(spec)
    result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-F0faDitsn',
                             *map(str, files)], capture_output=True, timeout=10)
    require(result.returncode == 0 and not result.stderr, 'Не получен список файлов эталона')
    observed = parse_selected_fds(result.stdout, pid, files)
    require(selected_files(spec) == files and ops.process_identity(pid) == identity,
            'Во время проверки изменился процесс или эталон')
    return dict(pid=pid, start=identity['start'], files=observed, marker_mapping='NOT_OBSERVED')


def verify_completion(spec, owner, result):
    require(owner.endswith('\n') and owner.count('\n') == 1, 'Некорректный владелец')
    request, _, response = result.partition('|')
    expected = owner
    if 'selected_reference' in spec:
        expected = owner[:-1] + '|' + spec['selected_reference'] + '\n'
    require(response == expected and re.fullmatch('[0-9]{13}-1-[0-9]{1,12}', request),
            'Чужой ответ или повторная заявка')
    return request


def selected_completion(path, spec, owner):
    before = path.lstat()
    text = read(path, 512).decode('ascii')
    verify_completion(spec, owner, text)
    current = path.lstat()
    require(os.path.samestat(before, current) and before.st_ctime_ns == current.st_ctime_ns,
            'Во время проверки изменился ответ агента')
    return text, current.st_dev, current.st_ino, current.st_ctime_ns, current.st_mtime_ns


def observe_host(report, spec, control, child):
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
    selected = 'selected_reference' in spec
    if selected:
        before = sample_selected(spec, identity)
        report['selected_observations'] = {'before_ready': before}
        report['selected_observed_ns'] = {'before_ready': time.time_ns()}
        require(child.poll() is None, 'AE вышел до сигнала готовности')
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
    live_result = None
    if selected:
        require(child.poll() is None and result_path.exists() and time.monotonic() < deadline,
                'Нет своевременного ответа работающего AE')
        # Sample before the slower installation checks and before asking the
        # user to close the host. Do not accept an answer created during exit.
        live_result = selected_completion(result_path, spec, owner)
        after = sample_selected(spec, identity)
        report['selected_observations']['after_completed'] = after
        report['selected_observed_ns']['after_completed'] = time.time_ns()
        require(after == before, 'Изменились открытые файлы эталона')
        require(selected_completion(result_path, spec, owner) == live_result and child.poll() is None,
                'Изменился ответ или AE уже вышел')
    if child.poll() is None:
        check_live()
    elif selected:
        raise ValueError('AE вышел до завершения проверки')
    return ready, check_owner, live_result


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
    if 'selected_reference' in spec:
        # Failed observations still need a normal exit before journal recovery.
        # The supervisor handles a timeout without terminating any process.
        try:
            ready, check_owner, live_result = observe_host(report, spec, control, child)
        finally:
            if child.poll() is None:
                print('Штатно закройте только пустой тестовый AE. Дождитесь восстановления.', flush=True)
            report['exit_code'] = child.wait(timeout=300)
    else:
        ready, check_owner, live_result = observe_host(report, spec, control, child)
        if child.poll() is None:
            print('Штатно закройте только пустой тестовый AE. Дождитесь восстановления.', flush=True)
        report['exit_code'] = child.wait()
    ops.check_absent()
    require(report['exit_code'] == 0, 'Нештатный выход AE')
    ops.installed()
    check_owner()
    owner_path, result_path = control / 'owner.txt', control / 'completed.txt'
    require(set(control.iterdir()) == {owner_path, control / 'ready.json', result_path} and
            json.loads(read(control / 'ready.json')) == ready, 'Неполный результат проверки')
    owner = ready['owner'] + '\n'
    if 'selected_reference' in spec:
        require(selected_completion(result_path, spec, owner) == live_result,
                'После выхода изменился ответ агента')
        result = live_result[0]
    else:
        result = read(result_path, 512).decode('ascii')
    request = verify_completion(spec, owner, result)
    started = ready['started_ms']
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
