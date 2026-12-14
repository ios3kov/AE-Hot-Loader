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
            controls = ('Brightness:p1:2;Glow%20Width:p2:0.4;Affect%20Alpha:p3:1;Expand%20Borders:p4:'+expand)
            queue.update(scene='GLOW_EDGE',width=192,height=128,expand=expand)
        else:
            pixels = timing(state)
            speed = ('100' if state.startswith('FULL') else '50') if active else 'NA'
            controls = 'Input%20FPS%20is%20Out%20FPS:p1:1;Time%20Remap%20Mode:p2:1;Speed%20%25:p3:'+speed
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
            ('retime','CHANGE',1,b'speed=50',b'speed=100'),
            ('retime','CHANGE',1,b'SQUARE7',b'SQUARE4'),
            ('retime','A',1,b'slot3:50',b'slot3:100'),
            ('retime','RESTORE',1,b'slot3:50',b'slot7:50'),
            ('retime','FULL_C',1,b'time=20/24',b'time=12/24')]:
            with self.subTest(state=state,old=old),self.assertRaises(ValueError):
                self.check(profile,True,(state,index,old,new))
