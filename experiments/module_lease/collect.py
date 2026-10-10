#!/usr/bin/env python3
"""File-only Adobe export review + owned dlopen controls. Never loads Adobe code."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROVIDER = Path('/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Required/AEGPDriver.plugin/Contents/MacOS/AEGPDriver')
PIN = '3d7a4a24505bb06d19509da4bacf963cf5e0b2b647a0791cbfdeccf6f496e778'
UUID = 'a1e61d1111e031e580fc1a594c5d1f31'


def require(okay, reason):
    if not okay:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(args, folder, leaf):
    result = subprocess.run(args, capture_output=True, timeout=30)
    (folder / (leaf + '.stdout')).write_bytes(result.stdout)
    (folder / (leaf + '.stderr')).write_bytes(result.stderr)
    require(result.returncode == 0, leaf + ' failed')
    return result.stdout.decode('utf-8', 'strict')


def provider_profile(data):
    require(sha(data) == PIN, 'provider file differs')
    # Select arm64 from the pinned universal file; offsets below are slice-relative.
    if data[:4] == b'\xca\xfe\xba\xbe':
        count = struct.unpack_from('>I', data, 4)[0]
        require(0 < count <= 16 and 8 + count*20 <= len(data), 'fat table')
        slices = []
        for i in range(count):
            cpu, subtype, start, size, align = struct.unpack_from('>IIIII', data, 8+i*20)
            require(start + size <= len(data), 'fat slice')
            if cpu == 0x100000c:
                slices.append(data[start:start+size])
        require(len(slices) == 1, 'arm64 slice ambiguity')
        data = slices[0]
    require(len(data) >= 32, 'header extent')
    magic, cpu, subtype, kind, ncmds, size, flags, reserved = struct.unpack_from('<8I', data)
    require(magic == 0xfeedfacf and cpu == 0x100000c and 0 < ncmds <= 256 and
            size <= 65536 and 32 + size <= len(data), 'arm64 commands')
    cursor, end, exports, uid, segments = 32, 32+size, [], [], []
    for _ in range(ncmds):
        require(cursor+8 <= end, 'command header')
        cmd, length = struct.unpack_from('<II', data, cursor)
        require(length >= 8 and length % 8 == 0 and cursor+length <= end, 'command extent')
        if cmd == 0x1b:
            require(length == 24, 'UUID extent')
            uid.append(data[cursor+8:cursor+24].hex())
        elif cmd == 0x19:
            require(length >= 72, 'segment extent')
            name, vm, vmsize, off, filesz, maxprot, initprot, sections, segflags = struct.unpack_from('<16sQQQQIIII', data, cursor+8)
            require(length == 72 + sections*80 and off+filesz <= len(data), 'segment sections')
            segments.append(dict(name=name.rstrip(b'\0').decode('ascii'), vmaddr=vm,
                                 vmsize=vmsize, fileoff=off, filesize=filesz, initprot=initprot))
        elif cmd == 0x80000022:
            require(length == 48, 'dyld info extent')
            exports.append(struct.unpack_from('<II', data, cursor+40))
        elif cmd == 0x80000033:
            require(length == 16, 'exports extent')
            exports.append(struct.unpack_from('<II', data, cursor+8))
        cursor += length
    require(cursor == end and uid == [UUID] and len(exports) == 1, 'profile identity')
    off, length = exports[0]
    require(length > 0 and off+length <= len(data), 'trie extent')
    trie = data[off:off+length]

    def uleb(pos):
        result = 0
        for shift in range(0, 70, 7):
            require(pos < len(trie), 'truncated uleb')
            byte = trie[pos]; pos += 1
            require(shift < 63 or byte <= 1, 'uleb overflow')
            result |= (byte & 127) << shift
            if byte < 128:
                return result, pos
        raise ValueError('uleb length')

    target, pos, seen = b'_GPMain_AEGPDriver', 0, set()
    while True:
        require(pos not in seen and pos < len(trie), 'trie cycle/bounds')
        seen.add(pos)
        terminal, p = uleb(pos)
        require(p+terminal < len(trie), 'terminal bounds')
        if not target:
            require(terminal > 0, 'not exported')
            export_flags, q = uleb(p)
            address, q = uleb(q)
            require(export_flags == 0 and q == p+terminal and address == 0x7fcc,
                    'anchor is resolver/reexport/weak/unsupported')
            break
        p += terminal
        children = trie[p]; p += 1
        matches = []
        for _ in range(children):
            z = trie.find(b'\0', p)
            require(z != -1 and z-p <= 1024, 'edge string')
            edge = trie[p:z]; p = z+1
            child, p = uleb(p)
            require(edge, 'empty edge')
            if target.startswith(edge):
                matches.append((target[len(edge):], child))
        require(len(matches) == 1, 'anchor edge ambiguity')
        target, pos = matches[0]
    headers = [s for s in segments if s['fileoff'] == 0 and s['filesize'] >= end and s['initprot'] & 1]
    require(len(headers) == 1, 'header segment')
    return dict(sha256=PIN, file_uuid_hex=UUID, architecture='arm64', ncmds=ncmds,
                sizeofcmds=size, header_extent=end, header_segment=headers[0],
                symbol='GPMain_AEGPDriver', export_flags=export_flags, export_offset=address,
                declared_executable_segments=[s for s in segments if s['initprot'] & 4],
                loaded_uuid='UNKNOWN', handle_binding='NOT_RUN')


def main():
    require(os.uname().sysname == 'Darwin' and os.uname().machine == 'arm64', 'profile')
    parent = ROOT / 'build-ae-hot-loader'
    require(parent.is_dir() and not parent.is_symlink(), 'output parent')
    folder = Path(tempfile.mkdtemp(prefix='module-lease-', dir=parent))
    os.chmod(folder, 0o700)
    sources = [Path(__file__), Path(__file__).with_name('Lease.hpp'),
               Path(__file__).with_name('fixture.cpp'), Path(__file__).with_name('control.cpp'),
               Path(__file__).with_name('Metadata.hpp'), ROOT/'tests/module_lease_metadata.cpp']
    hashes = {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources}
    profile = provider_profile(PROVIDER.read_bytes())
    (folder/'provider-profile.json').write_text(json.dumps(profile, indent=2)+'\n')
    run(['xcrun','dyld_info','-arch','arm64','-exports',str(PROVIDER)],folder,'provider-exports')
    sdk = Path(run(['xcrun','--show-sdk-path'],folder,'sdk').strip())
    header_names = ['dlfcn.h','mach-o/loader.h','mach-o/dyld.h']
    header_hashes = {n:sha((sdk/'usr/include'/n).read_bytes()) for n in header_names}
    common = ['xcrun','clang++','-std=c++17','-arch','arm64','-Wall','-Wextra','-Werror']
    image = folder/'owned-image.dylib'
    control = folder/'owned-control'
    run(common+['-dynamiclib','-fvisibility=hidden',str(sources[2]),'-o',str(image)],folder,'build-image')
    run(common+[str(sources[3]),'-o',str(control)],folder,'build-control')
    # A missing fresh path, and the existing but not yet loaded owned image, both refuse.
    require(not (folder/'missing.dylib').exists(), 'absent control path exists')
    for i, path in enumerate([folder/'missing.dylib',image]):
        result = run([str(control),'absent',str(path)],folder,'absent-'+str(i))
        require(result == 'ABSENT_REFUSED\n', 'unexpected absent output')
    expected = ['IMAGE_INIT','INITIAL_RELEASED','LEASE_STILL_VALID','IMAGE_FINI',
                'LEASE_RELEASED','POST_CLOSE_NOLOAD_REFUSED']
    for i in range(2):
        result = run([str(control),'retain',str(image)],folder,'retain-'+str(i))
        require(result.splitlines() == expected, 'initializer/lease/terminator ordering')
    raw = PROVIDER.read_bytes()
    if raw[:4] == b'\xca\xfe\xba\xbe':
        for i in range(struct.unpack_from('>I',raw,4)[0]):
            cpu,subtype,off,size,align = struct.unpack_from('>IIIII',raw,8+i*20)
            if cpu == 0x100000c:
                raw = raw[off:off+size]; break
    (folder/'provider-header.bin').write_bytes(raw[:profile['header_extent']])
    metadata_test=folder/'metadata-test'
    run(common+['-fsanitize=address,undefined',str(sources[5]),'-o',str(metadata_test)],folder,'build-metadata')
    require(run([str(metadata_test),str(folder/'provider-header.bin')],folder,'metadata') ==
            'PASS_METADATA_FILE_5_REFUSALS\n','metadata controls')
    require(profile == provider_profile(PROVIDER.read_bytes()), 'provider changed')
    require(hashes == {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources}, 'sources changed')
    record = dict(schema='AEHL-MODULE-LEASE-CONTROL-1',
                  baseline=run(['git','-C',str(ROOT),'rev-parse','HEAD'],folder,'head').strip(),
                  source_hashes=hashes, sdk=str(sdk), header_hashes=header_hashes,
                  os=run(['/usr/bin/sw_vers'],folder,'os'),
                  kernel=os.uname().release, provider=profile,
                  image_sha256=sha(image.read_bytes()), control_sha256=sha(control.read_bytes()),
                  checks={'export_kind':'PASS_FILE_ONLY', 'absent_NOLOAD':'PASS_OWNED',
                          'lease_retains_and_balances':'PASS_OWNED', 'post_close_refusal':'PASS_OWNED',
                          'missing_symbol_closed_handle':'PASS_OWNED', 'metadata_parser':'PASS_FILE_5_REFUSALS', 'AE_lease_lookup':'NOT_RUN'},
                  scope='Own fixture only; Adobe file metadata only; no AE launch, attach, module load or private call',
                  review='Runtime UUID, AE handle binding and metadata lifetime are not certified by this fixture')
    (folder/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
    print(folder)


if __name__ == '__main__':
    main()
