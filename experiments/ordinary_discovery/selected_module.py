"""Pin one owned fixture. Only --executable runs getters from a private copy of the 7666 marker."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re
import struct
import subprocess
import tempfile
from xml.parsers.expat import ExpatError

from build_registration_pair import pipl
from run_no_scan_directory_probe import no_links, private_directory, read, require
from verify_scoped_fixture import verify


# The accepted step 3 kit. Never infer these pins from a candidate or allow a
# freshly rebuilt marker to inherit the original render evidence.
_MARKER_RUN = '7666fbbb5bc649d4bf87db9f53b8a738'
_MARKER_COMMIT = '29a037f123d62e91a382f337b24fe689bfb9a298'
_MARKER_MANIFEST = '74fb2117983fbcaeace2e4aa72444656347139eef8d6fd0bf36f94ab7098dbd7'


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


def _manifest(manifest, owned_base, expected_sha256):
    require(manifest.is_absolute() and manifest.parent.parent == owned_base and
            manifest.resolve(strict=True) == manifest, 'noncanonical manifest path')
    private_directory(manifest.parent)
    raw = read(manifest, 1024 * 1024)
    require(hashlib.sha256(raw).hexdigest() == expected_sha256, 'manifest pin mismatch')
    return json.loads(raw, object_pairs_hook=_unique)


def inspect(manifest: Path, owned_base: Path, expected_sha256: str, selected: Path,
            match: str, bundle_version: str, effect_version: int) -> dict:
    """The caller pins a trusted manifest digest separately from the selected bundle."""
    spec = _manifest(manifest, owned_base, expected_sha256)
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
    _bundle(selected, probe.get('files'), name, 'com.os3kov.AEHotLoader.Pair.Embedded' + run,
            pipl(name, match), probe.get('pipl_sha256'), effect_version)
    record = verify(manifest, owned_base)
    require(record['manifest_sha256'] == expected_sha256 and record['files'] == probe['files'],
            'selection changed during inspection')
    return dict(record, status='IDENTITY_VERIFIED', selected=str(selected),
                bundle_version=bundle_version, effect_version=effect_version,
                queue='UNKNOWN', operation_allowed=False)


def inspect_marker(manifest: Path, owned_base: Path, expected_sha256: str, selected: Path,
                   match: str, bundle_version: str, effect_version: int) -> dict:
    """Inspect a separate one-bundle copy. Never visit the observer or use the kit as a scan root."""
    run = _MARKER_RUN
    stem = 'AEHLMarker' + run[:12]
    build = _MARKER_COMMIT + ':' + run
    root = selected.parent
    require(expected_sha256 == _MARKER_MANIFEST and
            manifest == owned_base / ('startup-calibration-' + run) / 'manifest.json',
            'wrong reference manifest')
    require(root.parent == owned_base and root != manifest.parent and
            selected == root / (stem + '.plugin') and selected.resolve(strict=True) == selected,
            'expected a separate owned marker copy')
    spec = _manifest(manifest, owned_base, expected_sha256)
    require(manifest.stat().st_mode & 0o7777 == 0o600, 'manifest is not private')
    require(spec['schema'] == 'AEHL-STARTUP-CALIBRATION-1' and spec['reference_queue'] is True
            and spec['resource_only_marker'] is False and spec['source']['clean'] is True
            and spec['source']['commit'] == _MARKER_COMMIT and spec['run_id'] == run
            and spec['build_id'] == build, 'wrong reference build')
    marker = spec['bundles'][0]
    resource = spec['resource_pipl_identity']
    require(marker['bundle'] == selected.name and marker['build_id'] == build and
            marker['files']['Contents/MacOS/' + stem] == marker['binary_sha256'] ==
            spec['config']['calibration_marker_sha256'], 'wrong marker binary')
    require(match == 'AEHL.M.' + run[:24] == spec['match_name'] == resource['match'] and
            resource['status'] == 'PASS' and bundle_version == '1' and type(effect_version) is int
            and effect_version == spec['marker_version'] == 0x8001, 'wrong marker identity or version')
    expected_pipl = pipl('AEHL Marker ' + run[:12], match, out_flags=4)
    _bundle(selected, marker['files'], stem, 'com.os3kov.AEHotLoader.Calibration.' + stem,
            expected_pipl, resource['pipl_sha256'], effect_version)
    return dict(status='IDENTITY_VERIFIED', build_id=run, source_commit=_MARKER_COMMIT,
                match=match, scan_root=str(root), manifest_sha256=expected_sha256,
                files=marker['files'], selected=str(selected), bundle_version=bundle_version,
                effect_version=effect_version, queue='UNKNOWN', operation_allowed=False)


def _bundle(selected, pins, name, identifier, expected_pipl, pipl_sha256, effect_version):
    stem = selected.stem
    root = selected.parent
    private_directory(root)
    require(set(root.iterdir()) == {selected}, 'expected one bundle in the owned root')
    no_links(selected)
    files = {'Contents/Info.plist', 'Contents/MacOS/' + stem,
             'Contents/Resources/' + stem + '.rsrc', 'Contents/_CodeSignature/CodeResources'}
    require(isinstance(pins, dict) and set(pins) == files, 'unexpected manifest inventory')
    # Reject extra directories before the existing fixture verifier traverses them.
    directories = {parent for f in files for parent in Path(f).parents}
    for folder in directories:
        no_links(selected / folder)
        children = {p for p in directories | set(map(Path, files)) if p.parent == folder and p != folder}
        require(set((selected / folder).iterdir()) == {selected / p for p in children}, 'unexpected entry')
    payload = {}
    for key in files:
        data = read(selected / key, 16 * 1024 * 1024)
        require(data and hashlib.sha256(data).hexdigest() == pins[key], 'file pin mismatch')
        payload[key] = data
    try:
        info = plistlib.loads(payload['Contents/Info.plist'])
    except (plistlib.InvalidFileException, ExpatError) as exc:
        raise ValueError('invalid Info.plist') from exc
    expected = dict(CFBundleExecutable=stem, CFBundleName=name, CFBundleVersion='1',
                    CFBundleIdentifier=identifier,
                    CFBundlePackageType='eFKT', CFBundleSignature='FXTC')
    require(isinstance(info, dict) and all(info.get(k) == v for k, v in expected.items())
            and plistlib.dumps(info) == payload['Contents/Info.plist'], 'bundle identity mismatch')
    # build_registration_pair.pipl encodes eVER=0x8001. No effect code is run.
    version = b'8BIMeVER' + struct.pack('>III', 0, 4, effect_version)
    require(expected_pipl.count(version) == 1 and
            hashlib.sha256(expected_pipl).hexdigest() == pipl_sha256, 'wrong PiPL pin')
    _resource(payload['Contents/Resources/' + stem + '.rsrc'], expected_pipl)


def agent_selection(root: Path):
    """The validation build accepts only the pinned step 3 marker in a private sibling."""
    base = root.parent
    manifest = base / ('startup-calibration-' + _MARKER_RUN) / 'manifest.json'
    bundle = root / ('AEHLMarker' + _MARKER_RUN[:12] + '.plugin')
    return inspect_marker(manifest, base, _MARKER_MANIFEST, bundle, 'AEHL.M.' + _MARKER_RUN[:24],
                          '1', 0x8001)


def stage_agent_selection(kit: Path, out: Path):
    """Copy only the four pinned files. The observer and launcher never enter the selection."""
    require(kit.is_absolute() and kit == kit.resolve(strict=True)
            and kit.name == 'startup-calibration-' + _MARKER_RUN, 'wrong startup kit')
    private_directory(kit)
    private_directory(kit / 'pair')
    private_directory(out)
    source = kit / 'manifest.json'
    spec = _manifest(source, kit.parent, _MARKER_MANIFEST)
    marker = spec['bundles'][0]
    root = out / 'selected-reference'
    root.mkdir(mode=0o700)
    for relative, digest in marker['files'].items():
        data = read(kit / 'pair' / marker['bundle'] / relative, 64 * 1024)
        require(hashlib.sha256(data).hexdigest() == digest, 'marker source changed')
        target = root / marker['bundle'] / relative
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(data)
        # This copy is data only. Do not grant execute permission.
        target.chmod(0o600)
    return root


def header(record, *, offline=False, agent=False):
    """Emit immutable inputs for SelectedModule.hpp, with no activation credentials."""
    def quote(value):
        return json.dumps(value, ensure_ascii=False)

    fields = [record['build_id'], record['source_commit'], '', '', '' if offline else record['scan_root'],
              Path(record['selected']).name, '', record['match']]
    files = ',\n'.join('{' + quote(k) + ',' + quote(v) + '}' for k, v in sorted(record['files'].items()))
    include = 'SelectedResource.hpp' if offline or agent else 'SelectedModule.hpp'
    return ('#pragma once\n#include "' + include + '"\nstatic const scoped::Config selected_config {\n' +
            ',\n'.join(map(quote, fields)) + ',\n{' + files + '}};\n')


def _executable_copy(record, work):
    """Never load from the user's selection or grant execute permission to agent data."""
    original = Path(record['selected'])
    require(record['build_id'] == _MARKER_RUN and record['manifest_sha256'] == _MARKER_MANIFEST and
            original.name == 'AEHLMarker' + _MARKER_RUN[:12] + '.plugin', 'unexpected executable')
    root = work / 'private'
    root.mkdir(mode=0o700)
    target = root / original.name
    files = list(map(Path, record['files']))
    require(all(not path.is_absolute() and '..' not in path.parts for path in files),
            'unexpected marker file')
    attributes = subprocess.check_output(['/usr/bin/xattr', original, *(original / path for path in files)],
                                         timeout=10)
    require(b'com.apple.quarantine' not in attributes, 'quarantined marker')
    for relative, digest in record['files'].items():
        source = original / relative
        data = read(source, 64 * 1024)
        require(hashlib.sha256(data).hexdigest() == digest, 'marker source changed')
        destination = target / relative
        destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(data)
        destination.chmod(0o500 if relative == 'Contents/MacOS/' + original.stem else 0o400)
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', target], timeout=10, check=True)
    return dict(record, scan_root=str(root))


