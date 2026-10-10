"""Bounded PRE/POST decoder. Equality is never continuous-stability evidence."""
import hashlib
import json
import re

COMMON = {'build','pid','birth','episode','call','thread','suite','version','key','table',
          'key_origin','capacity','output','manifest','address','base0','base1','claim'}
SLOTS = {10,11,36}


def need(okay, reason):
    if not okay:
        raise ValueError(reason)


def number(value, minimum=0):
    need(re.fullmatch(r'0|[1-9][0-9]*', value) is not None, 'snapshot integer')
    result = int(value)
    need(minimum <= result <= 2**64-1, 'snapshot integer bounds')
    return result


def fields(raw, expected, schema='AEHL-CAL-SNAPSHOT-1'):
    need(isinstance(raw, bytes) and 0 < len(raw) <= 32768 and raw.endswith(b'\n'), 'snapshot receipt bounds')
    lines=raw.decode('ascii','strict').splitlines()
    need(lines[0]==schema,'snapshot schema'); result={}
    for line in lines[1:]:
        key, sep, value=line.partition('=')
        need(sep and key in expected and key not in result,'snapshot fields')
        result[key]=value
    need(set(result)==expected,'snapshot missing fields')
    return result


def verify(record, raw_open, raw_pre, raw_post, raw_close, begin, end, selected=None):
    manifest=record['snapshot_manifest']; ranges=manifest['ranges']
    need(len(ranges)==37 and sum(r['extent'] for r in ranges)==3340,'snapshot manifest budget')
    identities=[(name,manifest['images'][name]['sha256'],manifest['images'][name]['uuid']) for name in ('AEGP','FLT')]
    digest=hashlib.sha256(json.dumps([identities,ranges],sort_keys=True).encode()).hexdigest()
    need(digest==manifest['digest'],'snapshot manifest identity')
    extra={f'r{i}' for i in range(37)} | {f'b{i}' for i in SLOTS}
    opened=fields(raw_open,COMMON|{'phase'})
    pre=fields(raw_pre,COMMON|{'phase','monotonic_ms'}|extra)
    post=fields(raw_post,COMMON|{'phase','monotonic_ms'}|extra)
    closed=fields(raw_close,COMMON|{'phase','close_ok'})
    for row in (opened,pre,post,closed):
        need(all(row[k]==opened[k] for k in COMMON),'snapshot episode pairing')
        # CALL_INTENT has address; RETURN intentionally contains only call identity/results.
        # Compare every available phase field independently, not the union against both.
        need(all(row[k]==phase[k] for phase in (begin,end) for k in COMMON if k in phase),
             'snapshot SDK pairing')
        need(row['manifest']==digest and row['claim']=='UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE','snapshot claim')
    need((opened['phase'],pre['phase'],post['phase'],closed['phase'])==('ACQUIRED','PRE','POST','RELEASED') and
         closed['close_ok']=='YES','snapshot closure')
    need(number(begin['monotonic_ms'])<=number(pre['monotonic_ms'])<=number(end['monotonic_ms'])<=number(post['monotonic_ms']),
         'snapshot ordering')
    need((begin['key']=='703' if selected is None else
          selected['status']=='OWN_MARKER_KEY_SELECTED_AND_MATCHED' and number(begin['key'])==selected['key'] and
          703<=selected['key']<=33469) and end['error']=='0' and end['reentry']=='NO','snapshot selected implication')
    bases=[number(pre['base0'],1),number(pre['base1'],1)]
    need(number(pre['address'])==bases[0]+0x42554,'snapshot Match entry')
    bindings={}
    for i,r in enumerate(ranges):
        need(pre[f'r{i}']==post[f'r{i}'],'snapshot changed samples')
        parts=pre[f'r{i}'].split(',');need(len(parts)==10,'snapshot range tuple')
        image,offset,extent=map(number,parts[:3])
        need((image,offset,extent)==(('AEGP','FLT').index(r['image']),r['offset'],r['extent']),'snapshot range identity')
        hexdata=parts[3]
        need(len(hexdata)==extent*2 and re.fullmatch('[0-9a-f]+',hexdata),'snapshot byte extent')
        before=list(map(number,parts[4:7]));after=list(map(number,parts[7:10]))
        address=bases[image]+offset
        need(address<=2**64-1 and before==after and before[0]<=address and
             address-before[0]<=before[1] and extent<=before[1]-(address-before[0]) and before[2]&1,
             'snapshot mapping coverage')
        if r['expected_hex'] is not None:
            need(i not in SLOTS and hexdata==r['expected_hex'],'snapshot immutable bytes')
        else:
            need(i in SLOTS and extent==8 and pre[f'b{i}']==post[f'b{i}'],'snapshot binding sample')
            values=pre[f'b{i}'].split(',');need(len(values)==8,'snapshot binding tuple')
            target,base=map(number,values[:2]);need(target>=base>0,'snapshot target base')
            need(target==int.from_bytes(bytes.fromhex(hexdata),'little'),'snapshot slot pointer')
            need(all(0<len(v)<=8192 and len(v)%2==0 and re.fullmatch('[0-9a-f]+',v) for v in values[2:4]),'snapshot attribution encoding')
            mapping_begin,mapping_size,protection,depth=map(number,values[4:])
            need(mapping_begin<=target and target-mapping_begin<mapping_size and protection&1 and protection&4 and depth<8,
                 'snapshot executable leaf mapping')
            path=bytes.fromhex(values[2]);symbol=bytes.fromhex(values[3])
            need(path.startswith(b'/') and b'\0' not in path and b'\0' not in symbol,'snapshot attribution')
            if i in (10,11):
                need(base==bases[1] and target==base+(0xf674 if i==10 else 0xfe30) and
                     path==b'/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib','snapshot FLT target')
            else:
                need(symbol==b'__gxx_personality_v0','snapshot personality attribution')
            bindings[str(i)]=dict(target=target,base=base,path_hex=values[2],symbol_hex=values[3],
                                 mapping_begin=mapping_begin,mapping_size=mapping_size,protection=protection,depth=depth)
    return dict(status='PAIRED_EQUAL_DIAGNOSTIC_SNAPSHOTS',range_count=37,bytes_per_snapshot=3340,
                bindings=bindings,continuous_stability='EXPLICIT_PREMISE_NOT_ESTABLISHED',
                necessary_reader_entry='CONDITIONAL_ON_VALIDATED_CFG_AND_EXECUTION_PREMISES',
                directly_observed_reader_entry=False,retention='UNKNOWN',publication_identity='UNKNOWN')
