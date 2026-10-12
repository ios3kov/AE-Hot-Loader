#!/usr/bin/env python3
"""Build/test/sign only a separate acquisition-only candidate. Never launches AE."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,plistlib,platform
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2]
SOURCE=Path('experiments/ordinary_discovery')
AE=Path('/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/MacOS/After Effects')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    out=Path(tempfile.mkdtemp(prefix='original-acquisition-',dir=ROOT/'build-ae-hot-loader'))
    print(json.dumps({'output':str(out)}),flush=True);commands=[]
    def command(argv,expected=(0,)):
        p=subprocess.run(argv,cwd=ROOT,env={'PATH':'/usr/bin:/bin','TMPDIR':str(out)},text=True,capture_output=True,timeout=90)
        commands.append({'argv':argv,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
        (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
        if p.returncode not in expected:raise RuntimeError('failed; receipts retained '+str(out))
        return p
    prev=json.loads((ROOT/'docs/research/native_session_child_review.json').read_text())
    preserved=list({str((ROOT/x['path']).resolve()):x for x in prev['source_pins']+prev['preserved_pins']}.values())
    def verify():
        for x in preserved:assert sha(ROOT/x['path'])==x['sha256'],x['path']
    verify()
    files=[SOURCE/n for n in ['OriginalChildAcquisition.hpp','OriginalChildOperations.hpp','original_child_acquisition.cpp','build_original_child_acquisition.py','PendingAcquisition.hpp','PendingNativeOperations.hpp','PendingNativeOperations.cpp','TaskControlSupervisor.hpp','ContinuousDeadline.hpp','debugger_caller.entitlements']]+[Path('tests/original_child_acquisition.cpp'),Path('tests/pending_acquisition.cpp')]
    pins=[{'path':str(p),'sha256':sha(ROOT/p)}for p in files]
    compiler=command(['xcrun','--find','clang++']).stdout.strip();sdk=command(['xcrun','--show-sdk-path']).stdout.strip()
    flags=['-std=c++17','-arch','arm64','-O0','-g','-Wall','-Wextra','-Wpedantic','-Werror','-Wno-deprecated-declarations','-isysroot',sdk]
    artifacts=[]
    for name,extra in [('plain',[]),('asan-ubsan',['-fsanitize=address,undefined','-fno-omit-frame-pointer']),('tsan',['-fsanitize=thread','-fno-omit-frame-pointer'])]:
        binary=out/('test-'+name);regression=out/('pending-regression-'+name)
        command([compiler,*flags,*extra,'tests/original_child_acquisition.cpp','-o',str(binary)])
        p=command([str(binary)]);rows=[json.loads(l)for l in p.stdout.splitlines()];assert len(rows)==17 and all(r['result']=='PASS'for r in rows)and not p.stderr
        command([compiler,*flags,*extra,'tests/pending_acquisition.cpp',str(SOURCE/'NativeTaskControl.cpp'),'-o',str(regression)])
        p=command([str(regression)]);reg=[json.loads(l)for l in p.stdout.splitlines()];assert len(reg)==21 and not p.stderr
        artifacts.append({'kind':name,'tests':rows,'regressions':reg,'test_binary':str(binary),'sha256':sha(binary),'regression':str(regression),'regression_sha256':sha(regression)})
    ae_sha=sha(AE);target={'path':str(AE),'sha256':ae_sha,'uuid':command(['xcrun','dwarfdump','--uuid',str(AE)]).stdout,'signature':command(['codesign','-d','--verbose=4',str(AE)]).stderr,'entitlements':command(['codesign','-d','--entitlements','-',str(AE)]).stdout}
    binary=out/'aehl-original-child-acquisition'
    command([compiler,*flags,'-DAEHL_ACQUIRE_AE_PATH='+json.dumps(str(AE)),'-DAEHL_ACQUIRE_AE_SHA='+json.dumps(ae_sha),str(SOURCE/'original_child_acquisition.cpp'),'-framework','Security','-framework','CoreFoundation','-o',str(binary)])
    # Signing is confined to fresh owned output; never touch AE or older candidates.
    command(['codesign','--force','--sign','-','--options','runtime','--timestamp=none','--identifier','com.ios3kov.aehl.original-child-acquisition','--entitlements',str(ROOT/SOURCE/'debugger_caller.entitlements'),str(binary)])
    command(['codesign','--verify','--strict',str(binary)])
    signed=command(['codesign','-d','--entitlements','-','--xml',str(binary)]).stdout
    ent=plistlib.loads(signed.encode());assert set(ent)=={'com.apple.security.cs.debugger'}and type(ent['com.apple.security.cs.debugger'])is bool and ent['com.apple.security.cs.debugger']
    own=command([str(binary),'--self-entitlement']);assert 'SELF_DEBUGGER_TRUE' in own.stdout and 'SELF_CDHASH' in own.stdout and not own.stderr
    for args in [[],['--pid','1'],['--authorize'],['--launch'],['--original-child-trial','extra']]:command([str(binary),*args],(64,))
    verify();assert sha(AE)==ae_sha
    for p in pins:assert sha(ROOT/p['path'])==p['sha256']
    receipt={'schema':1,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'baseline':command(['git','rev-parse','HEAD']).stdout.strip(),'source_pins':pins,'preserved_pins':preserved,'compiler':compiler,'compiler_version':command([compiler,'--version']).stdout,'SDK':sdk,'flags':flags,'OS':platform.platform(),'artifacts':artifacts,'candidate':{'path':str(binary),'sha256':sha(binary),'uuid':command(['xcrun','dwarfdump','--uuid',str(binary)]).stdout,'signature':command(['codesign','-d','--verbose=4',str(binary)]).stderr,'self_receipt':own.stdout,'entitlements':ent},'target':target,'native_acquisition':'NOT_RUN','AE_launch':'NOT_RUN','observer_AE_allowed':False,'approval_consumed':False,'tests':51,'regressions':63}
    (out/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':'PASS_PREPARATION','receipt':str(out/'build-receipt.json')}),flush=True)
if __name__=='__main__':main()
