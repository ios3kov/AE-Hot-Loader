"""Independent offline obligations over a bounded owned-fixture receipt."""
import json
from pathlib import Path
import re
import sys

from experiments.ordinary_discovery.retarget_protocol import need


def review(rows, report, fixture):
    need(report['status'] == 'OWNED_TWO_SLOT_EPISODES_OBSERVED' and report['cleanup_safe'], 'observer incomplete')
    need(len(rows) <= 256 and [r['sequence'] for r in rows] == list(range(1, len(rows)+1)), 'journal sequence/budget')
    owners = {r['host_thread'] for r in rows}; need(len(owners) == 1, 'control owner')
    active = {}
    roles = {}
    pending = None
    ids = []
    captures = []
    for row in rows:
        op = row['operation']
        if op == 'ARM_RETURN':
            need(row['success'] and row['hardware'] and row['locations'] == 1 and row['total'] <= 2,
                 'hardware budget')
            need(row['slot'] not in active and row['breakpoint_id'] not in active.values(), 'duplicate slot')
            active[row['slot']] = row['breakpoint_id']
            roles[row['slot']] = row['role']
            need(len(active) == row['total'], 'slot census differs')
        elif op == 'DELETE_BEGIN':
            need(active.pop(row['slot'], None) == row['breakpoint_id'], 'delete wrong generation')
            roles.pop(row['slot'], None)
        elif op == 'DELETE_RETURN': need(row['success'], 'delete refused')
        elif op in ('LAUNCH_BEGIN', 'CONTINUE_ALL_BEGIN'):
            need(pending is None, 'overlapping control')
            pending = op
        elif op in ('LAUNCH_RETURN', 'CONTINUE_RETURN'):
            need(row['success'] and pending == ('LAUNCH_BEGIN' if op == 'LAUNCH_RETURN' else
                                               'CONTINUE_ALL_BEGIN'), 'control refused/mismatched')
        elif op == 'STOP_ACCEPT':
            need(pending is not None and (not ids or row['stop_id'] > ids[-1]), 'replayed stop')
            ids.append(row['stop_id']); pending = None
        elif op == 'CONTINUE_CENSUS':
            need(row['threads'] and all(not t['suspended'] for t in row['threads']), 'frozen worker')
        elif op == 'CAPTURE':
            need(len(active) == 2 and row['role'] in roles.values() and pending is None,
                 'capture without admitted slots/stop')
            captures.append(row)
        elif op == 'EXIT':
            need(pending == 'CONTINUE_ALL_BEGIN' and row['status'] == 0, 'bad completion')
            pending = None
    need(pending is None and len(active) <= 2, 'unfinished control')
    mode = report['mode']
    expected = {'normal': ['call','entry','return','call','entry','return'],
                'reentry': ['call','entry','call','entry','return','return','call','entry','return'],
                'unwind': ['call','entry','call','entry','catch','call','entry','return']}[mode]
    need([r['role'] for r in captures] == expected and len({r['thread'] for r in captures}) == 1, 'capture schedule')
    from experiments.ordinary_discovery.retarget_protocol import Pairing
    pairing = Pairing(mode)
    for capture in captures:
        pairing.feed(capture['role'], capture['thread'], tuple(capture['values']))
    pairing.complete()
    entered = [e['id'] for e in fixture if e['kind'] == 'ENTER']
    progressed = [e['id'] for e in fixture if e['kind'] == 'WORKER_PROGRESS']
    need(entered == ([1,3] if mode == 'normal' else [1,2,3]) and progressed == entered, 'worker evidence')
    need(not any(r['operation'].startswith(('STEP', 'SUSPEND', 'RESUME_THREAD', 'EXPRESSION')) for r in rows), 'unadmitted operation')
    return dict(status='PASS_OWNED_RECEIPT', captures=len(captures), stops=len(ids),
                max_logical_slots=2, physical_state='UNKNOWN')


def packets(text):
    need(len(text.encode()) <= 4*1024*1024, 'packet bound')
    messages = re.findall(r'(send|read) packet: \$(.*?)#[0-9a-fA-F]{2}', text, re.S)
    counts = {k: 0 for k in ('Z1','z1','Z0','z0','x','MultiMemRead','M','X')}
    for i, (direction, value) in enumerate(messages):
        if direction != 'send': continue
        for kind in counts:
            if value.startswith(kind): counts[kind] += 1
        if value.startswith(('Z1,','z1,')):
            need(i+1 < len(messages) and messages[i+1] == ('read', 'OK'), 'hardware operation not acknowledged')
    return dict(status='PASS_BOUNDED_Z1_ACKS', counts=counts,
                limit='ACKs do not establish physical per-thread or template state; internal software/memory packets retained')


def main():
    root = Path(sys.argv[1])
    result = []
    for mode in ('normal','reentry','unwind'):
        phase = root/mode; output = phase/'observer'
        rows = [json.loads(line) for line in (output/'control.jsonl').read_text().splitlines()]
        report = json.loads((output/'result.json').read_text())
        fixture = json.loads((phase/'oracle.json').read_text())['events']
        result.append(dict(mode=mode, review=review(rows,report,fixture),
                           packets=packets((output/'packets.log').read_text())))
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
