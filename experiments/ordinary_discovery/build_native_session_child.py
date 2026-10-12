#!/usr/bin/env python3
"""Actual controlled-child adapter only. No AE, debugger, task calls or timeout kill."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,platform
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    if platform.system()!='Darwin' or platform.machine()!='arm64':raise RuntimeError('macOS arm64 required')
    out=Path(tempfile.mkdtemp(prefix='native-session-',dir=ROOT/'build-ae-hot-loader'))
    print(json.dumps({'output':str(out)}),flush=True);commands=[]
    def command(argv,expected=(0,),native=False):
        # Native driver has persistent owning scope: no subprocess timeout/kill.
        p=subprocess.run(argv,cwd=ROOT,env={'PATH':'/usr/bin:/bin','TMPDIR':str(out)},text=True,capture_output=True,timeout=None if native else 90)
        commands.append({'argv':argv,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
        (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
        if p.returncode not in expected:raise RuntimeError('command failed; retained '+str(out))
        return p
    baseline=command(['git','rev-parse','HEAD']).stdout.strip()
    previous=json.loads((ROOT/'docs/research/session_owner_integration_review.json').read_text())
    allowed={'experiments/ordinary_discovery/SessionOwner.hpp','tests/session_owner_integration.cpp'}
    old=previous['preserved_pins']+previous['source_pins']
    preserved=list({str((ROOT/x['path']).resolve()):x for x in old if x['path'] not in allowed}.values())
    for x in previous['artifacts']:
        preserved.append({'path':x['path'],'sha256':x['sha256']})
    preserved.append({'path':previous['helper']['path'],'sha256':previous['helper']['sha256']})
    for n in ['docs/research/session_owner_integration_review.json','docs/C1_SESSION_OWNER_INTEGRATION_2026-10-11.md']:
        preserved.append({'path':n,'sha256':sha(ROOT/n)})
    def verify():
        for x in preserved:assert sha(ROOT/x['path'])==x['sha256'],x['path']
    verify()
    sources=['experiments/ordinary_discovery/'+n for n in ['NativeSessionChild.hpp','NativeSessionChild.cpp','SessionOwner.hpp','session_control_child.cpp','build_native_session_child.py','PendingNativeOperations.hpp','PendingNativeOperations.cpp','PendingAcquisition.hpp','ContinuousDeadline.hpp','SessionChannels.hpp','AsyncStateJournal.hpp','PendingStateJournal.hpp']]+['tests/native_session_child.cpp','tests/session_owner_integration.cpp']
    pins=[{'path':n,'sha256':sha(ROOT/n)}for n in sources];(out/'source-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
    compiler=command(['xcrun','--find','clang++']).stdout.strip();sdk=command(['xcrun','--show-sdk-path']).stdout.strip()
    flags=['-std=c++17','-arch','arm64','-O0','-g','-Wall','-Wextra','-Wpedantic','-Werror','-Wno-deprecated-declarations','-isysroot',sdk]
    artifacts=[]
    for kind,extra in [('plain',[]),('asan-ubsan',['-fsanitize=address,undefined','-fno-omit-frame-pointer']),('tsan',['-fsanitize=thread','-fno-omit-frame-pointer'])]:
        child=out/('control-child-'+kind);driver=out/('native-session-'+kind);regression=out/('session-regression-'+kind);folder=out/kind;folder.mkdir()
        command([compiler,*flags,*extra,'experiments/ordinary_discovery/session_control_child.cpp','-o',str(child)])
        child_sha=sha(child)
        command([compiler,*flags,*extra,'-DAEHL_CONTROL_PATH='+json.dumps(str(child)),'-DAEHL_CONTROL_SHA='+json.dumps(child_sha),'tests/native_session_child.cpp','experiments/ordinary_discovery/NativeSessionChild.cpp','experiments/ordinary_discovery/PendingNativeOperations.cpp','-o',str(driver)])
        command([compiler,*flags,*extra,'tests/session_owner_integration.cpp','experiments/ordinary_discovery/PendingNativeOperations.cpp','-o',str(regression)])
        # Validate caller restriction before native start.
        command([str(driver),'--control-child','/dev/null'],expected=(64,))
        run=command([str(driver),'--control-child',str(child)],native=True)
        rows=[json.loads(x)for x in run.stdout.splitlines()];assert len(rows)==6 and all(x['result']=='PASS' for x in rows)
        if run.stderr:raise RuntimeError('native diagnostics need review')
        assert sum(x['reaped']for x in rows)==5
        child_diagnostics=[]
        for row in rows:
            diagnostic=Path(str(child)+'.'+row['test']+'.stderr')
            assert diagnostic.exists() and diagnostic.stat().st_size==0
            child_diagnostics.append({'path':str(diagnostic),'sha256':sha(diagnostic),'size':0})
        reg=command([str(regression),str(folder)]);cases=[json.loads(x)for x in reg.stdout.splitlines()]
        assert len(cases)==18 and not reg.stderr
        assert sha(child)==child_sha
        artifacts.append({'kind':kind,'child':{'path':str(child),'sha256':child_sha,'uuid':command(['xcrun','dwarfdump','--uuid',str(child)]).stdout},'driver':{'path':str(driver),'sha256':sha(driver),'uuid':command(['xcrun','dwarfdump','--uuid',str(driver)]).stdout},'regression':{'path':str(regression),'sha256':sha(regression)},'cases':rows,'regression_cases':cases,'stderr':'EMPTY','child_diagnostics':child_diagnostics})
    verify()
    for x in pins:assert sha(ROOT/x['path'])==x['sha256']
    receipt={'schema':1,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'baseline':baseline,'source_pins':pins,'preserved_pins':preserved,'intentional_delta':sorted(allowed),'compiler':compiler,'compiler_version':command([compiler,'--version']).stdout,'SDK':sdk,'flags':flags,'OS':platform.platform(),'headers':[{'path':sdk+'/usr/include/'+n,'sha256':sha(sdk+'/usr/include/'+n)}for n in ['spawn.h','sys/spawn.h','sys/wait.h','sys/signal.h','libproc.h','sys/resource.h']],'artifacts':artifacts,'actual_control_children_reaped':15,'native_cases':18,'regression_cases':54,'native_acquisition':'NOT_RUN','AE_allowed':False,'approval_consumed':False,'automatic_kill':False,'general_image_continuity':'UNKNOWN'}
    (out/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':'PASS_NATIVE_CONTROL_CHILD','receipt':str(out/'build-receipt.json')}),flush=True)
if __name__=='__main__':main()
