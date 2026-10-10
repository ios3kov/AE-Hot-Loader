"""Blind collector, post-entry supervisor choice, two fresh pinned-RA launches."""
import hashlib
import json
import os
from pathlib import Path
import platform
import secrets
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.run_scalar_step import runtime_manifest
from experiments.ordinary_discovery.pinned_protocol import reconcile
from experiments.startup_trace.image import Image, need
from experiments.startup_trace.lldb_collector import write_once


def run():
    need(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'macOS arm64')
    need(not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT), 'clean source')
    head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    base = Path(tempfile.mkdtemp(prefix='pinned-outer-',dir=ROOT/'build-ae-hot-loader'))
    base.chmod(0o700); print(str(base),flush=True)
    runtime,env = runtime_manifest(); write_once(base/'runtime.json',runtime)
    source = Path(__file__).with_name('pinned_fixture.cpp')
    binary = base/'aehl-pinned-fixture'
    command = ['clang++','-std=c++17','-arch','arm64','-O0','-g','-fno-optimize-sibling-calls',
               '-Wall','-Wextra','-Werror',str(source),'-o',str(binary)]
    with (base/'build.log').open('xb') as log:
        subprocess.run(command,env=env,stdout=log,stderr=log,check=True,timeout=60)
    im = Image(binary)
    outer = im.symbol('_aehl_outer_wrapper'); child = im.symbol('_aehl_child_wrapper')
    for address in (outer,child):
        need(im.bytes(address,8).hex() == 'fd7bbfa9fd030091' and
             im.bytes(address+12,8).hex() == 'fd7bc1a8c0035fd6', 'wrapper prologue/epilogue')
    sites = dict(call=outer+8, entry=im.symbol('_aehl_outer'), return_=outer+12,
                 child_call=child+8, child_entry=im.symbol('_aehl_child'), child_return=child+12)
    sites['return'] = sites.pop('return_')
    need(len(set(sites.values())) == 6, 'six distinct sites')
    sources = [source,Path(__file__),*[source.with_name(n) for n in
               ('pinned_protocol.py','retarget_control.py','standalone_scalar.py','eager_control.py','scalar_step.py','run_scalar_step.py')]]
    write_once(base/'build-receipt.json',dict(source_commit=head,
        source_tree=subprocess.check_output(['git','ls-tree','-r',head],cwd=ROOT,text=True),
        sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        build=command,sha256=im.sha256,uuid=im.uuid,sites=sites,
        words={r:im.bytes(a).hex() for r,a in sites.items()}))
    # Independent direct baselines validate catch/cleanup and register-return ABI
    # indirectly via driver oracle; observer still must capture actual registers.
    for i,choice in enumerate((b'N',b'T')):
        path=base/('direct-choice-'+str(i)); path.write_bytes(choice); path.chmod(0o600)
        direct=subprocess.run([str(binary),str(path)],capture_output=True,text=True,env=env,timeout=20)
        need(direct.returncode==0,'direct fixture exit')
        outcome=int(choice==b'T')
        write_once(base/('direct-'+str(i)+'.json'),reconcile(dict(outer_outcome=outcome,
                   child_pending=bool(outcome),discontinuity=bool(outcome)),direct.stdout))
    choices=[b'N',b'T']; results=[]
    for i in range(2):
        phase=base/('episode-'+str(i)); phase.mkdir(mode=0o700)
        output=phase/'observer'; output.mkdir(mode=0o700)
        choice_path=phase/'choice'; choice_path.touch(mode=0o600,exist_ok=False)
        manifest=dict(kind='pinned-outer',mode='pinned',binary=str(binary),sha256=im.sha256,
                      uuid=im.uuid,sites=sites,source_commit=head,arguments=[str(choice_path)])
        write_once(phase/'manifest.json',manifest)
        selected_env=dict(env,LLDB_DEBUGSERVER_PATH=runtime['server'],
                         LLDB_DEBUGSERVER_LOG_FILE=str(phase/'debugserver.log'),LLDB_DEBUGSERVER_LOG_FLAGS='0x801a26')
        launch=[runtime['python'],'-I','-S',str(source.with_name('retarget_control.py')),
                str(base/'runtime.json'),str(phase/'manifest.json'),str(output)]
        with (phase/'debugger.stdout').open('xb') as out,(phase/'debugger.stderr').open('xb') as err:
            debugger=subprocess.Popen(launch,env=selected_env,stdout=out,stderr=err)
            write_once(phase/'debugger-launch.json',dict(pid=debugger.pid,command=launch))
            deadline=time.monotonic()+55; chosen=None
            while debugger.poll() is None and time.monotonic()<deadline:
                ready=output/'child-entry-ready.json'
                if chosen is None and ready.exists():
                    receipt=json.loads(ready.read_text())
                    need(receipt['invocation']==2 and receipt['stop_id']>0,'child readiness')
                    # Select now, not before launch/entry. Outcome is not sent to
                    # the collector; it only observes returns and discontinuity.
                    chosen=choices.pop(secrets.randbelow(len(choices)))
                    with choice_path.open('wb') as selected:
                        selected.write(chosen); selected.flush(); os.fsync(selected.fileno())
                    write_once(phase/'supervisor-choice.json',dict(selected_after=receipt,
                        ready_sha256=hashlib.sha256(ready.read_bytes()).hexdigest(),
                        choice=chosen.decode(),monotonic_ns=time.monotonic_ns()))
                time.sleep(0.02)
            if debugger.poll() is None:
                write_once(phase/'supervisor.json',dict(status='MANUAL_ATTENTION',pid=debugger.pid,
                    reason='deadline; debugger retained, no second launch'))
                print('MANUAL_ATTENTION '+str(debugger.pid),flush=True); break
        result_path=output/'result.json'; need(result_path.exists(),'debugger exited without result')
        result=json.loads(result_path.read_text())
        row=dict(episode=i,status=result['status'],cleanup_safe=result['cleanup_safe'],debugger_exit=debugger.returncode)
        if result.get('owned'):
            deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                try: os.kill(result['owned']['pid'],0)
                except ProcessLookupError: break
                time.sleep(0.1)
            else: row['process_absence']='NOT_CONFIRMED'
            row.setdefault('process_absence','PASS')
        if result['status']=='OWNED_PINNED_BOUNDARIES_OBSERVED':
            reconciled=reconcile(result['pairing'],(output/'fixture.stdout').read_text())
            need(chosen is not None and reconciled['outcome']==int(chosen==b'T'),'supervisor choice differs')
            write_once(phase/'oracle.json',reconciled)
            row.update(outcome=reconciled['outcome'],child_exit=reconciled['child_exit'],oracle='PASS')
        else: row['reason']=result.get('reason')
        results.append(row); print(json.dumps(row),flush=True)
        if not result['cleanup_safe'] or row.get('process_absence')=='NOT_CONFIRMED': break
    write_once(base/'summary.json',dict(source_commit=head,results=results,
        scope='owned scheduling only',physical_debug_state='UNKNOWN',ae='NOT RUN'))
    return base


if __name__=='__main__':run()
