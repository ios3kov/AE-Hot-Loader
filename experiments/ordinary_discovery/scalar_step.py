"""Bounded local instruction edges; fixture-only launch, no data memory reads."""
from pathlib import Path
import ctypes
import hashlib
import json
import os
import re
import shlex
import signal
import threading
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.startup_trace.image import Image, need
from experiments.startup_trace.lldb_collector import load_native, reg, write_once, finalize
from experiments.startup_trace.lifecycle import stopped_event
from experiments.startup_trace.stops import capture, select, initial

REGS = ('x0', 'x1', 'x8', 'x9', 'x10', 'x11', 'x19')


class ControlJournal:
    """One public control owner and at most one pending execution request."""
    def __init__(self, path):
        self.file = Path(path).open('x')
        self.owner = threading.get_ident()
        self.pending = None
        self.last_stop = -1
        self.sequence = 0

    def emit(self, operation, **fields):
        need(threading.get_ident() == self.owner, 'control thread changed')
        self.sequence += 1
        self.file.write(json.dumps(dict(sequence=self.sequence, monotonic_ns=time.monotonic_ns(),
                                       host_thread=self.owner, operation=operation, pending=self.pending, **fields)) + '\n')
        self.file.flush(); os.fsync(self.file.fileno())

    def begin(self, operation):
        need(threading.get_ident() == self.owner, 'control thread changed')
        need(self.pending is None, 'execution request already pending')
        self.pending = operation
        self.emit(operation + '_BEGIN')

    def accept_stop(self, stop_id):
        need(type(stop_id) is int and stop_id >= 0, 'invalid stop ID')
        if stop_id <= self.last_stop:
            self.emit('STALE_STOP', stop_id=stop_id)
            return False
        need(self.pending is not None, 'stop without pending execution request')
        self.emit('STOP_ACCEPT', stop_id=stop_id)
        self.last_stop = stop_id; self.pending = None
        return True


def successor(role, offset, registers):
    """Exact bounded control flow. No address equality creates object lineage."""
    need(role in ('plug', 'flt') and type(offset) is int, 'unknown window')
    allowed = (0, 4) if role == 'plug' else (0, 4, 8, 12, 16, 20, 24)
    need(offset in allowed, 'instruction outside window')
    if role == 'flt' and offset == 4:
        value = registers.get('x8')
        need(type(value) is int and 0 <= value < 2**64, 'invalid branch register')
        return 20 if value == 0 else 8
    return offset + 4


def verify_edge(role, offset, actual_successor, pre, post):
    need(set(pre) == set(REGS) and set(post) == set(REGS) and
         all(type(v) is int and 0 <= v < 2**64 for v in (*pre.values(), *post.values())), 'register scope/type')
    need(actual_successor == successor(role, offset, pre), 'unexpected successor')
    changed = {'flt': {0: {'x8', 'x9'}, 8: {'x10'}, 12: {'x11'}, 16: {'x10'}, 20: {'x19'}}, 'plug': {}}
    allowed = changed[role].get(offset, set())
    need(all(pre[r] == post[r] for r in REGS if r not in allowed), 'unexpected register definition')
    if role == 'flt' and offset == 8:
        need(post['x10'] == (pre['x8'] + 8) % 2**64, 'owner-address addition differs')
    if role == 'flt' and offset == 12:
        need(post['x11'] == 1, 'atomic addend differs')
    if role == 'flt' and offset == 16:
        need(post['x10'] < 2**32, 'atomic old value not zero extended')


def step_packets(text, tid):
    """Protocol observations, not a proof of absence of backend memory reads."""
    packets = re.findall(r'send packet: \$(.*?)#[0-9a-fA-F]{2}', text)
    resumes = [p for p in packets if p.startswith(('vCont;', 'c', 's')) and
               (p.startswith('vCont;') or re.fullmatch('[cs][0-9a-fA-F]*', p))]
    need(resumes == ['vCont;s:' + format(tid, 'x')], 'not one isolated thread step packet')
    return dict(resume=resumes[0], memory_requests=sum(bool(re.match(r'[mx][0-9a-fA-F]+,', p)) for p in packets),
                unsolicited_memory=text.count('memory:') + text.count('"memory":'),
                software_requests=sum('Z0,' in p for p in packets),
                hardware_requests=sum('Z1,' in p for p in packets))


