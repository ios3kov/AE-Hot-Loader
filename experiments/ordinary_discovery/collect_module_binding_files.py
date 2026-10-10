#!/usr/bin/env python3
"""Pinned, file-only routine/provider/module review; never launches or attaches."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

import collect_resource_search_abi as abi

# Complete symbol-bounded bodies of the reviewed images, not a live ABI profile.
WINDOWS = (
    ('path-ctor', 'PLUG', 0xc9b4, 0xcc9c),
    ('provider-ctor', 'PLUG', 0xcd78, 0xd030),
    ('handle-ctor', 'PLUG', 0xd034, 0xd3f8),
    ('routine-entry', 'PLUG', 0x10b98, 0x10dac),
    ('load-routine', 'PLUG', 0x1087c, 0x10b98),
    ('plugin-load', 'PluginSupport', 0x4c440, 0x4c55c),
    ('plugin-entry', 'PluginSupport', 0x4c568, 0x4c71c),
    ('module-load', 'ASLFoundation', 0x23b18, 0x23e4c),
    ('module-create', 'ASLFoundation', 0x241d0, 0x24310),
    ('module-proc', 'ASLFoundation', 0x24594, 0x24aa4),
)


def collect():
    abi.require(sys.platform == 'darwin', 'macOS file inspection required')
    source = abi.source_identity()
    abi.profile_agrees()
    names = {row[1] for row in WINDOWS}
    observed = {name: abi.validate_input(*abi.INPUTS[name]) for name in names}
    parent = abi.ROOT / 'build-ae-hot-loader'
    parent.mkdir(mode=0o700, exist_ok=True)
    abi.require(not parent.is_symlink() and parent.is_dir() and
                parent.stat().st_uid == os.getuid(), 'unsafe output parent')
    folder = Path(tempfile.mkdtemp(prefix='module-binding-files-', dir=parent))
    os.chmod(folder, 0o700)
    records = []
    for label, image, start, end in WINDOWS:
        path = abi.INPUTS[image][0]
        script = abi.lldb_script(path, start, end)
        script_path = folder / (label + '.lldb')
        abi.write_exclusive(script_path, script)
        raw, errors = abi.run_tool(
            ['/usr/bin/lldb', '--no-lldbinit', '--batch', '--source', str(script_path)])
        abi.write_exclusive(folder / (label + '.txt'), raw)
        abi.write_exclusive(folder / (label + '.stderr'), errors)
        # A symbol such as std::runtime_error::runtime_error is not a diagnostic.
        abi.require(not re.search(r'^\s*error:', raw + '\n' + errors, re.M | re.I),
                    'LLDB inspection error')
        count = abi.validate_disassembly(raw, start, end)
        records.append(dict(label=label, image=image, start=hex(start), end=hex(end),
                            instructions=count, output_sha256=hashlib.sha256(raw.encode()).hexdigest()))
    for name in names:
        abi.require(abi.validate_input(*abi.INPUTS[name]) == observed[name],
                    'input changed during collection')
    abi.require(abi.source_identity() == source, 'source changed during collection')
    manifest = dict(schema='AEHL-MODULE-BINDING-FILES-1', source_commit=source,
                    scope='FILE_ONLY; no launch, attach, target call or live memory',
                    inputs={n: dict(path=str(abi.INPUTS[n][0]), sha256=observed[n])
                            for n in sorted(names)}, records=records,
                    live_owner_selector='UNKNOWN', late_registration='NOT_RUN')
    abi.write_exclusive(folder / 'manifest.json', json.dumps(manifest, indent=2) + '\n')
    return folder


if __name__ == '__main__':
    try:
        print(collect())
    except (ValueError, OSError, TimeoutError) as exc:
        sys.exit('BLOCKED: ' + str(exc))
