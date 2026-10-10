"""Standalone two-slot control, fixture only; all-thread Continue across calls."""
import json
import signal
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.ordinary_discovery.standalone_scalar import bootstrap
from experiments.ordinary_discovery.eager_control import configure
from experiments.ordinary_discovery.retarget_protocol import Pairing, need
from experiments.ordinary_discovery.pinned_protocol import PinnedPairing
from experiments.startup_trace.image import Image
from experiments.startup_trace.lldb_collector import load_native, reg, write_once, finalize
from experiments.ordinary_discovery.scalar_step import ControlJournal
from experiments.startup_trace.lifecycle import stopped_event
from experiments.startup_trace.stops import capture, select, initial


def observe(debugger, manifest, output, lldb):
    image = Image(Path(manifest['binary']))
    pinned = manifest.get('kind') == 'pinned-outer'
    need(image.sha256 == manifest['sha256'] and image.uuid == manifest['uuid'], 'fixture changed')
    need(image.path.name == ('aehl-pinned-fixture' if pinned else 'aehl-retarget-fixture'), 'not owned fixture')
    need(not pinned or manifest['mode'] == 'pinned', 'collector must not know outcome')
    sites = manifest['sites']
    word = int.from_bytes(image.bytes(sites['call']), 'little')
    delta = (word & 0x3ffffff) << 2
    if delta & (1 << 27): delta -= 1 << 28
    need(word >> 26 == 0b100101 and sites['call'] + delta == sites['entry'] and
         sites['return'] == sites['call'] + 4, 'original BL/continuation contract')
    if pinned:
        need(len(set(sites.values())) == 6, 'distinct sites required')
        child_word = int.from_bytes(image.bytes(sites['child_call']), 'little')
        child_delta = (child_word & 0x3ffffff) << 2
        if child_delta & (1 << 27): child_delta -= 1 << 28
        need(child_word >> 26 == 0b100101 and sites['child_call'] + child_delta == sites['child_entry'] and
             sites['child_return'] == sites['child_call'] + 4, 'child BL/continuation contract')
    journal = ControlJournal(output/'control.jsonl')
    report = dict(status='INCOMPLETE', cleanup_safe=False, mode=manifest['mode'],
                  source_commit=manifest['source_commit'], image_sha256=image.sha256,
                  uuid=image.uuid, collector_data_memory_reads=0,
                  physical_debug_state='UNKNOWN', adobe='NOT RUN',
                  debugger_internal_operations='SEE_PACKET_LOG_NOT_CLASSIFIED')
    process = None
    breaks = {}
    error = lldb.SBError()
    target = debugger.CreateTarget(str(image.path), 'arm64-apple-macosx', None, False, error)
    need(error.Success() and target.IsValid(), 'target creation failed')
    command = debugger.GetCommandInterpreter()
    native = load_native()
    pairing = PinnedPairing() if pinned else Pairing(manifest['mode'])
    try:
        report['eager'] = configure(command, lldb)
        need(report['eager']['status'] == 'EAGER_CONFIGURED', 'eager setting')
        reply = lldb.SBCommandReturnObject()
        command.HandleCommand('log enable -f ' + str(output/'packets.log') + ' gdb-remote packets', reply)
        need(reply.Succeeded(), 'packet logging')

        def arm(slot, role):
            if slot in breaks:
                old = breaks.pop(slot)
                journal.emit('DELETE_BEGIN', slot=slot, breakpoint_id=old.GetID())
                ok = target.BreakpointDelete(old.GetID())
                journal.emit('DELETE_RETURN', success=ok)
                need(ok, 'breakpoint deletion refused')
            journal.emit('ARM_BEGIN', slot=slot, role=role, file_address=sites[role])
            reply = lldb.SBCommandReturnObject()
            command.HandleCommand('breakpoint set --hardware --address ' + hex(sites[role]) +
                                  ' --shlib ' + image.path.name, reply)
            bp = target.GetBreakpointAtIndex(target.GetNumBreakpoints() - 1)
            # Preserve any created breakpoint for finalization even on refusal.
            if bp.IsValid(): breaks[slot] = bp
            journal.emit('ARM_RETURN', slot=slot, role=role, success=reply.Succeeded(),
                         output=reply.GetOutput(), error=reply.GetError(),
                         breakpoint_id=bp.GetID(), hardware=bp.IsHardware(),
                         locations=bp.GetNumLocations(), total=target.GetNumBreakpoints())
            need(reply.Succeeded() and bp.IsValid() and bp.IsHardware() and
                 bp.GetNumLocations() == 1 and target.GetNumBreakpoints() <= 2, 'two hardware slots refused')

        arm('H0', 'call'); arm('H1', 'entry')
        listener = lldb.SBListener('aehl-retarget-owned')
        launch = target.GetLaunchInfo()
        launch.SetListener(listener)
        launch.SetExecutableFile(lldb.SBFileSpec(str(image.path)), True)
        arguments = [str(image.path)] + (manifest['arguments'] if pinned else [manifest['mode']])
        launch.SetArguments(arguments, False)
        need([launch.GetArgumentAtIndex(i) for i in range(launch.GetNumArguments())] == arguments,
             'launch argument contract')
        launch.SetWorkingDirectory(str(output))
        launch.SetDetachOnError(True)
        launch.SetLaunchFlags(lldb.eLaunchFlagDebug | lldb.eLaunchFlagStopAtEntry)
        for fd, name in ((1, 'fixture.stdout'), (2, 'fixture.stderr')):
            path = output/name; path.touch(mode=0o600, exist_ok=False)
            need(launch.AddOpenFileAction(fd, str(path), False, True), 'stdio action')
        need(launch.AddOpenFileAction(0, '/dev/null', True, False), 'stdin action')
        journal.begin('LAUNCH')
        process = target.Launch(launch, error)
        journal.emit('LAUNCH_RETURN', success=error.Success(), error=str(error))
        need(error.Success() and process.IsValid(), 'owned launch refused')
        owned = native.common.process_identity(process.GetProcessID())
        need(owned['executable'] == str(image.path), 'process identity')
        report['owned'] = owned
        deadline = time.monotonic() + 35
        initial_seen = False
        active_role = 'entry'
        h0_role = 'call'
        while True:
            need(time.monotonic() < deadline, 'event deadline')
            need(journal.sequence < 256, 'event budget')
            need(not (output/'packets.log').exists() or (output/'packets.log').stat().st_size < 4*1024*1024,
                 'packet budget')
            need(not (output.parent/'debugserver.log').exists() or
                 (output.parent/'debugserver.log').stat().st_size < 16*1024*1024, 'server log budget')
            event = lldb.SBEvent()
            if not listener.WaitForEvent(1, event): continue
            if lldb.SBProcess.EventIsProcessEvent(event) and lldb.SBProcess.GetStateFromEvent(event) == lldb.eStateExited:
                need(process.GetState() == lldb.eStateExited, 'exit state changed')
                journal.emit('EXIT', status=process.GetExitStatus())
                need(process.GetExitStatus() == 0, 'fixture exit failure')
                need(journal.pending == 'CONTINUE_ALL', 'exit without active continuation')
                journal.pending = None
                if pinned:
                    report.update(status='OWNED_PINNED_BOUNDARIES_OBSERVED', pairing=pairing.complete())
                else:
                    pairing.complete()
                    report.update(status='OWNED_TWO_SLOT_EPISODES_OBSERVED', seen=pairing.seen,
                                  completed=pairing.completed, unwound=pairing.unwound)
                break
            if not stopped_event(event, process, lldb): continue
            if not journal.accept_stop(int(process.GetStopID())): continue
            need(native.common.process_identity(owned['pid']) == owned, 'PID generation changed')
            snapshot = capture(process, lldb)
            journal.emit('STOP_METADATA', snapshot=snapshot)
            if not initial_seen:
                initial(snapshot, lldb, int(signal.SIGSTOP))
                initial_seen = True
            else:
                roles = {breaks['H0'].GetID(): h0_role, breaks['H1'].GetID(): active_role}
                index, role = select(snapshot, lldb.eStateStopped, roles, pairing.thread)
                thread = process.GetThreadAtIndex(index)
                frame = thread.GetFrameAtIndex(0)
                pc = frame.GetPCAddress()
                need(pc.GetFileAddress() == sites[role] and str(pc.GetModule().GetUUIDString()).lower() == image.uuid.lower(),
                     'site/image mismatch')
                if role in ('call', 'entry', 'child_call', 'child_entry'):
                    values = tuple(reg(frame, n, lldb) for n in ('x0', 'x1', 'x2', 'x3', 'sp'))
                    if role in ('entry', 'child_entry'):
                        continuation = 'child_return' if role == 'child_entry' else 'return'
                        need(reg(frame, 'lr', lldb) == target.ResolveFileAddress(sites[continuation]).GetLoadAddress(target), 'BL link mismatch')
                elif pinned and role in ('return', 'child_return'):
                    values = tuple(reg(frame,n,lldb) for n in ('x0','x1','sp'))
                elif role == 'return': values = (reg(frame, 'sp', lldb),)
                else: values = (reg(frame, 'x0', lldb),)
                journal.emit('CAPTURE', role=role, thread=int(thread.GetThreadID()),
                             stop_id=int(process.GetStopID()), values=values)
                need(process.GetState() == lldb.eStateStopped and
                     process.GetStopID() == snapshot['stop_id'], 'capture stop changed')
                next_role = pairing.feed(role, int(thread.GetThreadID()), values)
                if not pinned:
                    active_role = next_role; arm('H1', active_role)
                elif role == 'call':
                    h0_role = 'return'; arm('H0', h0_role)
                elif role in ('entry', 'child_call', 'child_entry'):
                    active_role = next_role; arm('H1', active_role)
                    if role == 'child_entry':
                        write_once(output/'child-entry-ready.json', dict(stop_id=int(process.GetStopID()),
                                   pid=owned['pid'], invocation=2, h0=breaks['H0'].GetID()))
                elif role == 'return' and pairing.discontinuity:
                    journal.emit('DISCONTINUITY', child_exit='UNKNOWN_PENDING_RECEIPTS',
                                 child_invocation=2, outer_outcome=values[1])
            if pinned and h0_role == 'return':
                need(breaks['H0'].GetLocationAtIndex(0).GetAddress().GetFileAddress() == sites['return'], 'outer pin lost')
                journal.emit('PINNED_OUTER', breakpoint_id=breaks['H0'].GetID(), file_address=sites['return'])
            # No thread suspension, stepping, expressions, Finish or run-to-address.
            census = [dict(id=process.GetThreadAtIndex(i).GetThreadID(),
                           suspended=process.GetThreadAtIndex(i).IsSuspended())
                      for i in range(process.GetNumThreads())]
            need(all(not row['suspended'] for row in census), 'unexpected suspended thread')
            journal.emit('CONTINUE_CENSUS', threads=census)
            journal.begin('CONTINUE_ALL')
            error = process.Continue()
            journal.emit('CONTINUE_RETURN', success=error.Success(), error=str(error))
            need(error.Success(), 'continue refused')
    except Exception as exc:
        report['reason'] = str(exc)
        report['status'] = 'REFUSED_OR_INCOMPLETE'
    finally:
        journal.emit('FINALIZE', status=report['status'])
        finalize(target, process, breaks, report, output, lldb)
        journal.file.close()
    return report


def main():
    runtime_path, manifest_path, output_path = map(Path, sys.argv[1:4])
    output = output_path.resolve()
    need(output.is_dir() and not any(output.iterdir()) and output.stat().st_mode & 0o777 == 0o700, 'fresh private output')
    lldb, receipt = bootstrap(json.loads(runtime_path.read_text()))
    write_once(output.parent/'bootstrap.json', receipt)
    debugger = lldb.SBDebugger.Create(False)
    need(debugger.IsValid(), 'debugger creation')
    debugger.SetAsync(True)
    report = observe(debugger, json.loads(manifest_path.read_text()), output, lldb)
    if not report['cleanup_safe']:
        print('MANUAL_ATTENTION: owned debugger retained', flush=True)
        while True: time.sleep(1)
    lldb.SBDebugger.Destroy(debugger)
    lldb.SBDebugger.Terminate()
    print(json.dumps(dict(status=report['status'], cleanup_safe=report['cleanup_safe'])), flush=True)


if __name__ == '__main__':
    main()
