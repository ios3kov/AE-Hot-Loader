import json
import struct
import unittest
import zlib
from experiments.startup_calibration import run as live
from experiments.startup_calibration import scene_oracle as scene


def png(raw, width, height):
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    header = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    pixels = b''.join(b'\0' + raw[i:i+width*4] for i in range(0, len(raw), width*4))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(pixels)) + chunk(b'IEND', b'')


def glow(state):
    data = bytearray(192 * 128 * 4)
    for y in range(61, 67):
        for x in range(63, 71):
            pos = (y * 192 + x) * 4
            if 64 <= x < 70:
                data[pos:pos+4] = b'\xff' * 4
            elif state == 'EXPANDED' or (state == 'CLIPPED' and x == 70):
                data[pos:pos+4] = bytes((120, 124, 128, 60))
    return bytes(data)


def timing(state):
    center = {'OFF_A':72,'OFF_B':76,'OFF_C':104,'FULL_A':72,'FULL_B':76,'FULL_C':104,
              'A':48,'B':50,'C':64,'CHANGE':54,'RESTORE':50}[state]
    black = bytes((0,0,0,255))
    row = black*(center-16) + b'\xff'*128 + black*(112-center)
    return black*4096 + row*32 + black*4096


def receipt(schema, fields):
    return (schema+'\n'+''.join(f'{k}={v}\n' for k,v in fields.items())).encode()


def jobs(profile, bridge):
    run = ('9' if bridge else 'a') * 32
    record = dict(run_id=run, build_id='e'*40+':'+run, seed=int(run[:6],16))
    spec = dict(version='1.2.3',sha256='b'*64)
    frames = {}
    count = 0
    prefix = 'slot' if bridge else 'guest'
    for step,(state,frame) in enumerate(scene.FRAMES[profile].items(), 1):
        active = not state.startswith('OFF')
        before = count
        if active and state != 'RESTORE':
            count += 1
        meta = dict(build=record['build_id'], state=state, key=42, request=run+'-'+state, working_space='NONE',
                    revision_before=step,revision=step+1,counter_before=before if bridge else 'NA',
                    counter_after=count if bridge else 'NA')
        queue = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB + Alpha',
                     time=f'{frame}/24', duration='1/24', revision=step+1, state=state,
                     comp_id=1,source_id=2,square_id=3,target_id=4, effect='ON' if active else 'NONE',
                     parameters=25 if active else 0, inventory_complete='YES',selected_template='_HIDDEN%20X-Factor%208',
                     templates='_HIDDEN%20X-Factor%208:PNG%20Sequence:RGB%20%2B%20Alpha;', **spec)
        if profile == 'glow':
            pixels = glow(state)
            expand = {'OFF':'NA','CLIPPED':'0','EXPANDED':'1'}[state]
            controls = ('Brightness:p1:2;Glow%20Width:p2:12;Affect%20Alpha:p3:1;Expand%20Borders:p4:'+expand)
            queue.update(scene='GLOW_EDGE',width=192,height=128,expand=expand)
        else:
            pixels = timing(state)
            speed = ('100' if state.startswith('FULL') else '50') if active else 'NA'
            controls = 'Input%20FPS%20is%20Out%20FPS:p1:1;Time%20Remap%20Mode:p2:1;Frame%20Interp:p4:2;Speed%20%25:p3:'+speed
            queue.update(scene='SQUARE7' if state=='CHANGE' else 'SQUARE4', width=128,height=96,
                         background_id=5,speed=speed)
        queue.update(controls=controls.replace(':p', ':'+prefix) if active else 'NA')
        frames[state] = (receipt('AEHL-REFERENCE-1',meta),receipt('AEHL-CAL-QUEUE-1',queue),
                         png(pixels,queue['width'],queue['height']))
    return record, spec, frames


