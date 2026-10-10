"""Offline exact-candidate eight-frame manifest; no debugger or process APIs."""
import hashlib,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.startup_trace.image import Image,need

def word(image,address):return struct.unpack('<I',image.bytes(address,4))[0]
def call(image,address,target):
    instruction=word(image,address);need(instruction>>26==0b100101,'expected direct BL')
    displacement=instruction&0x3ffffff
    if displacement&(1<<25):displacement-=1<<26
    need(address+4*displacement==target,'direct call target')
    return address+4

def prepare(binary):
    image=Image(Path(binary).resolve())
    symbols={'terminal':'__ZN16startup_terminal6InvokeIPFiiPcEiEEDTclfp_fp0_fp1_EET_T0_S1_',
      'invoke':'__ZN13startup_match6InvokeIPFiiPcEiEEDTclfp_fp0_fp1_EET_T0_S1_',
      'once':'__ZN13startup_match4OnceIPFiiPcEiZN12_GLOBAL__N_17Backend5MatchEiEUlT_E_ZNS5_5MatchEiEUliE_EEDTclfp_fp0_fp1_EES6_T0_S1_T1_T2_',
      'backend':'__ZN12_GLOBAL__N_17Backend5MatchEi',
      'capture':'__ZN12_GLOBAL__N_17Backend15CaptureSelectedEiRKN13startup_names8SnapshotE'}
    sites={k:image.symbol(v) for k,v in symbols.items()}
    # Exact prologue words and call sites for the retained candidate only.
    expected={'terminal':[0xd10543ff,0xa9136ffc,0xa9147bfd,0x910503fd],
      'invoke':[0xd100c3ff,0xa9027bfd,0x910083fd],
      'once':[0xd10183ff,0xa9057bfd,0x910143fd],
      'backend':[0xa9be6ffc,0xa9017bfd,0x910043fd,0xd11283ff],
      'capture':[0xa9be6ffc,0xa9017bfd,0x910043fd,0xd119c3ff]}
    for name,values in expected.items():need([word(image,sites[name]+4*i) for i in range(len(values))]==values,'exact '+name+' prologue')
    continuations={'terminal':0x23ed4,
      'invoke':call(image,0x16ba0,sites['terminal']),
      'once':call(image,0x14a94,sites['invoke']),
      'backend':call(image,0x12478,sites['once']),
      'capture':call(image,0x10304,sites['backend'])}
    need(word(image,0x23ed0)==0xd63f0100,'captured-function BLR x8')
    rows=[('reader',0x20,0xa0,'FLT',0x97f8c),('checker',0xa0,0x120,'FLT',0xf6d8),
      ('wrapper',0x120,0x1e0,'AEGP',0x42624),('Match',0x1e0,0x330,'OWN',continuations['terminal']),
      ('terminal',0x330,0x360,'OWN',continuations['invoke']),('Invoke',0x360,0x3c0,'OWN',continuations['once']),
      ('Once',0x3c0,0x880,'OWN',continuations['backend']),('Backend',0x880,0xf10,'OWN',continuations['capture'])]
    reference=json.loads((ROOT/'docs/research/reader_load_reference_manifest.json').read_text())
    from experiments.match_snapshot.prepare import INPUTS
    external={}
    for name in ['FLT','AEGP']:
        other=Image(INPUTS[name][0].resolve())
        pin=reference['images'][name]
        need(other.sha256==pin['sha256'] and other.uuid==pin['uuid'],'external '+name+' identity')
        selected=[r for r in reference['code_ranges'] if r['image']==name]
        for r in selected:
            raw=b''.join(other.bytes(r['offset']+offset,min(64,r['extent']-offset)) for offset in range(0,r['extent'],64))
            need(raw.hex()==r['expected_hex'],'external frame instructions')
        external[name]=dict(sha256=other.sha256,uuid=other.uuid,verified_ranges=selected)
    return dict(status='PASS_EXACT_CANDIDATE_ANCESTRY_FILE_ONLY',binary=str(image.path),sha256=image.sha256,uuid=image.uuid,
      entries=sites,continuations=continuations,own_prologue_words=expected,external=external,
      saved_frames=[dict(frame=n,address_from_reader_sp=a,parent_fp_from_reader_sp=p,LR_image=im,LR_vm=lr,extent=16) for n,a,p,im,lr in rows],
      anchor_fp_from_reader_sp=0x330,anchor_sp_from_reader_sp=0x1f0,
      collector_bytes={'anchor':72,'frames':128},
      external_reference='reader_load_reference_manifest.json: external first four frames; independently pinned FLT/AEGP images still required',
      AE='NOT_RUN',live_ancestry='NOT_CAPTURED',execution='conditional on validated normal frames, code/bindings and no fabricated PC')

if __name__=='__main__':
    result=prepare(sys.argv[1]);out=Path(sys.argv[2])
    with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(result['status'])