def validate_profile(path):
    path = Path(path)
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)) and
         path.stat().st_uid == os.getuid() and path.stat().st_size <= 32768 and
         path.stat().st_mode & 0o777 == 0o600, 'profile path')
    record = json.loads(path.read_text())
    base = {'kind', 'source_commit', 'sources', 'image', 'sites'}
    need(set(record) in (base, base | {'breakpoint_mode', 'readback'}, base | {'breakpoint_mode', 'readback', 'register_survey'}, base | {'breakpoint_mode', 'readback', 'channel'}) and
         set(record['sites']) == {'plug', 'flt'}, 'profile fields')
    channel_mode = 'channel' in record
    survey = 'register_survey' in record
    if survey: need(record['register_survey'] is True, 'unknown survey mode')
    eager = 'breakpoint_mode' in record
    if eager: need(record['breakpoint_mode'] == 'eager', 'unknown breakpoint mode')
    need(not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT) and
         record['source_commit'] == subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
         'source identity changed')
    binary = Path(record['image']['path'])
    need(record['kind'] == 'owned-scalar-step' and binary.name == 'aehl-scalar-step' and
         binary.parent.parent == ROOT / 'build-ae-hot-loader' and
         binary.parent.name.startswith('scalar-step-') and binary.stat().st_uid == os.getuid(),
         'Adobe launch not admitted')
    im = Image(binary)
    need(record['image'] == dict(path=str(binary), sha256=im.sha256, uuid=im.uuid), 'image differs')
    for role in ('plug', 'flt'):
        site = record['sites'][role]
        start = im.symbol('_scalar_' + role + '_start')
        end = im.symbol('_scalar_' + role + '_end')
        need(site['start'] == start and site['end'] == end and
             site['bytes'] == im.bytes(start, end-start).hex(), 'window differs')
        expected = ('7f7e05a9602600f9' if role == 'plug' else
                    '292040a9880000b40a2100912b0080524a012bb8136440f909200ca9')
        need(site['bytes'] == expected, 'unreviewed instruction sequence')
    scope = {'experiments/ordinary_discovery/' + n for n in
             ('run_scalar_step.py', 'scalar_step.py', 'scalar_fixture.cpp', 'run_no_scan_directory_probe.py')}
    scope |= {'experiments/startup_trace/' + n for n in
              ('image.py', 'lldb_collector.py', 'lifecycle.py', 'stops.py', 'core.py', 'profile.py', 'timeline.py')}
    scope |= {'experiments/startup_calibration/' + n for n in ('run.py', 'oracle.py', 'identity.py', 'png_frame.py')}
    standalone_scope = scope | {'experiments/ordinary_discovery/standalone_scalar.py'}
    eager_scope = standalone_scope | {'experiments/ordinary_discovery/' + n for n in ('eager_control.py', 'debug_state_readback.cpp')}
    if channel_mode: eager_scope |= {'experiments/ordinary_discovery/' + n for n in ('mach_channel.py', 'mach_rendezvous.hpp', 'mach_rendezvous.cpp', 'rendezvous_fixture.cpp')}
    if survey: eager_scope |= {'experiments/ordinary_discovery/register_metadata.py'}
    need(set(record['sources']) in ((eager_scope,) if eager else (scope, standalone_scope)), 'source scope differs')
    if eager:
        helper = Path(record['readback']['path'])
        need(helper.parent == binary.parent and helper.name == 'aehl-debug-readback' and not helper.is_symlink() and
             hashlib.sha256(helper.read_bytes()).hexdigest() == record['readback']['sha256'], 'readback helper differs')
    if channel_mode:
        channel = record['channel']
        need(set(channel) == {'library','mode','nonce','headers'} and channel['mode'] in ('transport-positive','omitted','transport-wrong-nonce') and
             re.fullmatch('[0-9a-f]{64}', channel['nonce']), 'channel profile')
        library = Path(channel['library']['path'])
        need(library.parent == binary.parent and library.name == 'libaehl-channel.dylib' and not library.is_symlink() and
             hashlib.sha256(library.read_bytes()).hexdigest() == channel['library']['sha256'], 'channel library')
        need(len(channel['headers']) == 7 and all(Path(p).is_absolute() and
             str(p).startswith('/Applications/Xcode.app/') and hashlib.sha256(Path(p).read_bytes()).hexdigest() == h
             for p,h in channel['headers'].items()), 'channel header identity')
    for relative, digest in record['sources'].items():
        need(hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == digest, 'source differs')
    return record


