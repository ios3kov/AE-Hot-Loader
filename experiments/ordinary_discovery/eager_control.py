"""Owned eager-mode configuration and observer-side debug-state queries."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

SETTING = 'target.process.use-delayed-breakpoints'


def setting_value(reply):
    if not reply.Succeeded():
        return None
    match = re.fullmatch(re.escape(SETTING) + r' \(boolean\) = (true|false)\s*', reply.GetOutput() or '')
    return None if match is None else match.group(1) == 'true'


def configure(interpreter, lldb):
    receipts = []
    for text in ('settings show ' + SETTING, 'settings set ' + SETTING + ' false', 'settings show ' + SETTING):
        reply = lldb.SBCommandReturnObject()
        interpreter.HandleCommand(text, reply)
        receipts.append(dict(command=text, success=reply.Succeeded(), output=reply.GetOutput(), error=reply.GetError()))
        if not reply.Succeeded() or (text.startswith('settings show') and setting_value(reply) is None):
            return dict(status='EAGER_MODE_UNAVAILABLE_OR_REFUSED', commands=receipts)
    return dict(status='EAGER_CONFIGURED' if setting_value(reply) is False else 'EAGER_READBACK_REFUSED',
                commands=receipts, before_target_execution=True)


def readback_checkpoint(process, target, breaks, owned, profile, native, lldb):
    if process.GetState() != lldb.eStateStopped or native.common.process_identity(owned['pid']) != owned:
        raise ValueError('readback target not owned/stopped')
    helper = Path(profile['readback']['path'])
    if hashlib.sha256(helper.read_bytes()).hexdigest() != profile['readback']['sha256']:
        raise ValueError('readback helper changed')
    expected = {role: int(bp.GetLocationAtIndex(0).GetLoadAddress()) for role, bp in breaks.items()}
    before = sorted(int(process.GetThreadAtIndex(i).GetThreadID()) for i in range(process.GetNumThreads()))
    try:
        query = subprocess.run([str(helper), str(owned['pid']), owned['start'], owned['executable']],
                               capture_output=True, text=True, timeout=5)
        if query.returncode != 0 or len(query.stdout) > 65536:
            raise ValueError('readback helper failed/output budget')
        result = json.loads(query.stdout)
    except (subprocess.TimeoutExpired, ValueError) as exc:
        result = dict(status='READBACK_BLOCKED', reason=str(exc))
    after = sorted(int(process.GetThreadAtIndex(i).GetThreadID()) for i in range(process.GetNumThreads()))
    if process.GetState() != lldb.eStateStopped or native.common.process_identity(owned['pid']) != owned:
        raise ValueError('readback target identity/state changed')
    # Equal censuses are bounded observations, not a closed thread-set proof.
    return dict(status=result['status'], result=result, expected_load_addresses=expected,
                lldb_thread_ids_before=before, lldb_thread_ids_after=after,
                helper=profile['readback'], thread_set_closed='UNKNOWN', handoff_preservation='UNKNOWN')
