"""Owned queue jobs only. The caller authenticates both processes and both binaries first."""
import hashlib
import math
from pathlib import Path
import re
from urllib.parse import quote, unquote

GLOW = dict(OFF=12, CLIPPED=12, EXPANDED=12)
RETIME = dict(OFF_A=12, OFF_B=13, OFF_C=20, FULL_A=12, FULL_B=13, FULL_C=20,
              A=12, B=13, C=20, CHANGE=13, RESTORE=13)
PICK = dict(OFF=12, ON=12, REPEAT=12)
FRAMES = {'glow': GLOW, 'retime': RETIME, 'pick': PICK}
SIZES = {'glow': (192, 128), 'retime': (128, 96), 'pick': (128, 96)}


def need(value, message):
    if not value:
        raise ValueError(message)


# Test fixtures only. Selection and the forwarding engine do not use brand names.
_FIXTURES = {
    'retime': ('Twixtor8AE/TwixtorAE64.plugin', 'Twixtor 45 Lite', '8.1.1',
               '12017c3df2998d74ea7c1673f6f459555fc4fa96d5496787e922485e8a137ccd', 0x06400013, 0x08b01489),
    'glow': ('BorisFX/Sapphire Plug-ins/Sapphire Lighting/S_Glow.plugin', 'S_Glow', 'Version 2024.53',
             'fce4baa9948be957579c9dca7b06a9baa679e712355d36832edba524b0649851', 0x02008254, 0x08f0148f),
}


def verify_source(profile, guest):
    root = Path('/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore')
    filename, *identity = _FIXTURES[profile]
    need(guest['bundle'] == str(root / filename) and
         [guest[k] for k in ('match', 'version', 'sha256', 'flags', 'flags2')] == identity,
         'unexpected native scene fixture')


def number(value):
    need(isinstance(value, str) and re.fullmatch(r'0|[1-9][0-9]{0,19}', value) and int(value) < 2**64,
         'invalid counter')
    return int(value)