class Outputs(unittest.TestCase):
    def check(self, profile, bridge=False, change=None):
        record, spec, frames = jobs(profile,bridge)
        if change:
            state,i,old,new = change
            row = list(frames[state])
            self.assertIn(old,row[i])
            row[i] = row[i].replace(old,new)
            frames[state] = tuple(row)
        result = scene.verify(profile, record, 42, frames, spec, live, bridge=bridge)
        self.assertEqual(json.loads(json.dumps(result[0])), result[0])
        return result

    def test_pair(self):
        for profile, size in (('glow',3*192*128*4), ('retime',11*128*96*4)):
            native = self.check(profile)
            bridge = self.check(profile,True)
            self.assertEqual(scene.compare(profile,native,bridge)['rgba_bytes'], size)
            state = 'EXPANDED' if profile=='glow' else 'CHANGE'
            changed = bytearray(bridge[1][state])
            changed[1] ^= 1
            bridge[1][state] = bytes(changed)
            with self.assertRaises(ValueError):
                scene.compare(profile,native,bridge)

    def test_glow_requires_actual_alpha_on_the_correct_side(self):
        for state, replacement in [('OFF','CLIPPED'),('CLIPPED','OFF'),('CLIPPED','EXPANDED'),('EXPANDED','CLIPPED')]:
            with self.assertRaises(ValueError):
                scene.glow_pixels(state,glow(replacement))
        for alpha in (0,255):
            fake = bytearray(glow('EXPANDED'))
            for y in range(61,67):
                fake[4*(y*192+63)+3]=alpha
            with self.assertRaises(ValueError):
                scene.glow_pixels('EXPANDED',bytes(fake))

    def test_retime_rejects_wrong_rate_and_stale_neighbour(self):
        for state, other in [('A','FULL_A'),('B','A'),('CHANGE','B'),('RESTORE','CHANGE'),('FULL_C','C')]:
            with self.assertRaises(ValueError):
                scene.retime_pixels(state,timing(other))

    def test_receipt_mutations(self):
        for profile,state,index,old,new in [
            ('glow','EXPANDED',1,b'expand=1',b'expand=0'),
            ('glow','EXPANDED',1,b'Brightness:slot1:2',b'Brightness:slot1:1'),
            ('glow','EXPANDED',1,b'Glow%20Width:slot2',b'Glow%20Width:slot1'),
            ('glow','EXPANDED',1,b'target_id=4',b'target_id=45'),
            ('glow','EXPANDED',0,b'counter_after=2',b'counter_after=1'),
            ('retime','FULL_A',1,b'Frame%20Interp:slot4:2',b'Frame%20Interp:slot4:1'),
            ('retime','CHANGE',1,b'speed=50',b'speed=100'),
            ('retime','CHANGE',1,b'SQUARE7',b'SQUARE4'),
            ('retime','A',1,b'slot3:50',b'slot3:100'),
            ('retime','RESTORE',1,b'slot3:50',b'slot7:50'),
            ('retime','FULL_C',1,b'time=20/24',b'time=12/24')]:
            with self.subTest(state=state,old=old),self.assertRaises(ValueError):
                self.check(profile,True,(state,index,old,new))


class PairEvidence(unittest.TestCase):
    def setUp(self):
        from experiments.startup_calibration import reference
        from pathlib import Path
        from tempfile import TemporaryDirectory
        self.ref = reference
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.control = Path(root.name).resolve()
        self.owner = dict(pid=10, start='1.000001', executable='host')

    def write(self, path, raw):
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        path.write_bytes(raw)
        path.chmod(0o600)

    def test_change_exact_blend_is_the_mean_of_frame_six_and_revised_seven(self):
        pixels = bytearray(timing('A'))
        for y in range(32, 64):
            for x in range(32, 76):
                if x < 44 or x >= 64:
                    offset = 4 * (y * 128 + x)
                    pixels[offset:offset+3] = bytes([128]*3)
        self.assertEqual(scene.retime_pixels('CHANGE', pixels)['center_x'], 54)
        with self.assertRaises(ValueError):
            scene.retime_pixels('B', pixels)
        pixels[offset] -= 2
        with self.assertRaises(ValueError):
            scene.retime_pixels('CHANGE', pixels)

    def test_all_fourteen_images_reopened_and_compared(self):
        for profile in ('retime', 'glow'):
            native, spec, originals = jobs(profile, False)
            bridge, _, current = jobs(profile, True)
            native['source'] = dict(commit='e'*40)
            bridge.update(generic='universal', slotset=[], scene_profile=profile, native_reference_sha256='f'*64)
            frames, _ = scene.verify(profile, native, 42, originals, spec, live, bridge=False)
            checked, rgba = scene.verify(profile, bridge, 42, current, spec, live, bridge=True)
            report = dict(frames=frames, owned_process=self.owner, manifest_sha256='a'*64)
            for state, frame in scene.FRAMES[profile].items():
                image = self.control / ('queue-' + state) / f'control{frame:05}.png'
                self.write(image, originals[state][2])
            def compare(pid):
                self.ref._compare_frames(bridge, dict(self.owner, pid=pid, start='2.000002'), checked, rgba,
                                         native, report, self.control)
            compare(11)
            self.assertEqual(checked['native_comparison'], 'PASS')
            self.assertEqual(checked['rgba_bytes'], sum(map(len, rgba.values())))
            with self.assertRaises(ValueError):
                compare(10)
            self.write(image, b'changed')
            with self.assertRaises(ValueError):
                compare(11)

    def test_transition_requires_first_saved_hash_and_second_fresh_revision(self):
        record = dict(build_id='run')
        checked = {}
        for i, name in enumerate(('retime', 'glow'), 1):
            checked[name] = dict(installed_key=i, enumeration=dict(installed_key=3, count=9, revision=1),
                                 motion=dict(saved=dict(revision='31', project_sha256=str(i)*64)))
        for path in ('result', 'glow/result'):
            self.write(self.control / path, b'result')
        proof = dict(build='run', pid=10, birth=1000001, revision_before=31, revision_after=1, project_sha256='1'*64)
        def prove(**changes):
            self.write(self.control / 'pair-transition', receipt('AEHL-PAIR-TRANSITION-1', dict(proof, **changes)))
            self.ref._pair_transition(record, self.control, self.owner, checked, False)
        prove()
        for key, value in dict(pid=11, revision_before=30, revision_after=2, project_sha256='2'*64).items():
            with self.assertRaises(ValueError):
                prove(**{key: value})


