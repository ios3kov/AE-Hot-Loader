"""One local confirmation for exactly one native and one bridged scene-pair run."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference_launch as launch
from reference_launch import ops, need, live

_ORIGINAL_PREPARE = ops.prepare


def _manifest(out, pin):
    need(out.parent == live.ROOT / 'build-ae-hot-loader' and out.resolve(strict=True) == out,
         'Неверный путь комплекта')
    ops.private_directory(out)
    raw = ops.read(out / 'manifest.json', 4 * 1024 * 1024)
    need(hashlib.sha256(raw).hexdigest() == pin, 'Манифест изменился')
    record = json.loads(raw, object_pairs_hook=ops.unique)
    need(record.get('scene_pair') is True and record['source']['clean'] is True
         and re.fullmatch('[0-9a-f]{32}', record['run_id'])
         and out.name == 'startup-calibration-' + record['run_id'], 'Нужна проверенная парная сборка')
    return record


def _records(stages):
    native, bridge = [_manifest(out, pin) for out, pin in stages]
    need(native.get('compatibility') == 'native-motion' and 'generic' not in native
         and bridge.get('generic') == 'universal' and bridge.get('generic_auto') is True
         and 'slotset' in bridge and 'scene_records' not in bridge
         and native['source']['commit'] == bridge['source']['commit']
         and native['source']['tracked_sha256'] == bridge['source']['tracked_sha256']
         and native['sdk_files'] == bridge['sdk_files']
         and native['run_id'][:12] != bridge['run_id'][:12] and native['token'] != bridge['token'],
         'Сборки не образуют согласованную пару')
    return native, bridge


def package(native_out, bridge_out):
    """Only write the verified command. Running it requires a separate terminal confirmation."""
    stages = [(out, ops.sha(out / 'manifest.json')) for out in (native_out, bridge_out)]
    native, _ = _records(stages)
    tracked = native['source']['tracked_sha256']
    files = sorted(k for k in tracked if k.startswith('experiments/') and k.endswith('.py'))
    need('experiments/startup_calibration/paired_launch.py' in files and
         all(re.fullmatch('[a-zA-Z0-9_./-]+', name) and '..' not in name and
             ops.sha(live.ROOT / name) == tracked[name] for name in files), 'Не совпал код управляющих программ')
    pins = ''.join(tracked[name] + '  ' + name + '\n' for name in files)
    command = bridge_out / 'RUN_SCENE_PAIR.command'
    args = [str(sys.executable), '-IBS', str(Path(__file__).resolve()), '--run']
    for out, pin in stages:
        args.extend((str(out), pin))
    with command.open('x') as stream:
        stream.write('#!/bin/zsh -f\nset -eu\n(( $# == 0 )) || exit 2\ncd -- ' + shlex.quote(str(live.ROOT)) +
                     "\n/usr/bin/shasum -a 256 -c <<'PINS'\n" + pins + 'PINS\nexec ' + shlex.join(args) + '\n')
    command.chmod(0o700)
    print(command, ops.sha(command))


def _configure(stage):
    ops.prepare = _ORIGINAL_PREPARE
    launch.configure(*stage)


def _snapshot():
    return dict(roots=ops.roots(), files={str(p): ops.fingerprint(p) for p in ops.originals()})


def _approve(stages, records):
    approved = []
    initial = _snapshot()
    need(len(initial['files']) == 10, 'Изменился список компонентов')
    print('Два запуска After Effects 2025. Не запускайте другие приложения Adobe до восстановления.')
    print('Перед каждым запуском программа временно переместит эти десять компонентов.')
    for path in initial['files']:
        print(path)
    for stage, record in zip(stages, records):
        _configure(stage)
        approved.append(ops.prepare())
        need(_snapshot() == initial, 'Изменились исходные компоненты')
        print('Сборка', record['build_id'], 'SHA-256 манифеста', stage[1])
        print('Временная установка', ops.MEDIA / ops.BUNDLE, 'Резерв', ops.WORK / 'backup')
        for profile in ('retime', 'glow'):
            print('Тестовый проект', stage[0] / 'control' / profile / 'Motion.aep')
        for bundle in record['bundles']:
            print(bundle['bundle'], bundle['binary_sha256'])
    print('Первый запуск проверит штатные эффекты. Второй подключит их отдельные копии через мост.')
    for guest in (records[0]['motion_guest'], records[0]['second_guest']):
        print(guest['bundle'], guest['version'], guest['sha256'])
    print('В каждом запуске программа по очереди создаст два тестовых проекта и выведет кадры.')
    print('Она сохранит первый проект перед переходом ко второму. Всего программа сохранит четыре проекта.')
    print('Не открывайте другие проекты. Дождитесь инструкции и штатно закройте только тестовый AE.')
    print('После каждого выхода программа уберёт тестовые модули и проверит восстановление десяти компонентов.')
    print('При оранжевом кресте Twixtor программа сравнит полные кадры с крестом только для диагностики.')
    print('При ошибке программа остановится. Автоматического повтора нет.')
    need(input('Для подтверждения обоих запусков введите «ПЕРЕНЕСТИ 10» без кавычек: ') == 'ПЕРЕНЕСТИ 10',
         'Проверка отменена')
    return initial, approved


def _completed(stage, record, initial, code):
    ops.check_absent()
    need(_snapshot() == initial and not any(os.path.lexists(p) for p in ops.copies())
         and not any((ops.WORK / 'backup').iterdir()), 'Исходные компоненты не восстановлены')
    ops.environment()
    reports = list(ops.WORK.glob('report-*.json'))
    need(len(reports) == 1, 'Нужен один отчёт запуска')
    raw = ops.read(reports[0], 4 * 1024 * 1024)
    report = json.loads(raw, object_pairs_hook=ops.unique)
    status = launch.final_status(report)
    need((code, status) in ((0, 'PASS'), (2, launch.DIAGNOSTIC))
         and report['build'] == record['run_id'] and report['manifest_sha256'] == stage[1]
         and report['reference'] == status
         and report['cleanup'] == 'RESTORED' and report['recovery_only'] is False
         and set(report['scene_pair']) == {'retime', 'glow'}
         and report['registration_scope'] == ('BRIDGE_ONLY' if 'generic' in record else 'NATIVE'),
         'Проверка двух сцен не подтверждена')
    return dict(status=status, build=record['build_id'], manifest_sha256=stage[1], report=str(reports[0]),
                report_sha256=hashlib.sha256(raw).hexdigest(), restored=True, process=report['owned_process'])


def run(stages):
    need(len(stages) == 2 and os.getuid() == os.geteuid() != 0 and sys.stdin.isatty(),
         'Запускайте парную проверку вручную в Terminal без sudo')
    os.umask(0o077)
    summary_path = stages[1][0] / 'scene-pair-summary.json'
    need(not os.path.lexists(summary_path), 'Парная команда уже использована')
    records = _records(stages)
    native = records[0]
    initial, approved = _approve(stages, records)
    summary = dict(status='NOT_VERIFIED', manifests=[pin for _, pin in stages], sessions=[],
                   originals=initial, projects=[str(out / 'control' / name / 'Motion.aep')
                                               for out, _ in stages for name in ('retime', 'glow')])
    with summary_path.open('x', encoding='utf8') as stream:
        try:
            for index, (stage, record) in enumerate(zip(stages, records)):
                need(_records(stages) == records and _snapshot() == initial, 'Изменился подтверждённый план')
                _configure(stage)
                args = []
                if index:
                    first = summary['sessions'][0]
                    need(ops.sha(Path(first['report'])) == first['report_sha256'], 'Изменился штатный отчёт')
                    args = ['--runtime-bundle', native['motion_guest']['bundle'], native['second_guest']['bundle'],
                            '--native-reference', str(stages[0][0]), '--native-reference-sha256', first['report_sha256']]
                launch.prepare_scene_pair(record, args)
                print('Запуск', index + 1, 'из двух.', flush=True)
                code = ops._supervise(False, approved[index], launch.final_status,
                                      lambda: launch.verify_pair(ops.MEDIA / ops.BUNDLE))
                summary['sessions'].append(_completed(stage, record, initial, code))
            first, second = summary['sessions']
            need(launch.new_process(first['process'], second['process'])
                 and all(ops.sha(Path(s['report'])) == s['report_sha256'] for s in summary['sessions']),
                 'Не подтверждены два разных процесса и оба отчёта')
            need(first['status'] == second['status'], 'Разные статусы проверки двух сцен')
            summary['status'] = second['status']
        except (Exception, KeyboardInterrupt) as exc:
            summary['error'] = str(exc) or type(exc).__name__
            raise
        finally:
            json.dump(summary, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
            print('Сводный отчёт', summary_path, summary['status'], flush=True)
    return summary['status']


if __name__ == '__main__':
    try:
        if len(sys.argv) == 4 and sys.argv[1] == '--package':
            package(Path(sys.argv[2]), Path(sys.argv[3]))
        elif len(sys.argv) == 6 and sys.argv[1] == '--run':
            status = run(((Path(sys.argv[2]), sys.argv[3]), (Path(sys.argv[4]), sys.argv[5])))
            if status == launch.DIAGNOSTIC:
                raise SystemExit(2)
        else:
            raise ValueError('Укажите --package и папки штатной и мостовой сборок')
    except (Exception, KeyboardInterrupt) as exc:
        print('Остановка:', str(exc) or type(exc).__name__, file=sys.stderr)
        raise SystemExit(2)
