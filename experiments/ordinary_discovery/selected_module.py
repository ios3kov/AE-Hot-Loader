"""Pin one owned embedded fixture for read-only SDK inspection. No host or loader."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re
import struct
from xml.parsers.expat import ExpatError

from build_registration_pair import pipl
from run_no_scan_directory_probe import no_links, private_directory, read, require
from verify_scoped_fixture import verify


def _unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate manifest field')
    return result


def _resource(data, expected):
    # Match only the single, unnamed PiPL 16000 emitted by Rez for this fixture.
    # Verify the map and reference too. A matching substring can be unreachable.
    header = struct.pack('>IIII', 256, 260 + len(expected), 4 + len(expected), 50)
    reference = struct.pack('>HHH4sHHHHI', 28, 50, 0, b'PiPL', 0, 10, 16000, 0xffff, 0)
    require(data[:256] == header.ljust(256, b'\0') and
            data[256:-50] == struct.pack('>I', len(expected)) + expected and
            data[-50:-34] == header and data[-26:-4] == reference, 'wrong PiPL or resource map')


def inspect(manifest: Path, owned_base: Path, expected_sha256: str, selected: Path,
            match: str, bundle_version: str, effect_version: int) -> dict:
    """The caller pins a trusted manifest digest separately from the selected bundle."""
    require(manifest.is_absolute() and manifest.parent.parent == owned_base and
            manifest.resolve(strict=True) == manifest, 'noncanonical manifest path')
    raw = read(manifest, 1024 * 1024)
    require(hashlib.sha256(raw).hexdigest() == expected_sha256, 'manifest pin mismatch')
    spec = json.loads(raw, object_pairs_hook=_unique)
    require(isinstance(spec, dict) and isinstance(spec.get('run_id'), str) and
            isinstance(spec.get('commit'), str) and spec.get('source_state') == '' and
            isinstance(spec.get('probes'), list) and len(spec['probes']) == 1 and
            isinstance(spec['probes'][0], dict), 'invalid fixture identity')
    run = spec['run_id']
    require(re.fullmatch('[0-9a-f]{12}', run), 'invalid run ID')
    stem = 'AEHLPairEmbedded' + run
    name = 'AEHL Embedded ' + run
    probe = spec['probes'][0]
    root = manifest.parent / 'scan-root'
    require(match == 'AEHL.Embedded.' + run == probe.get('match') and probe.get('name') == name
            and bundle_version == '1' and type(effect_version) is int and effect_version == 0x8001,
            'wrong embedded identity or version')
    require(selected == root / (stem + '.plugin') and selected.parent == root and
            probe.get('bundle') == 'scan-root/' + selected.name, 'wrong selected bundle')
    private_directory(manifest.parent)
    private_directory(root)
    require(set(root.iterdir()) == {selected}, 'expected one bundle in the owned root')
    no_links(selected)
    files = {'Contents/Info.plist', 'Contents/MacOS/' + stem,
             'Contents/Resources/' + stem + '.rsrc', 'Contents/_CodeSignature/CodeResources'}
    require(isinstance(probe.get('files'), dict) and set(probe['files']) == files,
            'unexpected manifest inventory')
    # Reject extra directories before the existing fixture verifier traverses them.
    directories = {parent for f in files for parent in Path(f).parents}
    for folder in directories:
        no_links(selected / folder)
        children = {p for p in directories | set(map(Path, files)) if p.parent == folder and p != folder}
        require(set((selected / folder).iterdir()) == {selected / p for p in children}, 'unexpected entry')
    payload = {}
    for key in files:
        data = read(selected / key, 16 * 1024 * 1024)
        require(data and hashlib.sha256(data).hexdigest() == probe['files'][key], 'file pin mismatch')
        payload[key] = data
    try:
        info = plistlib.loads(payload['Contents/Info.plist'])
    except (plistlib.InvalidFileException, ExpatError) as exc:
        raise ValueError('invalid Info.plist') from exc
    expected = dict(CFBundleExecutable=stem, CFBundleName=name, CFBundleVersion=bundle_version,
                    CFBundleIdentifier='com.os3kov.AEHotLoader.Pair.Embedded' + run,
                    CFBundlePackageType='eFKT', CFBundleSignature='FXTC')
    require(isinstance(info, dict) and all(info.get(k) == v for k, v in expected.items())
            and plistlib.dumps(info) == payload['Contents/Info.plist'], 'bundle identity mismatch')
    # build_registration_pair.pipl encodes eVER=0x8001. No effect code is run.
    expected_pipl = pipl(name, match)
    version = b'8BIMeVER' + struct.pack('>III', 0, 4, effect_version)
    require(expected_pipl.count(version) == 1 and
            hashlib.sha256(expected_pipl).hexdigest() == probe.get('pipl_sha256'), 'wrong PiPL pin')
    _resource(payload['Contents/Resources/' + stem + '.rsrc'], expected_pipl)
    record = verify(manifest, owned_base)
    require(record['manifest_sha256'] == expected_sha256 and record['files'] == probe['files'],
            'selection changed during inspection')
    return dict(record, status='IDENTITY_VERIFIED', selected=str(selected),
                bundle_version=bundle_version, effect_version=effect_version,
                queue='UNKNOWN', operation_allowed=False)


def header(record):
    """Emit immutable inputs for SelectedModule.hpp, with no activation credentials."""
    def quote(value):
        return json.dumps(value, ensure_ascii=False)

    fields = [record['build_id'], record['source_commit'], '', '', record['scan_root'],
              Path(record['selected']).name, '', record['match']]
    files = ',\n'.join('{' + quote(k) + ',' + quote(v) + '}' for k, v in sorted(record['files'].items()))
    return ('#pragma once\n#include "SelectedModule.hpp"\nstatic const scoped::Config selected_config {\n' +
            ',\n'.join(map(quote, fields)) + ',\n{' + files + '}};\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--owned-base', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--selected', required=True, type=Path)
    parser.add_argument('--match', required=True)
    parser.add_argument('--bundle-version', required=True)
    parser.add_argument('--effect-version', required=True, type=lambda value: int(value, 0))
    parser.add_argument('--header', action='store_true', help='print C++ inputs instead of JSON')
    args = parser.parse_args()
    try:
        result = inspect(args.manifest, args.owned_base, args.sha256, args.selected, args.match,
                         args.bundle_version, args.effect_version)
    except (ValueError, OSError, plistlib.InvalidFileException) as error:
        parser.exit(1, 'Selection refused: ' + str(error) + '\n')
    print(header(result) if args.header else json.dumps(result, indent=2))
