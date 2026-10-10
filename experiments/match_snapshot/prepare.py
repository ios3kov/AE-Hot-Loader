#!/usr/bin/env python3
"""Pinned file-only capture manifest. Never loads Adobe code or launches AE."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[2]
APP = Path('/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents')
INPUTS = {
    'AEGP': (APP/'Required/AEGPDriver.plugin/Contents/MacOS/AEGPDriver',
             '3d7a4a24505bb06d19509da4bacf963cf5e0b2b647a0791cbfdeccf6f496e778'),
    'FLT': (APP/'Frameworks/FLT.dylib',
            '227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256'),
}


def require(okay, reason):
    if not okay:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Image:
    def __init__(self, path, pin=None):
        self.path = path
        raw = path.read_bytes()
        self.digest = sha(raw)
        require(pin is None or pin == self.digest, 'file identity differs')
        offset, extent = 0, len(raw)
        if raw[:4] == bytes.fromhex('cafebabe'):
            count = struct.unpack_from('>I', raw, 4)[0]
            require(0 < count <= 16 and 8+count*20 <= len(raw), 'fat table')
            arches = [struct.unpack_from('>IIIII', raw, 8+20*i) for i in range(count)]
            selected = [x for x in arches if x[0] == 0x100000c]
            require(len(selected) == 1, 'arm64 slice ambiguity')
            _, _, offset, extent, _ = selected[0]
        require(offset+extent <= len(raw), 'slice extent')
        self.data = raw[offset:offset+extent]
        self.slice_offset = offset
        magic, self.cpu, self.subtype, _, count, size, _, _ = struct.unpack_from('<8I', self.data)
        require(magic == 0xfeedfacf and self.cpu == 0x100000c and
                0 < count <= 256 and size <= 65536 and 32+size <= extent, 'Mach-O header')
        self.commands, self.segments, self.sections = [], [], []
        self.libraries = []
        cursor = 32
        for _ in range(count):
            cmd, length = struct.unpack_from('<II', self.data, cursor)
            require(length >= 8 and length % 8 == 0 and cursor+length <= 32+size, 'command bounds')
            self.commands.append((cmd, cursor, length))
            if cmd == 0x1b:
                require(length == 24, 'UUID size')
                self.uuid = str(uuid.UUID(bytes=self.data[cursor+8:cursor+24]))
            elif cmd == 0x19:
                name, vm, vs, fo, fs, maximum, initial, n, flags = struct.unpack_from('<16sQQQQIIII', self.data, cursor+8)
                require(length == 72+n*80 and fo+fs <= extent, 'segment bounds')
                self.segments.append(dict(name=name.rstrip(b'\0').decode(), vm=vm,
                                          size=vs, fileoff=fo, filesize=fs,
                                          initial=initial, maximum=maximum, flags=flags))
                for j in range(n):
                    sec, seg, address, nbytes, fileoff, align, ro, nr, sf, r1, r2, r3 = struct.unpack_from('<16s16sQQIIIIIIII', self.data, cursor+72+80*j)
                    self.sections.append(dict(name=sec.rstrip(b'\0').decode(), segment=seg.rstrip(b'\0').decode(),
                                              address=address, size=nbytes, fileoff=fileoff, flags=sf,
                                              relocation_count=nr))
            elif cmd in (0xc, 0x80000018, 0x8000001f, 0x80000023):
                nameoff = struct.unpack_from('<I', self.data, cursor+8)[0]
                require(24 <= nameoff < length, 'dylib name')
                self.libraries.append(self.data[cursor+nameoff:cursor+length].split(b'\0')[0].decode())
            cursor += length
        require(cursor == 32+size, 'command completion')
        self.header_extent = cursor

    def bytes(self, address, extent):
        matches = [s for s in self.segments if s['vm'] <= address and address+extent <= s['vm']+s['filesize']]
        require(len(matches) == 1, 'file-backed extent')
        segment = matches[0]
        begin = segment['fileoff']+address-segment['vm']
        return self.data[begin:begin+extent]

    def export(self, name):
        rows = [x for x in self.commands if x[0] == 0x80000033]
        require(len(rows) == 1, 'exports command')
        off, size = struct.unpack_from('<II', self.data, rows[0][1]+8)
        require(off+size <= len(self.data), 'export trie bounds')
        trie = self.data[off:off+size]
        def uleb(at):
            value = 0
            for shift in range(0, 64, 7):
                require(at < len(trie), 'ULEB bounds')
                byte = trie[at]; at += 1
                require(shift < 63 or byte <= 1, 'ULEB overflow')
                value |= (byte & 127) << shift
                if byte < 128:
                    return value, at
            raise ValueError('ULEB length')
        suffix, node, seen = name.encode(), 0, set()
        while True:
            require(node not in seen and node < len(trie), 'trie cycle')
            seen.add(node)
            size, start = uleb(node)
            require(start+size < len(trie), 'trie terminal bounds')
            if not suffix:
                require(size > 0, 'missing export')
                flags, at = uleb(start)
                require(flags == 0, 'non-regular, weak, resolver or reexport')
                address, at = uleb(at)
                require(at == start+size, 'extra export payload')
                return dict(symbol=name, flags=flags, address=address,
                            trie_fileoff=off, terminal_offset=start,
                            terminal_raw=trie[start:start+size].hex())
            cursor = start+size
            children = trie[cursor]; cursor += 1
            matches = []
            for _ in range(children):
                end = trie.find(b'\0', cursor)
                require(end >= cursor and end-cursor <= 1024, 'edge bounds')
                edge = trie[cursor:end]; cursor = end+1
                child, cursor = uleb(cursor)
                require(edge, 'empty edge')
                if suffix.startswith(edge):
                    matches.append((suffix[len(edge):], child))
            require(len(matches) == 1, 'export edge ambiguity')
            suffix, node = matches[0]


def manifest(images):
    ranges = []
    personalities = set()
    def add(label, image, address, extent, kind='immutable-file-comparison'):
        require(0 < extent <= 16384, 'range budget')
        raw = images[image].bytes(address, extent)
        require(len(raw) == extent, 'range copy extent')
        ranges.append(dict(label=label, image=image, offset=address, extent=extent,
                           kind=kind, expected_hex=None if kind == 'runtime-slot' else raw.hex(),
                           file_word_hex=raw.hex() if kind == 'runtime-slot' else None))
    for label, image, begin, end in (
        ('Match', 'AEGP', 0x42554, 0x42660), ('FLT-stub', 'AEGP', 0x98c40, 0x98c4c),
        ('count-stub', 'AEGP', 0x98c10, 0x98c1c),
        ('InqPFInfo', 'FLT', 0xf674, 0xfae0), ('checker', 'FLT', 0x97ecc, 0x9839c),
        ('GetInstance', 'FLT', 0x458c, 0x4598), ('reader', 'FLT', 0x4b9c, 0x4c4c),
        ('reader-LSDA', 'FLT', 0xa74e4, 0xa7504), ('info-LSDA', 'FLT', 0xa8624, 0xa8680),
        ('checker-LSDA', 'FLT', 0xb6a94, 0xb6ae4)):
        add(label, image, begin, end-begin)
    add('FLT-import-slot', 'AEGP', 0xb4500, 8, 'runtime-slot')
    add('count-import-slot', 'AEGP', 0xb44e0, 8, 'runtime-slot')
    # Capture only the compact-unwind lookup records needed for these functions.
    for image, functions in [('AEGP', [0x42554]), ('FLT', [0xf674, 0x97ecc, 0x4b9c])]:
        im = images[image]
        sec = next(s for s in im.sections if s['name'] == '__unwind_info')
        base = sec['address']; data = im.bytes(base, sec['size'])
        version, co, cn, po, pn, io, count = struct.unpack_from('<7I', data)
        require(version == 1 and count > 1 and io+count*12 <= len(data), 'unwind index')
        add(image+'-unwind-header', image, base, 28)
        first = [struct.unpack_from('<III', data, io+i*12) for i in range(count)]
        for f in functions:
            ix = next(i for i in range(count-1) if first[i][0] <= f < first[i+1][0])
            lo, pageoff, lsdaoff = first[ix]; high, _, lsdaend = first[ix+1]
            require(pageoff+8 <= len(data), 'unwind page')
            kind = struct.unpack_from('<I', data, pageoff)[0]
            entryoff, n = struct.unpack_from('<HH', data, pageoff+4)
            add(f'{image}-{f:x}-level1', image, base+io+ix*12, 24)
            if kind == 3:
                eo, en = struct.unpack_from('<HH', data, pageoff+8)
                require(pageoff+entryoff+4*n <= len(data), 'compressed entries')
                entries = [struct.unpack_from('<I', data, pageoff+entryoff+4*j)[0] for j in range(n)]
                starts = [lo+(word & 0xffffff) for word in entries]
                j = max(j for j, a in enumerate(starts) if a <= f)
                encidx = entries[j] >> 24
                encpos = co+encidx*4 if encidx < cn else pageoff+eo+(encidx-cn)*4
                require(encidx < cn+en and encpos+4 <= len(data), 'encoding bounds')
                add(f'{image}-{f:x}-page', image, base+pageoff, 12)
                add(f'{image}-{f:x}-entry', image, base+pageoff+entryoff+j*4, 4)
                add(f'{image}-{f:x}-encoding', image, base+encpos, 4)
                encoding = struct.unpack_from('<I', data, encpos)[0]
            elif kind == 2:
                require(pageoff+entryoff+8*n <= len(data), 'regular entries')
                entries = [struct.unpack_from('<II', data, pageoff+entryoff+j*8) for j in range(n)]
                j = max(j for j, (a, _) in enumerate(entries) if a <= f)
                starts = [a for a, _ in entries]; encoding = entries[j][1]
                add(f'{image}-{f:x}-page', image, base+pageoff, 8)
                add(f'{image}-{f:x}-entry', image, base+pageoff+entryoff+j*8, 8)
            else:
                raise ValueError('unsupported unwind page')
            require(starts[j] == f and (j+1 == n or f < starts[j+1]), 'unwind function boundary')
            if encoding & 0x40000000:
                require(lsdaoff <= lsdaend <= len(data) and (lsdaend-lsdaoff) % 8 == 0, 'LSDA index bounds')
                pairs = [(at, struct.unpack_from('<II', data, at)) for at in range(lsdaoff, lsdaend, 8)]
                selected = [(at, row) for at, row in pairs if row[0] == f]
                require(len(selected) == 1, 'LSDA function association')
                at, row = selected[0]
                add(f'{image}-{f:x}-LSDA-index', image, base+at, 8)
            pi = (encoding >> 28) & 3
            if pi:
                require(pi <= pn and po+pi*4 <= len(data), 'personality index')
                add(f'{image}-{f:x}-personality', image, base+po+(pi-1)*4, 4)
                reference = struct.unpack_from('<I', data, po+(pi-1)*4)[0]
                personalities.add((image, reference))
    require(personalities == {('FLT', 0xcd578)}, 'personality reference differs')
    section = next(s for s in images['FLT'].sections if
                   s['address'] <= 0xcd578 and 0xcd580 <= s['address']+s['size'])
    require(section['segment'] == '__DATA_CONST' and section['name'] == '__got' and
            section['flags'] & 0xff == 6, 'personality slot section')
    add('personality-import-slot', 'FLT', 0xcd578, 8, 'runtime-slot')
    require(sum(r['extent'] for r in ranges) <= 32768, 'episode snapshot budget')
    return ranges


def write_header(images, ranges, destination):
    """Only the offline builder calls this; no runtime file parsing or image load."""
    identities = [(name, images[name].digest, images[name].uuid) for name in ('AEGP', 'FLT')]
    digest = sha(json.dumps([identities, ranges], sort_keys=True).encode())
    quoted = lambda value: json.dumps(value, ensure_ascii=True)
    lines = ['#pragma once', '#include "Episode.hpp"', 'namespace match_snapshot { namespace pinned {',
             'static constexpr const char* digest = '+quoted(digest)+';',
             'static constexpr ImageDefinition images[] = {']
    for name, anchor, offset in [('AEGP', 'GPMain_AEGPDriver', 0x7fcc),
                                 ('FLT', '_Z13FLT_InqPFInfosPK13FLT_FCSeqSpecP10FLT_PFInfo', 0xf674)]:
        im = images[name]
        lines.append('{'+','.join([quoted(str(im.path)), quoted(anchor), str(offset),
                                  quoted(im.uuid.replace('-', '')), str(im.header_extent)])+'},')
    lines += ['};', 'static constexpr RangeDefinition ranges[] = {']
    for r in ranges:
        lines.append('{'+','.join([quoted(r['label']), str(('AEGP', 'FLT').index(r['image'])),
                                  str(r['offset']), str(r['extent']),
                                  'nullptr' if r['expected_hex'] is None else quoted(r['expected_hex'])])+'},')
    lines += ['};', '} }', '']
    destination.write_text('\n'.join(lines))
    return digest


def main():
    images = {name: Image(path, pin) for name, (path, pin) in INPUTS.items()}
    require(all(im.subtype == 0 for im in images.values()), 'native arm64 subtype')
    export = images['FLT'].export('__Z13FLT_InqPFInfosPK13FLT_FCSeqSpecP10FLT_PFInfo')
    require(export['address'] == 0xf674, 'FLT export target')
    count_export = images['FLT'].export('__Z12FLT_InqNumPFPsb')
    require(count_export['address'] == 0xfe30, 'count export target')
    for stub, expected in ((0x98c40, 0xb4500), (0x98c10, 0xb44e0)):
        adrp, load, branch = struct.unpack('<III', images['AEGP'].bytes(stub, 12))
        require(adrp & 0x9f00001f == 0x90000010 and load & 0xffc003ff == 0xf9400210 and
                branch == 0xd61f0200, 'stub opcode profile')
        immediate = ((adrp >> 5) & 0x7ffff) << 2 | ((adrp >> 29) & 3)
        if immediate & (1 << 20):
            immediate -= 1 << 21
        slot = (stub & ~0xfff) + (immediate << 12) + ((load >> 10) & 0xfff)*8
        require(slot == expected, 'stub slot differs')
    ranges = manifest(images)
    dyld = Image(Path('/usr/lib/dyld'))
    source = next(row for row in dyld.commands if row[0] == 0x2a)
    version = struct.unpack_from('<Q', dyld.data, source[1]+8)[0]
    out = Path(tempfile.mkdtemp(prefix='match-snapshot-preparation-', dir=ROOT/'build-ae-hot-loader'))
    identity = {name: dict(path=str(im.path), sha256=im.digest, uuid=im.uuid,
                          cpu=im.cpu, subtype=im.subtype, header_extent=im.header_extent,
                          slice_fileoff=im.slice_offset, segments=im.segments,
                          function_variant_commands=[hex(c) for c, _, _ in im.commands if c in (0x37, 0x38)],
                          interpose_sections=[s for s in im.sections if 'interpose' in s['name']],
                          section_relocations=sum(s['relocation_count'] for s in im.sections))
                for name, im in images.items()}
    record = dict(schema='AEHL-MATCH-SNAPSHOT-PREP-1',
                  baseline=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  dirty=subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip() != '',
                  source_sha256={str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
                                 (Path(__file__).resolve(), Path(__file__).with_name('ReadSelf.hpp'),
                                  ROOT/'tests/match_snapshot_self.cpp', ROOT/'tests/test_match_snapshot_files.py')},
                  images=identity, flt_export=export, count_export=count_export, ranges=ranges,
                  expected_bindings=[dict(image='AEGP', slot=0xb4500, target_image='FLT', target_offset=0xf674),
                                     dict(image='AEGP', slot=0xb44e0, target_image='FLT', target_offset=0xfe30)],
                  total_bytes=sum(r['extent'] for r in ranges),
                  disk_dyld=dict(path=str(dyld.path), sha256=dyld.digest, uuid=dyld.uuid,
                                 cpu=dyld.cpu, subtype=dyld.subtype, source_version_raw=version,
                                 source_major=version >> 40),
                  runtime_dyld='NOT_CAPTURED', installed_source_correspondence='UNKNOWN',
                  capture_claim='UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE',
                  continuous_code_binding_stability='EXPLICIT_PREMISE_NOT_ESTABLISHED', AE='NOT_RUN')
    (out/'manifest.json').write_text(json.dumps(record, indent=2)+'\n')
    require(all(Image(path, pin).digest == images[name].digest for name, (path, pin) in INPUTS.items()), 'inputs changed')
    print(out)


if __name__ == '__main__':
    main()
