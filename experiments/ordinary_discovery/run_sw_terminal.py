"""Prepare and optionally supervise exactly one owned terminal run; no AE."""
from pathlib import Path
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.startup_trace.image import Image, need
from experiments.ordinary_discovery.run_scalar_step import runtime_manifest

def main():
    need(sys.argv[1:] in [[], ['--run']], 'only optional --run accepted')
    d=Path(tempfile.mkdtemp(prefix='sw-terminal-',dir=ROOT/'build-ae-hot-loader')); d.chmod(0o700)
    print(str(d),flush=True)
    binary=d/'aehl-sw-terminal'
    fixture=Path(__file__).with_name('sw_terminal_fixture.cpp')
    command=['xcrun','clang++','-std=c++17','-arch','arm64','-O0','-g','-fno-omit-frame-pointer',
             '-fno-optimize-sibling-calls','-Wall','-Wextra','-Werror',str(fixture),'-o',str(binary)]
    build=subprocess.run(command,capture_output=True,text=True,timeout=60)
    (d/'build.json').write_text(json.dumps(dict(argv=command,returncode=build.returncode,stdout=build.stdout,stderr=build.stderr),indent=2)+'\n')
    need(build.returncode==0,'fixture compilation')
    im=Image(binary); entry=im.symbol('_sw_load'); site=im.symbol('_sw_consumer')
    words=struct.unpack('<6I',im.bytes(entry,24))
    need(words==(0xa9bf7bfd,0x910003fd,0x3dc00000,0x4e083c02,0xa8c17bfd,0xd65f03c0) and site==entry+12,'owned instruction manifest')
    invocation=im.symbol('_sw_invoke'); end=im.symbol('_main')
    calls=[]
    for a in range(invocation,end,4):
        word=struct.unpack('<I',im.bytes(a,4))[0]
        if word>>26==0b100101:
            immediate=word&0x3ffffff
            if immediate&(1<<25): immediate-=1<<26
            if a+4*immediate==entry: calls.append(a)
    need(len(calls)==1,'one direct Invoke-to-load edge')
    runtime,env=runtime_manifest()
    need(runtime['hashes'][runtime['server']]=='6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9','exact server')
    profile=dict(scope='OWNED_TERMINAL_ONLY',parent_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                 binary=str(binary),sha256=im.sha256,uuid=im.uuid,site_vm=site,load_vm=entry,
                 original=im.bytes(site,4).hex(),invoke_vm=invocation,invoke_continuation=calls[0]+4,
                 selected_words=list(words),server_sha256=runtime['hashes'][runtime['server']],
                 sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          [fixture,Path(__file__),Path(__file__).with_name('sw_terminal_worker.py'),Path(__file__).with_name('sw_terminal_receipt.py')]},
                 backend_operations='Owned fixture selected Z0 plus debugger service operations; full journal retained, not184-byte total budget',
                 cleanup='Kill only exact owned stopped disposable target; no consumer resume or detach')
    (d/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
    (d/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
    if len(sys.argv)==1:
        print('PASS_PREPARED_OWNED_TERMINAL; NOT_RUN',flush=True);return
    env.update(LLDB_DEBUGSERVER_PATH=runtime['server'],LLDB_DEBUGSERVER_LOG_FILE=str(d/'debugserver.log'),LLDB_DEBUGSERVER_LOG_FLAGS='0x801b66')
    worker=Path(__file__).with_name('sw_terminal_worker.py')
    with (d/'worker.log').open('xb') as f:
        child=subprocess.Popen([runtime['python'],'-I','-S',str(worker),str(d)],env=env,stdout=f,stderr=subprocess.STDOUT)
        (d/'worker-pid.json').write_text(json.dumps({'pid':child.pid,'argv':[runtime['python'],str(worker)]})+'\n')
        try: code=child.wait(timeout=65)
        except subprocess.TimeoutExpired:
            (d/'supervisor.json').write_text(json.dumps({'status':'TIMEOUT_PRESERVED','worker_pid':child.pid,'AE':'NOT_RUN'})+'\n')
            print('TIMEOUT_PRESERVED: see owned-process.json; no automatic external kill',flush=True);return
    print((d/'worker.log').read_text(),flush=True)
    need(code==0 and (d/'result.json').exists(),'worker incomplete')
    closure=json.loads((d/'closure.json').read_text())
    need(closure['status']=='PASS_OWNED_TERMINAL_SW_LOAD' and closure['cleanup_safe'] and closure['server_absence']=='CONFIRMED','owned run refused or closure incomplete')

if __name__=='__main__': main()
