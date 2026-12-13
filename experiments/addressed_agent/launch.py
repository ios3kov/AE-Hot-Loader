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
MFR_BRIEFING = """Программа временно установит агента, панель и тестовый эффект для штатной загрузки при старте AE.
После Diagnostics агент создаст одну композицию в пустом тестовом проекте и запустит рендер 23 кадров.
Не меняйте проект. Не закрывайте AE до отдельного сообщения о рендере в Terminal.
Программа не сохраняет и не закрывает проекты."""


def copies():
    kit = ops.OUT / 'kit'
    result = {ops.MEDIA / ops.BUNDLE: kit / 'AEHotLoaderAgent.plugin',
              ops.PANELS / ops.PANEL: kit / 'AE Hot Loader.jsx'}
    if getattr(ops, 'MFR_BUNDLE', None):
        result[ops.MEDIA / ops.MFR_BUNDLE] = kit / 'AEHLMFR.plugin'
    return result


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
    if spec.get('mfr'):
        ops.signed(ops.OUT / 'kit/AEHLMFR.plugin')


def loaded(pid, module=None):
    module = module or ops.MEDIA / ops.BUNDLE / 'Contents/MacOS/AEHotLoaderAgent'
    result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-d', 'txt',
                             '-Ffn', str(module)], text=True, capture_output=True, timeout=10)
    require(result.returncode == 0 and not result.stderr and
            result.stdout.splitlines() == ['p' + str(pid), 'ftxt', 'n' + str(module)],
            'Не удалось подтвердить загрузку ' + str(module))


def loaded_reader(pid, spec):
    path = ops.MEDIA / ops.MFR_BUNDLE / 'Contents/MacOS/AEHLMFR'
    before = path.lstat()
    require(sha(path) == spec['files']['kit/AEHLMFR.plugin/Contents/MacOS/AEHLMFR'],
            'Другие байты тестового эффекта')
    result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-d', 'txt',
                             '-F0fDin', str(path)], capture_output=True, timeout=10)
    expected = (f'p{pid}\0\nftxt\0D{before.st_dev:#x}\0i{before.st_ino}\0n'.encode('ascii') +
                os.fsencode(path) + b'\0\n')
    after = path.lstat()
    require(result.returncode == 0 and not result.stderr and result.stdout == expected and
            os.path.samestat(before, after) and before.st_ctime_ns == after.st_ctime_ns,
            'Не подтверждена загрузка точного файла тестового эффекта')
    return before


def selected_files(spec, *, kit=None, archive=False):
    """Recheck only the four pinned data files, never enumerate the host's files."""
    root = (ops.OUT if kit is None else kit) / 'selected-reference'
    original = Path(spec['selected_root'])
    require((root == original and not archive) or
            (archive and kit is not None and original.is_absolute() and original.name == root.name and
             root != original), 'Изменился путь к эталону')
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


def verify_admission(raw, spec, owner, request):
    require(spec.get('selected_admission') is True and 'mfr' not in spec and
            'selected_reference' in spec and owner.endswith('\n') and owner.count('\n') == 1 and
            re.fullmatch('[0-9]{13}-1-[0-9]{1,12}', request) and
            len(raw) <= 1024 and raw.endswith(b'\n') and raw.count(b'\n') == 1,
            'Неверный формат проверки допуска')
    result = json.loads(raw.decode('ascii'), object_pairs_hook=ops.unique)
    require(isinstance(result, dict), 'Некорректный ответ проверки допуска')
    reason = result.get('reason')
    if reason in ('INVALID_SELECTION', 'OWNER_CONFLICT', 'SUITE_UNKNOWN', 'RELEASE_FAILED',
                  'REGISTRY_UNKNOWN', 'QUEUE_UNKNOWN', 'TIMED_OUT', 'REENTRANT',
                  'ALREADY_PRESENT', 'PAUSED', 'RENDERING'):
        raise ValueError('Агент остановил проверку допуска (' + reason + ')')
    count = result.get('installed')
    require(type(count) is int and 1 <= count <= 8192 and
            result == dict(status='REFUSED', reason='OWNERSHIP_READERS_ROLLBACK_UNPROVEN',
                           registration='NOT_RUN', queue='STOPPED', marker='ABSENT', installed=count,
                           owner=owner[:-1], request=request, selected_reference=spec['selected_reference']),
            'Не подтверждён отказ до регистрации')
    return result


