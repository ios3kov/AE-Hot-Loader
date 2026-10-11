"""Fresh opt-in file-only ancestry/epilogue extract; no process/debugger API."""
import json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.startup_trace.image import Image,need
from experiments.ordinary_discovery.prepare_terminal_ancestry import call
from experiments.match_snapshot.prepare import INPUTS

def word(im,pc):return struct.unpack('<I',im.bytes(pc,4))[0]
def extent(im,start):
    end=min(v for values in im.symbols.values() for v in values if v>start)
    need(0<end-start<=24000,'bounded unique symbol extent');return end

def prologue(im,start):
    sp=0;fp=None;saved=None;used=[]
    for i in range(8):
        w=word(im,start+4*i)
        if w&0xff8003ff==0xd10003ff:
            sp-=((w>>10)&0xfff)*(4096 if w&(1<<22) else 1)
        elif w&0xffc00000 in (0xa9800000,0xa9000000) and (w>>5)&31==31:
            offset=(w>>15)&127;offset=offset-128 if offset&64 else offset;offset*=8
            if w&0xffc00000==0xa9800000:sp+=offset;offset=0
            if (w&31)==29 and ((w>>10)&31)==30:saved=sp+offset
        elif w&0xff8003ff==0x910003fd:
            fp=sp+((w>>10)&0xfff)*(4096 if w&(1<<22) else 1)
        else:break
        used.append(w)
    need(sp<0 and fp is not None and fp==saved and -sp%16==0,'recognized saved FP/LR prologue')
    return {'entry':start,'frame_bytes':-sp,'fp_from_sp':fp-sp,'words':used}

def edge(im,start,target,allow_two=False):
    hits=[]
    for pc in range(start,extent(im,start),4):
        w=word(im,pc)
        if w>>26==0b100101:
            d=w&0x3ffffff;d=d-(1<<26) if d&(1<<25) else d
            if pc+4*d==target:hits.append(pc)
    need(len(hits)==1 or (allow_two and len(hits)==2),'bounded applicable direct call edge')
    if len(hits)==2:return {'alternatives':[{'call':p,'continuation':call(im,p,target)} for p in hits]}
    return {'call':hits[0],'continuation':call(im,hits[0],target)}

def frame_transfer(instruction,kind,register):
    # Only unscaled FP-relative forms; unknown compiler form is a refusal.
    codes={'store64':0xf8000000,'store32':0xb8000000,
           'load64':0xf8400000,'load32':0xb8400000}
    need(instruction&0xffe00c00==codes[kind] and instruction&31==register and
         (instruction>>5)&31==29,'exact FP-relative parameter transfer')
    offset=(instruction>>12)&511
    return offset-512 if offset&256 else offset

def typed_call(im,start,end,frame):
    parameter_stores=start+4*len(frame['words'])
    slots=[frame_transfer(word(im,parameter_stores+4*i),kind,i)
           for i,kind in enumerate(['store64','store32','store64'])]
    candidates=[]
    for pc in range(parameter_stores+24,end,4):
        if word(im,pc)!=0xd63f0100:continue
        try:
            loads=[frame_transfer(word(im,pc-12+4*i),kind,reg)
                   for i,(kind,reg) in enumerate([('load64',8),('load32',0),('load64',1)])]
        except ValueError:continue
        if loads==slots:candidates.append(pc)
    need(len(candidates)==1,'one parameter-derived typed terminal BLR x8')
    pc=candidates[0]
    return {'call':pc,'continuation':pc+4,'word':word(im,pc),
            'parameter_stores':parameter_stores,'FP_slots':slots,
            'store_words':[word(im,parameter_stores+4*i) for i in range(3)],
            'load_words':[word(im,pc-12+4*i) for i in range(3)],
            'basis':'exact incoming parameter stores and matching FP-slot loads; other BLR sites are not selected'}

