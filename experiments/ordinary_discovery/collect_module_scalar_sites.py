#!/usr/bin/env python3
"""File-verified scalar observation candidates, NOT a live capture admission."""
import json
import os
from pathlib import Path
import sys
import tempfile

import collect_resource_search_abi as abi

sys.path.insert(0, str(abi.ROOT))
from experiments.startup_trace.image import Image

# Stops are BEFORE the listed instruction. An after-load/store candidate alone
# cannot prove execution of its predecessor or uninterrupted memory history.
SITES = (
    ('routine-allocation-call', 'PLUG', 0x724c, 'ce280094', ('x0', 'x19')),
    ('routine-allocation-return', 'PLUG', 0x7250, 'f40300aa', ('x0', 'x19')),
    ('routine-constructor-call', 'PLUG', 0x72d4, '57170094', ('x0', 'x1', 'x2', 'x19', 'x20')),
    ('routine-constructor-thunk', 'PLUG', 0xd030, '52ffff17', ('x0', 'x1', 'x2')),
    ('routine-constructor-return', 'PLUG', 0x72d8, '16008052', ('x19', 'x20')),
    ('routine-owner-call', 'PLUG', 0x72e4, '9bffff97', ('x0', 'x1', 'x19', 'x20')),
    ('routine-owner-return', 'PLUG', 0x72e8, 'f41b40f9', ('x19', 'x20')),
    ('provider-unwrapped', 'PLUG', 0xce80, '970000b4', ('x19', 'x24', 'x23')),
    ('provider-query-call', 'PLUG', 0xceb4, '00013fd6', ('x19', 'x0', 'x8')),
    ('provider-query-return', 'PLUG', 0xceb8, '7f7e05a9', ('x19', 'x0', 'x24', 'x23')),
    ('provider-store-before', 'PLUG', 0xcebc, '602600f9', ('x19', 'x0')),
    ('provider-store-after', 'PLUG', 0xcec0, 'a00100b4', ('x19', 'x0')),
    ('provider-owner-before', 'PLUG', 0xcec4, '785e05a9', ('x19', 'x24', 'x23')),
    ('provider-owner-after', 'PLUG', 0xcec8, '7f820139', ('x19', 'x24', 'x23')),
    ('routine-pair-load-before', 'FLT', 0x5e278, '292040a9', ('x0', 'x1')),
    ('routine-pair-load-after', 'FLT', 0x5e27c, '880000b4', ('x0', 'x9', 'x8')),
    ('routine-store-before', 'FLT', 0x5e290, '09200ca9', ('x0', 'x9', 'x8')),
    ('routine-store-after', 'FLT', 0x5e294, '730200b4', ('x0', 'x9', 'x8')),
    ('provider-load-before', 'PLUG', 0x10bb8, '602640f9', ('x19',)),
    ('provider-load-after', 'PLUG', 0x10bbc, '400b00b4', ('x19', 'x0')),
    ('routine-target-call', 'PLUG', 0x10bd0, '00013fd6', ('x19', 'x0', 'x8')),
    ('routine-target-return-store', 'PLUG', 0x10bd4, '600600f9', ('x19', 'x0')),
    ('routine-entry-store-after', 'PLUG', 0x10bd8, '200700b4', ('x19', 'x0')),
    ('bundle-resolver-call', 'ASLFoundation', 0x24674, '34130094', ('x19', 'x0', 'x1')),
    ('bundle-resolver-return', 'ASLFoundation', 0x24678, 'f30300aa', ('x19', 'x0')),
)


def project(label, registers):
    """Restrict an already supplied scalar snapshot; no target reads or joins."""
    rows = [row for row in SITES if row[0] == label]
    abi.require(len(rows) == 1 and type(registers) is dict, 'unknown site/snapshot')
    wanted = rows[0][4]
    abi.require(set(registers) == set(wanted), 'register scope differs')
    abi.require(all(type(v) is int and 0 <= v < 2**64 for v in registers.values()),
                'register is not an unsigned scalar')
    return dict(site=label, registers=dict(registers), status='UNATTRIBUTED_SNAPSHOT',
                lineage='UNKNOWN', object_generation='UNKNOWN')


def collect():
    source = abi.source_identity()
    abi.profile_agrees()
    images = {}
    for name in sorted({row[1] for row in SITES}):
        path, pin = abi.INPUTS[name]
        abi.validate_input(path, pin)
        images[name] = Image(path)
        abi.require(images[name].sha256 == pin, 'image changed before site review')
    records = []
    for label, image, address, word, registers in SITES:
        abi.require(images[image].bytes(address).hex() == word, 'site word differs: ' + label)
        records.append(dict(label=label, image=image, address=hex(address), word=word,
                            registers=list(registers), observation='BEFORE_INSTRUCTION',
                            target_data_reads=0, field_borrow='NOT_ADMITTED'))
    for name in images:
        abi.validate_input(*abi.INPUTS[name])
    abi.require(abi.source_identity() == source, 'source changed during review')
    parent = abi.ROOT / 'build-ae-hot-loader'
    parent.mkdir(mode=0o700, exist_ok=True)
    abi.require(not parent.is_symlink() and parent.stat().st_uid == os.getuid(), 'unsafe output parent')
    folder = Path(tempfile.mkdtemp(prefix='module-scalar-sites-', dir=parent))
    os.chmod(folder, 0o700)
    record = dict(schema='AEHL-MODULE-SCALAR-SITES-1', source_commit=source,
                  status='PASS_FILE_BYTES_ONLY', live_admission='BLOCKED',
                  images={n: dict(path=str(im.path), uuid=im.uuid, sha256=im.sha256)
                          for n, im in images.items()}, sites=records,
                  missing=['preselection scalar capture admission', 'executed edge pairing',
                           'creation/destruction and link mutation coverage',
                           'independent live own module witness', 'writer and genuine SDK lookup'])
    abi.write_exclusive(folder / 'sites.json', json.dumps(record, indent=2) + '\n')
    return folder


if __name__ == '__main__':
    try:
        print(collect())
    except (OSError, ValueError) as exc:
        sys.exit('BLOCKED: ' + str(exc))
