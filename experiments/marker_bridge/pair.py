"""Compare two pinned Skeleton kits. Each RUN_ONCE.command owns its Terminal prompt."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / 'startup_calibration'))
import reference_launch as launch
from reference_launch import live, need, ops


def compare(native, bridge):
    """Compare decoded pixels from two independently revalidated queue receipts."""
    expected = dict(A='20', B='60', OFF='60')
    digests = {}
    for checked, scope in ((native, 'NATIVE'), (bridge, 'BRIDGE_ONLY')):
        if scope == 'BRIDGE_ONLY':
            expected['REOPEN'] = '60'
        frames = checked['frames']
        need(checked['registration_scope'] == scope and frames['pixel_status'] == 'PASS'
             and frames['jobs'].keys() == expected.keys(), 'Другой режим или набор кадров')
        for state, gain in expected.items():
            job = frames['jobs'][state]
            digest = job['rgba_sha256']
            need(job['metadata']['gain'] == gain and re.fullmatch('[0-9a-f]{64}', digest)
                 and digests.setdefault(state, digest) == digest, 'Не совпал кадр ' + state)
    need(len(set(digests.values())) == 3 and digests['B'] == digests['REOPEN'],
         'Не подтверждены изменение Gain и повторное открытие')
    return digests


def bind(kit, mode):
    out, manifest_sha, command_sha = kit
    need(out.is_absolute() and out.resolve(strict=True) == out
         and ops.sha(out / 'RUN_ONCE.command') == command_sha, 'Другой путь или команда')
    tail = f' {shlex.quote(str(out))} {manifest_sha} "$@"\n'
    need(ops.read(out / 'RUN_ONCE.command').endswith(tail.encode()), 'Команда относится к другому комплекту')
    launch.bind(out, manifest_sha)
    record = launch.manifest()
    need(record.get('skeleton') == mode and record['config']['calibration_control'] == str(out / 'control')
         and record['source']['tracked_sha256'][HERE.relative_to(live.ROOT).as_posix()] == ops.sha(HERE),
         'Другой комплект Skeleton или код проверки')
    return record


def preflight(kit, mode):
    record = bind(kit, mode)
    pins = ops.prepare()
    checked, _, install = live.prepare(kit[0] / 'manifest.json', kit[1])
    need(checked == record and install == ops.MEDIA / ops.BUNDLE, 'Изменился комплект или путь установки')
    return record, pins


def read_json(path):
    return json.loads(ops.read(path), object_pairs_hook=ops.unique)


def restored():
    pins = ops.journal()
    ops.private_directory(ops.WORK / 'backup', empty=True)
    staged = ops.WORK / 'stage' / ops.BUNDLE
    need(not os.path.lexists(ops.MEDIA / ops.BUNDLE) and set(staged.parent.iterdir()) == {staged}
         and ops.fingerprint(staged) == pins.pop(ops.BUNDLE), 'Проверочный комплект не возвращён')
    launch.verify_pair(staged)
    need(pins == {p.name: ops.fingerprint(p) for p in ops.originals()}, 'Исходные файлы изменились')
    ops.environment()
    ops.check_absent()
    return pins


def result(kit, mode):
    record = bind(kit, mode)
    live.verify_sources(record)
    launch.verify_pair(kit[0] / 'pair')
    pins = restored()
    reports = list(ops.WORK.glob('report-*.json'))
    need(len(reports) == 1, 'Нужен ровно один отчёт')
    report = read_json(reports[0])
    need(report['build'] == record['run_id'] and report['manifest_sha256'] == kit[1]
         and report['reference'] == launch.final_status(report) == 'PASS', 'Нет подтверждения завершения')
    observed = report['owned_process']
    intent = read_json(ops.WORK / 'intent.json')
    need(intent['build'] == record['build_id'] and intent['process'] == observed
         and observed['executable'] == str(live.HOST) and type(observed['pid']) is int and observed['pid'] > 0,
         'Изменился процесс AE')
    control = kit[0] / 'control'
    ops.private_directory(control)
    live.ready_identity(ops.read(control / 'ready', 512), record, observed)
    need(ops.read(control / 'request') == launch.queue_request(record, observed, intent['deadline']),
         'Изменилась заявка очереди')
    checked = launch.evidence(record, control, observed)
    need(checked == read_json(control / 'checked.json') and checked.items() <= report.items(),
         'Изменились результаты проверки')
    return checked, pins, reports[0].stat().st_mtime_ns


def execute(kit):
    command = kit[0] / 'RUN_ONCE.command'
    need(ops.sha(command) == kit[2], 'Команда изменилась после проверки')
    subprocess.run([str(command)], check=True)


def run_pair(native, bridge, verify=False):
    if verify:
        first, second = bind(native, 'native'), bind(bridge, 'bridge')
    else:
        need(sys.stdin.isatty() and os.environ.get('TERM_PROGRAM') == 'Apple_Terminal',
             'Запускайте вручную в Terminal')
        first, initial = preflight(native, 'native')
        second, before = preflight(bridge, 'bridge')
        need(initial == before, 'Во время подготовки изменились файлы')
    need(first['run_id'][:12] != second['run_id'][:12] and first['token'] != second['token']
         and all(first[k] == second[k] for k in ('source', 'sdk_files', 'skeleton_guest')),
         'Нужны разные запуски одной сборки Skeleton')
    if not verify:
        execute(native)
    baseline, original, finished = result(native, 'native')
    need(baseline['registration_scope'] == 'NATIVE' and live.birth(baseline['owned_process']) * 1000 < finished,
         'Не подтверждён штатный запуск Skeleton')
    if not verify:
        need(initial == original and preflight(bridge, 'bridge') == (second, original),
             'После первого запуска изменились файлы')
        execute(bridge)
        need(result(native, 'native') == (baseline, original, finished), 'Изменился эталон')
    candidate, restored_pins, _ = result(bridge, 'bridge')
    need(original == restored_pins and finished < live.birth(candidate['owned_process']) * 1000,
         'Не подтверждён порядок запусков или восстановление')
    return dict(status='PASS', native=first['build_id'], bridge=second['build_id'],
                rgba_sha256=compare(baseline, candidate), project_sha256=candidate['reopen']['project_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, usage=(
        '%(prog)s NATIVE_DIR MANIFEST_SHA COMMAND_SHA BRIDGE_DIR MANIFEST_SHA COMMAND_SHA [--verify]'))
    for profile in ('native', 'bridge'):
        parser.add_argument(profile, nargs=3, help='DIR MANIFEST_SHA COMMAND_SHA')
    parser.add_argument('--verify', action='store_true', help='read existing results without launching AE')
    args = parser.parse_args()

    def kit(values):
        return Path(values[0]), values[1], values[2]

    try:
        print(json.dumps(run_pair(kit(args.native), kit(args.bridge), args.verify), indent=2))
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