def admission_record(path, spec, owner, completion):
    request = verify_completion(spec, owner, completion[0])
    before = path.lstat()
    raw = read(path, 1024)
    result = verify_admission(raw, spec, owner, request)
    info = path.lstat()
    require(os.path.samestat(before, info) and before.st_ctime_ns == info.st_ctime_ns and
            int(request[:13]) * 1000000 <= info.st_mtime_ns <= completion[4],
            'Изменился отчёт проверки допуска или нарушен порядок ответов')
    return dict(result, receipt_sha256=hashlib.sha256(raw).hexdigest(),
                device=info.st_dev, inode=info.st_ino, ctime_ns=info.st_ctime_ns)


def mfr_record(raw):
    result = json.loads(raw, object_pairs_hook=ops.unique)
    require(isinstance(result, dict), 'Некорректный ответ MFR')
    if result.get('status') == 'REFUSED':
        stage = result.get('stage', '')
        reason = result.get('reason', 'unknown')
        require(all(isinstance(v, str) and re.fullmatch('[a-z0-9-]{1,64}', v) for v in (stage, reason)),
                'Некорректное сообщение об ошибке MFR')
        raise ValueError(f'Отказ MFR на этапе {stage} ({reason})')
    return result


def parse_mfr(raw, recovery=False, reader_lease=False):
    result = mfr_record(raw)
    extra = {'recovery'} if recovery else set()
    if reader_lease:
        require(recovery, 'Для удержания модуля требуется проверка восстановления')
        extra.add('reader_lease')
    counters = {'key', 'revision', 'registrations_before', 'registrations_after',
                'installed_before', 'installed_after', 'queue_start', 'queue_end', 'registration_ns'}
    require(result.keys() == counters | {'status', 'records'} | extra and result['status'] == 'DONE' and
            all(type(result[k]) is int and 0 < result[k] < 2**64 for k in counters) and
            result['registration_ns'] < result['queue_start'] and
            result['registrations_before'] == result['registrations_after'] and
            result['installed_before'] == result['installed_after'], 'Изменилась регистрация эффекта')
    return result


def frame_images(frames, folder_id):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mfr
    require(ops.private_directory(frames) == folder_id and
            set(frames.iterdir()) == {frames / f'control{i:05d}.png' for i in mfr.FRAMES},
            'Неполный набор кадров')
    return {i: read(frames / f'control{i:05d}.png', 1024 * 1024) for i in mfr.FRAMES}


def verify_mfr(build, request, pid, birth, payload, result, images, raw):
    import mfr
    verified = mfr.verify_frames(build, request, pid, birth, payload, result['records'], images)
    require(all(result['queue_start'] < item['render_start'] < item['render_end'] < result['queue_end']
                for item in result['records']), 'Кадр вне интервала очереди')
    return dict(verified, receipt_sha256=hashlib.sha256(raw).hexdigest(),
                **{key: value for key, value in result.items() if key not in ('status', 'records')})


