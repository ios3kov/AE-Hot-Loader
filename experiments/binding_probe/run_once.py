"""Single-use Terminal supervisor for one pinned Mac probe. Never starts on import."""
import argparse
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'ordinary_discovery')]
import preflight
from verify import verify, require, unique
from run_no_scan_directory_probe import no_links, private_directory, process_identity, read, sha

OUT = Path('/private/tmp/aehl-198780c-build.hO4nINWC/probe')
MANIFEST_SHA = 'a0abaabac6bf66c5ce64d0338eb89b0271775af25c407f009c9c4a7e36c47fa8'
BUILD = 'a74444cdc41e61bd19ccedaffe0e8d4a'
WORK = Path.home() / 'Library/Application Support' / ('AEHL-test-' + BUILD)
MEDIA, PANELS = preflight.MEDIA, preflight.PANELS
MEDIA_NAMES = (
    'AEHLCleanupd548b007e316.plugin', 'AEHLInventorya96d55e17240.plugin',
    'AEHLNoScan8f9cb9fea71c.plugin', 'AEHLNoScanf0aa4a3bd54a.plugin',
    'AEHLPica1840ac76ef3b.plugin', 'AEHLRetainedd5480a2a4090.plugin',
    'AEHotLoaderAgent.plugin', 'AEHotLoaderControlShell.plugin', 'AEHotLoaderRustProbe.plugin',
)
PANEL_NAMES = ('AE Hot Loader.jsx',)
BUNDLE = 'AEHLBinding-' + BUILD[:12] + '.plugin'
PANEL = 'AEHL Binding ' + BUILD[:12] + '.jsx'


def originals():
    return [MEDIA / name for name in MEDIA_NAMES] + [PANELS / name for name in PANEL_NAMES]


def copies():
    return {MEDIA / BUNDLE: OUT / 'AEHLBinding.plugin', PANELS / PANEL: OUT / 'Panel.jsx'}


def check_absent():
    for name in ('After Effects', 'aerender'):
        require(preflight.process_state(name) == 'ABSENT', 'Не подтверждено отсутствие ' + name)


def fingerprint(path):
    """Capture every entry, including empty directories. Refuse links and special files."""
    no_links(path)
    digest = hashlib.sha256()

    def visit(item):
        st = item.lstat()
        require(st.st_uid == os.getuid() and (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)),
                'Неизвестный тип или владелец ' + str(item))
        entry = [str(item.relative_to(path)), st.st_mode, sha(item) if item.is_file() else None]
        digest.update(json.dumps(entry).encode() + b'\n')
        if item.is_dir():
            for child in sorted(item.iterdir()):
                visit(child)
    visit(path)
    st = path.lstat()
    return [st.st_dev, st.st_ino, digest.hexdigest()]


def rename_exclusive(src, dst):
    # Darwin RENAME_EXCL refuses collisions atomically, including dangling links.
    move = ctypes.CDLL(None, use_errno=True).renamex_np
    move.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
    move.restype = ctypes.c_int
    if move(os.fsencode(src), os.fsencode(dst), 4):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), str(dst))


def record(name, data):
    with (WORK / name).open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())


def roots():
    result = {}
    for folder in (MEDIA, PANELS):
        no_links(folder)
        st = folder.stat()
        require(folder.is_dir() and st.st_uid == os.getuid() and os.access(folder, os.R_OK | os.W_OK | os.X_OK),
                'Нет доступа к ' + str(folder))
        result[str(folder)] = [st.st_dev, st.st_ino]
    return result


def transfer(src, dst, expected):
    check_absent()
    no_links(dst)
    require(fingerprint(src) == expected, 'Изменился файл ' + str(src))
    rename_exclusive(src, dst)
    require(fingerprint(dst) == expected, 'Ошибка проверки переноса ' + str(dst))


