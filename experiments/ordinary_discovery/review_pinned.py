"""Offline schedule/pin review; does not certify physical hardware continuity."""
import hashlib
import json
from pathlib import Path
import sys
from experiments.ordinary_discovery.pinned_protocol import PinnedPairing,reconcile
from experiments.ordinary_discovery.retarget_protocol import need
from experiments.ordinary_discovery.review_retarget import packets


def review(rows,report,manifest,fixture,ready,choice,ready_bytes):
    need(report['status']=='OWNED_PINNED_BOUNDARIES_OBSERVED' and report['cleanup_safe'], 'incomplete observer')
    need(manifest['kind']=='pinned-outer' and manifest['mode']=='pinned' and
         len(manifest['arguments'])==1 and Path(manifest['arguments'][0]).name=='choice', 'outcome leaked in manifest')
    need(report['source_commit']==manifest['source_commit'] and report['image_sha256']==manifest['sha256'] and
         report['uuid']==manifest['uuid'], 'source/image mismatch')
    need(len(rows)<=256 and [r['sequence'] for r in rows]==list(range(1,len(rows)+1)), 'journal bounds/order')
    need(len({r['host_thread'] for r in rows})==1, 'multiple control owners')
    pairing=PinnedPairing(); live={}; pending=None; stop=-1; pinned_id=None
    captures=[]; arm_schedule=[]; discontinuities=[]; pin_seen=False
    for row in rows:
        op=row['operation']
        if op=='ARM_RETURN':
            need(pending is None and row['success'] and row['hardware'] and row['locations']==1 and
                 row['total']<=2 and row['slot'] not in live, 'retarget/slot failure')
            need(row['slot']!='H0' or pinned_id is None, 'outer continuation moved after pin')
            live[row['slot']]=(row['breakpoint_id'],row['role'])
            need(row['total']==len(live), 'slot census mismatch')
            arm_schedule.append((row['slot'],row['role']))
            if row['slot']=='H0' and row['role']=='return':pinned_id=row['breakpoint_id']
        elif op=='DELETE_BEGIN':
            need(pending is None and row['slot'] in live and live[row['slot']][0]==row['breakpoint_id'], 'wrong delete')
            need(row['slot']!='H0' or pinned_id is None, 'outer pin deleted')
            del live[row['slot']]
        elif op=='DELETE_RETURN':need(row['success'], 'delete refused')
        elif op in ('LAUNCH_BEGIN','CONTINUE_ALL_BEGIN'):
            need(pending is None and len(live)==2, 'overlapping control or incomplete slots')
            if op=='CONTINUE_ALL_BEGIN' and pinned_id is not None:
                need(live.get('H0')==(pinned_id,'return') and pin_seen, 'pin missing before continuation')
            pending=op
        elif op in ('LAUNCH_RETURN','CONTINUE_RETURN'):
            need(row['success'] and pending==('LAUNCH_BEGIN' if op=='LAUNCH_RETURN' else 'CONTINUE_ALL_BEGIN'), 'control return')
        elif op=='STOP_ACCEPT':
            need(pending is not None and row['stop_id']>stop, 'stale or unrequested stop')
            stop=row['stop_id'];pending=None;pin_seen=False
        elif op=='CAPTURE':
            need(pending is None and row['stop_id']==stop and len(live)==2 and
                 row['role'] in [v[1] for v in live.values()], 'capture without site')
            pairing.feed(row['role'],row['thread'],tuple(row['values']));captures.append(row)
        elif op=='PINNED_OUTER':
            need(pending is None and row['breakpoint_id']==pinned_id and
                 row['file_address']==manifest['sites']['return'], 'wrong pin receipt')
            pin_seen=True
        elif op=='DISCONTINUITY':
            need(pairing.discontinuity and row['child_exit']=='UNKNOWN_PENDING_RECEIPTS' and
                 row['child_invocation']==2, 'invalid early classification')
            discontinuities.append(row)
        elif op=='CONTINUE_CENSUS':
            need(row['threads'] and all(not t['suspended'] for t in row['threads']), 'worker frozen')
        elif op=='EXIT':
            need(pending=='CONTINUE_ALL_BEGIN' and row['status']==0, 'wrong exit');pending=None
    need(pending is None and arm_schedule==[('H0','call'),('H1','entry'),('H0','return'),
         ('H1','child_call'),('H1','child_entry'),('H1','child_return')], 'schedule differs')
    result=pairing.complete();need(result==report['pairing'], 'pairing result mismatch')
    need(len(discontinuities)==int(result['discontinuity']), 'missing/excess discontinuity')
    entry=next(r for r in captures if r['role']=='child_entry')
    need(ready==choice['selected_after'] and ready['stop_id']==entry['stop_id'] and
         ready['pid']==report['owned']['pid'] and ready['invocation']==2 and ready['h0']==pinned_id,
         'choice not bound to this child entry')
    need(hashlib.sha256(ready_bytes).hexdigest()==choice['ready_sha256'] and choice['choice'] in ('N','T'), 'choice receipt')
    oracle=reconcile(result,fixture)
    need(oracle['outcome']==int(choice['choice']=='T'), 'fixture choice differs')
    return dict(status='PASS_FIXTURE_DISTINCT_SITE_PAIRING',
                logical_pin='PASS_FIXTURE_OUTER_CONTINUATION_REMAINS_ARMED',
                unwind_detection='PASS_FIXTURE_UNEXPECTED_CHILD_UNWIND_DETECTED' if result['discontinuity'] else 'NOT_APPLICABLE',
                outcome=oracle['outcome'],captures=len(captures),physical_debug_state='UNKNOWN')


def main():
    base=Path(sys.argv[1]);results=[]
    for i in range(2):
        p=base/('episode-'+str(i));o=p/'observer';ready_bytes=(o/'child-entry-ready.json').read_bytes()
        result=review([json.loads(l) for l in (o/'control.jsonl').read_text().splitlines()],
            json.loads((o/'result.json').read_text()),json.loads((p/'manifest.json').read_text()),
            (o/'fixture.stdout').read_text(),json.loads(ready_bytes),
            json.loads((p/'supervisor-choice.json').read_text()),ready_bytes)
        results.append(dict(episode=i,review=result,packets=packets((o/'packets.log').read_text())))
    need(sorted(r['review']['outcome'] for r in results)==[0,1], 'both outcomes not covered')
    print(json.dumps(results,indent=2))


if __name__=='__main__':main()
