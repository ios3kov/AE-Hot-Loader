"""Three fresh owned launches; exact runtime/source, bounded supervision."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.ordinary_discovery.run_scalar_step import runtime_manifest
from experiments.startup_trace.image import Image, need
from experiments.startup_trace.lldb_collector import write_once


def oracle(mode, text):
    rows = [json.loads(line) for line in text.splitlines()]
    kinds = [(r['kind'], r['id'], r['parent'], r['depth']) for r in rows]
    first = [('ENTER', 1, 0, 1), ('WORKER_PROGRESS', 1, 0, 1)]
    if mode == 'normal':
        first += [('NORMAL_RETURN', 1, 0, 1), ('CLEANUP', 1, 0, 1)]
    else:
        first += [('CHILD_CALL', 1, 0, 1), ('ENTER', 2, 1, 2), ('WORKER_PROGRESS', 2, 1, 2)]
        if mode == 'reentry':
            first += [('NORMAL_RETURN', 2, 1, 2), ('CLEANUP', 2, 1, 2),
                      ('CHILD_RETURN', 1, 0, 1), ('NORMAL_RETURN', 1, 0, 1), ('CLEANUP', 1, 0, 1)]
        else:
            first += [('BEFORE_THROW', 2, 1, 2), ('CLEANUP', 2, 1, 2),
                      ('CLEANUP', 1, 0, 1), ('CAUGHT', 1, 0, 1)]
    expected = first + [('ENTER', 3, 0, 1), ('WORKER_PROGRESS', 3, 0, 1),
                        ('NORMAL_RETURN', 3, 0, 1), ('CLEANUP', 3, 0, 1)]
    need(kinds == expected, 'fixture oracle mismatch')
    return dict(status='PASS_OWNED_JOURNAL', events=rows)


def run():
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'macOS arm64 required')
    need(not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT), 'clean source required')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    base = Path(tempfile.mkdtemp(prefix='retarget-', dir=ROOT/'build-ae-hot-loader'))
    base.chmod(0o700)
    print(str(base), flush=True)
    runtime, env = runtime_manifest()
    write_once(base/'runtime.json', runtime)
    source = Path(__file__).with_name('retarget_fixture.cpp')
    binary = base/'aehl-retarget-fixture'
    build = ['clang++', '-std=c++17', '-arch', 'arm64', '-O0', '-g', '-fno-optimize-sibling-calls',
             '-Wall', '-Wextra', '-Werror', str(source), '-o', str(binary)]
    with (base/'build.log').open('xb') as log:
        subprocess.run(build, check=True, stdout=log, stderr=log, timeout=60, env=env)
    image = Image(binary)
    wrapper = image.symbol('_aehl_invoke')
    need(image.bytes(wrapper, 8).hex() == 'fd7bbfa9fd030091', 'wrapper prologue changed')
    sites = dict(call=wrapper + 8, entry=image.symbol('_aehl_episode'),
                 return_=wrapper + 12, catch=image.symbol('_aehl_caught'))
    sites['return'] = sites.pop('return_')
    dependencies = [Path(__file__), source, *[source.with_name(n) for n in
        ('retarget_protocol.py', 'retarget_control.py', 'standalone_scalar.py',
         'eager_control.py', 'scalar_step.py', 'run_scalar_step.py')]]
    # Complete committed source snapshot identifies imported transitive helpers.
    tree = subprocess.check_output(['git', 'ls-tree', '-r', head], cwd=ROOT, text=True)
    write_once(base/'build-receipt.json', dict(source_commit=head, source_tree=tree,
        sources={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies},
        command=build, image_sha256=image.sha256, uuid=image.uuid, sites=sites,
        original_words={r: image.bytes(a).hex() for r, a in sites.items()}))
    results = []
    for mode in ('normal', 'reentry', 'unwind'):
        direct = subprocess.run([str(binary), mode], capture_output=True, text=True, timeout=20, env=env)
        need(direct.returncode == 0, 'direct fixture failed ' + mode)
        write_once(base/(mode+'-direct.json'), oracle(mode, direct.stdout))
        phase = base/mode; phase.mkdir(mode=0o700)
        output = phase/'observer'; output.mkdir(mode=0o700)
        write_once(phase/'manifest.json', dict(binary=str(binary), sha256=image.sha256, uuid=image.uuid,
                                             sites=sites, source_commit=head, mode=mode))
        selected_env = dict(env, LLDB_DEBUGSERVER_PATH=runtime['server'],
                            LLDB_DEBUGSERVER_LOG_FILE=str(phase/'debugserver.log'),
                            LLDB_DEBUGSERVER_LOG_FLAGS='0x801a26')
        command = [runtime['python'], '-I', '-S', str(source.with_name('retarget_control.py')),
                   str(base/'runtime.json'), str(phase/'manifest.json'), str(output)]
        with (phase/'debugger.stdout').open('xb') as out, (phase/'debugger.stderr').open('xb') as err:
            child = subprocess.Popen(command, stdout=out, stderr=err, env=selected_env)
            write_once(phase/'debugger-launch.json', dict(pid=child.pid, command=command))
            try: returncode = child.wait(timeout=55)
            except subprocess.TimeoutExpired:
                write_once(phase/'supervisor.json', dict(status='MANUAL_ATTENTION', pid=child.pid,
                          reason='deadline; no termination or second launch'))
                print('MANUAL_ATTENTION: debugger PID ' + str(child.pid), flush=True)
                break
        result_path = output/'result.json'
        need(result_path.is_file(), 'debugger exited without result; see phase logs')
        report = json.loads(result_path.read_text())
        row = dict(mode=mode, observer=report['status'], cleanup_safe=report['cleanup_safe'], debugger_exit=returncode)
        if report.get('owned'):
            pid = report['owned']['pid']
            limit = time.monotonic() + 15
            while time.monotonic() < limit:
                try: os.kill(pid, 0)
                except ProcessLookupError: break
                time.sleep(0.1)
            else: row['process_absence'] = 'NOT_CONFIRMED'
            row.setdefault('process_absence', 'PASS')
        if report['status'] == 'OWNED_TWO_SLOT_EPISODES_OBSERVED':
            write_once(phase/'oracle.json', oracle(mode, (output/'fixture.stdout').read_text()))
            row['oracle'] = 'PASS'
        else: row['reason'] = report.get('reason')
        results.append(row)
        print(json.dumps(row), flush=True)
        if not report['cleanup_safe'] or row.get('process_absence') == 'NOT_CONFIRMED': break
    write_once(base/'summary.json', dict(source_commit=head, results=results,
        scope='owned fixture only', physical_debug_state='UNKNOWN', ae='NOT RUN'))
    return base


if __name__ == '__main__':
    run()
