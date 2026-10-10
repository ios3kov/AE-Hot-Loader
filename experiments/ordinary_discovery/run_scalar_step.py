"""Build and supervise one owned scalar control; preserve unsafe cleanup."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.startup_trace.image import Image, need
from experiments.startup_trace.lldb_collector import write_once


def run():
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'arm64 macOS required')
    need(not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT), 'clean source required')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    sources = [Path(__file__), Path(__file__).with_name('scalar_step.py'), Path(__file__).with_name('scalar_fixture.cpp')]
    sources += [ROOT/'experiments/startup_trace'/p for p in ('image.py', 'lldb_collector.py', 'lifecycle.py', 'stops.py', 'core.py', 'profile.py', 'timeline.py')]
    sources += [ROOT/'experiments/startup_calibration'/p for p in ('run.py', 'oracle.py', 'identity.py', 'png_frame.py')]
    sources += [ROOT/'experiments/ordinary_discovery/run_no_scan_directory_probe.py']
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    directory = Path(tempfile.mkdtemp(prefix='scalar-step-', dir=ROOT/'build-ae-hot-loader'))
    directory.chmod(0o700)
    binary = directory/'aehl-scalar-step'
    build = ['clang++', '-std=c++17', '-arch', 'arm64', '-O0', '-g', '-Wall', '-Wextra', '-Werror',
             str(Path(__file__).with_name('scalar_fixture.cpp')), '-o', str(binary)]
    with (directory/'build.log').open('xb') as log:
        subprocess.run(build, check=True, stdout=log, stderr=log, timeout=60)
    im = Image(binary)
    sites = {}
    for role in ('plug', 'flt'):
        start = im.symbol('_scalar_' + role + '_start'); end = im.symbol('_scalar_' + role + '_end')
        sites[role] = dict(start=start, end=end, bytes=im.bytes(start, end-start).hex())
    # Independent normal run tests outputs; it is not a debugger PASS.
    normal = subprocess.run([str(binary)], capture_output=True, text=True, timeout=10, check=True)
    write_once(directory/'normal.json', dict(stdout=normal.stdout, returncode=normal.returncode))
    profile = directory/'profile.json'
    write_once(profile, dict(kind='owned-scalar-step', source_commit=head, sources=hashes,
                            image=dict(path=str(binary), sha256=im.sha256, uuid=im.uuid), sites=sites))
    output = directory/'capture'; output.mkdir(mode=0o700)
    with (directory/'debugger.log').open('xb') as log:
        server_log = output/'debugserver-launch.log'
        need(not server_log.exists(), 'server log exists')
        environment = {k: v for k, v in os.environ.items() if not k.startswith(('LLDB_DEBUGSERVER_', 'AEHL_'))}
        environment.update(LLDB_DEBUGSERVER_LOG_FILE=str(server_log), LLDB_DEBUGSERVER_LOG_FLAGS='0x801a26')
        child = subprocess.Popen(['lldb', '--no-lldbinit'], stdin=subprocess.PIPE, stdout=log, stderr=log,
                                 env=environment, umask=0o077)
        commands = ['command script import ' + shlex.quote(str(Path(__file__).with_name('scalar_step.py'))),
                    'aehl-scalar-step ' + shlex.quote(str(profile)) + ' ' + shlex.quote(str(output))]
        child.stdin.write(('\n'.join(commands)+'\n').encode()); child.stdin.flush()
        print(json.dumps(dict(directory=str(directory), debugger_pid=child.pid)), flush=True)
        deadline = time.monotonic() + 65
        while not (output/'result.json').exists() and child.poll() is None and time.monotonic() < deadline:
            time.sleep(0.2)
        if not (output/'result.json').exists():
            write_once(directory/'attention.json', dict(status='MANUAL_ATTENTION', debugger_pid=child.pid,
                                                       debugger_exit=child.poll(), cleanup_safe=False))
            print('MANUAL_ATTENTION: debugger retained; no automatic quit', flush=True)
            # A delayed collector receipt can still authorize ordinary debugger
            # quit. Never strand the owner by ignoring a late safe-detach result.
            while child.poll() is None and not (output/'result.json').exists(): time.sleep(1)
            need((output/'result.json').exists(), 'debugger attention; cleanup not certified')
        report = json.loads((output/'result.json').read_text())
        if not report['cleanup_safe']:
            write_once(directory/'attention.json', dict(status='MANUAL_ATTENTION', debugger_pid=child.pid, cleanup_safe=False))
            print('MANUAL_ATTENTION: detach unproven; debugger retained', flush=True)
            while child.poll() is None: time.sleep(1)
            raise ValueError('debugger attention; cleanup not certified')
        child.stdin.write(b'quit\n'); child.stdin.flush()
        child.wait(timeout=10); child.stdin.close()
    owned = report.get('owned_process')
    if owned:
        deadline = time.monotonic() + 10
        while True:
            try: os.kill(owned['pid'], 0)
            except ProcessLookupError: report['process_absence'] = 'PASS'; break
            need(time.monotonic() < deadline, 'owned fixture remains; preserve it')
            time.sleep(0.1)
        report['fixture_values'] = ('PASS' if (output/'stdout.log').read_text().startswith('PASS_OWNED_VALUES') else 'FAIL_OR_INCOMPLETE')
    report['debugger_exit'] = child.returncode
    need(all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == h for p, h in hashes.items()), 'source changed')
    write_once(directory/'supervisor.json', report)
    need(report['status'] == 'OWNED_WINDOWS_OBSERVED' and report['cleanup_safe'] and
         report.get('process_absence') == 'PASS' and report.get('fixture_values') == 'PASS' and
         report['debugger_exit'] == 0, 'control incomplete; see preserved supervisor.json')
    return directory


if __name__ == '__main__':
    print(run())
