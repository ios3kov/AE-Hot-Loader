"""Offline journal extraction. Packet order is not API/thread-plan causality."""
import hashlib,json,re
from pathlib import Path
PACKET=re.compile(r'(send|read) packet: \$(.*)#[0-9a-fA-F]{2}$')
SITE=re.compile(r'([Zz])0,([0-9a-f]+),([0-9a-f]+)$')
RUN=re.compile(r'(?:c|vCont;s:[0-9a-f]+)$')
def extract(raw,ready_thread):
    if not isinstance(raw,bytes) or len(raw)>16*1024*1024:raise ValueError('bounded byte journal')
    packets=[]
    for line,text in enumerate(raw.decode('latin1').splitlines(),1):
        if text.lstrip().startswith('history['):continue
        hit=PACKET.search(text)
        if hit:
            if hit[1]=='send' and hit[2].startswith('jMultiBreakpoint'):raise ValueError('batch installation requires explicit decoder')
            packets.append({'line':line,'direction':hit[1],'payload':hit[2]})
            if len(packets)>2048:raise ValueError('packet inventory budget')
    stops=[]
    for i,p in enumerate(packets):
        if p['direction']=='read' and re.match(r'[TSWX][0-9a-fA-F]{2}',p['payload']):
            thread=re.search(r'(?:^|;)thread:([0-9a-f]+)',p['payload'][3:])
            pc=re.search(r'(?:^|;)thread-pcs:([0-9a-f]+)(?:;|$)',p['payload'][3:])
            stops.append({'index':i,'line':p['line'],'kind':p['payload'][:3],'thread':int(thread[1],16) if thread else None,'pc':int(pc[1],16) if pc else None})
    ready=[s for s in stops if s['kind']=='T11' and s['thread']==ready_thread]
    if len(ready)!=2:raise ValueError('exact retained initial and READY SIGSTOP-shaped replies')
    start,end=ready[0]['index'],ready[1]['index']
    # Boundary is corroborated externally by owned public-event receipt/code,
    # not certified from the signal value alone.
    episodes=[];active={};executions=[];last_stop=None;reads=[]
    for i,p in enumerate(packets):
        if i>end:break
        stop=next((s for s in stops if s['index']==i),None)
        if stop:
            last_stop=stop
            if stop['pc'] in active:episodes[active[stop['pc']]]['hits'].append({'line':stop['line'],'thread':stop['thread'],'pc':stop['pc'],'meaning':'PC_MATCH_ONLY; logical breakpoint cause UNKNOWN'})
        if p['direction']=='send':
            site=SITE.fullmatch(p['payload'])
            if site:
                address=int(site[2],16);size=int(site[3],16)
                reply=packets[i+1] if i+1<len(packets) and packets[i+1]['direction']=='read' else None
                response={'line':reply['line'],'status':reply['payload']} if reply and reply['payload'] in ('OK','E01') else {'status':'UNPAIRED_UNKNOWN'}
                if site[1]=='Z':
                    if address in active:raise ValueError('duplicate unremoved installation at site')
                    episodes.append({'episode':len(episodes)+1,'address':address,'size':size,'type':'software','installation_line':p['line'],'response':response,'logical_owner':'UNKNOWN','role':'UNKNOWN','image':'UNKNOWN','image_offset':'UNKNOWN','raw_patch':'NOT_JOINED','hits':[],'removal_line':None})
                    if response['status']=='OK':active[address]=len(episodes)-1
                elif address in active and response['status']=='OK':
                    episodes[active.pop(address)]['removal_line']=p['line']
            if i>=start and RUN.fullmatch(p['payload']):
                after=next((s for s in stops if s['index']>i),None)
                executions.append({'request_line':p['line'],'packet':p['payload'],'preceding_stop':last_stop,'ensuing_reply':after,'responsible_API_call_or_plan':'UNKNOWN_NO_CAUSAL_ID','public_delivery':'UNKNOWN_NO_PER_PACKET_PUBLIC_EVENT_ID'})
            if i>=start and (p['payload'].startswith(('x','m','MultiMemRead','jGet','qMemoryRegionInfo'))):
                category=p['payload'].split(':',1)[0].split(';',1)[0]
                if re.match(r'^[xm][0-9a-f]',category):category=category[0]
                reads.append({'request_line':p['line'],'category':category,'purpose':'UNKNOWN','arguments':'RETAINED_RAW_JOURNAL; no payload copied'})
    return {'status':'PASS_OFFLINE_ORDERED_EXTRACTION_NOT_CAUSAL_ATTRIBUTION','journal_sha256':hashlib.sha256(raw).hexdigest(),'boundary':{'initial_reply_line':ready[0]['line'],'READY_reply_line':ready[1]['line'],'basis':'T11/thread plus separate launch-event/source corroboration; no shared causal ID'},'site_episodes':episodes,'execution_requests':executions,'service_requests':reads,'still_installed_at_READY':[hex(x) for x in active],'limits':['No API-call/thread-plan IDs in retained packet journal','Signal-shaped reply alone does not certify READY','No image generation or logical breakpoint owner attribution','No packet-count subtraction','Raw patch/cache/protection effects not joined by this extraction','Batch breakpoint messages not supported by this retained-profile parser; absence checked separately','Apple2103 implementation correspondence UNKNOWN']}
