"""Read only the saved failed MFR run. No host/process checks or kit code execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'tools')]
from agent_build_identity import SELECTED_REFERENCE
from launch import (frame_images, ops, parse_mfr, read, require, selected_files, verify_completion,
                    verify_mfr, verify_owner)


def pinned(path, expected):
    raw = read(path, 16384)
    require(hashlib.sha256(raw).hexdigest() == expected, 'saved evidence digest mismatch')
    return raw


def observations(report, files, archive):
    samples = report['selected_observations']
    times = report['selected_observed_ns']
    first = samples['before_ready']
    require(samples.keys() == times.keys() == {'before_ready', 'after_completed', 'after_render'} and
            all(type(t) is int and t > 0 for t in times.values()) and
            first == samples['after_completed'] == samples['after_render'] and
            first['pid'] == report['pid'] and first['marker_mapping'] == 'NOT_OBSERVED' and
            len(first['files']) == len(files) == 4, 'saved file observations differ')
    seconds, micros = map(int, first['start'].split('.'))
    require(seconds > 0 and 0 <= micros < 1000000, 'invalid process start')
    seen = set()
    for saved, path in zip(first['files'], sorted(files)):
        fd = saved['fd']
        require(type(fd) is int and 0 <= fd < 10**9 and fd not in seen, 'invalid file descriptor')
        seen.add(fd)
        expected = dict(files[path], fd=fd, access='r')
        if archive:
            # The copied files have their own identities. The recorded objects
            # must still agree across all three observations of the original.
            for key in ('device', 'inode', 'ctime_ns'):
                require(type(saved[key]) is int and saved[key] > 0, 'invalid original object')
                expected[key] = saved[key]
        require(saved == expected, 'wrong saved reference file')
    return seconds * 1000000 + micros


def recheck(kit, report_path, report_sha256, receipt_sha256, *, archive=False):
    kit, report_path = Path(kit), Path(report_path)
    control, frames = kit / 'run', kit / 'frames'
    directories = {p: ops.private_directory(p) for p in (kit, control, frames)}
    report = json.loads(pinned(report_path, report_sha256), object_pairs_hook=ops.unique)
    spec = json.loads(pinned(kit / 'manifest.json', report['manifest_sha256']), object_pairs_hook=ops.unique)
    build, pid, started = report['build'], report['pid'], report['started_ms']
    require(spec['mfr'] is True and spec['selected_reference'] == SELECTED_REFERENCE and
            spec['build_id'] == build and re.fullmatch('[0-9a-f]{32}', build) and
            re.fullmatch('[0-9a-f]{40}', spec['commit']) and report['module_loaded'] is True and
            report['error'] == 'unbound frame or invalid render and read intervals' and
            report['visibility'] == 'NOT_VERIFIED' and report['cleanup'] == 'RESTORED' and
            report['recovery_only'] is False and type(report['exit_code']) is int and
            report['exit_code'] == 0 and 'mfr' not in report, 'wrong run or outcome')
    files = selected_files(spec, kit=kit, archive=archive)
    birth = observations(report, files, archive)
    names = {'owner.txt', 'ready.json', 'completed.txt', 'mfr.go', 'mfr.json'}
    require({p.name for p in control.iterdir()} == names, 'unexpected control files')
    saved = {n: read(control / n, 1024) for n in names - {'mfr.json'}}
    owner = saved['owner.txt'].decode('ascii')
    verify_owner(owner, pid, birth, build, spec['commit'])
    ready = json.loads(saved['ready.json'], object_pairs_hook=ops.unique)
    require(type(started) is int and report['panel'] == 'AEHL Diagnostics ' + build[:12] + '.jsx' and
            report['timeout_seconds'] == 300 and owner == report['owner'] + '\n' and
            ready == {k: report[k] for k in ('pid', 'panel', 'owner', 'started_ms', 'timeout_seconds')},
            'wrong saved session')
    request = verify_completion(spec, owner, saved['completed.txt'].decode('ascii'))
    require(saved['mfr.go'] == (request + '|' + owner).encode('ascii'), 'wrong render permit')
    clicked = int(request[:13])
    times = report['selected_observed_ns']
    completed = (control / 'completed.txt').stat().st_mtime_ns
    require(birth * 1000 <= times['before_ready'] < (started + 1) * 1000000 and
            started <= clicked <= started + 300000 and clicked <= completed // 1000000 < clicked + 30000 and
            completed <= times['after_completed'] <= (control / 'mfr.go').stat().st_mtime_ns <=
            (control / 'mfr.json').stat().st_mtime_ns <= times['after_render'], 'invalid saved timeline')
    raw = pinned(control / 'mfr.json', receipt_sha256)
    result = parse_mfr(raw)
    images = frame_images(frames, directories[frames])
    payload = b''.join(read(p, 65536) for p in sorted(files))
    verified = verify_mfr(build, request, pid, birth, payload, result, images, raw)
    require(all(ops.private_directory(p) == identity for p, identity in directories.items()) and
            {p.name for p in control.iterdir()} == names and
            all(read(control / n, 1024) == data for n, data in saved.items()) and
            pinned(control / 'mfr.json', receipt_sha256) == raw and
            selected_files(spec, kit=kit, archive=archive) == files and
            frame_images(frames, directories[frames]) == images, 'evidence changed during verification')
    return dict(status='OFFLINE_VERIFIED', source='ARCHIVE' if archive else 'ORIGINAL',
                live_visibility=report['visibility'], post_frame_live_check='NOT_RUN',
                build=build, pid=pid, birth=birth, request=request, report_sha256=report_sha256,
                manifest_sha256=report['manifest_sha256'], **verified)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('report_path', type=Path)
    parser.add_argument('report_sha256')
    parser.add_argument('receipt_sha256')
    parser.add_argument('--archive', action='store_true', help='verify a data-only copy of the original files')
    try:
        print(json.dumps(recheck(**vars(parser.parse_args())), sort_keys=True))
    except (OSError, ValueError, TypeError, AttributeError, KeyError, OverflowError):
        sys.exit('Saved MFR evidence was not verified.')
