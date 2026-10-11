#!/usr/bin/env python3
"""Targeted combined-boundary checks; no native child/Mach/AE/debugger trial."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[2]
SOURCE = ['experiments/ordinary_discovery/' + x for x in (
    'AsyncStateJournal.hpp','SessionOwner.hpp','SessionChannels.hpp','session_owner_preparation.cpp',
    'build_session_owner_integration.py','PendingAcquisition.hpp','PendingNativeOperations.hpp',
    'PendingNativeOperations.cpp','ContinuousDeadline.hpp','PendingStateJournal.hpp','TaskControlSupervisor.hpp')]
SOURCE += ['tests/session_owner_integration.cpp']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=Path(tempfile.mkdtemp(prefix='session-owner-',dir=ROOT/'build-ae-hot-loader'))
    print(json.dumps({'output':str(out)}),flush=True)
    tmp=out/'compiler-temp';tmp.mkdir();commands=[]
    def command(argv, expected=(0,), extra=None):
        env={'PATH':'/usr/bin:/bin','TMPDIR':str(tmp)}
        if extra: env.update(extra)
        run=subprocess.run(argv,cwd=ROOT,env=env,text=True,capture_output=True,timeout=90)
        commands.append({'argv':argv,'returncode':run.returncode,'stdout':run.stdout,'stderr':run.stderr})
        (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
        if run.returncode not in expected: raise RuntimeError('command failure; retained: '+str(out))
        return run
    baseline=command(['git','rev-parse','HEAD']).stdout.strip()
    prior_path=ROOT/'docs/research/real_pending_preparation_review.json'
    prior=json.loads(prior_path.read_text()); protected=list(prior['preserved_pins'])+prior['source_pins']+prior['artifacts']
    protected += [{'path':prior['signed_helper']['path'],'sha256':prior['signed_helper']['sha256']},
        {'path':prior['build_receipt'],'sha256':prior['build_receipt_sha256']},
        {'path':str(prior_path),'sha256':sha(prior_path)}]
    for name in ('docs/C1_REAL_PENDING_PREPARATION_2026-10-11.md','docs/research/real_pending_retention_policy.json'):
        protected.append({'path':name,'sha256':hashlib.sha256(command(['git','show',baseline+':'+name]).stdout.encode()).hexdigest()})
    protected=list({str((ROOT/x['path']).resolve()):x for x in protected}.values())
    for row in protected:
        if sha(ROOT/row['path'])!=row['sha256']:raise RuntimeError('protected pin changed: '+row['path'])
    pins=[{'path':p,'sha256':sha(ROOT/p)} for p in SOURCE]
    (out/'source-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
    compiler=command(['xcrun','--find','clang++']).stdout.strip();sdk=command(['xcrun','--show-sdk-path']).stdout.strip()
    version=command([compiler,'--version']).stdout
    flags=['-std=c++17','-arch','arm64','-O0','-g','-Wall','-Wextra','-Wpedantic','-Werror','-isysroot',sdk]
    artifacts=[]
    provider='experiments/ordinary_discovery/PendingNativeOperations.cpp'
    for kind,extra in [('plain',[]),('asan-ubsan',['-fsanitize=address,undefined','-fno-omit-frame-pointer']),('tsan',['-fsanitize=thread','-fno-omit-frame-pointer'])]:
        binary=out/('session-owner-tests-'+kind);folder=out/kind;folder.mkdir()
        command([compiler,*flags,*extra,'tests/session_owner_integration.cpp',provider,'-o',str(binary)])
        run=command([str(binary),str(folder)])
        cases=[json.loads(x) for x in run.stdout.splitlines()]
        assert len(cases)==18 and all(x['result']=='PASS' and x['native_child']=='NOT_RUN' for x in cases)
        if run.stderr:raise RuntimeError('diagnostics require review: '+str(out))
        path=folder/'session.jsonl';rows=[json.loads(x) for x in path.read_text().splitlines()]
        assert rows and [x['sequence'] for x in rows]==list(range(1,len(rows)+1))
        assert all(x['episode']==9 and x['pid']==101 and x['birth']==7 and x['deadline_ticks']==1000 and not x['AE_allowed'] for x in rows)
        assert rows[-1]['joined'] and rows[-1]['reap_prerequisite'] and rows[-1]['closure']=='READY_FOR_SEPARATE_FINAL_WAIT'
        partial=folder/'partial-write.txt';assert partial.read_bytes()==b'cut'
        artifacts.append({'partial_write':{'path':str(partial),'sha256':sha(partial),'size':3},'kind':kind,'path':str(binary),'sha256':sha(binary),'uuid':command(['xcrun','dwarfdump','--uuid',str(binary)]).stdout,
            'cases':cases,'journal':{'path':str(path),'sha256':sha(path),'rows':rows},'diagnostics':'EMPTY'})
    helper=out/'session-owner-preparation'
    command([compiler,*flags,'experiments/ordinary_discovery/session_owner_preparation.cpp',provider,'-o',str(helper)])
    description=json.loads(command([str(helper),'--describe']).stdout)
    assert description['AE_allowed'] is False and description['approval_consumed'] is False
    for args in ([],['--launch'],['--pid','101'],['--acquire'],['--describe','--live']):
        denied=command([str(helper),*args],expected=(64,));assert json.loads(denied.stderr)['status']=='BLOCKED_BEFORE_LAUNCH'
    env=json.loads(command([str(helper),'--describe'],extra={'AEHL_RUNTIME_ALLOWED':'1','AEHL_TASK_CONTROL_ADMITTED':'1'}).stdout)
    assert env==description
    imports=command(['xcrun','nm','-u',str(helper)]).stdout
    assert '_task_terminate' not in imports and '_posix_spawn' not in imports and '_waitpid' not in imports
    for row in pins+protected:assert sha(ROOT/row['path'])==row['sha256']
    receipt={'schema':1,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'baseline':baseline,'compiler':compiler,'compiler_version':version,'SDK':sdk,'flags':flags,
        'source_pins':pins,'preserved_pins':protected,'artifacts':artifacts,'helper':{'path':str(helper),'sha256':sha(helper),'description':description,'imports':imports,'CLI_refusals':5},
        'AE_allowed':False,'native_acquisition':'NOT_RUN_NOT_ADMITTED','native_child':'NOT_RUN_INJECTED_RECORDS_ONLY','approval_consumed':False}
    (out/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':'PASS_SESSION_OWNER_PREPARATION','cases_per_build':18,'builds':3,'receipt':str(out/'build-receipt.json')}))
    return 0
if __name__=='__main__':raise SystemExit(main())