def stage_bridge_marker(kit: Path, output: Path):
    """Stage the pinned guest outside the installable observer/shell pair."""
    require(kit.is_absolute() and kit.resolve(strict=True) == kit and
            kit.name == 'startup-calibration-' + _MARKER_RUN, 'wrong reference kit')
    private_directory(kit / 'pair')
    private_directory(output)
    spec = _manifest(kit / 'manifest.json', kit.parent, _MARKER_MANIFEST)
    marker = spec['bundles'][0]
    original = kit / 'pair' / marker['bundle']
    no_links(original)
    record = _executable_copy(dict(build_id=_MARKER_RUN, manifest_sha256=_MARKER_MANIFEST,
        source_commit=_MARKER_COMMIT, match=spec['match_name'], selected=str(original),
        files=marker['files']), output)
    guest = Path(record['scan_root']) / original.name
    _bundle(guest, marker['files'], original.stem, 'com.os3kov.AEHotLoader.Calibration.' + original.stem,
            pipl(spec['config']['calibration_name'], spec['match_name'], out_flags=4),
            spec['resource_pipl_identity']['pipl_sha256'], 0x8001)
    record['selected'] = str(guest)
    with (output / 'SelectedReferenceConfig.hpp').open('x', encoding='utf-8') as stream:
        stream.write(header(record, agent=True))
    return (dict(bundle=guest.name, files=marker['files']), spec['seed'],
            dict(calibration_guest_build=spec['build_id'], calibration_guest_match=spec['match_name'],
                 calibration_guest_module=str(guest / 'Contents/MacOS' / guest.stem),
                 calibration_guest_sha256=marker['binary_sha256']))