def install(created=False, approved=None):
    check_absent()
    folders = roots()
    if not created:
        WORK.mkdir(mode=0o700)
    private_directory(WORK, empty=True)
    backup, stage = WORK / 'backup', WORK / 'stage'
    backup.mkdir(mode=0o700)
    stage.mkdir(mode=0o700)
    pins = {p.name: fingerprint(p) for p in originals()}
    require(approved is None or pins == approved, 'После подтверждения состав файлов изменился')
    for dest, source in copies().items():
        require(not os.path.lexists(dest), 'Место установки занято')
        staged = stage / dest.name
        if source.is_dir():
            shutil.copytree(source, staged)
        else:
            shutil.copy2(source, staged)
        pins[dest.name] = fingerprint(staged)
        require(pins[dest.name][2] == fingerprint(source)[2], 'Копия не совпала с оригиналом')
    # Both ends and the original inodes are known before the very first rename.
    record('journal.json', dict(build=BUILD, roots=folders, pins=pins))
    for path in originals():
        transfer(path, backup / path.name, pins[path.name])
    for dest in copies():
        transfer(stage / dest.name, dest, pins[dest.name])


def journal():
    private_directory(WORK)
    private_directory(WORK / 'backup')
    private_directory(WORK / 'stage')
    data = json.loads(read(WORK / 'journal.json'), object_pairs_hook=unique)
    require(data['build'] == BUILD and data['roots'] == roots(), 'Изменились каталоги запуска')
    require(set(data['pins']) == {p.name for p in originals() + list(copies())}, 'Другой состав журнала')
    return data['pins']


def recover():
    """Derive all paths locally. A partial run or interrupted recovery is resumable."""
    check_absent()
    pins = journal()
    # Do not mix a replaced deployment with the original components. First
    # account for every inode, including previously completed recovery moves.
    moves = []
    for path in list(copies()) + originals():
        trying_copy = path in copies()
        saved = WORK / ('stage' if trying_copy else 'backup') / path.name
        src, dst = (path, saved) if trying_copy else (saved, path)
        pending = os.path.lexists(src)
        require(pending != os.path.lexists(dst), 'Конфликт восстановления ' + path.name)
        require(fingerprint(src if pending else dst) == pins[path.name],
                'Файл заменён или изменён: ' + path.name)
        if pending:
            moves.append((src, dst, pins[path.name]))
    for move in moves:
        transfer(*move)
    check_absent()
    require(not any((WORK / 'backup').iterdir()), 'В резерве остались файлы')


def signed(bundle):
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(bundle)], check=True, timeout=30)


def artifact():
    private_directory(OUT)
    private_directory(OUT / 'control', empty=True)
    raw = read(OUT / 'manifest.json')
    require(hashlib.sha256(raw).hexdigest() == MANIFEST_SHA, 'Изменился манифест')
    manifest = json.loads(raw, object_pairs_hook=unique)
    require(manifest['build_id'] == BUILD, 'Другая сборка')
    files = {}
    for item in OUT.rglob('*'):
        no_links(item)
        if not item.is_dir() and item != OUT / 'manifest.json':
            files[str(item.relative_to(OUT))] = sha(item)
    require(files == manifest['files'], 'Изменились файлы сборки')
    require(sha(HERE / 'verify.py') == manifest.get('source_inputs', {}).get('binding_probe/verify.py'),
            'Проверяющий код отличается от проверенной сборки')
    signed(OUT / 'AEHLBinding.plugin')


def environment(staged=False):
    inventory = preflight.evaluate()
    allowed = {key + ' contains a possible Hot Loader or probe conflict' for key in inventory['folders']}
    require(not set(inventory['blockers']) - allowed, 'Проверьте AE и доступ к папкам через PREFLIGHT.command')
    for key, folder, names in [('MediaCore', MEDIA, MEDIA_NAMES), ('ScriptUI Panels', PANELS, PANEL_NAMES)]:
        if staged:
            names = [p.name for p in copies() if p.parent == folder]
        require(sorted(inventory['folders'][key]['conflicts']) == sorted(names), 'Изменился список ' + key)


