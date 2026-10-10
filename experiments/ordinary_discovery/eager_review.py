"""Offline protocol ordering at owned eager stops; not physical-state proof."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from experiments.ordinary_discovery.standalone_review import review as review_control


def restoration(segment, address, tid):
    packets = re.findall(r'(send|read) packet: \$(.*?)#[0-9a-fA-F]{2}', segment)
    remove = ('send', 'z1,%x,4' % address)
    enable = ('send', 'Z1,%x,4' % address)
    step = ('send', 'vCont;s:%x' % tid)
    if packets.count(remove) != 1 or packets.count(enable) != 1 or packets.count(step) != 1:
        raise ValueError('one removal/step/restoration required')
    z, s, Z = (packets.index(p) for p in (remove, step, enable))
    stops = [i for i,(direction,p) in enumerate(packets) if direction == 'read' and p.startswith('T05')]
    if len(stops) != 1 or not z < s < stops[0] < Z:
        raise ValueError('restore not after isolated step stop')
    for index in (z, Z):
        if index+1 >= len(packets) or packets[index+1] != ('read','OK'):
            raise ValueError('hardware operation did not return OK')
    resumes = [p for d,p in packets if d=='send' and (p.startswith('vCont;') or re.fullmatch('[cs][0-9a-fA-F]*',p))]
    if resumes != [step[1]]:
        raise ValueError('extra execution before checkpoint')
    return dict(status='PASS_PROTOCOL_RESTORE_BEFORE_CHECKPOINT', remove_packet=z, step_packet=s,
                stop_packet=stops[0], restore_packet=Z, restore_response=Z+1,
                physical_all_thread_state='UNKNOWN')


def review(directory):
    directory=Path(directory).resolve(); capture=directory/'capture'
    control=review_control(directory)
    profile=json.loads((directory/'profile.json').read_text())
    if profile.get('breakpoint_mode') != 'eager': raise ValueError('not eager profile')
    config=json.loads((capture/'eager-configuration.json').read_text())
    if config['status'] != 'EAGER_CONFIGURED': raise ValueError('eager config refused')
    result=json.loads((directory/'supervisor.json').read_text())
    raw=(capture/'remote.log').read_bytes()
    if len(raw)>4*1024*1024: raise ValueError('remote budget')
    rows=[json.loads(s) for s in (capture/'control.jsonl').read_text().splitlines()]
    points=[]
    for invocation,receipt in enumerate(result['receipts']):
        checkpoint=json.loads((capture/('readback-%d.json'%invocation)).read_text())
        edge=receipt['edges'][0]; start,end=edge['remote_extent']
        if not 0<=start<end<=len(raw) or checkpoint['remote_end']!=end or checkpoint['stop_id']!=edge['stop_id']:
            raise ValueError('checkpoint extent/stop mismatch')
        markers=[i for i,r in enumerate(rows) if r['operation']=='EAGER_CHECKPOINT' and r['invocation']==invocation]
        if len(markers)!=1: raise ValueError('checkpoint marker missing/ambiguous')
        marker=markers[0]
        accepts=[i for i,r in enumerate(rows[:marker]) if r['operation']=='STOP_ACCEPT' and r['stop_id']==checkpoint['stop_id']]
        if len(accepts)!=1 or any(r['operation'] in ('STEP_BEGIN','CONTINUE_BEGIN','LAUNCH_BEGIN') for r in rows[accepts[0]+1:marker]):
            raise ValueError('execution between stop and marker')
        if rows[marker]['remote_end']!=end: raise ValueError('journal extent mismatch')
        segment=raw[start:end]
        points.append(dict(invocation=invocation, role=receipt['role'], stop_id=edge['stop_id'],
                           remote_extent=[start,end], segment_sha256=hashlib.sha256(segment).hexdigest(),
                           **restoration(segment.decode(),checkpoint['expected_load_addresses'][receipt['role']],receipt['thread']),
                           readback=checkpoint['status']))
    return dict(status='PASS_OWNED_EAGER_PROTOCOL_ORDER', control=control, points=points,
                remote_sha256=hashlib.sha256(raw).hexdigest(), review_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                hardware_register_readback='BLOCKED' if any(p['readback']=='READBACK_BLOCKED' for p in points) else 'RAW_CAPTURE_REQUIRES_REVIEW',
                template_inheritance='UNKNOWN', handoff_preservation='UNKNOWN', AE_admission='NOT_ESTABLISHED')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('directory',type=Path)
    print(json.dumps(review(parser.parse_args().directory),indent=2))
