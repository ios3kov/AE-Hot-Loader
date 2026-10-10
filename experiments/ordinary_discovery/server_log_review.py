"""Offline bounded server-log inventory; never certifies physical restoration."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def review(text):
    if len(text.encode()) > 16 * 1024 * 1024:
        raise ValueError('server log budget')
    lines = text.splitlines()
    requests = []
    for i, line in enumerate(lines):
        match = re.search(r'getpkt: \$(.*)#[0-9a-fA-F]{2}$', line)
        if match:
            requests.append((i, match[1]))
    records = []
    for n, (start, packet) in enumerate(requests):
        end = requests[n + 1][0] if n + 1 < len(requests) else len(lines)
        operations = re.findall(r'(?<![A-Za-z0-9])[Zz][01],[0-9a-fA-F]+,[0-9a-fA-F]+', packet)
        if not operations:
            continue
        body = lines[start + 1:end]
        responses = [m[1] for line in body if (m := re.search(r'putpkt: \$(.*)#[0-9a-fA-F]{2}$', line))]
        # Batch result strings and target-thread mapping require a separate
        # contract. An OK, a zero kret or logger thread ID is never enough.
        backend = []
        for j, line in enumerate(body):
            match = re.search(r'EnableHardwareBreakpoint\(addr = 0x([0-9a-fA-F]+), size = (\d+)\)', line)
            if not match:
                continue
            tail = body[j + 1:]
            stop = next((k for k, item in enumerate(tail) if 'EnableHardwareBreakpoint(addr =' in item or
                         'MachProcess::CreateBreakpoint ( addr =' in item), len(tail))
            values = re.findall(r'EnableHardwareBreakpoint\(\) SetDBGState\(\) => 0x([0-9a-fA-F]+)', '\n'.join(tail[:stop]))
            backend.append(dict(line=start + j + 2, address=int(match[1], 16), size=int(match[2]),
                                set_debug_state_results=[int(v, 16) for v in values]))
        records.append(dict(line_start=start + 1, line_end=end, packet=packet,
                            requested_operations=operations, responses=responses, backend=backend))
    return dict(status='LOG_INVENTORY_ONLY', operations=records,
                hardware_enable_calls=sum(len(r['backend']) for r in records),
                zero_set_debug_state=sum(v == 0 for r in records for b in r['backend'] for v in b['set_debug_state_results']),
                nonzero_set_debug_state=sum(v != 0 for r in records for b in r['backend'] for v in b['set_debug_state_results']),
                explicit_software_requests=sum(op.startswith('Z0,') for r in records for op in r['requested_operations']),
                physical_restoration='UNKNOWN', all_target_threads='UNKNOWN', software_fallback_prevention='NOT_ESTABLISHED')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('logs', nargs='+', type=Path)
    args = parser.parse_args()
    results = []
    for path in args.logs:
        if path.stat().st_size > 16 * 1024 * 1024:
            raise ValueError('server log budget')
        raw = path.read_bytes()
        results.append(dict(path=str(path.resolve()), sha256=hashlib.sha256(raw).hexdigest(), encoding='latin-1-byte-preserving', **review(raw.decode('latin-1'))))
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
