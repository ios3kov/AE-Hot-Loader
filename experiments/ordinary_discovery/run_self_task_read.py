"""Build/run a short self-only task-read probe, binding source, SDK and output."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

from experiments.startup_trace.image import need

ROOT = Path(__file__).resolve().parents[2]


def run():
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'native arm64 required')
    need(not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT), 'clean source required')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    source = Path(__file__).with_name('self_task_read.cpp')
    directory = Path(tempfile.mkdtemp(prefix='self-task-read-', dir=ROOT/'build-ae-hot-loader'))
    directory.chmod(0o700)
    env = {k: v for k, v in os.environ.items() if not k.startswith(('DYLD_', 'PYTHON', 'LLDB_'))
           and k not in ('SDKROOT', 'TOOLCHAINS')}
    env['DEVELOPER_DIR'] = '/Applications/Xcode.app/Contents/Developer'
    sdk = Path(subprocess.check_output(['xcrun', '--sdk', 'macosx', '--show-sdk-path'], env=env, text=True, timeout=15).strip())
    compiler = subprocess.check_output(['xcrun', '--find', 'clang++'], env=env, text=True, timeout=15).strip()
    headers = [sdk/'usr/include'/n for n in ('mach/task_special_ports.h', 'mach/task.h',
               'mach/task_info.h', 'mach/thread_act.h', 'mach/thread_info.h', 'mach/arm/thread_status.h', 'mach/arm/_structs.h')]
    hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, Path(__file__), *headers)}
    binary = directory/'aehl-self-task-read'
    command = [compiler, '-std=c++17', '-arch', 'arm64', '-isysroot', str(sdk),
               '-Wall', '-Wextra', '-Werror', str(source), '-o', str(binary)]
    build = subprocess.run(command, env=env, capture_output=True, text=True, timeout=60)
    (directory/'build.json').write_text(json.dumps(dict(command=command, returncode=build.returncode,
                                             stdout=build.stdout, stderr=build.stderr), indent=2)+'\n')
    need(build.returncode == 0, 'self probe build failed: ' + str(directory))
    observed = subprocess.run([str(binary)], env=env, capture_output=True, text=True, timeout=10)
    (directory/'run.json').write_text(json.dumps(dict(returncode=observed.returncode,
                                          stdout=observed.stdout, stderr=observed.stderr), indent=2)+'\n')
    need(len(observed.stdout) <= 65536 and len(observed.stderr) <= 65536, 'self output bounds')
    result = json.loads(observed.stdout)
    need(observed.returncode == 0 and result['scope'] == 'SELF_ONLY', 'self probe run refused')
    try:
        os.kill(result['pid'], 0)
    except ProcessLookupError:
        absent = True
    else:
        absent = False
    need(absent, 'self probe process still present')
    need(all(hashlib.sha256(Path(p).read_bytes()).hexdigest() == h for p, h in hashes.items()), 'source/header changed')
    receipt = dict(source_commit=head, sources_and_headers=hashes, sdk=str(sdk),
                   compiler=compiler, binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                   environment=subprocess.check_output(['sw_vers'], text=True, timeout=10),
                   returncode=observed.returncode, stdout=observed.stdout, stderr=observed.stderr,
                   result=result, process_absence=absent, Adobe='NOT_RUN', IPC='NOT_RUN')
    (directory/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(directory=str(directory), result=result)), flush=True)
    return directory


if __name__ == '__main__':
    run()