class CrossDiagnostics(unittest.TestCase):
    @staticmethod
    def sample(state):
        # Synthetic fixture only. The verifier reads the original bytes unchanged.
        pixels = bytearray(timing(state))
        for y in range(96):
            for x in range(128):
                distance = min(abs(0.75*(x+0.5) - y - 0.5), abs(0.75*(127.5-x) - y - 0.5)) / 1.25
                if distance < 2:
                    at = (128*y+x)*4
                    if distance < 1:
                        pixels[at:at+3] = bytes([255, 128, 0])
                    else:
                        pixels[at:at+3] = bytes([255, 191, 127] if pixels[at] else [128, 64, 0])
        return bytes(pixels)

    def diagnostic(self, bridge=False, missing=None, paired=True):
        record, spec, frames = jobs('retime', bridge)
        record['scene_pair'] = paired
        for state, (meta, queue, _) in frames.items():
            if not state.startswith('OFF') and state != missing:
                frames[state] = meta, queue, png(self.sample(state), 128, 96)
        return scene.verify('retime', record, 42, frames, spec, live, bridge=bridge)

    def test_visible_cross_cannot_become_clean_or_hide_a_single_byte_change(self):
        native, bridge = self.diagnostic(), self.diagnostic(True)
        self.assertEqual(native[0]['pixel_status'], 'DIAGNOSTIC_VISIBLE_CROSS')
        self.assertEqual(bridge[0]['watermark'], 'VISIBLE_ORANGE_CROSS')
        result = scene.compare('retime', native, bridge)
        self.assertEqual(result['native_comparison'], 'EXACT_RGBA_WITH_VISIBLE_CROSS')
        self.assertEqual(result['rgba_bytes'], 11*128*96*4)
        changed = bytearray(bridge[1]['FULL_A'])
        changed[1] = 127
        bridge[1]['FULL_A'] = bytes(changed)
        with self.assertRaises(ValueError):
            scene.compare('retime', native, bridge)
        with self.assertRaises(ValueError):
            self.diagnostic(missing='FULL_A')
        with self.assertRaises(ValueError):
            self.diagnostic(paired=False)

    def test_only_the_two_expected_diagonals_and_visible_geometry_are_diagnostic(self):
        raw = self.sample('A')
        with self.assertRaises(ValueError):
            scene.cross_pixels('CHANGE', raw)
        with self.assertRaises(ValueError):
            scene.cross_pixels('OFF_A', raw)
        for index in (0, 1, 2, 3, 256, 257):
            invalid = bytearray(raw)
            invalid[index] ^= 1
            with self.subTest(index=index), self.assertRaises(ValueError):
                scene.cross_pixels('A', invalid)