def run_mfr(report, spec, control, child, identity, owner, request, check_live):
    check_live()
    require(set(control.iterdir()) == {control / name for name in ('ready.json', 'owner.txt', 'completed.txt')},
            'Посторонние данные перед рендером')
    frames = ops.OUT / 'frames'
    frames.mkdir(mode=0o700)
    folder_id = ops.private_directory(frames, empty=True)
    permit = request + '|' + owner
    recovery = spec.get('mfr_recovery', False)
    reader_lease = spec.get('mfr_reader_lease', False)
    deadline = time.monotonic() + 150

    def authorize(name, text):
        temporary = control / 'mfr.pending'
        with temporary.open('x') as stream:
            stream.write(text)
        ops.rename_exclusive(temporary, control / name)

    def wait_for(path):
        while not path.exists():
            require(child.poll() is None and time.monotonic() < deadline, 'Нет результата рендера MFR')
            time.sleep(0.1)
        require(child.poll() is None and time.monotonic() < deadline and
                read(control / 'mfr.go', 512).decode('ascii') == permit, 'Изменилось задание MFR')
        return read(path, 16384)

    authorize('mfr.go', permit)
    if recovery:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import mfr
        print('Агент проверяет отмену чтения. Дождитесь результата в Terminal.', flush=True)
        first = control / 'mfr-a.json'
        cancelled_raw = wait_for(first)
        cancelled = mfr_record(cancelled_raw)
        files = selected_files(spec)
        original = b''.join(read(p, 65536) for p in sorted(files))
        mfr.verify_cancelled(cancelled, ops.BUILD, request, child.pid, int(owner.split(':')[1]),
                             original, reader_lease)
        check_live()
        if reader_lease:
            info = loaded_reader(child.pid, spec)
            mfr.verify_reader_lease(cancelled, info.st_dev, info.st_ino)
        else:
            loaded(child.pid, ops.MEDIA / ops.MFR_BUNDLE / 'Contents/MacOS/AEHLMFR')
        sample = sample_selected(spec, identity)
        report['selected_observations']['after_cancel'] = sample
        report['selected_observed_ns']['after_cancel'] = time.time_ns()
        require(sample == report['selected_observations']['before_ready'] and
                selected_files(spec) == files and ops.private_directory(frames, empty=True) == folder_id and
                {p.name for p in control.iterdir()} ==
                {'ready.json', 'owner.txt', 'completed.txt', 'mfr.go', 'mfr-a.json'} and
                read(first, 16384) == cancelled_raw and cancelled_raw.endswith(b'\n') and
                cancelled_raw.count(b'\n') == 1 and read(control / 'mfr.go', 512).decode('ascii') == permit and
                verify_completion(spec, owner, read(control / 'completed.txt', 512).decode('ascii')) == request and
                child.poll() is None and time.monotonic() < deadline, 'Не подтверждена отмена задания')
        report['mfr_cancelled'] = dict(cancelled, receipt_sha256=hashlib.sha256(cancelled_raw).hexdigest())
        resume = request + '|B|' + owner[:-1] + '|' + cancelled_raw.decode('ascii')
        authorize('mfr-b.go', resume)
    print('Агент получил задание на 23 кадра. Не закрывайте AE до подтверждения в Terminal.', flush=True)
    path = control / 'mfr.json'
    raw = wait_for(path)
    result = parse_mfr(raw, recovery, reader_lease)
    if recovery:
        require(read(first, 16384) == cancelled_raw and read(control / 'mfr-b.go', 32768).decode('ascii') == resume,
                'Изменилось разрешение второго задания')
        mfr.verify_recovery(cancelled, result)
    check_live()
    if reader_lease:
        current = loaded_reader(child.pid, spec)
        require(os.path.samestat(info, current) and info.st_ctime_ns == current.st_ctime_ns,
                'После рендера изменился тестовый эффект')
        mfr.verify_reader_lease(cancelled, current.st_dev, current.st_ino, result)
    else:
        loaded(child.pid, ops.MEDIA / ops.MFR_BUNDLE / 'Contents/MacOS/AEHLMFR')
    after = sample_selected(spec, identity)
    report['selected_observations']['after_render'] = after
    report['selected_observed_ns']['after_render'] = time.time_ns()
    require(after == report['selected_observations']['before_ready'], 'После рендера изменились файлы эталона')
    images = frame_images(frames, folder_id)
    files = selected_files(spec)
    payload = b''.join(read(p, 65536) for p in sorted(files))
    require(len(payload) == 58913 and selected_files(spec) == files, 'Изменились данные для сверки кадров')
    if recovery:
        require(original == payload, 'После отмены изменился эталон')
    verified = verify_mfr(ops.BUILD, request, child.pid, int(owner.split(':')[1]),
                          payload, result, images, raw)
    check_live()
    require(read(path, 16384) == raw and ops.private_directory(frames) == folder_id,
            'Изменился результат рендера')
    report['mfr'] = verified