def prepare():
    check_absent()
    no_links(WORK.parent)
    require(not os.path.lexists(WORK), 'Запуск уже подготовлен. Используйте --recover для восстановления.')
    environment()
    artifact()
    return {p.name: fingerprint(p) for p in originals()}


def only_host(pid):
    result = subprocess.run(['/usr/bin/pgrep', '-x', 'After Effects'], capture_output=True,
                            text=True, timeout=5)
    require(result.returncode == 0 and not result.stderr and result.stdout.split() == [str(pid)]
            and preflight.process_state('aerender') == 'ABSENT', 'Не подтверждён единственный процесс AE')


def loaded(pid):
    module = MEDIA / BUNDLE / 'Contents/MacOS/AEHLBinding'
    result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-d', 'txt',
                             '-Ffn', str(module)], text=True, capture_output=True, timeout=10)
    require(result.returncode == 0 and not result.stderr and
            result.stdout.splitlines() == ['p' + str(pid), 'ftxt', 'n' + str(module)],
            'Не удалось подтвердить загрузку ' + str(module))


def installed():
    pins = journal()
    for dest, src in copies().items():
        require(fingerprint(dest) == pins[dest.name] and pins[dest.name][2] == fingerprint(src)[2],
                'Изменились файлы пробы')
    for path in originals():
        require(not os.path.lexists(path) and fingerprint(WORK / 'backup' / path.name) == pins[path.name],
                'Не подтверждён резерв ' + path.name)