class PinnedPng(unittest.TestCase):
    def test_only_standalone_isolated_glow_can_use_the_targeted_exporter(self):
        record, spec, frames = jobs('glow', True)
        record.update(generic='universal', slotset=[], isolated_glow=True, scene_profile='glow')
        with self.assertRaises(ValueError):
            scene.verify('glow', record, 42, frames, spec, live, bridge=True)
        names = b'HAP;_HIDDEN%20X-Factor%208;png;'
        extra = b'inventory_scope=PINNED_PNG\ntemplate_names=' + names + b'\n'
        candidate = {k: (header, queue + extra, image) for k, (header, queue, image) in frames.items()}
        result = scene.verify('glow', record, 42, candidate, spec, live, bridge=True)
        self.assertEqual(scene.compare('glow', Outputs().check('glow'), result)['native_comparison'], 'PASS')
        for options in (dict(isolated_glow=False), dict(scene_pair=True), dict(generic='opacity')):
            with self.assertRaises(ValueError):
                scene.verify('glow', dict(record, **options), 42, candidate, spec, live, bridge=True)
        header, queue, image = candidate['CLIPPED']
        for original, modified in ((names, b'png;'), (names, names*2), (names, b'HAP;;'+names),
                                   (names, names+b'EXTRA'), (names, b'%ZZ;'+names), (names, b'A;'*64+names),
                                   (b'PINNED_PNG', b'PARTIAL'), (b'templates=', b'templates=HAP:x:y;')):
            with self.subTest(modified=modified), self.assertRaises(ValueError):
                changed = dict(candidate, CLIPPED=(header, queue.replace(original, modified), image))
                scene.verify('glow', record, 42, changed, spec, live, bridge=True)


class PickRender(unittest.TestCase):
    def setUp(self):
        self.record = dict(pick_render=True, scene_profile='pick', generic='universal', slotset=[],
                           run_id='9'*32, build_id='a'*40 + ':' + '9'*32, seed=0x999999)
        self.spec = dict(version='1.0', sha256='3'*64, match='Previously.Unseen')
        self.frames = {}
        pixels = timing('OFF_A')
        edited = bytes([14, 55, 61, 2]) + pixels[4:]
        for i, state in enumerate(('OFF', 'ON', 'REPEAT')):
            meta = dict(build=self.record['build_id'], key=42, state=state, request='9'*32+'-'+state,
                        working_space='NONE', revision_before=i+1, revision=i+2,
                        counter_before=int(i == 2), counter_after=int(i > 0))
            queue = dict(status='DONE', stage='after-render', format='PNG Sequence', channels='RGB + Alpha',
                         width=128, height=96, time='12/24', duration='1/24', state=state, revision=i+2,
                         comp_id=1, source_id=2, square_id=3, target_id=4, background_id=5, parameters=0,
                         effect='ON' if i else 'NONE', scene='SQUARE4', sha256=self.spec['sha256'], version='1.0',
                         inventory_complete='YES', inventory_scope='PINNED_PNG', template_names='_HIDDEN%20X-Factor%208;',
                         templates='_HIDDEN%20X-Factor%208:PNG%20Sequence:RGB%20%2B%20Alpha;',
                         selected_template='_HIDDEN%20X-Factor%208')
            self.frames[state] = (receipt('AEHL-REFERENCE-1', meta), receipt('AEHL-CAL-QUEUE-1', queue),
                                  png(edited if i else pixels, 128, 96))

    def verify(self):
        return scene.verify('pick', self.record, 42, self.frames, self.spec, live, bridge=True)[0]

    def test_defaults_and_repeat_with_no_reference(self):
        checked = self.verify()
        self.assertTrue(checked['render_only'] and checked['repeat_identical'] and checked['visual_change'])
        self.assertEqual(checked['different_pixels'], 1)
        self.assertEqual(checked['native_comparison'], 'NOT_RUN')
        for state in ('ON', 'REPEAT'):
            self.frames[state] = (*self.frames[state][:2], self.frames['OFF'][2])
        self.assertFalse(self.verify()['visual_change'])

    def test_input_repeat_and_callback_are_all_required(self):
        for state in ('OFF', 'REPEAT'):
            old = self.frames[state]
            self.frames[state] = (*old[:2], self.frames['ON' if state == 'OFF' else 'OFF'][2])
            with self.assertRaises(ValueError):
                self.verify()
            self.frames[state] = old
        meta, queue, image = self.frames['ON']
        self.frames['ON'] = (meta.replace(b'counter_after=1', b'counter_after=0'), queue, image)
        with self.assertRaises(ValueError):
            self.verify()
