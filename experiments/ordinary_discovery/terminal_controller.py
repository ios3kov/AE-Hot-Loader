"""One-shot controller core. No launcher, attach, application install or private call."""
from dataclasses import dataclass,field
import struct,time
from experiments.ordinary_discovery.terminal_reader_frames import add,validate
from experiments.ordinary_discovery.sw_terminal_receipt import require,installation,protection_cycle,restoration

GATES=('configured_candidate','owned_process','loaded_code_and_bindings','backend_service_scope','disposable_closure','bounded_stack_access','restoration_procedure')

def decode_ready(raw,expected):
    require(isinstance(raw,bytes) and 0<len(raw)<=4096,'READY extent')
    text=raw.decode('ascii');lines=text.splitlines()
    require(lines and lines[0]=='AEHL-CAL-MATCH-CALL-1','READY header')
    fields={}
    for line in lines[1:]:
        require('=' in line,'READY field');key,value=line.split('=',1)
        require(key not in fields,'duplicate READY field');fields[key]=value
    require(fields.get('phase')=='TERMINAL_READY' and fields.get('mechanism')=='SIGSTOP_SW_PREPARED','READY phase')
    for key,value in expected.items():require(fields.get(key)==str(value),'READY '+key)
    numbers=[]
    for key in ['anchor']+['word%d'%i for i in range(9)]:
        value=fields.get(key,'');require(value.isascii() and value.isdecimal(),'READY integer')
        number=int(value);require(0<=number<1<<64,'READY word width');numbers.append(number)
    address,*anchor=numbers
    require(address>0 and address%8==0 and anchor[:3]==[1,int(fields['episode']),int(fields['call'])],'READY identity')
    require(anchor[3]>0 and anchor[4]==int(fields['key']) and anchor[5]>0 and anchor[6]>0,'READY arguments')
    return address,anchor

@dataclass
class Controller:
    backend:object
    manifest:dict
    bases:dict
    site:int
    original:str
    deadline:float
    gates:dict
    clock:object=time.monotonic
    state:str='PREPARING'
    events:list=field(default_factory=list)
    consumed:bool=False
    capture_validator:object=validate
    anchor_thread_index:int=3
    failure_close_authorized:bool=False
    closure_mode:str='TERMINAL'

    def tick(self,name):
        require(self.clock()<self.deadline,'fixed episode deadline')
        self.events.append(name)

    def run(self,anchor_address,anchor):
        require(not self.consumed,'consumed controller')
        self.consumed=True
        result={'status':'REFUSED','released':False,'captured':False,'closure':'NOT_ATTEMPTED','basis':getattr(self.backend,'basis','UNKNOWN')}
        attempted=False
        try:
            require(self.closure_mode in ('TERMINAL','RESTORE_CONTINUE'),'unknown closure profile')
            required=GATES+(() if self.closure_mode=='TERMINAL' else ('post_capture_continue','normal_completion_boundary','exit_backend_closure'))
            require(all(self.gates.get(key) is True for key in required),'missing admission gate')
            require(self.closure_mode=='TERMINAL' or not self.failure_close_authorized,'continuing profile forbids failure termination')
            self.tick('VERIFY_READY_STOP')
            self.backend.verify_ready(anchor_address,anchor)
            self.state='READY'
            self.tick('INSTALL');attempted=True
            log=self.backend.install(self.site,self.deadline)
            receipt=installation(log,self.site,self.original)
            lo,hi=receipt['log_lines']
            receipt['protection']=protection_cycle('\n'.join(log.splitlines()[lo-1:hi]),self.site)
            result['activation']=receipt;self.state='ARMED'
            self.tick('RECHECK_READY')
            self.backend.verify_ready(anchor_address,anchor)
            self.tick('RELEASE')
            self.backend.release();result['released']=True;self.state='RELEASED'
            captured=self.backend.capture(self.site,anchor_address,anchor,self.manifest,self.bases,self.deadline)
            self.tick('CAPTURE_VALIDATION')
            require(captured['pc']==self.site and captured['thread']==anchor[self.anchor_thread_index],'capture attribution')
            require(captured['anchor']==anchor,'frozen anchor')
            self.capture_validator(self.manifest,captured['sp'],self.bases,captured['frames'],anchor)
            raw=captured['q0'];require(isinstance(raw,bytes) and len(raw)==16,'full q0 extent')
            result['capture']={'q0_hex':raw.hex(),'D':int.from_bytes(raw[:8],'little'),'C':int.from_bytes(raw[8:],'little'),'thread':captured['thread'],'sp':captured['sp'],'pc':captured['pc'],'anchor':anchor,'frames':[{'address':a,'hex':raw.hex()} for a,raw in captured['frames']],'registers':captured.get('registers',{}),'effective_address':captured.get('effective_address'),'membership':'UNKNOWN','generation':'UNKNOWN'}
            result['captured']=True;self.state='CAPTURED'
        except Exception as exc:
            self.state='REFUSED'
            result['reason']=str(exc)
        finally:
            # Capture/removal never resumes implicitly. The explicitly selected
            # closure policy owns terminal disposition or one admitted continuation.
            if attempted:
                try:
                    self.tick('RESTORE')
                    self.backend.verify_stopped()
                    journal=self.backend.remove(self.site,self.deadline)
                    result['restoration']=restoration(journal,self.site,self.original)
                    self.state='RESTORED'
                    require(self.closure_mode=='TERMINAL' or result['captured'],'continuation requires controller-validated capture')
                    self.tick('CLOSE')
                    require(self.backend.close_owned(self.deadline) is True,'owned closure acknowledgement')
                    result['closure']='CONFIRMED';self.state='CLOSED'
                except Exception as exc:
                    result['cleanup_reason']=str(exc);result['closure']='PRESERVED_UNCONFIRMED'
                    if self.failure_close_authorized:
                        try:
                            require(self.backend.close_failed_owned() is True,'failure closure acknowledgement')
                            result['closure']='CONFIRMED_FAILURE_TERMINATION'
                        except Exception as close_exc:
                            result['failure_cleanup_reason']=str(close_exc)
            if result['captured'] and result['closure']=='CONFIRMED':result['status']='PASS_TERMINAL_CONTROLLER_EPISODE' if self.closure_mode=='TERMINAL' else 'PASS_OWNED_RESTORE_CONTINUE'
            result['closure_mode']=self.closure_mode
            result['events']=list(self.events);result['state']=self.state
        return result
