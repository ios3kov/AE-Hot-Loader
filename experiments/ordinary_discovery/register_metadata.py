"""Bounded advertised-register survey on an already owned stopped process.

No value reads, invented register numbers, target calls or state writes.
E45 is the observed candidate terminator (LLVM RNBRemote); other errors refuse.
"""
import re
import time

from experiments.startup_trace.image import need


def parse_response(output):
    need(isinstance(output, str) and len(output) <= 8192, 'metadata response bounds')
    replies = [line[len('response: '):] for line in output.splitlines() if line.startswith('response: ')]
    need(len(replies) == 1, 'metadata response framing')
    payload = replies[0]
    if payload == 'E45':
        return None
    need(payload.endswith(';') and not payload.startswith('E'), 'metadata response refused')
    fields = {}
    for item in payload[:-1].split(';'):
        key, separator, value = item.partition(':')
        need(separator and key and value and key not in fields, 'metadata field malformed')
        fields[key] = value
    need({'name', 'bitsize', 'offset', 'encoding', 'format'} <= fields.keys(), 'metadata fields missing')
    need(fields['bitsize'].isdigit() and 0 < int(fields['bitsize']) <= 8192 and
         fields['offset'].isdigit() and int(fields['offset']) <= 1048576, 'metadata numeric bounds')
    return fields


def classify(entries, terminated):
    candidates = [e for e in entries if any(re.fullmatch(r'(?:[bw][vc]r\d+|mdscr(?:_el1)?)',
                         e['fields'].get(k, ''), re.IGNORECASE) for k in ('name', 'alt-name'))]
    return dict(status=('DEBUG_NAMES_ADVERTISED' if candidates else 'NO_DEBUG_NAMES_ADVERTISED')
                if terminated else 'SURVEY_INCOMPLETE', candidates=candidates,
                physical_state='NOT_READ', task_template='UNKNOWN', Adobe='NOT_RUN')


def survey(interpreter, lldb, process):
    identity = (process.GetUniqueID(), process.GetStopID())
    deadline = time.monotonic() + 12
    entries, commands = [], []
    terminated = False
    for index in range(256):
        need(time.monotonic() < deadline, 'metadata survey deadline')
        need(process.GetState() == lldb.eStateStopped and
             (process.GetUniqueID(), process.GetStopID()) == identity, 'metadata stop changed')
        command = 'process plugin packet send qRegisterInfo' + format(index, 'x')
        result = lldb.SBCommandReturnObject()
        interpreter.HandleCommand(command, result)
        row = dict(index=index, command=command, success=result.Succeeded(),
                   output=result.GetOutput() or '', error=result.GetError() or '')
        commands.append(row)
        need(row['success'] and not row['error'], 'metadata command failed')
        fields = parse_response(row['output'])
        if fields is None:
            terminated = True
            break
        entries.append(dict(index=index, fields=fields))
    need(process.GetState() == lldb.eStateStopped and
         (process.GetUniqueID(), process.GetStopID()) == identity, 'metadata final stop changed')
    return dict(classify(entries, terminated), entries=entries, commands=commands,
                terminator='E45' if terminated else None, unique_id=identity[0], stop_id=identity[1])