def verify_owner(owner, pid, birth, build, commit):
    suffix = f":{build}:{commit}:true:aarch64-apple-darwin:0.1.0:diagnostics-only-v1\n"
    require(re.fullmatch(f'{pid}:{birth}:(?!0{{32}}:)[0-9a-f]{{32}}' + re.escape(suffix), owner),
            'Другой агент или сеанс')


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
    verify_owner(owner, pid, birth, ops.BUILD, spec['commit'])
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
    if spec.get('mfr'):
        print('Diagnostics запустит рендер. После ответа панели дождитесь отдельного сообщения Terminal.')
    if spec.get('selected_admission'):
        print('Diagnostics проверит очередь и список установленных эффектов. Дождитесь сообщения Terminal.')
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
    if spec.get('mfr') or spec.get('selected_admission'):
        request = verify_completion(spec, owner, live_result[0])
        clicked, finished = int(request[:13]), live_result[4] // 1000000
        require(started <= clicked <= started + 300000 and clicked <= finished < clicked + 30000,
                'Устаревшая заявка')
    if spec.get('selected_admission'):
        path = control / 'admission.json'
        admission = admission_record(path, spec, owner, live_result)
        require(set(control.iterdir()) == {owner_path, control / 'ready.json', result_path, path} and
                child.poll() is None, 'Неполный отчёт работающего AE')
        report['admission'] = admission
        print('Очередь остановлена. Эталон отсутствует в списке эффектов. Агент отказал в регистрации.', flush=True)
    if spec.get('mfr'):
        run_mfr(report, spec, control, child, identity, owner, request, check_live)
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
                if spec.get('mfr'):
                    if 'mfr' in report:
                        print('Проверены 23 кадра и параллельные чтения. Тестовая композиция AEHL MFR ' + ops.BUILD[:12])
                        print('Убедитесь, что в проекте только тестовая сцена. Штатно закройте только тестовый AE.')
                    else:
                        print('Проверка рендера не завершена. Проверьте проект вручную. При сомнениях ничего не закрывайте.')
                    print('Программа ждёт штатного выхода до пяти минут. Не теряйте несохранённую работу.', flush=True)
                else:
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
    expected = {owner_path, control / 'ready.json', result_path}
    if spec.get('selected_admission'):
        path = control / 'admission.json'
        expected.add(path)
        require(admission_record(path, spec, ready['owner'] + '\n', live_result) == report['admission'],
                'После выхода изменился отчёт проверки допуска')
    if spec.get('mfr'):
        expected.update({control / 'mfr.go', control / 'mfr.json'})
        require(sha(control / 'mfr.json') == report['mfr']['receipt_sha256'] and
                read(control / 'mfr.go', 512).decode('ascii') == live_result[0].split('|')[0] + '|' +
                ready['owner'] + '\n', 'Задание или результат MFR изменились')
        if spec.get('mfr_recovery'):
            first = control / 'mfr-a.json'
            expected.update({first, control / 'mfr-b.go'})
            raw = read(first, 16384)
            require(hashlib.sha256(raw).hexdigest() == report['mfr_cancelled']['receipt_sha256'] and
                    read(control / 'mfr-b.go', 32768).decode('ascii') ==
                    live_result[0].split('|')[0] + '|B|' + ready['owner'] + '|' + raw.decode('ascii'),
                    'После выхода изменилось подтверждение отмены')
        for index, digest in report['mfr']['png_sha256'].items():
            require(sha(ops.OUT / 'frames' / f'control{int(index):05d}.png') == digest, 'Изменился кадр MFR')
    require(set(control.iterdir()) == expected and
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
    require('mfr' not in spec or (spec['mfr'] is True and 'selected_reference' in spec),
            'Неверный профиль MFR')
    require('selected_admission' not in spec or (spec['selected_admission'] is True and
            'selected_reference' in spec and 'mfr' not in spec), 'Неверный профиль проверки допуска')
    require('mfr_recovery' not in spec or (spec['mfr_recovery'] is True and spec.get('mfr') is True),
            'Неверный профиль восстановления')
    require('mfr_reader_lease' not in spec or (spec['mfr_reader_lease'] is True and
            spec.get('mfr_recovery') is True), 'Неверный профиль удержания модуля')
    ops.MFR_BUNDLE = 'AEHLMFR-' + ops.BUILD[:12] + '.plugin' if spec.get('mfr') else None
    ops.copies, ops.artifact, ops.run_host = copies, artifact, run_host


if __name__ == '__main__':
    try:
        configure(Path(__file__).resolve().parents[2], sys.argv.pop(1))
        briefing = MFR_BRIEFING if ops.MFR_BUNDLE else None
        if manifest().get('mfr_recovery'):
            briefing += '\nПеред рендером агент проверит отмену чтения при слишком коротком буфере.'
        raise SystemExit(ops.main(briefing=briefing))
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
