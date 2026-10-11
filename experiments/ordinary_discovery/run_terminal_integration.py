"""Prepare or run one genuine integration of retained owned software fixture."""
import hashlib,json,os,struct,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.startup_trace.image import Image,need

RETAINED=ROOT/'build-ae-hot-loader/sw-terminal-_d4n6erq'

def prepare():
    previous=json.loads((RETAINED/'profile.json').read_text());binary=Path(previous['binary'])
    im=Image(binary)
    need(binary.parent==RETAINED and im.sha256=='ebac4a4a6daaee54c08fd7b2f4ffad5857b9d51a1cefe3637b49cc58981ef2f5' and im.uuid=='a150c0dd-89bd-44bb-a895-612d9402b028','retained fixture')
    need(im.bytes(previous['load_vm'],24)==struct.pack('<6I',*previous['selected_words']),'retained six instructions')
    runtime=json.loads((RETAINED/'runtime.json').read_text())
    for name,digest in runtime['hashes'].items():need(hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,'pinned runtime changed')
    need(runtime['hashes'][runtime['server']]=='6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9','pinned backend')
    names=['terminal_controller.py','terminal_stop_events.py','terminal_breakpoint_policy.py','terminal_sb_adapter.py','terminal_owned_adapter.py','terminal_owned_lifecycle.py','terminal_owned_worker.py','run_terminal_integration.py','sw_terminal_receipt.py','terminal_reader_frames.py','standalone_scalar.py','sw_terminal_worker.py','run_no_scan_directory_probe.py']
    profile={k:previous[k] for k in ['binary','sha256','uuid','site_vm','load_vm','original','invoke_vm','invoke_continuation','selected_words','server_sha256']}
    profile.update(scope='OWNED_CONTROLLER_INTEGRATION',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)),
                   sources={str((Path(__file__).parent/name).relative_to(ROOT)):hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in names},
                   allowance={'target':'exact launched disposable fixture only; no AE attach/launch', 'backend':'standard pinned SB launch/resume/register/memory and debugger image-service operations within this process; journal retained', 'selected_patch':'one intentional original→BRK four-byte site after READY', 'collector_reads':'READY anchor72 + prepatch code24 + capture anchor72/frame16; no pair dereference','terminal_disposal':'exact stopped fixture Kill and backend teardown authorized on success or failure; no continuation after capture','deadline':'40s episode; separate5s terminal-disposal budget; no capture deadline renewal'},
                   gates_by_phase={'before_RELEASE':['identity','loaded code','operation allowance','actual activation','read policy','implemented restoration and authorized closure'], 'capture':['fresh stop','actual q0','frozen anchor','own one-frame ancestry'], 'cleanup':['actual restoration','process absence','backend teardown']})
    directory=Path(tempfile.mkdtemp(prefix='terminal-integration-',dir=ROOT/'build-ae-hot-loader'));directory.chmod(0o700)
    (directory/'profile.json').write_text(json.dumps(profile,indent=2)+'\n');(directory/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
    print(str(directory));return directory


def run(directory):
    directory=Path(directory).resolve()
    need(directory.parent==ROOT/'build-ae-hot-loader' and directory.name.startswith('terminal-integration-') and directory.stat().st_mode&0o777==0o700,'private integration output')
    need(not (directory/'worker.log').exists(),'integration one-shot')
    runtime=json.loads((directory/'runtime.json').read_text());profile=json.loads((directory/'profile.json').read_text())
    need(profile['scope']=='OWNED_CONTROLLER_INTEGRATION','profile scope')
    env={k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','DYLD_','LLDB_')) and k not in ('TOOLCHAINS','SDKROOT')}
    env.update(DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',LLDB_DEBUGSERVER_PATH=runtime['server'],LLDB_DEBUGSERVER_LOG_FILE=str(directory/'debugserver.log'),LLDB_DEBUGSERVER_LOG_FLAGS='0x801b66')
    worker=Path(__file__).with_name('terminal_owned_worker.py')
    with (directory/'worker.log').open('xb') as log:
        child=subprocess.Popen([runtime['python'],'-I','-S',str(worker),str(directory)],env=env,stdout=log,stderr=subprocess.STDOUT)
        (directory/'worker-pid.json').write_text(json.dumps({'pid':child.pid,'argv':[runtime['python'],str(worker),str(directory)]})+'\n')
        try:code=child.wait(timeout=55)
        except subprocess.TimeoutExpired:
            (directory/'supervisor.json').write_text(json.dumps({'status':'TIMEOUT_PRESERVED','worker_pid':child.pid,'AE':'NOT_RUN'})+'\n')
            print('TIMEOUT_PRESERVED; no further launch');return
    print((directory/'worker.log').read_text())
    need(code==0 and (directory/'result.json').exists(),'integration worker incomplete')
    result=json.loads((directory/'result.json').read_text())
    need(result['status']=='PASS_TERMINAL_CONTROLLER_EPISODE' and result.get('closure_receipt',{}).get('server_absence')=='CONFIRMED','integration refused; see exact result')

if __name__=='__main__':
    need(sys.argv[1:]==['--prepare'] or len(sys.argv)==3 and sys.argv[1]=='--run','--prepare or --run <prepared directory>')
    if sys.argv[1]=='--prepare':prepare()
    else:run(sys.argv[2])
