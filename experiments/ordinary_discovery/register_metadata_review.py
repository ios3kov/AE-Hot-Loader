"""Independent ordered packet/CLI pairing for the owned metadata receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from experiments.ordinary_discovery.register_metadata import classify, parse_response
from experiments.startup_trace.image import need


def verify_pairs(raw, commands):
    need(len(raw) <= 4*1024*1024 and 1 < len(commands) <= 256, 'survey bounds')
    packets = re.findall(r'(send|read) packet: \$(.*?)#[0-9a-fA-F]{2}', raw)
    starts = [i for i, p in enumerate(packets) if p == ('send', 'qRegisterInfo0')]
    need(len(starts) == 1, 'survey start missing or ambiguous')
    cursor = starts[0]
    entries = []
    for index, command in enumerate(commands):
        expected = 'qRegisterInfo' + format(index, 'x')
        need(command['index'] == index and command['command'] == 'process plugin packet send ' + expected
             and command['success'] is True and command['error'] == '', 'survey command mismatch')
        need(cursor+1 < len(packets) and packets[cursor] == ('send', expected) and
             packets[cursor+1][0] == 'read', 'survey packet order mismatch')
        reply = packets[cursor+1][1]
        fields = parse_response(command['output'])
        need(fields == parse_response('response: ' + reply), 'packet/CLI metadata mismatch')
        if fields is None:
            need(index == len(commands)-1 and entries, 'premature metadata termination')
        else:
            need(index < len(commands)-1, 'metadata terminator missing')
            entries.append(dict(index=index, fields=fields))
        cursor += 2
    need(not any(d == 'send' and p.startswith('qRegisterInfo') for d,p in packets[cursor:]),
         'extra metadata requests')
    return dict(classify(entries, True), entries=entries, packet_pairs=len(commands))


def review(directory):
    directory = Path(directory).resolve()
    raw = (directory/'capture/remote.log').read_bytes()
    receipt = json.loads((directory/'capture/register-metadata.json').read_text())
    result = verify_pairs(raw.decode(), receipt['commands'])
    need(result['entries'] == receipt['entries'] and result['status'] == receipt['status'] and
         receipt['terminator'] == 'E45', 'metadata receipt differs')
    return dict(result, remote_sha256=hashlib.sha256(raw).hexdigest(),
                review_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                AE_admission='NOT_ESTABLISHED')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('directory', type=Path)
    print(json.dumps(review(parser.parse_args().directory), indent=2))
