#!/usr/bin/env python3
"""Separate preparation: fake syscall tests, real continuous clock, fresh signing.
No native acquisition, real Mach right cleanup, child, debugger, AE or system UI.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import plistlib
import random
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
S = Path('experiments/ordinary_discovery')
SOURCES = [S / name for name in ('PendingNativeOperations.hpp', 'PendingNativeOperations.cpp',
    'ContinuousDeadline.hpp', 'PendingStateJournal.hpp', 'pending_native_preparation.cpp',
    'build_pending_native_preparation.py', 'PendingAcquisition.hpp', 'TaskControlSupervisor.hpp',
    'debugger_caller.entitlements')]
SOURCES += [Path('tests/pending_native_preparation.cpp'), Path('docs/research/real_pending_retention_policy.json')]
KEY = 'com.apple.security.cs.debugger'

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> int:
    output = Path(tempfile.mkdtemp(prefix='pending-native-', dir=ROOT / 'build-ae-hot-loader'))
    compiler_temp = output / 'compiler-temp'
    compiler_temp.mkdir()
    print(json.dumps({'output': str(output)}), flush=True)
    commands = []
    def command(args, expected=(0,), input_text=None, extra_env=None):
        env = {'PATH': '/usr/bin:/bin', 'TMPDIR': str(compiler_temp)}
        if extra_env:
            env.update(extra_env)
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                                timeout=90, input=input_text, env=env)
        commands.append({'argv': args, 'returncode': result.returncode,
                         'stdout': result.stdout, 'stderr': result.stderr})
        (output / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
        if result.returncode not in expected:
            raise RuntimeError(f'command failed; evidence: {output}')
        return result
    if command(['/usr/bin/uname', '-m']).stdout.strip() != 'arm64':
        raise RuntimeError('BLOCKED: selected native preparation requires arm64')
    baseline = command(['git', 'rev-parse', 'HEAD']).stdout.strip()
    compiler = command(['xcrun', '--find', 'clang++']).stdout.strip()
    sdk = Path(command(['xcrun', '--show-sdk-path']).stdout.strip())
    version = command([compiler, '--version']).stdout
    pins = [{'path': str(p), 'sha256': digest(ROOT / p)} for p in SOURCES]
    (output / 'source-pins.json').write_text(json.dumps(pins, indent=2)+'\n')
    policy = json.loads((ROOT / 'docs/research/real_pending_retention_policy.json').read_text())
    assert policy['status'] == 'ADOPTED_FOR_ONE_DIAGNOSTIC_EPISODE'
    assert policy['AE_allowed'] is False and policy['native_acquisition_allowed'] is False
    prior_path = Path('docs/research/native_child_fixture_review.json')
    prior_bytes = (ROOT / prior_path).read_bytes()
    prior_committed = command(['git', 'show', f'{baseline}:{prior_path}']).stdout.encode()
    if prior_bytes != prior_committed:
        raise RuntimeError('prior native fixture review changed')
    prior = json.loads(prior_bytes)
    protected = list(prior['preserved_pins'])
    protected += prior['source_pins'] + prior['artifacts']
    protected += [{'path': str(prior_path), 'sha256': hashlib.sha256(prior_bytes).hexdigest()},
                  {'path': prior['build_receipt'], 'sha256': prior['build_receipt_sha256']}]
    # Keep one pin per path; no prior source, binary or receipt is rebuilt here.
    protected = list({str((ROOT / row['path']).resolve()): row for row in protected}.values())
    for row in protected:
        if digest(ROOT / row['path']) != row['sha256']:
            raise RuntimeError('protected anchor changed: ' + row['path'])
    flags = ['-std=c++17', '-arch', 'arm64', '-O0', '-g', '-Wall', '-Wextra',
             '-Wpedantic', '-Werror', '-isysroot', str(sdk)]
    provider = str(S / 'PendingNativeOperations.cpp')
    rng = random.Random(492)
    maximum = (1 << 64) - 1
    vectors = [(100, 100, 125, 3), (0, maximum, 1, 2), (maximum, 1, 1, 1),
               (0, maximum, (1 << 32)-1, (1 << 32)-1), (1, 0, 1, 1),
               (1, 1, 0, 1), (1, 1, 1, 0), (0, 1, 1, (1 << 32)-1)]
    vectors += [(rng.randrange(maximum+1), rng.randrange(maximum+1),
                 rng.randrange(1, 1 << 32), rng.randrange(1, 1 << 32)) for _ in range(1000)]
    expected = []
    for now, ns, numer, denom in vectors:
        ticks = (ns * denom + numer - 1) // numer if numer and denom and ns else 0
        ok = bool(ticks and ticks <= maximum and now + ticks <= maximum)
        expected.append({'ok': ok, 'deadline': now + ticks if ok else 777})
    vector_text = ''.join(' '.join(map(str, row))+'\n' for row in vectors)
    (output / 'clock-vectors.json').write_text(json.dumps({'inputs': vectors, 'expected': expected}, indent=2)+'\n')
    artifacts = []
    for kind, extra in (('plain', []), ('asan-ubsan', ['-fsanitize=address,undefined', '-fno-omit-frame-pointer']),
                        ('tsan', ['-fsanitize=thread', '-fno-omit-frame-pointer'])):
        binary = output / ('pending-native-tests-' + kind)
        command([compiler, *flags, *extra, 'tests/pending_native_preparation.cpp', provider, '-o', str(binary)])
        folder = output / kind
        folder.mkdir()
        test = command([str(binary), str(folder)])
        tests = [json.loads(line) for line in test.stdout.splitlines()]
        assert len(tests) == 15 and all(row['result'] == 'PASS' for row in tests)
        if test.stderr:
            raise RuntimeError('test diagnostics require review')
        actual_vectors = command([str(binary), '--vectors'], input_text=vector_text)
        if actual_vectors.stderr or [json.loads(line) for line in actual_vectors.stdout.splitlines()] != expected:
            raise RuntimeError('independent clock oracle mismatch or diagnostic')
        journals = []
        for path in sorted(folder.glob('*.jsonl')):
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            assert [row['sequence'] for row in rows] == list(range(1, len(rows)+1))
            assert all(row['AE_allowed'] is False and row['closure'] != 'CLOSED' for row in rows)
            assert all(row['deadline_ticks'] == rows[0]['deadline_ticks'] for row in rows)
            journals.append({'path': str(path), 'sha256': digest(path), 'rows': rows})
        assert len(journals) == 4
        late = next(j for j in journals if j['path'].endswith('/late.jsonl'))['rows']
        assert len(late) == 2 and not late[0]['accounted'] and late[0]['expired']
        assert late[1]['joined'] and late[1]['reference'] == 2 and late[1]['reap_prerequisite']
        assert [r['action'] for r in late[1]['receipts']] == [0, 5]
        unknown = next(j for j in journals if j['path'].endswith('/unknown.jsonl'))['rows']
        assert unknown[0]['reference'] == 3 and not unknown[0]['reap_prerequisite']
        assert unknown[0]['closure'] == 'CLOSURE_UNKNOWN'
        artifacts.append({'kind': kind, 'path': str(binary), 'sha256': digest(binary),
                          'uuid': command(['xcrun', 'dwarfdump', '--uuid', str(binary)]).stdout,
                          'tests': tests, 'independent_clock_vectors': len(vectors), 'journals': journals})
    helper = output / 'pending-native-linker-control'
    command([compiler, *flags, str(S / 'pending_native_preparation.cpp'), provider,
             '-framework', 'Security', '-framework', 'CoreFoundation', '-o', str(helper)])
    absent = json.loads(command([str(helper), '--self-entitlement'], expected=(2,)).stdout)
    assert absent['debugger_entitlement'] == 'ABSENT' and absent['error_code'] == 0
    signed = output / 'aehl-pending-native-preparation'
    shutil.copy2(helper, signed)
    command(['/usr/bin/codesign', '--force', '--sign', '-', '--options', 'runtime', '--timestamp=none',
             '--identifier', 'com.ios3kov.aehl.pending-native-preparation',
             '--entitlements', str(S / 'debugger_caller.entitlements'), str(signed)])
    command(['/usr/bin/codesign', '--verify', '--strict', str(signed)])
    signature = command(['/usr/bin/codesign', '-d', '--verbose=4', str(signed)]).stderr
    embedded = plistlib.loads(command(['/usr/bin/codesign', '-d', '--entitlements', '-', '--xml', str(signed)]).stdout.encode())
    assert set(embedded) == {KEY} and type(embedded[KEY]) is bool and embedded[KEY] is True
    assert 'adhoc' in signature and 'runtime' in signature
    pinned_binary = digest(signed)
    own = json.loads(command([str(signed), '--self-entitlement']).stdout)
    assert own['debugger_entitlement'] == 'BOOLEAN_TRUE' and own['error_code'] == 0 and own['eligibility'] == 'UNKNOWN'
    description = json.loads(command([str(signed), '--describe']).stdout)
    assert not description['AE_allowed'] and description['native_acquisition'] == 'NOT_RUN'
    clock = json.loads(command([str(signed), '--clock-receipt']).stdout)
    ticks = (clock['duration_ns'] * clock['denom'] + clock['numer']-1) // clock['numer']
    assert clock['deadline_ticks'] == clock['sample_ticks'] + ticks and clock['after_ticks'] >= clock['sample_ticks']
    refusal = [[], ['--pid', '101'], ['--launch', 'After Effects'], ['--acquire'],
               ['--authorize'], ['--dispose', '42'], ['--describe', '--live']]
    for args in refusal:
        denied = command([str(signed), *args], expected=(64,))
        assert json.loads(denied.stderr)['status'] == 'BLOCKED_BEFORE_LAUNCH'
    with_env = json.loads(command([str(signed), '--describe'], extra_env={
        'AEHL_RUNTIME_ALLOWED': '1', 'AEHL_TASK_CONTROL_ADMITTED': '1'}).stdout)
    assert with_env == description and digest(signed) == pinned_binary
    imports = command(['xcrun', 'nm', '-u', str(signed)]).stdout
    assert '_task_terminate' not in imports and '_ptrace' not in imports
    for row in protected:
        assert digest(ROOT / row['path']) == row['sha256']
    assert pins == [{'path': str(p), 'sha256': digest(ROOT / p)} for p in SOURCES]
    headers = [sdk / 'usr/include' / h for h in ('mach/mach_time.h', 'mach/mach_port.h', 'mach/mach_init.h')]
    headers += [sdk / 'System/Library/Frameworks/Security.framework/Headers/SecTask.h']
    receipt = {'schema': 1, 'timestamp_utc': datetime.now(timezone.utc).isoformat(),
        'baseline': baseline, 'scope': 'PREPARATION_ONLY_REAL_API_PROVIDER_INERT',
        'source_pins': pins, 'protected_pins': protected, 'artifacts': artifacts,
        'compiler': compiler, 'compiler_version': version, 'flags': flags, 'sdk': str(sdk),
        'SDK_headers': [{'path': str(p), 'sha256': digest(p)} for p in headers],
        'signed_helper': {'path': str(signed), 'sha256': pinned_binary, 'signature': signature,
            'embedded_entitlements': embedded, 'self_receipt': own, 'missing_control': absent,
            'description': description, 'clock_receipt': clock, 'CLI_refusals': len(refusal),
            'environment_cannot_enable_native': True, 'imports': imports,
            'uuid': command(['xcrun', 'dwarfdump', '--uuid', str(signed)]).stdout},
        'native_acquisition': 'NOT_RUN', 'native_reference_cleanup': 'NOT_RUN', 'authorization': 'NOT_RUN',
        'child_lifecycle': 'NOT_RUN_NO_NEW_CHILD_FIXTURE', 'real_clock_read': 'PASS',
        'real_pending_retention_policy': 'ADOPTED_ONE_EPISODE', 'AE_allowed': False,
        'runtime_allowed': False, 'approval_consumed': False}
    (output / 'build-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps({'status': 'PASS_PENDING_NATIVE_PREPARATION', 'cases_per_build': 15,
                      'clock_vectors_per_build': len(vectors), 'builds': 3, 'receipt': str(output / 'build-receipt.json')}))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
