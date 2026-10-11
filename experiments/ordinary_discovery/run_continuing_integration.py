"""Prepare/run a new one-shot natural-return profile, no AE or terminal Kill."""
import hashlib,json,os,struct,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.startup_trace.image import Image,need


def direct_call(image,start,end,target):
    found=[]
    for pc in range(start,end,4):
        word=struct.unpack('<I',image.bytes(pc,4))[0]
        if word>>26==0b100101:
            delta=word&0x3ffffff
            if delta&(1<<25):delta-=1<<26
            if pc+delta*4==target:found.append(pc)
    need(len(found)==1,'one direct bounded call edge');return found[0]


def prepare():
    directory=Path(tempfile.mkdtemp(prefix='continue-integration-',dir=ROOT/'build-ae-hot-loader'));directory.chmod(0o700)
    fixture=Path(__file__).with_name('continuing_fixture.cpp');binary=directory/'aehl-sw-continue'
    argv=['xcrun','clang++','-std=c++17','-arch','arm64','-O0','-g','-fno-omit-frame-pointer','-fno-optimize-sibling-calls','-Wall','-Wextra','-Werror',str(fixture),'-o',str(binary)]
    build=subprocess.run(argv,capture_output=True,text=True,timeout=60)
    (directory/'build.json').write_text(json.dumps({'argv':argv,'returncode':build.returncode,'stdout':build.stdout,'stderr':build.stderr},indent=2)+'\n');need(build.returncode==0,'native return fixture build')
    image=Image(binary);load=image.symbol('_sw_load');site=image.symbol('_sw_consumer')
    words=struct.unpack('<6I',image.bytes(load,24))
    need(words==(0xa9bf7bfd,0x910003fd,0x3dc00000,0x4e083c00,0xa8c17bfd,0xd65f03c0) and site==load+12,'return consumer instruction contract')
    invoke=image.symbol('_sw_invoke');callback=image.symbol('_owned_callback');nextcb=image.symbol('_next_callback');main=image.symbol('_main')
    need(load<invoke<callback<nextcb<main,'bounded function order')
    edges={'invoke_load':direct_call(image,invoke,callback,load),'callback_invoke':direct_call(image,callback,nextcb,invoke),'main_callback':direct_call(image,main,main+96,callback),'main_next_callback':direct_call(image,main,main+96,nextcb)}
    need(edges['main_callback']<edges['main_next_callback'],'next callback follows first return')
    runtime=json.loads((ROOT/'build-ae-hot-loader/sw-terminal-_d4n6erq/runtime.json').read_text())
    for name,digest in runtime['hashes'].items():need(hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,'exact pinned runtime')
    names=['continuing_fixture.cpp','continuing_worker.py','continuing_adapter.py','continuing_lifecycle.py','run_continuing_integration.py','terminal_controller.py','terminal_sb_adapter.py','terminal_owned_adapter.py','terminal_stop_events.py','terminal_breakpoint_policy.py','terminal_reader_frames.py','sw_terminal_receipt.py','standalone_scalar.py','sw_terminal_worker.py','run_no_scan_directory_probe.py','terminal_owned_lifecycle.py']
    profile={'scope':'OWNED_RESTORE_CONTINUE','binary':str(binary),'sha256':image.sha256,'uuid':image.uuid,'load_vm':load,'site_vm':site,'original':image.bytes(site,4).hex(),'invoke_continuation':edges['invoke_load']+4,'direct_edges':edges,'selected_words':list(words),'server_sha256':runtime['hashes'][runtime['server']],'baseline':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'sources':{str((Path(__file__).parent/n).relative_to(ROOT)):hashlib.sha256((Path(__file__).parent/n).read_bytes()).hexdigest() for n in names},'permission_profile':{'owned':'fresh own process only, no AE','continuation':'one explicit post-capture Continue after raw restoration and unchanged context','completion':'RETURN→SCOPE_COMPLETE→NEXT_CALLBACK→normal zero exit','failure':'preserve live process; no Kill, PC edit, retry, live detach or unverified Continue','backend':'pinned standard SB process/service operations, complete raw journal','deadlines_seconds':{'capture_restoration':40,'completion':10,'backend_shutdown':5}}}
    (directory/'profile.json').write_text(json.dumps(profile,indent=2)+'\n');(directory/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
    print(str(directory));return directory


def run(directory):
    directory=Path(directory).resolve();need(directory.parent==ROOT/'build-ae-hot-loader' and directory.name.startswith('continue-integration-') and directory.stat().st_mode&0o777==0o700,'private continuing output')
    need(not (directory/'worker.log').exists(),'one run only')
    runtime=json.loads((directory/'runtime.json').read_text());profile=json.loads((directory/'profile.json').read_text());need(profile['scope']=='OWNED_RESTORE_CONTINUE','separate profile')
    env={k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','DYLD_','LLDB_')) and k not in ('TOOLCHAINS','SDKROOT')}
    env.update(DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',LLDB_DEBUGSERVER_PATH=runtime['server'],LLDB_DEBUGSERVER_LOG_FILE=str(directory/'debugserver.log'),LLDB_DEBUGSERVER_LOG_FLAGS='0x801b66')
    worker=Path(__file__).with_name('continuing_worker.py')
    with (directory/'worker.log').open('xb') as log:
        child=subprocess.Popen([runtime['python'],'-I','-S',str(worker),str(directory)],env=env,stdout=log,stderr=subprocess.STDOUT)
        (directory/'worker-pid.json').write_text(json.dumps({'pid':child.pid,'argv':[runtime['python'],str(worker),str(directory)]})+'\n')
        try:code=child.wait(timeout=60)
        except subprocess.TimeoutExpired:
            (directory/'supervisor.json').write_text(json.dumps({'status':'PRESERVED_ATTENTION','worker_pid':child.pid,'AE':'NOT_RUN'})+'\n');print('PRESERVED_ATTENTION; no automatic termination');return
    print((directory/'worker.log').read_text());need(code==0 and (directory/'result.json').exists(),'continuation worker incomplete')
    result=json.loads((directory/'result.json').read_text());need(result['status']=='PASS_OWNED_RESTORE_CONTINUE' and result['closure_receipt']['server_absence']=='CONFIRMED','restore/continue refused')

if __name__=='__main__':
    need(sys.argv[1:]==['--prepare'] or len(sys.argv)==3 and sys.argv[1]=='--run','--prepare or --run directory')
    if sys.argv[1]=='--prepare':prepare()
    else:run(sys.argv[2])
