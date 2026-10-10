"""Pure eight-frame arithmetic validator; caller must separately admit memory reads."""
import struct
MAX=(1<<64)-1

def need(value,reason):
    if not value:raise ValueError(reason)
def add(base,offset,extent=1):
    need(type(base) is int and type(offset) is int and type(extent) is int and base>=0 and offset>=0 and extent>0,'address operands')
    result=base+offset
    need(result<=MAX and result+extent-1<=MAX,'address overflow')
    return result

def validate(manifest,sp,bases,records,anchor):
    need(type(sp) is int and 0<sp<=MAX and sp%16==0,'reader SP')
    rows=manifest['saved_frames']
    need(len(rows)==8 and len(records)==8 and len(anchor)==9,'frame/anchor count')
    need(all(type(value) is int and 0<=value<=MAX for value in anchor),'anchor word widths')
    need(anchor[0]==1 and anchor[1]>0 and anchor[2]>0 and anchor[3]>0,'anchor identity')
    need(anchor[7]==add(sp,manifest['anchor_fp_from_reader_sp']) and anchor[8]==add(sp,manifest['anchor_sp_from_reader_sp']),'anchor Invoke frame')
    for row,record in zip(rows,records):
        need(row['extent']==16 and row['LR_image'] in bases,'frame manifest')
        address,raw=record
        need(address==add(sp,row['address_from_reader_sp'],16) and isinstance(raw,bytes) and len(raw)==16,'frame extent/address')
        fp,lr=struct.unpack('<2Q',raw)
        need(fp==add(sp,row['parent_fp_from_reader_sp']),'saved parent FP')
        need(lr==add(bases[row['LR_image']],row['LR_vm']),'saved return address')
    return 'PASS_FRAME_ARITHMETIC_ONLY'