def run_host(report):
    control = OUT / 'control'
    private_directory(control, empty=True)
    check_absent()
    env = {k: v for k, v in os.environ.items() if not k.startswith(('AEHL_', 'AE_HOT_LOADER_'))}
    env['AEHL_BINDING_PROBE'] = BUILD
    print('Запускаю тестовый AE. Не открывайте рабочие проекты. Дождитесь инструкции.', flush=True)
    child = subprocess.Popen([str(preflight.HOST)], env=env, cwd=WORK, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    identity = process_identity(child.pid)
    require(identity['pid'] == child.pid and identity['executable'] == str(preflight.HOST),
            'Другой исполняемый файл')
    seconds, micros = map(int, identity['start'].split('.'))
    require(seconds > 0 and 0 <= micros < 1000000, 'Нет времени запуска AE')
    prefix = f'{BUILD}:{child.pid}:{seconds * 1000000 + micros}:'
    deadline = time.monotonic() + 120
    while not (control / 'panel.ticket').exists():
        require(child.poll() is None and time.monotonic() < deadline and
                not (control / 'conflict.txt').exists(), 'Агент не выдал билет')
        time.sleep(0.2)
    only_host(child.pid)
    require(child.poll() is None and process_identity(child.pid) == identity, 'Процесс изменился')
    owner = read(control / 'owner.txt', 256).decode('ascii')
    require(re.fullmatch(prefix + '[0-9a-f]{32}', owner), 'Другой владелец пробы')
    ticket = read(control / 'panel.ticket', 256).decode('ascii')
    require(re.fullmatch(owner + ':[0-9a-f]{32}', ticket), 'Другой билет')
    require({p.name for p in control.iterdir()} == {'owner.txt', 'panel.ticket'}, 'Конфликт запуска')
    loaded(child.pid)
    installed()
    only_host(child.pid)
    require(child.poll() is None and process_identity(child.pid) == identity, 'Процесс изменился')
    report.update(pid=child.pid, owner=owner, module_loaded=True)
    print('Проверен тестовый AE с PID', child.pid, flush=True)
    record('owner.json', {'owner': owner, 'ticket': ticket, 'identity': identity})
    print('Убедитесь, что в тестовом AE нет пользовательской работы. Иначе остановитесь.')
    print('Откройте Window → ' + PANEL + ' один раз и нажмите «Проверить связь».')
    print('После ответа или через 30 секунд штатно закройте только пустой тестовый AE.')
    print('Ничего не сохраняйте и не сбрасывайте. Дождитесь отчёта в Terminal.', flush=True)
    report['exit_code'] = child.wait()
    require(report['exit_code'] == 0, 'Нештатный выход AE')
    check_absent()
    installed()
    require(read(control / 'panel.claim', 256).decode('ascii') == ticket, 'Билет изменился')
    require(verify(OUT, MANIFEST_SHA, owner) == 'VISIBLE', 'Нет подтверждения видимости')
    report['visibility'] = 'VISIBLE'


def main(briefing=None, assess=None, verify_installed=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recover', action='store_true', help='restore only, never launch')
    args = parser.parse_args()
    require(os.getuid() == os.geteuid() != 0, 'Не используйте sudo')
    require(sys.stdin.isatty(), 'Запускайте вручную в Terminal')
    os.umask(0o077)
    approved = None
    if args.recover:
        check_absent()
        private_directory(WORK)
    else:
        approved = prepare()
        print('Отдельный тестовый сеанс. Не запускайте другие приложения Adobe до восстановления.')
        print('Программа временно переместит только эти компоненты в', WORK / 'backup')
        for path in originals():
            print(path)
        if briefing:
            print(briefing)
        else:
            print('Затем программа временно установит тестовый модуль и панель и запустит After Effects 2025.')
            print('Вы вручную откроете панель, проверите связь и штатно закроете только пустой тестовый AE.')
        print('После выхода программа проверит файлы, уберёт пробу и восстановит десять компонентов.')
        require(input('Для подтверждения всех действий введите «ПЕРЕНЕСТИ 10» без кавычек: ') == 'ПЕРЕНЕСТИ 10',
                'Проверка отменена')
    return _supervise(args.recover, approved, assess, verify_installed)


def _supervise(recovery, approved, assess, verify_installed):
    """One exclusive work directory. The caller confirms the exact plan first."""
    if not recovery:
        require(approved is not None, 'Не указан проверенный состав компонентов')
        require(prepare() == approved, 'После подтверждения состав файлов изменился')
        WORK.mkdir(mode=0o700)
    private_directory(WORK)
    fd = os.open(WORK, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        report = dict(build=BUILD, manifest_sha256=MANIFEST_SHA, visibility='NOT_VERIFIED',
                      cleanup='PENDING', recovery_only=recovery)
        print('Каталог отчёта:', WORK, flush=True)
        try:
            if not recovery:
                install(created=True, approved=approved)
                artifact()
                installed()
                if verify_installed:
                    verify_installed()
                else:
                    signed(MEDIA / BUNDLE)
                environment(staged=True)
                run_host(report)
        except (Exception, KeyboardInterrupt) as exc:
            report['error'] = str(exc) or type(exc).__name__
        finally:
            try:
                if (WORK / 'journal.json').exists() or recovery:
                    recover()
                    report['cleanup'] = 'RESTORED'
                else:
                    report['cleanup'] = 'NOT_INSTALLED'
            except (Exception, KeyboardInterrupt) as exc:
                report['cleanup_error'] = str(exc) or type(exc).__name__
                print('Восстановление не завершено. Вручную проверьте, какой экземпляр AE запущен.')
                print('При сомнениях ничего не закрывайте. Не используйте PID из отчёта для завершения процесса.')
                print('После штатного выхода AE и aerender выполните RUN_ONCE.command --recover.')
            if report['cleanup'] == 'RESTORED':
                print('Проба убрана. Все десять компонентов восстановлены.')
            if 'error' in report:
                print('Проверка не завершена:', report['error'])
            if assess:
                report.pop('visibility')
                report['reference'] = assess(report)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            record('report-' + str(time.time_ns()) + '.json', report)
        if assess and not recovery:
            return 0 if report['reference'] == 'PASS' else 2
        return 0 if 'error' not in report and report['cleanup'] == 'RESTORED' else 2
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
