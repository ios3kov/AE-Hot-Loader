"""Prepared twelve-record arithmetic only; no permission for live memory access."""
import struct
from experiments.ordinary_discovery.terminal_reader_frames import add,need,MAX

def validate(manifest,sp,bases,records,anchor):
    need(manifest.get('status')=='PASS_GUARDED_ANCESTRY_FILE_ONLY','guarded file profile')
    rows=manifest['saved_frames']
    need(len(rows)==12 and len(records)==12 and len(anchor)==9,'guarded twelve-record count')
    need(manifest.get('collector_bytes')=={'anchor':72,'frames':192},'guarded access extent')
    need(type(sp) is int and 0<sp<=MAX and sp%16==0,'reader SP')
    need(all(type(v) is int and 0<=v<=MAX for v in anchor),'anchor word widths')
    need(anchor[0]==1 and all(anchor[i]>0 for i in [1,2,3]),'anchor identity')
    need(anchor[7]==add(sp,manifest['anchor_fp_from_reader_sp']) and anchor[8]==add(sp,manifest['anchor_sp_from_reader_sp']),'guarded anchor Invoke frame')
    previous=-1
    for row,(address,raw) in zip(rows,records):
        need(row['extent']==16 and row['LR_image'] in bases,'guarded frame manifest')
        need(row['address_from_reader_sp']>previous,'ordered guarded frames');previous=row['address_from_reader_sp']
        need(address==add(sp,row['address_from_reader_sp'],16) and isinstance(raw,bytes) and len(raw)==16,'guarded frame extent')
        fp,lr=struct.unpack('<2Q',raw)
        need(fp==add(sp,row['parent_fp_from_reader_sp']),'guarded parent FP')
        candidates=row['LR_vm']
        if isinstance(candidates,list):
            need(row['frame']=='PollNames' and len(candidates)==2 and candidates[0]!=candidates[1],'bounded PollNames alternatives')
        else:candidates=[candidates]
        need(lr in [add(bases[row['LR_image']],p) for p in candidates],'guarded return edge')
    return 'PASS_GUARDED_FRAME_ARITHMETIC_ONLY'
