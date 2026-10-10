"""Offline acceptance of complete owned control receipts, not AE admission."""
import argparse
import hashlib
import json
from pathlib import Path


def need(value, reason):
    if not value:
        raise ValueError(reason)


def verify_control(rows, completion_exit=False):
    need(0 < len(rows) < 4096, 'control journal size')
    owner = rows[0]['host_thread']; pending = None; returned = False
    last_stop = -1; timestamp = -1; stops = 0; counts = dict(LAUNCH=0, STEP=0, CONTINUE=0)
    stop_event = False; finalized = False; exited = False
    for sequence, row in enumerate(rows, 1):
        need(row['sequence'] == sequence and row['host_thread'] == owner, 'sequence/owner mismatch')
        need(type(row['monotonic_ns']) is int and row['monotonic_ns'] >= timestamp, 'timestamp order')
        timestamp = row['monotonic_ns']; operation = row['operation']
        if operation in ('LAUNCH_BEGIN', 'STEP_BEGIN', 'CONTINUE_BEGIN'):
            need(pending is None and not finalized, 'overlapping request')
            pending = operation[:-6]; returned = False; stop_event = False; counts[pending] += 1
        need(row['pending'] == pending, 'pending state mismatch')
        if operation in ('LAUNCH_RETURN', 'STEP_RETURN', 'CONTINUE_RETURN'):
            need(pending == operation[:-7] and not returned and row['success'] is True, 'operation return refused/missing owner')
            returned = True
        elif operation == 'STOP_EVENT':
            need(row['state'] == 5 and row['restarted'] is False, 'restarted/non-stop event')
            stop_event = True
        elif operation == 'STOP_ACCEPT':
            need(pending is not None and returned and stop_event, 'stop lacks completed request/event')
            need(type(row['stop_id']) is int and row['stop_id'] > last_stop, 'old stop accepted')
            last_stop = row['stop_id']; pending = None; returned = False; stop_event = False; stops += 1
        elif operation == 'EXIT_ACCEPT':
            need(completion_exit and pending == 'CONTINUE' and returned and stops == 20 and
                 row['state'] == 10 and row['exit_status'] == 0, 'unexpected/failed completion exit')
            pending = None; returned = False; exited = True
        elif operation == 'FINALIZE_BEGIN':
            need(pending is None, 'finalize while execution pending')
        elif operation == 'FINALIZE_RETURN':
            need(row['cleanup_safe'] is True and row['detach'] == ('ALREADY_EXITED' if completion_exit else 'PASS'), 'cleanup not proven')
            finalized = True
    need(counts == dict(LAUNCH=1, STEP=15, CONTINUE=5 if completion_exit else 4) and
         exited == completion_exit and stops == 20 and finalized and
         rows[-1]['operation'] == 'FINALIZE_RETURN', 'complete owned windows missing')
    return dict(status='PASS_OWNED_CONTROL_JOURNAL', owner=owner, counts=counts, accepted_stops=stops,
                physical_restoration='UNKNOWN', AE_admission='NOT_ESTABLISHED')


def read_json(path):
    need(path.stat().st_size < 4*1024*1024, 'receipt size')
    return json.loads(path.read_text())


def review(directory):
    directory = Path(directory).resolve()
    capture = directory/'capture'; path = capture/'control.jsonl'
    need(path.stat().st_size < 4*1024*1024, 'journal byte budget')
    profile = read_json(directory/'profile.json'); eager = profile.get('breakpoint_mode') == 'eager'
    raw = path.read_bytes(); control = verify_control([json.loads(s) for s in raw.splitlines()], eager)
    result = read_json(directory/'supervisor.json'); runtime = read_json(directory/'runtime.json')
    cleanup = read_json(capture/'standalone-cleanup.json'); bootstrap = read_json(directory/'bootstrap.json')
    need(result['status'] == 'OWNED_WINDOWS_OBSERVED' and result['standalone'] is True and result['cleanup_safe'] is True and
         result['process_absence'] == 'PASS' and result['fixture_values'] == 'PASS' and result['debugger_exit'] == 0, 'control result incomplete')
    need(cleanup == (dict(safe=True, process_state=10, detach='ALREADY_EXITED') if eager else
                     dict(safe=True, process_state=9, detach='PASS')), 'not safely retired before debugger destruction')
    if eager: need(result['fixture_exit_status'] == 0, 'fixture exit not observed')
    need(result['source_commit'] == profile['source_commit'], 'source receipt mismatch')
    need([(r['role'], len(r['edges'])) for r in result['receipts']] == [('plug',2),('flt',4),('flt',7),('plug',2)], 'edge counts')
    need(result['debugserver']['process']['executable'] == runtime['server'] and
         result['debugserver']['sha256'] == runtime['hashes'][runtime['server']], 'wrong actual server')
    need(bootstrap['mapped_lldb'] == [runtime['framework']] and bootstrap['mapped_python'] == [runtime['python_framework']] and
         bootstrap['python_launcher'] == runtime['python_launcher'], 'bootstrap images mismatch')
    events = capture/'events.log'; need(events.stat().st_size < 16*1024*1024, 'events log budget')
    default_handler_records = events.read_bytes().count(b'DefaultEventHandler')
    need(default_handler_records == 0, 'default CLI event handler observed')
    return dict(directory=str(directory), source_commit=result['source_commit'], control_sha256=hashlib.sha256(raw).hexdigest(),
                review_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), **control,
                default_handler_records=default_handler_records, default_handler_absence='OBSERVED_LOG_SCOPE_ONLY')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('directory', type=Path)
    print(json.dumps(review(parser.parse_args().directory), indent=2))