def glow_pixels(state, raw):
    """Layer occupies [64,128) x [32,96), white input occupies [64,70) x [61,67)."""
    need(state in GLOW and len(raw) == 192 * 128 * 4, 'invalid glow frame')
    inside = outside = 0
    rows = set()
    for offset in range(0, len(raw), 4):
        y, x = divmod(offset // 4, 192)
        r, g, b, alpha = raw[offset:offset + 4]
        if 64 <= x < 70 and 61 <= y < 67:
            need(r == g == b == alpha == 255, 'white source changed')
            continue
        if state == 'OFF':
            need((r | g | b | alpha) == 0, 'OFF must be transparent black outside source')
            continue
        if not alpha:
            continue
        if not (64 <= x < 128 and 32 <= y < 96):
            need(state == 'EXPANDED', 'halo escaped the clipped frame')
            outside += 1
        if 0 < alpha < 255 and max(r, g, b) > 0 and 61 <= y < 67:
            if x == 70:
                inside += 1
            if x == 63:
                rows.add(y)
        if x < 8 or x >= 184 or y < 8 or y >= 120:
            raise ValueError('unexpected opacity at outer frame')
    if state != 'OFF':
        need(inside >= 4, 'missing translucent glow inside the layer')
    if state == 'EXPANDED':
        need(len(rows) >= 4, 'missing translucent glow across the left edge')
    return dict(outside_alpha_pixels=outside, inner_halo_rows=inside, outer_halo_rows=len(rows))


CROSS = 'VISIBLE_ORANGE_CROSS'
DIAGNOSTIC = 'DIAGNOSTIC_VISIBLE_CROSS'
CROSS_COMPARISON = 'EXACT_RGBA_WITH_VISIBLE_CROSS'


def cross_pixels(state, raw):
    """Recognize only the visible orange X of this 128x96 fixture. Never edit the rendered image."""
    need(state in RETIME and not state.startswith('OFF') and len(raw) == 128 * 96 * 4,
         'unexpected cross frame')
    expected = 24 + (4 if state.startswith('FULL') else 2) * RETIME[state]
    if state == 'CHANGE':
        expected = 54
    visible = []
    orange = colored = error = 0
    for offset in range(0, len(raw), 4):
        y, x = divmod(offset // 4, 128)
        r, g, b, alpha = raw[offset:offset + 4]
        # Distances to the two diagonals in tenths of a pixel. Their
        # normals (3,4) and (-3,4) have length five. Sample pixel centres.
        d = min(abs(3*(2*x+1) - 4*(2*y+1)), abs(3*(255-2*x) - 4*(2*y+1)))
        need(alpha == 255 and abs(2*g-r-b) <= 1 and
             ((r, g, b) == (255, 128, 0) if d < 10 else 1 < r-b < 255 if d < 20 else r == g == b),
             'unrecognized colour or cross in ' + state)
        orange += d < 10
        colored += d < 20
        if b >= 128:
            visible.append((x, y))
        # Visible white still has full red under orange. Black still has zero
        # blue. Bound deviations without modifying or replacing any pixels.
        white = 32 <= y < 64 and expected - 16 <= x < expected + 16
        error += (255-r) if white else b
    need(colored == 1248 and orange == 632 and len(visible) >= 700 and
         error <= (128 * 255 if state in ('B', 'CHANGE', 'RESTORE') else 0), 'cross or square differs')
    xs, ys = zip(*visible)
    need((min(xs), max(xs), min(ys), max(ys)) == (expected-16, expected+15, 32, 63),
         'visible retime geometry differs: ' + state)
    return dict(center_x=(min(xs)+max(xs)+1)/2, center_y=(min(ys)+max(ys)+1)/2, watermark=CROSS,
                cross_pixels=colored, orange_pixels=orange, visible_square_pixels=len(visible), visible_error=error)


def retime_pixels(state, raw):
    """The opaque square moves four pixels per frame. Derive the visual centre independently."""
    need(state in RETIME and len(raw) == 128 * 96 * 4, 'invalid retime frame')
    half = not state.startswith(('FULL_', 'OFF_'))
    expected = 24 + (2 if half else 4) * RETIME[state]
    if state == 'CHANGE':
        expected = 54
    mass = moment = vertical = error = 0
    # Blend can average adjacent source frames without warping. At frame 6.5
    # their centres are 48 and 52 (60 after editing frame 7).
    blend = state in ('B', 'CHANGE', 'RESTORE')
    right_center = 60 if state == 'CHANGE' else 52
    for offset in range(0, len(raw), 4):
        y, x = divmod(offset // 4, 128)
        r, g, b, a = raw[offset:offset + 4]
        need(a == 255 and max(r, g, b) - min(r, g, b) <= 1, 'unexpected alpha or colour in retime')
        white = 32 <= y < 64 and expected - 16 <= x < expected + 16
        if blend:
            layers = (int(32 <= x < 64) + int(right_center - 16 <= x < right_center + 16)) if 32 <= y < 64 else 0
            blend = all(abs(2 * channel - 255 * layers) <= 1 for channel in (r, g, b))
        level = r + g + b
        mass += level
        moment += level * (2 * x + 1)
        vertical += level * (2 * y + 1)
        error += abs(level - (765 if white else 0))
    need(mass > 0, 'empty retime frame')
    cx, cy = moment / (2 * mass), vertical / (2 * mass)
    # At 6.5 frames, optical interpolation need not be an ideal shifted square.
    fractional = state in ('B', 'CHANGE', 'RESTORE')
    need((blend or error <= (128 * 765 if fractional else 0)) and abs(cx - expected) < 1 and abs(cy - 48) < 1,
         'retime geometry differs: ' + state)
    return dict(center_x=cx, center_y=cy, absolute_rgb_error=error)


def text(raw):
    value = unquote(raw, errors='strict')
    need(value.isprintable() and 0 < len(value) <= 128 and quote(value, safe="~!*'()-._") == raw,
         'invalid parameter evidence')
    return value


def controls(profile, raw, value):
    if value == 'NA':
        need(raw == 'NA', 'unexpected controls without effect')
        return []
    need(isinstance(raw, str) and len(raw) <= 700, 'invalid control size')
    names, keys, values = [], [], []
    for row in raw.split(';'):
        parts = row.split(':')
        need(len(parts) == 3, 'malformed control row')
        name, match = map(text, parts[:2])
        need(match not in keys and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?(?:e[+-]?\d+)?', parts[2]) and
             math.isfinite(float(parts[2])), 'invalid control value or identity')
        names.append(' '.join(name.lower().split()).strip(' :'))
        keys.append(match)
        values.append(parts[2])
    if profile == 'glow':
        need([name.replace(' ', '').replace(':', '') for name in names] ==
             ['brightness', 'glowwidth', 'affectalpha', 'expandborders'] and
             values == ['2', '12', '1', value], 'glow controls differ')
    else:
        compact = [name.replace(' ', '').replace(':', '') for name in names]
        need(len(compact) == 4 and compact[0] in ('inputfpsisoutfps', 'infpsisoutfps') and
             compact[1:] == ['timeremapmode', 'frameinterp', 'speed%'] and
             values == ['1', '1', '2', value], 'retime controls differ')
    return [[name, value] for name, value in zip(names, values)]


def pinned_png(queue):
    target = '_HIDDEN X-Factor 8'
    raw = queue.get('template_names', '')
    need(raw.endswith(';') and len(raw) <= 1800, 'missing template inventory')
    names = [text(part) for part in raw[:-1].split(';')]
    need(1 <= len(names) <= 64 and len(set(names)) == len(names) and target in names and
         queue.get('inventory_scope') == 'PINNED_PNG' and
         queue.get('templates') == '_HIDDEN%20X-Factor%208:PNG%20Sequence:RGB%20%2B%20Alpha;',
         'isolated PNG selector differs')
    return dict(inventory_scope='PINNED_PNG', template_names=raw)


def verify(profile, record, key, frames, spec, live, *, bridge):
    """Verify metadata and fresh callbacks. Keep decoded bytes until the two runs have been compared."""
    layout = FRAMES[profile]
    glow = profile == 'glow'
    pick = profile == 'pick'
    if pick:
        need(bridge and record.get('pick_render') is True and record.get('scene_profile') == profile
             and record.get('generic') == 'universal' and 'slotset' in record and not record.get('scene_pair')
             and not record.get('isolated_glow'), 'invalid picked render profile')
    width, height = SIZES[profile]
    run = record['run_id']
    need(re.fullmatch('[0-9a-f]{32}', run) and re.fullmatch('[0-9a-f]{40}:' + run, record['build_id'])
         and type(record['seed']) is int and record['seed'] == int(run[:6], 16) and
         type(key) is int and 0 < key < 2**31 and set(frames) == set(layout), 'scene provenance differs')
    identity = ['comp_id', 'source_id', 'target_id', 'square_id']
    if not glow:
        identity.append('background_id')
    last = 0
    previous = objects = count = pinned = None
    jobs, decoded = {}, {}
    marked = set()
    for state, frame in layout.items():
        meta, raw, image = frames[state]
        metadata = live.fields(meta, 'AEHL-REFERENCE-1')
        queue = live.fields(raw, 'AEHL-CAL-QUEUE-1')
        start, end = number(metadata.get('revision_before')), number(metadata.get('revision'))
        enabled = not state.startswith('OFF')
        before = after = 'NA'
        if bridge:
            before, after = metadata.get('counter_before'), metadata.get('counter_after')
            delta = number(after) - last
            need(number(before) == last and (delta >= int(state not in ('RESTORE', 'REPEAT')) if enabled else not delta),
                 'scene render counter differs: ' + state)
            last = number(after)
        need(0 < start <= end < 2**53 and (previous is None or previous == start)
             and metadata == dict(build=record['build_id'], key=str(key), state=state, request=run + '-' + state,
                                  working_space='NONE', counter_before=before, counter_after=after,
                                  revision_before=str(start), revision=str(end)), 'scene provenance differs: ' + state)
        if state in ('ON', 'CLIPPED', 'EXPANDED', 'FULL_A', 'A', 'CHANGE', 'RESTORE'):
            need(end > start, 'missing project edit')
        previous = end
        current = {k: queue.get(k) for k in identity}
        need(all(0 < number(n) < 2**31 for n in current.values()) and current['comp_id'] != current['source_id']
             and len({current[k] for k in identity[2:]}) == len(identity) - 2
             and (objects is None or current == objects), 'scene objects changed')
        objects = current
        if enabled and count is None:
            count = number(queue.get('parameters'))
            need((0 if pick else 4) <= count <= 1024, 'invalid observed parameter count')
        scene = 'GLOW_EDGE' if glow else ('SQUARE7' if state == 'CHANGE' else 'SQUARE4')
        readings = []
        if not pick:
            value = 'NA'
            if enabled:
                value = str(int(state == 'EXPANDED')) if glow else ('100' if state.startswith('FULL_') else '50')
            evidence = queue.get('controls')
            readings = controls(profile, evidence, value)
            if enabled:
                base = evidence.rsplit(':', 1)[0]
                need(pinned is None or base == pinned, 'control changed outside transition')
                pinned = base
        expected = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB + Alpha',
                        width=str(width), height=str(height), time=f'{frame}/24', duration='1/24', revision=str(end),
                        scene=scene, state=state, version=spec['version'], sha256=spec['sha256'],
                        effect='ON' if enabled else 'NONE', parameters=str(count) if enabled else '0', **objects)
        if pick:
            expected.update(pinned_png(queue))
        else:
            expected['controls'] = evidence
            expected['expand' if glow else 'speed'] = value
        if bridge and record.get('isolated_glow') is True and not record.get('scene_pair'):
            need(glow and record.get('generic') == 'universal' and 'slotset' in record,
                 'unexpected isolated PNG profile')
            expected.update(pinned_png(queue))
        need(set(queue) == set(expected) | {'templates', 'inventory_complete', 'selected_template'}
             and expected.items() <= queue.items(), 'queue differs: ' + state)
        live.queue_templates(queue, rgba_only=True)
        rgba, info = live.png._decode(image, width, height)
        need(info['source_channels'] == 4, 'RGBA8 required')
        if pick:
            # The input at 12/24 is an opaque frame with a 32x32 white square centred at (72,48).
            if state == 'OFF':
                black = bytes((0, 0, 0, 255))
                row = black*56 + bytes((255,))*128 + black*40
                need(rgba == black*4096 + row*32 + black*4096, 'unexpected input in picked render')
            stats = {}
        elif glow:
            stats = glow_pixels(state, rgba)
        elif (enabled and record.get('scene_pair') is True and
              any(r - b > 1 for r, b in zip(rgba[0::4], rgba[2::4]))):
            stats = cross_pixels(state, rgba)
            marked.add(state)
        else:
            stats = retime_pixels(state, rgba)
        decoded[state] = rgba
        jobs[state] = dict(metadata=metadata, queue=queue, source_channels=4, readings=readings,
                           png_sha256=hashlib.sha256(image).hexdigest(), rgba_sha256=hashlib.sha256(rgba).hexdigest(), **stats)
    if not glow and not pick:
        need(decoded['B'] == decoded['RESTORE'] != decoded['CHANGE'], 'retiming did not change and restore')
    summary = dict(jobs=jobs, objects=objects, scope=profile, license='UNKNOWN', pixel_status='PASS')
    if pick:
        need(decoded['ON'] == decoded['REPEAT'], 'picked effect produced different repeat pixels')
        changed = sum(decoded['OFF'][i:i+4] != decoded['ON'][i:i+4] for i in range(0, len(decoded['ON']), 4))
        summary.update(native_comparison='NOT_RUN', different_pixels=changed, visual_change=bool(changed),
                       repeat_identical=True, render_only=True)
    if marked:
        need(marked == {state for state in RETIME if not state.startswith('OFF')}, 'inconsistent visible cross')
        summary.update(pixel_status=DIAGNOSTIC, watermark=CROSS)
    return summary, decoded


def compare(profile, native_run, bridge_run):
    """Compare every decoded RGBA byte, including colour at alpha zero."""
    native, original = native_run
    bridge, current = bridge_run
    expected = set(FRAMES[profile])
    diagnostic = profile == 'retime' and native['pixel_status'] == DIAGNOSTIC
    for result, pixels in (native_run, bridge_run):
        need(result.get('scene_profile', result['scope']) == profile and
             result['pixel_status'] == (DIAGNOSTIC if diagnostic else 'PASS') and
             result.get('watermark') == (CROSS if diagnostic else None)
             and set(pixels) == set(result['jobs']) == expected, 'scene inventory differs')
    for state in expected:
        a, b = native['jobs'][state], bridge['jobs'][state]
        need(original[state] == current[state] and a['rgba_sha256'] == b['rgba_sha256'] ==
             hashlib.sha256(original[state]).hexdigest() and a['readings'] == b['readings'] and
             all(a['queue'][field] == b['queue'][field] for field in
                 ('state', 'time', 'scene', 'parameters', 'version', 'sha256')),
             'native reference differs: ' + state)
    return dict(native_comparison=CROSS_COMPARISON if diagnostic else 'PASS', rgba_bytes=sum(map(len, original.values())))