def snapshot(record, manifest, *, executable=False):
    """Build the isolated reader from trusted inputs. Paths travel as data, never as code."""
    native = Path(__file__).resolve().parents[2] / 'agent/native'
    with tempfile.TemporaryDirectory(prefix='aehl-read-marker-') as directory:
        work = Path(directory).resolve(strict=True)
        if executable:
            record = _executable_copy(record, work)
        inputs = header(record, offline=not executable, agent=executable)
        (work / 'SelectedResourceConfig.hpp').write_text(inputs, encoding='utf-8')
        reader = work / 'read-marker'
        subprocess.run(['/usr/bin/clang++', '-std=c++17', '-arch', 'arm64', '-Wall', '-Wextra', '-Werror',
                        *(['-DAEHL_CHECK_EXECUTABLE=1'] if executable else []),
                        '-I', work, '-I', native, native / 'ReadSelectedResource.cpp', '-o', reader],
                       timeout=45, check=True)
        result = subprocess.run([reader, record['scan_root'], manifest, _MARKER_MANIFEST],
                                timeout=10, check=True, stdout=subprocess.PIPE)
    result = json.loads(result.stdout, object_pairs_hook=_unique)
    stem = Path(record['selected']).stem
    expected = dict(status='LOCAL_SNAPSHOT_READY', registration='NOT_RUN', file_count=4,
                    byte_count=58913, binary_sha256=record['files']['Contents/MacOS/' + stem],
                    resource_sha256=record['files']['Contents/Resources/' + stem + '.rsrc'])
    if executable:
        expected.update(status='LOCAL_EXECUTABLE_RELEASED', readers=2)
    require(result == expected, 'snapshot does not match the reference marker')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--owned-base', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--selected', required=True, type=Path)
    parser.add_argument('--match', required=True)
    parser.add_argument('--bundle-version', required=True)
    parser.add_argument('--effect-version', required=True, type=lambda value: int(value, 0))
    parser.add_argument('--reference-marker', action='store_true', help='require the exact step 3 Dynamic marker')
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--header', action='store_true', help='print C++ inputs instead of JSON')
    output.add_argument('--snapshot', action='store_true', help='read a local marker snapshot without AE')
    output.add_argument('--executable', action='store_true',
                        help='verify ownership of the exact 7666 executable outside AE')
    args = parser.parse_args()
    if (args.snapshot or args.executable) and not args.reference_marker:
        parser.error('--snapshot and --executable require --reference-marker')
    try:
        check = inspect_marker if args.reference_marker else inspect
        result = check(args.manifest, args.owned_base, args.sha256, args.selected, args.match,
                       args.bundle_version, args.effect_version)
        if args.snapshot:
            result['snapshot'] = snapshot(result, args.manifest)
        if args.executable:
            result['executable'] = snapshot(result, args.manifest, executable=True)
    except (ValueError, OSError, plistlib.InvalidFileException, subprocess.SubprocessError) as error:
        parser.exit(1, 'Selection refused: ' + str(error) + '\n')
    print(header(result) if args.header else json.dumps(result, indent=2))
