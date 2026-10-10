"""Build and supervise one owned scalar control; preserve unsafe cleanup."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shlex
import secrets
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.startup_trace.image import Image, need
from experiments.startup_trace.lldb_collector import write_once


def runtime_manifest(discovery=None):
    xcode = Path('/Applications/Xcode.app/Contents')
    binary = xcode/'Developer/usr/bin/lldb'
    environment = {k: v for k, v in os.environ.items() if not k.startswith(('PYTHON', 'DYLD_', 'LLDB_')) and
                   k not in ('TOOLCHAINS', 'SDKROOT')}
    environment['DEVELOPER_DIR'] = str(xcode/'Developer')
    def query(option):
        if discovery: discovery.write(json.dumps(dict(operation=option, phase='BEGIN')) + '\n'); discovery.flush()
        try:
            value = subprocess.check_output([str(binary), '--no-lldbinit', option], env=environment,
                                             text=True, timeout=15).strip()
        except Exception as exc:
            if discovery: discovery.write(json.dumps(dict(operation=option, phase='ERROR', reason=str(exc))) + '\n'); discovery.flush()
            raise
        if discovery: discovery.write(json.dumps(dict(operation=option, phase='RETURN', output=value)) + '\n'); discovery.flush()
        return value
    version = query('--version'); need(version.splitlines()[0] == 'lldb-2103.0.34.103', 'unexpected LLDB')
    bindings = Path(query('-P')).resolve(strict=True)
    info = json.loads(query('--print-script-interpreter-info'))
    python = Path(info['executable']).resolve(strict=True)
    framework = (xcode/'SharedFrameworks/LLDB.framework/Versions/A/LLDB').resolve(strict=True)
    wrapper = (bindings/'lldb/__init__.py').resolve(strict=True)
    server = (framework.parent/'Resources/debugserver').resolve(strict=True)
    py_framework = (Path(info['prefix'])/'Python3').resolve(strict=True)
    py_launcher = (Path(info['prefix'])/'Resources/Python.app/Contents/MacOS/Python').resolve(strict=True)
    need(all(xcode in p.parents for p in (binary, bindings, python, framework, wrapper, server, py_framework, py_launcher)), 'runtime escaped selected Xcode')
    need(Path(info['lldb-pythonpath']).resolve() == bindings, 'bindings metadata mismatch')
    need('SBDebugger.Initialize()' in wrapper.read_text().splitlines(), 'installed import initialization unknown')
    hashes = {}
    for path in (binary, python, framework, wrapper, server, py_framework, py_launcher):
        before = path.stat(); need(before.st_size < 256*1024*1024, 'runtime file budget')
        digest = hashlib.sha256(path.read_bytes()).hexdigest(); after = path.stat()
        need((before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns), 'runtime changed')
        hashes[str(path)] = digest
    return dict(python=str(python), bindings=str(bindings), framework=str(framework), wrapper=str(wrapper),
                server=str(server), python_framework=str(py_framework), python_launcher=str(py_launcher), hashes=hashes, interpreter_info=info,
                version=version), environment


def run(standalone=False, eager=False, register_survey=False, channel_mode=None):
    need(channel_mode is None or (standalone and eager and not register_survey and channel_mode in ("transport-positive", "omitted", "transport-wrong-nonce")), "channel requires eager standalone")
    need(not register_survey or (standalone and eager), "register survey requires eager standalone")
    need(not eager or standalone, 'eager requires standalone control')
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'arm64 macOS required')
    need(not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT), 'clean source required')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    sources = [Path(__file__), Path(__file__).with_name('scalar_step.py'), Path(__file__).with_name('scalar_fixture.cpp')]
    sources += [ROOT/'experiments/startup_trace'/p for p in ('image.py', 'lldb_collector.py', 'lifecycle.py', 'stops.py', 'core.py', 'profile.py', 'timeline.py')]
    sources += [ROOT/'experiments/startup_calibration'/p for p in ('run.py', 'oracle.py', 'identity.py', 'png_frame.py')]
    sources += [ROOT/'experiments/ordinary_discovery/run_no_scan_directory_probe.py']
    if standalone: sources += [Path(__file__).with_name('standalone_scalar.py')]
    if eager: sources += [Path(__file__).with_name(n) for n in ('eager_control.py', 'debug_state_readback.cpp')]
    if channel_mode: sources += [Path(__file__).with_name(n) for n in ('mach_channel.py', 'mach_rendezvous.hpp', 'mach_rendezvous.cpp', 'rendezvous_fixture.cpp')]
    if register_survey: sources += [Path(__file__).with_name('register_metadata.py')]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    directory = Path(tempfile.mkdtemp(prefix='scalar-step-', dir=ROOT/'build-ae-hot-loader'))
    directory.chmod(0o700)
    binary = directory/'aehl-scalar-step'
    build = ['clang++', '-std=c++17', '-arch', 'arm64', '-O0', '-g', '-Wall', '-Wextra', '-Werror',
             str(Path(__file__).with_name('rendezvous_fixture.cpp' if channel_mode else 'scalar_fixture.cpp')), '-o', str(binary)]
    with (directory/'build.log').open('xb') as log:
        subprocess.run(build, check=True, stdout=log, stderr=log, timeout=60)
    im = Image(binary)
    readback = None
    if eager:
        helper = directory/'aehl-debug-readback'
        with (directory/'readback-build.log').open('xb') as log:
            subprocess.run(['clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra', '-Werror',
                            str(Path(__file__).with_name('debug_state_readback.cpp')), '-o', str(helper)],
                           check=True, stdout=log, stderr=log, timeout=60)
        readback = dict(path=str(helper), sha256=hashlib.sha256(helper.read_bytes()).hexdigest())
    channel = None
    if channel_mode:
        library = directory/'libaehl-channel.dylib'
        with (directory/'channel-build.log').open('xb') as log:
            subprocess.run(['clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra', '-Werror', '-dynamiclib',
                            str(Path(__file__).with_name('mach_rendezvous.cpp')), '-o', str(library)],
                           check=True, stdout=log, stderr=log, timeout=60)
        sdk = Path(subprocess.check_output(['xcrun', '--sdk', 'macosx', '--show-sdk-path'], text=True, timeout=15).strip())
        header_paths = [sdk/'usr/include'/n for n in ('mach/task.h', 'mach/mach_traps.h', 'mach/task_info.h',
                        'mach/message.h', 'mach/mach_port.h', 'mach/arm/thread_status.h', 'mach/arm/_structs.h')]
        channel = dict(library=dict(path=str(library), sha256=hashlib.sha256(library.read_bytes()).hexdigest()),
                       mode=channel_mode, nonce=secrets.token_hex(32),
                       headers={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in header_paths})
    sites = {}
    for role in ('plug', 'flt'):
        start = im.symbol('_scalar_' + role + '_start'); end = im.symbol('_scalar_' + role + '_end')
        sites[role] = dict(start=start, end=end, bytes=im.bytes(start, end-start).hex())
    # Independent normal run tests outputs; it is not a debugger PASS.
    normal = subprocess.run([str(binary)], capture_output=True, text=True, timeout=10, check=True)
    write_once(directory/'normal.json', dict(stdout=normal.stdout, returncode=normal.returncode))
    profile = directory/'profile.json'
    fields = dict(kind='owned-scalar-step', source_commit=head, sources=hashes,
                  image=dict(path=str(binary), sha256=im.sha256, uuid=im.uuid), sites=sites)
    if eager: fields.update(breakpoint_mode='eager', readback=readback)
    if channel: fields['channel'] = channel
    if register_survey: fields['register_survey'] = True
    write_once(profile, fields)
    output = directory/'capture'; output.mkdir(mode=0o700)
    runtime = None
    if standalone:
        with (directory/'runtime-discovery.jsonl').open('x') as discovery:
            runtime, runtime_env = runtime_manifest(discovery)
        runtime_path = directory/'runtime.json'; write_once(runtime_path, runtime)
        smoke = directory/'smoke'; smoke.mkdir(mode=0o700)
        bootstrap_script = Path(__file__).with_name('standalone_scalar.py')
        probe = subprocess.run([runtime['python'], '-I', '-S', str(bootstrap_script), str(runtime_path), str(smoke)],
                               env=runtime_env, capture_output=True, text=True, timeout=30)
        write_once(directory/'smoke-result.json', dict(returncode=probe.returncode, stdout=probe.stdout, stderr=probe.stderr))
        need(probe.returncode == 0 and 'PASS_BOOTSTRAP_NO_TARGET' in probe.stdout, 'standalone bootstrap refused')
    with (directory/'debugger.log').open('xb') as log:
        server_log = output/'debugserver-launch.log'
        need(not server_log.exists(), 'server log exists')
        environment = {k: v for k, v in os.environ.items() if not k.startswith(('LLDB_DEBUGSERVER_', 'AEHL_'))}
        environment.update(LLDB_DEBUGSERVER_LOG_FILE=str(server_log), LLDB_DEBUGSERVER_LOG_FLAGS='0x801a26')
        argv = ['lldb', '--no-lldbinit']
        if standalone:
            environment = runtime_env.copy()
            environment.update(LLDB_DEBUGSERVER_PATH=runtime['server'], LLDB_DEBUGSERVER_LOG_FILE=str(server_log),
                               LLDB_DEBUGSERVER_LOG_FLAGS='0x801a26')
            argv = [runtime['python'], '-I', '-S', str(bootstrap_script), str(runtime_path), str(output), str(profile)]
        child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=log, stderr=log,
                                 env=environment, umask=0o077)
        commands = ['command script import ' + shlex.quote(str(Path(__file__).with_name('scalar_step.py'))),
                    'aehl-scalar-step ' + shlex.quote(str(profile)) + ' ' + shlex.quote(str(output))]
        if not standalone:
            child.stdin.write(('\n'.join(commands)+'\n').encode()); child.stdin.flush()
        print(json.dumps(dict(directory=str(directory), debugger_pid=child.pid)), flush=True)
        deadline = time.monotonic() + 65
        while not (output/'result.json').exists() and child.poll() is None and time.monotonic() < deadline:
            time.sleep(0.2)
        if not (output/'result.json').exists() and child.poll() is not None:
            write_once(directory/'supervisor.json', dict(status='DEBUGGER_EXITED_WITHOUT_RESULT',
                       cleanup_safe=False, debugger_pid=child.pid, debugger_exit=child.returncode,
                       detach='UNKNOWN', Adobe='NOT_RUN'))
            raise ValueError('debugger exited without result; no automatic target action')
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
        if not standalone:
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
    need(sys.argv[1:] in ([], ['--standalone'], ['--standalone', '--eager'], ['--standalone', '--eager', '--register-survey'], *[['--standalone', '--eager', '--channel', m] for m in ('transport-positive','omitted','transport-wrong-nonce')]), 'unknown mode')
    print(run('--standalone' in sys.argv[1:], '--eager' in sys.argv[1:], '--register-survey' in sys.argv[1:], sys.argv[-1] if '--channel' in sys.argv else None))