def observe(debugger, profile, output, standalone=False):
    import lldb
    record = validate_profile(profile)
    need(standalone == ('experiments/ordinary_discovery/standalone_scalar.py' in record['sources']), 'observer mode/source mismatch')
    output = Path(output)
    need(output.is_absolute() and output.is_dir() and not any(output.iterdir()) and
         not any(p.is_symlink() for p in (output, *output.parents)) and
         output.stat().st_mode & 0o777 == 0o700, 'private fresh output')
    need(debugger.GetNumTargets() == 0, 'target already exists')
    debugger.SetAsync(True)
    err = lldb.SBError()
    target = debugger.CreateTarget(record['image']['path'], 'arm64-apple-macosx', None, False, err)
    need(err.Success() and target.IsValid(), 'target creation')
    native = load_native(); process = None; breaks = {}
    journal = ControlJournal(output/'control.jsonl')
    report = dict(status='INCOMPLETE', cleanup_safe=False, receipts=[],
                  collector_explicit_data_reads=0, debugger_internal_reads='NOT_CLASSIFIED',
                  hardware_reinsertion='PROTOCOL_REVIEW_REQUIRED',
                  Adobe_observation='NOT_RUN', lineage='UNKNOWN', lifetime='UNKNOWN',
                  source_commit=record['source_commit'], standalone=standalone)
    channel = None
    eager = record.get('breakpoint_mode') == 'eager'
    report['breakpoint_mode'] = 'eager' if eager else 'default'
    try:
        interpreter = debugger.GetCommandInterpreter()
        if eager:
            need(standalone, 'eager requires standalone')
            from experiments.ordinary_discovery.eager_control import configure, readback_checkpoint
            report['eager_configuration'] = configure(interpreter, lldb)
            write_once(output/'eager-configuration.json', report['eager_configuration'])
            need(report['eager_configuration']['status'] == 'EAGER_CONFIGURED', 'EAGER_MODE_UNAVAILABLE_OR_REFUSED')
        command = lldb.SBCommandReturnObject()
        interpreter.HandleCommand('log enable -f ' + shlex.quote(str(output/'remote.log')) +
                                  ' gdb-remote packets', command)
        need(command.Succeeded(), 'remote logging unavailable')
        event_log = lldb.SBCommandReturnObject()
        interpreter.HandleCommand('log enable -f ' + shlex.quote(str(output/'events.log')) +
                                  ' lldb events process state api', event_log)
        need(event_log.Succeeded(), 'event logging unavailable')
        for role, site in record['sites'].items():
            command = lldb.SBCommandReturnObject()
            interpreter.HandleCommand('breakpoint set --hardware --address ' + hex(site['start']) +
                                      ' --shlib aehl-scalar-step', command)
            need(command.Succeeded(), 'hardware creation refused')
            bp = target.GetBreakpointAtIndex(target.GetNumBreakpoints()-1)
            need(bp.IsValid() and bp.IsHardware() and bp.GetNumLocations() == 1,
                 'not one hardware location')
            breaks[role] = bp
        listener = lldb.SBListener('scalar-step')
        launch = target.GetLaunchInfo(); launch.SetListener(listener)
        launch.SetExecutableFile(lldb.SBFileSpec(record['image']['path']), True)
        arguments = []
        if record.get('channel'):
            from experiments.ordinary_discovery.mach_channel import Channel
            channel = Channel(record['channel'], record['image']['path'], output)
            arguments = ['--channel', str(channel.slot), record['channel']['nonce'], record['channel']['mode']]
        if channel: arguments.insert(0, record['image']['path'])
        launch.SetArguments(arguments, False); launch.SetWorkingDirectory(str(output))
        if channel: need([launch.GetArgumentAtIndex(i) for i in range(launch.GetNumArguments())] == arguments, 'launch arguments differ')
        launch.SetDetachOnError(True)
        launch.SetLaunchFlags(lldb.eLaunchFlagDebug | (lldb.eLaunchFlagStopAtEntry if standalone else 0))
        launch.AddOpenFileAction(0, '/dev/null', True, False)
        for fd, name in ((1, 'stdout.log'), (2, 'stderr.log')):
            p = output/name
            handle = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600); os.close(handle)
            launch.AddOpenFileAction(fd, str(p), False, True)
        write_once(output/'launch-intent.json', dict(executable=record['image']['path'], arguments=arguments))
        journal.begin('LAUNCH')
        process = target.Launch(launch, err)
        journal.emit('LAUNCH_RETURN', success=err.Success())
        report['launch_error'] = None if err.Success() else str(err)
        need(err.Success() and process.IsValid(), 'launch refused')
        owned = native.common.process_identity(int(process.GetProcessID()))
        need(owned['executable'] == record['image']['path'], 'launch identity')
        report['owned_process'] = owned; report['lldb_version'] = lldb.SBDebugger.GetVersionString()
        write_once(output/'owned-process.json', owned)
        deadline = time.monotonic() + 45; last = -1

        def wait_stop():
            nonlocal last
            while time.monotonic() < deadline:
                need((output/'remote.log').stat().st_size < 4*1024*1024, 'packet budget')
                need(sum(p.stat().st_size for p in output.glob('debugserver-*.log')) < 16*1024*1024, 'server log budget')
                event = lldb.SBEvent()
                journal.emit('WAIT_BEGIN', process_unique_id=process.GetUniqueID())
                got = listener.WaitForEvent(1, event)
                journal.emit('WAIT_RETURN', got=got, event_type=int(event.GetType()) if got else None,
                             stop_id=int(process.GetStopID()))
                if got and stopped_event(event, process, lldb):
                    journal.emit('STOP_EVENT', state=int(lldb.SBProcess.GetStateFromEvent(event)),
                                 restarted=lldb.SBProcess.GetRestartedFromEvent(event))
                    stop = process.GetStopID()
                    if stop != last and journal.accept_stop(stop):
                        last = stop
                        need(native.common.process_identity(owned['pid']) == owned, 'process changed')
                        return stop
                need(process.GetState() != lldb.eStateExited, 'exit before completed windows')
            raise ValueError('window deadline')

        if standalone:
            wait_stop()
            initial(capture(process, lldb), lldb, int(signal.SIGSTOP))
            if channel: channel.launch_stop(process, lldb)
            journal.begin('CONTINUE')
            resumed = process.Continue(); journal.emit('CONTINUE_RETURN', success=resumed.Success())
            need(resumed.Success(), 'initial continue refused')
        for invocation in range(4):
            wait_stop()
            if invocation == 0:
                # Query only this LLDB's own debugserver child metadata; no attach.
                library = ctypes.CDLL('/usr/lib/libproc.dylib')
                library.proc_listchildpids.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
                library.proc_listchildpids.restype = ctypes.c_int
                children = (ctypes.c_int * 64)()
                count = library.proc_listchildpids(os.getpid(), children, ctypes.sizeof(children))
                need(0 < count < 64, 'own child inventory unavailable/oversized')
                candidates = []
                for pid in children[:count]:
                    identity = native.common.process_identity(pid)
                    if identity['executable'].endswith('/debugserver'):
                        candidates.append(pid)
                need(len(candidates) == 1, 'own debugserver child identity unavailable')
                server_identity = native.common.process_identity(candidates[0])
                server_path = Path(server_identity['executable']).resolve()
                before = server_path.stat()
                need(server_path.is_file() and before.st_size < 64*1024*1024, 'server file bounds')
                server_bytes = server_path.read_bytes(); after = server_path.stat()
                need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
                     (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), 'server image changed')
                # Service identity is the whole executable hash, not a guessed
                # arm64 slice from a universal arm64/arm64e service binary.
                report['debugserver'] = dict(process=server_identity, sha256=hashlib.sha256(server_bytes).hexdigest(),
                                            uuid='NOT_CAPTURED', slice='NOT_SELECTED')
                server_log = output/'debugserver-monitor.log'
                need(not server_log.exists() and not any(c.isspace() for c in str(server_log)), 'fresh literal server log path')
                report['monitor_commands'] = []
                for text in ('process plugin packet send qGDBServerVersion',
                             'process plugin packet monitor set logmask = 0x801a26',
                             'process plugin packet monitor set logfile = ' + str(server_log)):
                    reply = lldb.SBCommandReturnObject(); interpreter.HandleCommand(text, reply)
                    report['monitor_commands'].append(dict(command=text, success=reply.Succeeded(),
                                                           output=reply.GetOutput(), error=reply.GetError()))
                    need(reply.Succeeded(), 'server logging command refused')
                    if ' monitor ' in text:
                        need('response: OK' in reply.GetOutput().splitlines(), 'monitor operation not OK')
                if channel:
                    write_once(output/'channel-topology.json', channel.call('topology', server_identity['pid'], str(server_path).encode()))
                write_once(output/'server-identity.json', report['debugserver'])
                write_once(output/'monitor-commands.json', report['monitor_commands'])
                if record.get('register_survey'):
                    from experiments.ordinary_discovery.register_metadata import survey
                    report['register_metadata'] = survey(interpreter, lldb, process)
                    write_once(output/'register-metadata.json', report['register_metadata'])
            snap = capture(process, lldb)
            index, role = select(snap, lldb.eStateStopped, {bp.GetID(): r for r, bp in breaks.items()})
            if channel: channel.checkpoint(process, target, breaks, lldb, 'entry-%d' % invocation)
            thread = process.GetThreadAtIndex(index)
            tid = thread.GetThreadID(); index_id = thread.GetIndexID()
            frame = thread.GetFrameAtIndex(0)
            pc = target.ResolveLoadAddress(reg(frame, 'pc', lldb)); start = record['sites'][role]['start']
            need(pc.GetFileAddress() == start and pc.GetModule().GetUUIDString().lower() == record['image']['uuid'], 'entry mapping')
            receipt = dict(invocation=invocation, role=role, thread=tid, index_id=index_id,
                           edges=[], status='UNKNOWN', object_generation='UNKNOWN')
            report['receipts'].append(receipt)
            others = [process.GetThreadAtIndex(i) for i in range(process.GetNumThreads()) if i != index]
            need(others, 'worker not present')
            suspended = []
            try:
                for other in others:
                    need(not other.IsSuspended(), 'pre-existing suspension unsupported')
                    need(other.Suspend(), 'worker suspension refused'); suspended.append(other)
                offset = 0
                while offset != record['sites'][role]['end'] - start:
                    frame = thread.GetFrameAtIndex(0)
                    pre = {r: reg(frame, r, lldb) for r in REGS}
                    expected = successor(role, offset, pre)
                    log_start = (output/'remote.log').stat().st_size
                    journal.begin('STEP')
                    journal.emit('STEP_CONTEXT', tid=tid, stop_id=int(process.GetStopID()), role=role, offset=offset)
                    step_error = lldb.SBError(); thread.StepInstruction(False, step_error)
                    journal.emit('STEP_RETURN', success=step_error.Success())
                    need(step_error.Success(), 'instruction step refused')
                    stop_id = wait_stop()
                    thread = process.GetThreadByID(tid)
                    need(thread.GetThreadID() == tid and thread.GetIndexID() == index_id and
                         thread.GetStopReason() in (lldb.eStopReasonTrace, lldb.eStopReasonPlanComplete),
                         'not isolated instruction trace')
                    frame = thread.GetFrameAtIndex(0)
                    address = target.ResolveLoadAddress(reg(frame, 'pc', lldb))
                    report['last_step'] = dict(role=role, offset=offset, expected=expected,
                                              actual=address.GetFileAddress()-start, stop_id=stop_id)
                    need(address.GetModule().GetUUIDString().lower() == record['image']['uuid'] and
                         address.GetFileAddress() == start + expected, 'unexpected successor')
                    post = {r: reg(frame, r, lldb) for r in REGS}
                    verify_edge(role, offset, address.GetFileAddress() - start, pre, post)
                    need(all(t.IsSuspended() for t in suspended), 'worker suspension lost')
                    need(all(bp.IsHardware() and bp.IsEnabled() and bp.GetLocationAtIndex(0).IsEnabled()
                             for bp in breaks.values()), 'breakpoint restoration unknown')
                    log_end = (output/'remote.log').stat().st_size
                    with (output/'remote.log').open('rb') as log:
                        log.seek(log_start); segment = log.read(log_end-log_start).decode()
                    protocol = step_packets(segment, tid)
                    if channel and offset == 0:
                        channel.checkpoint(process, target, breaks, lldb, 'edge-%d' % invocation)
                    if eager and offset == 0:
                        checkpoint = readback_checkpoint(process, target, breaks, owned, record, native, lldb)
                        checkpoint.update(invocation=invocation, stop_id=int(stop_id), remote_end=log_end,
                                          no_later_resume=True)
                        write_once(output/('readback-%d.json' % invocation), checkpoint)
                        journal.emit('EAGER_CHECKPOINT', invocation=invocation, stop_id=int(stop_id), remote_end=log_end,
                                     readback_status=checkpoint['status'])
                    receipt['edges'].append(dict(offset=offset, successor=expected, pre=pre, post=post,
                                                 stop_id=stop_id, stop_reason=int(thread.GetStopReason()),
                                                 remote_extent=[log_start, log_end], protocol=protocol))
                    write_once(output/('edge-%d-%d.json' % (invocation, offset)), receipt['edges'][-1])
                    offset = expected
                receipt['status'] = 'LOCAL_EXECUTED_TRANSFER'
            finally:
                for other in reversed(suspended):
                    need(other.Resume(), 'worker suspension restoration refused')
            if invocation != 3:
                journal.begin('CONTINUE')
                resumed = process.Continue(); journal.emit('CONTINUE_RETURN', success=resumed.Success())
                need(resumed.Success(), 'continue refused')
        need([r['role'] for r in report['receipts']] == ['plug', 'flt', 'flt', 'plug'], 'fixture sequence')
        if eager:
            # Complete the owned oracle while still connected. Detaching at an
            # instruction stop does not certify the fixture's eventual exit.
            journal.begin('CONTINUE')
            resumed = process.Continue(); journal.emit('CONTINUE_RETURN', success=resumed.Success())
            need(resumed.Success(), 'completion continue refused')
            completion_deadline = time.monotonic() + 10
            completed = False
            while time.monotonic() < completion_deadline:
                event = lldb.SBEvent()
                journal.emit('WAIT_BEGIN', process_unique_id=process.GetUniqueID())
                got = listener.WaitForEvent(1, event)
                journal.emit('WAIT_RETURN', got=got, event_type=int(event.GetType()) if got else None,
                             stop_id=int(process.GetStopID()))
                if got and lldb.SBProcess.EventIsProcessEvent(event):
                    owner = lldb.SBProcess.GetProcessFromEvent(event)
                    need(owner.GetUniqueID() == process.GetUniqueID(), 'completion event owner')
                    state = lldb.SBProcess.GetStateFromEvent(event)
                    if state == lldb.eStateExited:
                        report['fixture_exit_status'] = process.GetExitStatus()
                        report['fixture_exit_description'] = process.GetExitDescription()
                        journal.emit('EXIT_ACCEPT', state=int(state), exit_status=process.GetExitStatus())
                        journal.pending = None
                        need(process.GetState() == lldb.eStateExited and process.GetExitStatus() == 0,
                             'fixture completion failed')
                        completed = True; break
                    need(state != lldb.eStateStopped or lldb.SBProcess.GetRestartedFromEvent(event),
                         'unexpected stop during fixture completion')
            need(completed, 'fixture completion timeout')
        report['status'] = 'OWNED_WINDOWS_OBSERVED'
        validate_profile(profile)
    except Exception as exc:
        report.update(status='REFUSED_OR_INCOMPLETE', reason=str(exc))
    finally:
        if channel:
            try:
                report['channel_cleanup'] = channel.close()
            except Exception as exc:
                report['channel_cleanup'] = dict(status='CLEANUP_FAILED', cleanup=False, reason=str(exc))
                report.update(status='REFUSED_OR_INCOMPLETE', reason='channel cleanup failed: '+str(exc))
        journal.emit('FINALIZE_BEGIN')
        finalize(target, process, breaks, report, output, lldb)
        journal.emit('FINALIZE_RETURN', cleanup_safe=report['cleanup_safe'], detach=report.get('detach'))
        journal.file.close()
    return report


def command(debugger, arguments, result, _):
    args = shlex.split(arguments)
    try:
        need(len(args) == 2, 'expected profile and output')
        report = observe(debugger, *args); result.PutCString(json.dumps(report))
    except Exception as exc:
        if len(args) == 2 and not (Path(args[1])/'result.json').exists():
            write_once(Path(args[1])/'result.json', dict(status='REFUSED_BEFORE_LAUNCH', reason=str(exc), cleanup_safe=True))
        result.SetError(str(exc))


def __lldb_init_module(debugger, _):
    debugger.HandleCommand('command script add -s asynchronous -f scalar_step.command aehl-scalar-step')