def prepare(binary):
    im=Image(Path(binary).resolve())
    symbols={'terminal':'__ZN16startup_terminal6InvokeIPFiiPcEiEEDTclfp_fp0_fp1_EET_T0_S1_',
    'Invoke':'__ZN13startup_match6InvokeIPFiiPcEiEEDTclfp_fp0_fp1_EET_T0_S1_',
    'Once':'__ZN13startup_match4OnceIPFiiPcEiZN12_GLOBAL__N_17Backend5MatchEiEUlT_E_ZNS5_5MatchEiEUliE_EEDTclfp_fp0_fp1_EES6_T0_S1_T1_T2_',
    'Backend':'__ZN12_GLOBAL__N_17Backend5MatchEi','CaptureSelected':'__ZN12_GLOBAL__N_17Backend15CaptureSelectedEiRKN13startup_names8SnapshotE',
    'PollNames':'__ZN12_GLOBAL__N_19PollNamesEv','IdleBody':'__ZN12_GLOBAL__N_18IdleBodyEP18_AEGP_GlobalRefconP16_AEGP_IdleRefconPi',
    'Dispatch':'__ZN12_GLOBAL__N_119GuardedIdleDispatchEP18_AEGP_GlobalRefconP16_AEGP_IdleRefconPiRNS_9IdleLeaveE',
    'Idle':'__ZN12_GLOBAL__N_14IdleEP18_AEGP_GlobalRefconP16_AEGP_IdleRefconPi'}
    sites={n:im.symbol(s) for n,s in symbols.items()};frames={n:prologue(im,p) for n,p in sites.items()}
    names=list(sites);edges={names[i]:edge(im,sites[names[i+1]],sites[names[i]],allow_two=names[i]=='PollNames') for i in range(len(names)-1)}
    historical=json.loads((ROOT/'docs/research/guarded_idle_ancestry.json').read_text())
    if im.sha256==historical['sha256'] and im.uuid==historical['uuid']:
        # Preserve the exact historical recipe; do not extend its count-only
        # selection to any new binary or label it a new parameter-dataflow proof.
        blr=[pc for pc in range(sites['terminal'],extent(im,sites['terminal']),4)
             if word(im,pc)==0xd63f0100]
        need(blr==[historical['typed_call']['call']],'pinned historical typed-call site')
        typed=dict(historical['typed_call'],basis='REUSED_HASH_PINNED_HISTORICAL_RECEIPT')
    else:
        typed=typed_call(im,sites['terminal'],extent(im,sites['terminal']),frames['terminal'])
    final=im.symbol('__ZN15idle_completion8Protocol10FinalLeaveEy');final_call=edge(im,sites['Idle'],final)
    clear=[p for p in range(final,extent(im,final),4) if word(im,p)==0xf9000d1f]
    need(len(clear)==1,'one active-field clear')
    def no_calls(start,end):
        words=[word(im,p) for p in range(start,end,4)]
        need(not any(w>>26==0b100101 or w&0xfffffc1f in (0xd63f0000,0xd61f0000) for w in words),'no call/tail helper after clear')
        need(words[-1]==0xd65f03c0,'ordinary terminal RET');return {'start':start,'end':end,'words':words}
    final_tail=no_calls(clear[0],extent(im,final));wrapper_tail=no_calls(final_call['continuation'],extent(im,sites['Idle']))
    need(wrapper_tail['words']==[0x14000001,0xb94017e0,0xa9447bfd,0x910143ff,0xd65f03c0],'reviewed wrapper final scalar/epilogue path')
    reference=json.loads((ROOT/'docs/research/reader_load_reference_manifest.json').read_text());external={}
    for n in ['FLT','AEGP']:
        other=Image(INPUTS[n][0].resolve());pin=reference['images'][n]
        need(other.sha256==pin['sha256'] and other.uuid==pin['uuid'],'pinned external image')
        for r in reference['code_ranges']:
            if r['image']==n:
                raw=b''.join(other.bytes(r['offset']+o,min(64,r['extent']-o)) for o in range(0,r['extent'],64))
                need(raw.hex()==r['expected_hex'],'unchanged external frame bytes')
        external[n]={'sha256':other.sha256,'uuid':other.uuid}
    fp=0x1f0+frames['terminal']['fp_from_sp'];rows=[('reader',0x20,0xa0,'FLT',0x97f8c),('checker',0xa0,0x120,'FLT',0xf6d8),('wrapper',0x120,0x1e0,'AEGP',0x42624),('Match',0x1e0,fp,'OWN',typed['continuation'])]
    anchor_fp=fp
    for i,n in enumerate(names[:-1]):
        caller=names[i+1];parent=fp-frames[n]['fp_from_sp']+frames[n]['frame_bytes']+frames[caller]['fp_from_sp']
        lr=edges[n].get('continuation')
        if lr is None:lr=[x['continuation'] for x in edges[n]['alternatives']]
        rows.append((n,fp,parent,'OWN',lr));fp=parent
    # Last parent identifies Idle FP; no guessed host-return continuation/read.
    return {'status':'PASS_GUARDED_ANCESTRY_FILE_ONLY','binary':str(im.path),'sha256':im.sha256,'uuid':im.uuid,'entries':sites,'prologues':frames,'edges':edges,'typed_call':typed,'final_leave':{'entry':final,'call':final_call,'active_clear':clear[0],'callee_tail':final_tail,'wrapper_tail':wrapper_tail},'external':external,'saved_frames':[dict(frame=n,address_from_reader_sp=a,parent_fp_from_reader_sp=p,LR_image=x,LR_vm=lr,extent=16) for n,a,p,x,lr in rows],'anchor_fp_from_reader_sp':anchor_fp,'anchor_sp_from_reader_sp':0x1f0,'collector_bytes':{'anchor':72,'frames':16*len(rows)},'registered_wrapper':'FILE_CODE_REVIEW_REQUIRED; no live registration receipt','AE':'NOT_RUN','live_access_and_ancestry':'NOT_ADMITTED_NOT_CAPTURED'}
if __name__=='__main__':
    result=prepare(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
