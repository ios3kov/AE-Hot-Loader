"""Offline reconciliation only: never launches or accesses a process."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.sw_terminal_receipt import require, restoration

def review(directory):
    directory=Path(directory).resolve()
    capture=json.loads((directory/'capture.json').read_text())
    closure=json.loads((directory/'closure.json').read_text())
    profile=json.loads((directory/'profile.json').read_text())
    raw=(directory/'debugserver.log').read_bytes()
    require(len(raw)<=16*1024*1024,'journal budget')
    lines=raw.decode('latin1').splitlines()
    from experiments.startup_trace.image import Image
    import struct
    image=Image(directory/'aehl-sw-terminal')
    require(image.sha256==profile['sha256'] and image.uuid==profile['uuid'],'exact fixture image')
    require(struct.unpack('<6I',image.bytes(profile['load_vm'],24)) == (0xa9bf7bfd,0x910003fd,0x3dc00000,0x4e083c02,0xa8c17bfd,0xd65f03c0), 'executed local instruction contract')
    require(profile['site_vm']==profile['load_vm']+12 and image.bytes(profile['site_vm'],4).hex()==profile['original'],'site instruction')
    item=capture['capture']; site=item['site']; thread=item['thread']
    stops=[i for i,line in enumerate(lines) if 'putpkt: $T05thread:%x;' % thread in line and 'thread-pcs:%x;' % site in line]
    require(len(stops)==1,'unique selected stop')
    stop=stops[0]
    kills=[i for i,line in enumerate(lines) if re.search(r'getpkt: \$k(?:#|;)',line)]
    require(len(kills)==1 and kills[0]>stop,'terminal kill order')
    kill=kills[0]
    require(not any(re.search(r'getpkt: \$(?:[cCsS](?:#|[0-9a-f])|vCont(?:;|#))',x) for x in lines[stop+1:kill]),'execution after selected stop')
    request='z0,%x,4' % site
    requests=[i for i in range(stop+1,kill) if 'getpkt:' in lines[i] and request in lines[i]]
    require(len(requests)==1,'selected removal request')
    receipt=restoration('\n'.join(lines[requests[0]:kill]),site,profile['original'])
    require(capture['captured'] and capture['released'],'capture/release')
    require(item['q0_hex']=='887766554433221100ffeeddccbbaa99','distinct q0 oracle')
    anchor=capture['anchor']['words']
    require(anchor[2]==thread and anchor[8]==site and item['fp']==item['sp'],'thread/frame context')
    require(anchor[4] == profile['load_vm'] + site-profile['site_vm'], 'loaded function mapping')
    require(item['saved_frame'][1] == profile['invoke_continuation'] + site-profile['site_vm'], 'exact Invoke continuation')
    require(capture['server']['sha256']==profile['server_sha256'], 'server digest')
    require(hashlib.sha256((directory/'aehl-sw-terminal').read_bytes()).hexdigest()==profile['sha256'], 'fixture digest')
    require(item['sp']+16==anchor[7] and item['saved_frame'][0]==anchor[6],'Invoke frame')
    require(closure['process_id']==capture['process_id'] and closure['cleanup_safe'] and closure['server_absence']=='CONFIRMED','closure identity')
    require(capture['server']['architecture']['slice']=='arm64e' and capture['target_architecture']['slice']=='arm64','observed architecture')
    evidence={name:hashlib.sha256((directory/name).read_bytes()).hexdigest() for name in ['profile.json','activation.json','capture.json','closure.json','debugserver.log','aehl-sw-terminal']}
    return dict(status='PASS_OWNED_TERMINAL_SW_LOAD_RECONCILED',AE='NOT_RUN',online_restoration_ACK='NOT_PASSED_IN_CAPTURE_RUN',source_adapter_fix_runtime='NOT_RUN',process=capture['process_id'],capture=item,restoration=receipt,stop_line=stop+1,request_line=requests[0]+1,kill_line=kill+1,no_resume_after_capture=True,evidence_sha256=evidence)

if __name__=='__main__':
    directory=Path(sys.argv[1]).resolve()
    result=review(directory)
    with (directory/'reconciliation.json').open('x') as output:
        json.dump(result,output,indent=2);output.write('\n')
    print(result['status'])
