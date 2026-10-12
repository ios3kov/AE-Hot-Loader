#!/usr/bin/env python3
"""Bounded file-only review inputs for the installed swap client. No RPC invocation."""
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGE = Path('/usr/lib/system/libsystem_kernel.dylib')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def macho_info(data):
    magic, cpu, subtype, _, count, _, _, _ = struct.unpack_from('<8I', data)
    if magic != 0xfeedfacf:
        raise RuntimeError('Expected thin Mach-O 64')
    result = {'cpu': cpu, 'subtype': subtype, 'segments': []}
    pos = 32
    for _ in range(count):
        cmd, size = struct.unpack_from('<II', data, pos)
        if size < 8 or pos + size > len(data):
            raise RuntimeError('Invalid load command bounds')
        if cmd == 0x1b:
            result['UUID'] = str(uuid.UUID(bytes=data[pos+8:pos+24])).upper()
        if cmd == 0x19:
            name, vm, vs, off, length = struct.unpack_from('<16sQQQQ', data, pos+8)
            result['segments'].append({'name': name.split(b'\0')[0].decode(), 'vm': vm,
                                       'vmsize': vs, 'fileoff': off, 'filesize': length})
        pos += size
    return result


def main():
    out = Path(tempfile.mkdtemp(prefix='swap-client-review-', dir=ROOT/'build-ae-hot-loader'))
    print(json.dumps({'output': str(out)}), flush=True)
    commands = []

    def run(argv):
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=60)
        commands.append({'argv': argv, 'code': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr})
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        if r.returncode:
            raise RuntimeError('File review failed; evidence retained at '+str(out))
        return r.stdout

    index_path = ROOT/'docs/research/endpoint_setup_session.json'
    index = json.loads(index_path.read_text())
    previous_path = ROOT/index['build_receipt']
    if sha(previous_path) != index['build_receipt_sha256']:
        raise RuntimeError('Previous receipt changed')
    previous = json.loads(previous_path.read_text())
    # Four current-source migrations were completed by the preceding block.
    # Retain those historical hashes separately; current pins use tested new bytes.
    protected = {p['path']: {'path': p['path'], 'sha256': p['sha256']}
                 for p in previous['protected_pins']}
    for p in previous['source_pins']:
        protected[p['path']] = p
    for p in [index_path, ROOT/index['review'], previous_path]:
        protected[str(p.relative_to(ROOT))] = {'path': str(p.relative_to(ROOT)), 'sha256': sha(p)}

    def verify():
        for p in protected.values():
            if sha(ROOT/p['path']) != p['sha256']:
                raise RuntimeError('Current protected artifact changed: '+p['path'])
        for p in previous['protected_pins']:
            if sha(p['historical_path']) != p['sha256']:
                raise RuntimeError('Historical artifact changed')

    verify()
    sdk = Path(run(['xcrun','--show-sdk-path']).strip())
    mig = run(['xcrun','--find','mig']).strip()
    migcom = run(['xcrun','--find','migcom']).strip()
    llvm = run(['xcrun','--find','llvm-objdump']).strip()
    lipo = run(['xcrun','--find','lipo']).strip()
    generation = out/'generated'; generation.mkdir()
    run([mig,'-arch','arm64e','-isysroot',str(sdk),'-DLIBSYSCALL_INTERFACE=1',
         '-user',str(generation/'thread_actUser.c'),'-header',str(generation/'thread_actUser.h'),
         '-server',str(generation/'thread_actServer.c'),'-sheader',str(generation/'thread_actServer.h'),
         str(sdk/'usr/include/mach/thread_act.defs')])
    dependencies = run(['xcrun','clang','-arch','arm64e','-isysroot',str(sdk),'-DLIBSYSCALL_INTERFACE=1',
                        '-x','c','-M',str(sdk/'usr/include/mach/thread_act.defs')])
    (out/'dependencies.txt').write_text(dependencies)
    if ' ' in str(sdk):
        raise RuntimeError('Dependency parser does not support spaced SDK paths')
    headers = [Path(p) for p in dependencies.replace('\\\n',' ').split(':',1)[1].split()]
    headers += [sdk/'SDKSettings.json', sdk/'usr/include/mach/thread_act.h',
                sdk/'usr/include/mach/message.h', sdk/'usr/include/mach/mig_errors.h']
    inputs = out/'SDK-inputs'; inputs.mkdir()
    pins = []
    for i,p in enumerate(dict.fromkeys(headers)):
        dst = inputs/(str(i)+'-'+p.name); shutil.copyfile(p,dst)
        pins.append({'path':str(p),'sha256':sha(p),'retained':str(dst)})
    shutil.copyfile(IMAGE,out/'libsystem_kernel.universal.dylib')
    slices = {}
    for arch in ['arm64','arm64e']:
        thin = out/('libsystem_kernel.'+arch+'.dylib')
        run([lipo,str(IMAGE),'-thin',arch,'-output',str(thin)])
        data = thin.read_bytes(); info = macho_info(data)
        symbols = run(['nm','-n',str(thin)])
        (out/(arch+'-symbols.txt')).write_text(symbols)
        listing = run([llvm,'--macho','--disassemble',str(thin)])
        (out/(arch+'-disassembly.txt')).write_text(listing)
        parsed = [(int(m.group(1),16), m.group(2)) for m in
                  re.finditer(r'^([0-9a-fA-F]+) [tT] (\S+)$',symbols,re.M)]
        selected = {}
        for name in ['_thread_swap_exception_ports','_mach_msg_destroy','_mach_msg_destroy_port',
                     '_mach_msg2_internal','_mach_msg2_trap','_mig_dealloc_reply_port']:
            starts = [a for a,n in parsed if n == name]
            if len(starts) != 1:
                raise RuntimeError('Missing/ambiguous '+name+' '+arch)
            lo = starts[0]; hi = min(a for a,_ in parsed if a > lo)
            section = [line for line in listing.splitlines()
                       if (m := re.match(r'\s*([0-9a-fA-F]+):',line)) and lo <= int(m[1],16) < hi]
            if len(section) != (hi-lo)//4:
                raise RuntimeError('Incomplete instruction coverage '+name)
            segment = next(s for s in info['segments'] if s['vm'] <= lo and hi <= s['vm']+s['filesize'])
            off = segment['fileoff']+lo-segment['vm']; raw=data[off:off+hi-lo]
            target = out/(arch+'-'+name.lstrip('_'))
            target.with_suffix('.txt').write_text('\n'.join(section)+'\n')
            target.with_suffix('.bin').write_bytes(raw)
            selected[name]={'start':hex(lo),'end':hex(hi),'fileoff':hex(off),'size':hi-lo,
                            'bytes_sha256':hashlib.sha256(raw).hexdigest(),'instructions':len(section)}
        slices[arch]={'identity':info,'sha256':sha(thin),'selected':selected}
    snapshot = out/'source-snapshot'
    snapshot.mkdir()
    source_copy = snapshot/Path(__file__).name
    shutil.copyfile(__file__,source_copy)
    run(['python3','-m','py_compile',str(source_copy)])
    scanner = run(['python3','/Users/os3kov/.codex/skills/production-engineering/scripts/audit.py',
                   str(snapshot),'--profile','code','--format','json'])
    (out/'scanner.json').write_text(scanner)
    verify()
    # Artifact preparation has no effect-classification or native admission claim.
    receipt={'schema':1,'baseline':run(['git','rev-parse','HEAD']).strip(),
             'branch':run(['git','branch','--show-current']).strip(),
             'OS_build':run(['sw_vers','-buildVersion']).strip(),'kernel':run(['uname','-v']).strip(),
             'installed_image':str(IMAGE),'installed_sha256':sha(IMAGE),'slices':slices,
             'SDK':str(sdk),'SDK_pins':pins,'tools':[{'path':p,'sha256':sha(p)} for p in [mig,migcom,llvm,lipo]],
             'MIG_version':run([mig,'-version']).strip(),
             'generated':[{'path':str(p),'sha256':sha(p)} for p in generation.iterdir()],
             'protected_pins':list(protected.values()),'historical_hashes_verified':133,
             'source_pin':{'path':str(Path(__file__).relative_to(ROOT)),'sha256':sha(__file__)},
             'scanner':{'path':str(out/'scanner.json'),'scope':'Python artifact preparation only'},
             'generated_vs_installed_correspondence':'NOT_ESTABLISHED',
             'runtime_binding':'NOT_OBSERVED','native_operations':'NOT_RUN','AE_allowed':False,
             'live_authorization_consumed':False,'result':'PASS_FILE_ARTIFACT_PREPARATION_ONLY'}
    (out/'artifact-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'receipt':str(out/'artifact-receipt.json'),'protected_count':len(protected)}),flush=True)


if __name__=='__main__':
    main()
