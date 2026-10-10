"""Bounded hardware-breakpoint candidate survey, owned executable only.

Registers/code locations only; no target data reads, expressions or getters.
Symbol/backtrace hits are candidates, not continuous file or descriptor lineage.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import signal
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.resource_trace.core import need
from experiments.resource_trace.transport_profile import clean_source
from experiments.resource_trace.fsref_debug import preserve_debugger
from experiments.startup_trace.image import Image
from experiments.startup_trace.lldb_collector import finalize, load_native, reg, write_once
from experiments.startup_trace.stops import capture, select, initial as initial_stop
from experiments.startup_trace.lifecycle import same_stop, stopped_event

FAMILIES = {
    'fstat': ('fstat', 'fstat$INODE64', 'fstat64', '__fstat64', '__fstat'),
    'fgetattrlist': ('fgetattrlist', '__fgetattrlist'),
    'getattrlist': ('getattrlist', '__getattrlist'),
    'open': ('open', 'open$NOCANCEL', '__open', 'openat', 'openat$NOCANCEL', '__openat'),
    'read': ('read', 'read$NOCANCEL', '__read'),
    'pread': ('pread', 'pread$NOCANCEL', '__pread'),
    'close': ('close', 'close$NOCANCEL', '__close'),
}
PIN_FILES = ('experiments/resource_trace/carbon_discovery.cpp',
             'experiments/resource_trace/carbon_discovery.py',
             'experiments/resource_trace/fsref_debug.py',
             'experiments/startup_trace/lldb_collector.py',
             'experiments/startup_trace/image.py', 'experiments/startup_trace/stops.py',
             'experiments/startup_trace/lifecycle.py')

def pins():
    return {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PIN_FILES}

def marker(invocation, phase, inv, new_phase, status, actual):
    need(all(type(x) is int for x in (invocation, phase, inv, new_phase, status, actual)), 'marker scalar types')
    need((inv == invocation and new_phase == phase + 1 and invocation in (1, 2) and 1 <= phase < 8) or
         (new_phase == 1 and inv == invocation + 1 and phase in (0, 8) and inv in (1, 2)) or
         (inv == 0 and new_phase == 9 and invocation == 2 and phase == 8), 'own marker order')
    need(status == (1 if new_phase == 2 else 0) and actual == (1024 if new_phase == 7 else 0), 'own Carbon call failed')
    return inv, new_phase

def private(path, directory=False):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)), 'symlink/relative scope')
    st = path.stat()
    need(st.st_uid == os.getuid() and (path.is_dir() if directory else path.is_file()) and
         st.st_mode & 0o777 == (0o700 if directory else 0o600) and
         (directory or st.st_nlink == 1), 'private owned mode/type')

def build():
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'macOS arm64 only')
    source = clean_source(); before = pins(); run = uuid.uuid4().hex
    folder = ROOT / 'build-ae-hot-loader' / ('carbon-discovery-' + run)
    folder.mkdir(mode=0o700, parents=True)
    for name in ('A.resource', 'B.resource'):
        with (folder / name).open('xb') as out: out.write(bytes(i % 251 for i in range(1024)))
        (folder / name).chmod(0o600)
    binary = folder / 'aehl-carbon-discovery'
    command = ['clang++', '-std=c++17', '-arch', 'arm64', '-g', '-O0', '-Wall', '-Wextra', '-Werror',
               str(ROOT / PIN_FILES[0]), '-framework', 'CoreFoundation', '-framework', 'CoreServices', '-o', str(binary)]
    compilation = subprocess.run(command, capture_output=True, timeout=60)
    (folder / 'compiler.stdout').write_bytes(compilation.stdout)
    (folder / 'compiler.stderr').write_bytes(compilation.stderr)
    need(compilation.returncode == 0, 'compile failed; retained logs')
    binary.chmod(0o700); image = Image(binary)
    record = {'kind': 'OWNED_CARBON_SCALAR_DISCOVERY', 'source_commit': source, 'sources': before,
              'run_id': run, 'command': command, 'image': {'path': str(binary), 'uuid': image.uuid, 'sha256': image.sha256},
              'site': image.symbol('_carbon_probe_site')}
    need(pins() == before and clean_source() == source, 'build source changed')
    write_once(folder / 'build.json', record)
    return folder / 'build.json'

def admitted(profile, digest):
    profile = Path(profile); private(profile); private(profile.parent, True)
    need(profile.name == 'build.json' and profile.parent.parent == ROOT / 'build-ae-hot-loader' and
         profile.stat().st_size <= 32768, 'profile scope/extent')
    raw = profile.read_bytes(); need(hashlib.sha256(raw).hexdigest() == digest, 'profile hash changed')
    row = json.loads(raw)
    need(set(row) == {'kind', 'source_commit', 'sources', 'run_id', 'command', 'image', 'site'} and
         row['kind'] == 'OWNED_CARBON_SCALAR_DISCOVERY' and row['sources'] == pins() and
         row['source_commit'] == clean_source() and profile.parent.name == 'carbon-discovery-' + row['run_id'],
         'source/kind changed')
    binary = profile.parent / 'aehl-carbon-discovery'; private_binary = binary.stat()
    need(not binary.is_symlink() and private_binary.st_uid == os.getuid() and private_binary.st_nlink == 1 and
         private_binary.st_mode & 0o777 == 0o700, 'owned executable')
    image = Image(binary)
    need(row['image'] == {'path': str(binary), 'uuid': image.uuid, 'sha256': image.sha256} and
         row['site'] == image.symbol('_carbon_probe_site') and image.bytes(row['site']).hex() == '1f2003d5', 'image/site changed')
    for name in ('A.resource', 'B.resource'):
        p = profile.parent / name; private(p)
        need(p.read_bytes() == bytes(i % 251 for i in range(1024)), 'own input changed')
    return row

def address_row(address, target):
    module = address.GetModule()
    return {'load': int(address.GetLoadAddress(target)), 'file': int(address.GetFileAddress()),
            'uuid': module.GetUUIDString(), 'image': module.GetFileSpec().fullpath,
            'symbol': address.GetSymbol().GetName()}

def hardware(debugger, target, command):
    import lldb
    before = {b.GetID() for b in target.breakpoint_iter()}
    result = lldb.SBCommandReturnObject()
    options = '-H -K false ' if command.startswith('-n ') else '-H '
    debugger.GetCommandInterpreter().HandleCommand('breakpoint set ' + options + command, result)
    created = [b for b in target.breakpoint_iter() if b.GetID() not in before]
    if not result.Succeeded() or len(created) != 1 or not created[0].IsHardware() or created[0].GetNumLocations() != 1:
        for bp in created: target.BreakpointDelete(bp.GetID())
        raise ValueError('hardware breakpoint unresolved/ambiguous: ' + (result.GetError() or result.GetOutput() or ''))
    return created[0]

def observe(debugger, profile, digest, family, order, output):
    import lldb
    row = admitted(profile, digest); output = Path(output); private(output, True)
    need(family in FAMILIES and order in ('AB', 'BA') and debugger.GetNumTargets() == 0 and
         output.parent == Path(profile).parent and output.name == 'capture-' + family + '-' + order and
         not any(output.iterdir()), 'capture scope')
    debugger.SetAsync(True); error = lldb.SBError()
    target = debugger.CreateTarget(row['image']['path'], 'arm64-apple-macosx', None, False, error)
    need(error.Success() and target.IsValid(), 'target creation')
    process = None; breaks = {}; verified_stop = None
    report = {'status': 'UNKNOWN', 'cleanup_safe': False, 'family': family,
        'order': order, 'source_commit': row['source_commit'], 'image': row['image'], 'events': [],
        'candidates': [], 'data_reads': 0, 'target_calls': 0, 'AE_run': 'NOT_RUN', 'source_selector': 'BLOCKED',
        'coverage': 'Named candidate locations and stack context only; hidden paths, fd generations and executed dataflow UNKNOWN',
        'patch_scope': 'Explicit breakpoints hardware; debugserver internal launch behavior UNKNOWN'}
    try:
        breaks['probe'] = hardware(debugger, target, '-n carbon_probe -s aehl-carbon-discovery')
        listener = lldb.SBListener('aehl-carbon-discovery'); launch = target.GetLaunchInfo(); launch.SetListener(listener)
        files = {c: str(Path(profile).parent / (c + '.resource')) for c in 'AB'}
        launch.SetArguments([files[c] for c in order], False)
        launch.SetExecutableFile(lldb.SBFileSpec(row['image']['path']), True); launch.SetDetachOnError(True)
        launch.SetWorkingDirectory(str(output))
        launch.SetLaunchFlags(lldb.eLaunchFlagDebug | lldb.eLaunchFlagStopAtEntry)
        launch.AddOpenFileAction(0, '/dev/null', True, False)
        for fd, leaf in ((1, 'fixture.stdout'), (2, 'fixture.stderr')):
            descriptor = os.open(output / leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            os.close(descriptor); launch.AddOpenFileAction(fd, str(output / leaf), False, True)
        write_once(output / 'launch-intent.json', {'executable': row['image']['path'], 'state': 'OUTCOME_UNKNOWN'})
        process = target.Launch(launch, error)
        report['launch'] = {'error': str(error), 'pid': int(process.GetProcessID()), 'state': int(process.GetState())}
        need(error.Success() and process.IsValid() and process.GetProcessID() > 0, 'launch refused')
        identity = load_native().common.process_identity(int(process.GetProcessID()))
        need(identity['executable'] == row['image']['path'], 'wrong launched executable')
        report['owned_process'] = identity; write_once(output / 'launch.json', identity)
        unique = process.GetUniqueID(); last_stop = None; thread_id = None; native = load_native()
        deadline = time.monotonic() + 45; phase = 0; invocation = 0; pending = None; complete = False
        entry_stop = True
        inventoried = False
        while not complete:
            need(time.monotonic() < deadline and len(report['events']) < 128 and not (output / 'cancel').exists(), 'budget/cancel')
            need(process.GetUniqueID() == unique and native.common.process_identity(identity['pid']) == identity,
                 'process identity changed')
            # State alone can precede a complete public stop. Consume the
            # process-owned event before inspecting threads or resuming.
            event = lldb.SBEvent()
            if not listener.WaitForEvent(1, event) or not stopped_event(event, process, lldb):
                need(process.GetState() != lldb.eStateExited, 'early process exit'); continue
            stop = int(process.GetStopID())
            if stop == last_stop: continue
            last_stop = stop
            if entry_stop:
                snapshot = capture(process, lldb)
                write_once(output / 'initial-stop.json', snapshot)
                initial_stop(snapshot, lldb, int(signal.SIGSTOP))
                same_stop(process, stop, lldb)
                entry_stop = False
                verified_stop = None
                need(process.Continue().Success(), 'initial continue refused')
                continue
            roles = {b.GetID(): key for key, b in breaks.items()}
            selected, role = select(capture(process, lldb), lldb.eStateStopped, roles, thread_id)
            verified_stop = stop
            thread = process.GetThreadAtIndex(selected); thread_id = int(thread.GetThreadID())
            frame = thread.GetFrameAtIndex(0); same_stop(process, stop, lldb)
            registers = {name: reg(frame, name, lldb) for name in ('pc', 'sp', 'fp', 'lr', *(f'x{i}' for i in range(8)))}
            item = {'sequence': len(report['events']), 'stop': stop, 'thread': thread_id, 'role': role,
                    'invocation': invocation, 'phase_before': phase, 'location': address_row(frame.GetPCAddress(), target),
                    'registers': registers}
            write_once(output / ('stop-%03d.json' % item['sequence']), item)
            if role == 'probe':
                need(pending is None, 'lost API normal return')
                need(item['location']['uuid'].lower() == row['image']['uuid'] and
                     item['location']['file'] == row['site'] and item['location']['image'] == row['image']['path'],
                     'own probe mapped identity changed')
                inv, new_phase, status, actual = [registers[f'x{i}'] for i in range(4)]
                invocation, phase = marker(invocation, phase, inv, new_phase, status, actual)
                item['ground_truth'] = {'invocation': inv, 'phase': new_phase, 'status': status, 'actual': actual}
                if phase == 1 and not inventoried:
                    inventoried = True
                    locations = {}
                    for name in FAMILIES[family]:
                        contexts = target.FindFunctions(name, lldb.eFunctionNameTypeFull)
                        need(contexts.GetSize() <= 16, 'symbol inventory budget')
                        for index in range(contexts.GetSize()):
                            context = contexts.GetContextAtIndex(index)
                            address = context.GetSymbol().GetStartAddress()
                            if not address.IsValid(): address = context.GetFunction().GetStartAddress()
                            if not address.IsValid(): continue
                            loc = address_row(address, target)
                            if loc['load'] == lldb.LLDB_INVALID_ADDRESS: continue
                            key = (loc['uuid'], loc['file'])
                            locations.setdefault(key, dict(loc, aliases=[]))['aliases'].append(name)
                    report['candidates'] = list(locations.values())
                    need(len(locations) <= 3, 'candidate hardware budget; split profile required')
                    for index, loc in enumerate(locations.values()):
                        breaks['api' + str(index)] = hardware(debugger, target, '-a ' + hex(loc['load']))
                    write_once(output / 'targets.json', report['candidates'])
                if phase == 9: complete = True
            elif role.startswith('api'):
                need(pending is None and invocation in (1, 2) and phase in range(1, 9), 'nested/outside API; lineage refused')
                frames = []
                for i in range(min(thread.GetNumFrames(), 32)):
                    f = thread.GetFrameAtIndex(i); frames.append(address_row(f.GetPCAddress(), target))
                item['stack_context_only'] = frames
                caller = thread.GetFrameAtIndex(1)
                need(caller.IsValid(), 'missing caller continuation')
                continuation = int(caller.GetPC())
                need(continuation not in (0, lldb.LLDB_INVALID_ADDRESS), 'continuation unresolved')
                pending = {'entry': item['sequence'], 'continuation': continuation, 'sp': registers['sp'], 'role': role}
                breaks['return'] = hardware(debugger, target, '-a ' + hex(continuation))
                item['pairing'] = dict(pending)
            else:
                need(role == 'return' and pending is not None and registers['pc'] == pending['continuation'] and
                     registers['sp'] == pending['sp'], 'API return mismatch')
                item['paired_entry'] = pending['entry']
                need(target.BreakpointDelete(breaks.pop('return').GetID()), 'return breakpoint removal failed')
                pending = None
            same_stop(process, stop, lldb); report['events'].append(item)
            write_once(output / ('event-%03d.json' % item['sequence']), item)
            if not complete:
                verified_stop = None
                need(process.Continue().Success(), 'continue refused')
        admitted(profile, digest)
        report['status'] = 'BOUNDED_CANDIDATE_SURVEY_COMPLETE'
        report['api_entries'] = sum(e['role'].startswith('api') for e in report['events'])
        report['normal_returns'] = sum(e['role'] == 'return' for e in report['events'])
    except Exception as exc:
        report.update(status='UNKNOWN', reason=str(exc))
    finally:
        finish(target, process, breaks, report, output, lldb, verified_stop)
    return report

def finish(target, process, breaks, report, output, api, verified_stop):
    # A launch-transition state without verified public stop metadata is not
    # a safe detach point. Preserve it for explicit reconciliation.
    live = (process is not None and process.IsValid() and
            process.GetProcessID() > 0 and process.GetState() != api.eStateExited)
    if live and (verified_stop is None or process.GetState() != api.eStateStopped or
                 int(process.GetStopID()) != verified_stop):
        report.update(cleanup_safe=False, detach='BLOCKED_UNVERIFIED_STOP')
        write_once(output / 'observation.json', report)
        write_once(output / 'result.json', report)
    else:
        finalize(target, process, breaks, report, output, api)


def command(debugger, arguments, result, _):
    args = shlex.split(arguments)
    if len(args) != 5: result.SetError('profile digest family order output required'); return
    try: result.PutCString(json.dumps(observe(debugger, *args)))
    except Exception as exc: result.SetError(str(exc))

def __lldb_init_module(debugger, _):
    debugger.HandleCommand('command script add -s asynchronous -f carbon_discovery.command aehl-carbon-discovery')

def _drive(profile, family, order):
    profile = Path(profile); digest = hashlib.sha256(profile.read_bytes()).hexdigest()
    admitted(profile, digest); output = profile.parent / ('capture-' + family + '-' + order); output.mkdir(mode=0o700)
    console = output.with_name('debugger-' + family + '-' + order + '.log')
    with os.fdopen(os.open(console, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), 'wb') as log:
        child = subprocess.Popen(['lldb', '--no-lldbinit'], stdin=subprocess.PIPE, stdout=log, stderr=log,
                                 env={k: v for k, v in os.environ.items() if not k.startswith('AEHL_')})
        lines = ['command script import ' + shlex.quote(str(Path(__file__))),
                 'aehl-carbon-discovery ' + ' '.join(shlex.quote(str(x)) for x in (profile, digest, family, order, output))]
        child.stdin.write(('\n'.join(lines) + '\n').encode()); child.stdin.flush(); deadline = time.monotonic() + 65
        while not (output / 'result.json').exists():
            if child.poll() is not None:
                failure = {'status': 'DEBUGGER_EXITED_WITHOUT_RESULT', 'cleanup_safe': False, 'returncode': child.returncode}
                write_once(output / 'launcher-failure.json', failure); child.stdin.close(); return failure
            if time.monotonic() > deadline:
                return preserve_debugger(child, output, 'missing result; detach UNKNOWN')
            if console.stat().st_size > 1048576 and not (output / 'cancel').exists(): write_once(output / 'cancel', {'reason': 'console budget'})
            time.sleep(0.2)
        result = json.loads((output / 'result.json').read_text())
        if not result.get('cleanup_safe'): return preserve_debugger(child, output, 'detach not proven')
        child.stdin.write(b'quit\n'); child.stdin.flush()
        try: child.wait(timeout=10)
        except subprocess.TimeoutExpired: return preserve_debugger(child, output, 'debugger quit incomplete')
        child.stdin.close(); result['debugger_exit_code'] = child.returncode
    if 'owned_process' in result:
        deadline = time.monotonic() + 10
        while True:
            try: os.kill(result['owned_process']['pid'], 0)
            except ProcessLookupError: break
            if time.monotonic() >= deadline:
                result.update(cleanup_safe=False, process_absence='BLOCKED', status='ATTENTION',
                              reason='owned process remains after detach; no kill')
                write_once(output / 'supervisor.json', result)
                return result
            time.sleep(0.1)
        result['process_absence'] = 'PASS'
        if result['status'] == 'BOUNDED_CANDIDATE_SURVEY_COMPLETE':
            need((output / 'fixture.stderr').read_bytes() == b'' and
                 json.loads((output / 'fixture.stdout').read_bytes()) == {'status': 'OWNED_CARBON_COMPLETE', 'invocations': 2, 'bytes_each': 1024},
                 'normal owned completion missing')
            result['normal_completion'] = 'PASS'
    admitted(profile, digest); write_once(output / 'supervisor.json', result)
    return result

def drive(profile, family, order):
    # Independent controller identity only. These descriptors never enter the
    # producer and their numbers are never equated with producer descriptors.
    profile = Path(profile)
    admitted(profile, hashlib.sha256(profile.read_bytes()).hexdigest())
    need(family in FAMILIES and order in ('AB', 'BA'), 'controller family/order')
    refs = []
    with contextlib.ExitStack() as stack:
        for name in ('A', 'B'):
            fd = os.open(Path(profile).parent / (name + '.resource'), os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
            stack.callback(os.close, fd); st = os.fstat(fd)
            need(st.st_size == 1024, 'controller file extent')
            refs.append({'label': name, 'device': st.st_dev, 'inode': st.st_ino, 'size': st.st_size})
        need((refs[0]['device'], refs[0]['inode']) != (refs[1]['device'], refs[1]['inode']), 'same inode twin')
        write_once(Path(profile).parent / ('references-' + family + '-' + order + '.json'),
                   {'kind': 'CONTROLLER_ONLY', 'fds_held_through_run': True, 'fields': refs,
                    'producer_fd_binding': 'UNKNOWN'})
        return _drive(profile, family, order)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', choices=FAMILIES, default='fstat')
    parser.add_argument('--order', choices=('AB', 'BA'), default='AB')
    parser.add_argument('--profile', type=Path)
    args = parser.parse_args(); profile = args.profile or build()
    print(json.dumps({'profile': str(profile)}), flush=True)
    print(json.dumps(drive(profile, args.family, args.order)), flush=True)
