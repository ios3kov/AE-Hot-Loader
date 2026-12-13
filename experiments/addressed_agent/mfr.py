"""Independent pixel and interval checks for one owned 24 fps MFR job."""
import hashlib
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'startup_calibration'))
import oracle
import png_frame

FRAMES = range(1, 24)
FIELDS = {'build', 'request', 'pid', 'birth', 'frame', 'thread', 'render_start', 'read_start',
          'read_end', 'render_end', 'seed'}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def frame_seed(build, frame, payload):
    need(isinstance(build, str) and re.fullmatch('[0-9a-f]{32}', build) and
         type(frame) is int and frame in FRAMES and isinstance(payload, bytes) and
         0 < len(payload) <= 65536, 'invalid frame challenge')
    return int.from_bytes(hashlib.sha256(build.encode() + bytes([frame]) + payload).digest()[:3], 'big')


def expected_frame(build, frame, payload):
    seed = frame_seed(build, frame, payload)
    output = bytearray(oracle.expected(64, 48, seed, 'RGBA8'))
    base = build.encode() + bytes([frame])
    for y in range(48):
        for x in range(64):
            digest = hashlib.sha256(base + bytes([x, y]) + payload).digest()
            offset = (y * 64 + x) * 4
            for c in range(3):
                output[offset + c] ^= digest[c]
    return bytes(output)


def verify_frames(build, request, pid, birth, payload, records, images):
    need(isinstance(request, str) and re.fullmatch('[0-9]{13}-1-[0-9]{1,12}', request)
         and type(pid) is int and 0 < pid < 2**31 and type(birth) is int and 0 < birth < 2**64
         and isinstance(records, list) and len(records) == len(FRAMES)
         and isinstance(images, dict) and all(type(key) is int for key in images) and
         set(images) == set(FRAMES), 'invalid request or incomplete frame inventory')
    frames = {}
    seeds = set()
    for row in records:
        need(isinstance(row, dict) and row.keys() == FIELDS and
             (row['build'], row['request'], row['pid'], row['birth']) == (build, request, pid, birth) and
             all(type(row[key]) is int and 0 < row[key] < 2**64 for key in FIELDS - {'build', 'request', 'seed'}),
             'unbound frame or invalid frame fields')
        # Adjacent samples within one callback may share a clock tick. Reads
        # must last strictly longer than zero and stay inside their callback.
        need(row['render_start'] <= row['read_start'] < row['read_end'] <= row['render_end'],
             f"read interval empty or outside render in frame {row['frame']}")
        frame, seed = row['frame'], row['seed']
        need(frame not in frames and type(seed) is int and seed not in seeds and
             seed == frame_seed(build, frame, payload), 'duplicate frame or wrong marker seed')
        frames[frame] = row
        seeds.add(seed)

    def overlap(a, b, kind):
        return max(a[kind + '_start'], b[kind + '_start']) < min(a[kind + '_end'], b[kind + '_end'])

    pairs = {}
    for i in FRAMES:
        for j in range(i + 1, 24):
            left, right = frames[i], frames[j]
            if overlap(left, right, 'render'):
                need(left['thread'] != right['thread'], 'overlapping frames on one thread')
                pairs.setdefault('render_overlap', [i, j])
                if overlap(left, right, 'read'):
                    pairs.setdefault('read_overlap', [i, j])
    need('render_overlap' in pairs, 'no parallel render callbacks observed')
    need('read_overlap' in pairs, 'no overlapping snapshot reads observed')
    hashes = {}
    for frame in FRAMES:
        rgba, _ = png_frame.decode(images[frame])
        need(rgba == expected_frame(build, frame, payload), f'wrong pixels in frame {frame}')
        hashes[str(frame)] = hashlib.sha256(images[frame]).hexdigest()
    need(len(set(hashes.values())) == len(FRAMES), 'duplicated image output')
    return dict(frame_count=len(FRAMES), pixel_status='PASS', png_sha256=hashes, **pairs)


def verify_cancelled(record, build, request, pid, birth, payload, reader_lease=False):
    counters = {'attempt', 'pid', 'birth', 'key', 'revision', 'installed', 'registrations', 'registration_ns',
                'layer_id', 'owners_before', 'owners_after', 'active_during', 'read_start', 'failure_ns',
                'released_ns'}
    other = {'status', 'build', 'request', 'seed', 'copy_status', 'active_after', 'expired', 'unbound',
             'output_cleared'}
    if reader_lease:
        other.add('reader_lease')
    need(isinstance(record, dict) and record.keys() == counters | other and
         all(type(record[k]) is int and 0 < record[k] < 2**64 for k in counters) and
         all(type(record[k]) is int for k in ('seed', 'copy_status', 'active_after')) and
         (record['status'], record['attempt'], record['build'], record['request'], record['pid'], record['birth'])
         == ('CANCELLED', 1, build, request, pid, birth), 'invalid first attempt identity')
    need(record['registration_ns'] < record['read_start'] < record['failure_ns'] < record['released_ns'] and
         record['seed'] == frame_seed(build, 1, payload) and record['copy_status'] == -2 and
         record['output_cleared'] is True and record['active_during'] == 1 and not record['active_after'] and
         record['owners_before'] == record['owners_after'] == 2 and
         record['unbound'] is True and record['expired'] is True, 'first attempt was not cleanly cancelled')


def verify_recovery(cancelled, result):
    resume = result.get('recovery')
    need(isinstance(resume, dict) and all(type(value) is int for value in resume.values()) and
         resume == dict(attempt=2, layer_id=cancelled['layer_id'], revision_before=cancelled['revision'],
                        released_ns=cancelled['released_ns']) and
         cancelled['released_ns'] < result['queue_start'] and cancelled['revision'] <= result['revision'] and
         cancelled['key'] == result['key'] and cancelled['registration_ns'] == result['registration_ns'] and
         cancelled['installed'] == result['installed_before'] == result['installed_after'] and
         cancelled['registrations'] == result['registrations_before'] == result['registrations_after'],
         'second attempt does not match the cancelled session')


def verify_reader_lease(cancelled, device, inode, result=None):
    first = cancelled.get('reader_lease')
    fields = {'device', 'inode', 'acquired_ns', 'checked_ns'}
    need(isinstance(first, dict) and first.keys() == fields and
         all(type(v) is int and 0 < v < 2**64 for v in first.values()) and
         (first['device'], first['inode']) == (device, inode) and
         cancelled['registration_ns'] < first['acquired_ns'] < cancelled['read_start'] and
         cancelled['released_ns'] < first['checked_ns'], 'wrong reader lease before resume')
    if result is None:
        return
    last = result.get('reader_lease')
    need(isinstance(last, dict) and last.keys() == fields | {'resumed_ns', 'closed_ns', 'close_status'} and
         all(type(v) is int and 0 <= v < 2**64 for v in last.values()) and
         all(first[key] == last[key] for key in ('device', 'inode', 'acquired_ns')) and
         first['checked_ns'] < last['resumed_ns'] < result['queue_start'] < result['queue_end'] <
         last['checked_ns'] < last['closed_ns'] and last['close_status'] == 0, 'wrong reader lease after render')
