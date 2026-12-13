import importlib.util
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('queue_live', ROOT/'experiments/startup_calibration/run.py')
live = importlib.util.module_from_spec(spec); spec.loader.exec_module(live)

def reference_launcher():
    spec = importlib.util.spec_from_file_location('reference_launch',
        ROOT / 'experiments/startup_calibration/reference_launch.py')
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    return launcher


def chunk(kind, data):
    return struct.pack('>I', len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)


def image(channels=4, filter_type=0, seed=0x345678, state='A', transparent=False):
    rgba = (b'\x00\x00\x00\xff' * (64 * 48) if state == 'OFF' else
            live.oracle.expected(64, 48, seed, 'RGBA8', state=state))
    if transparent:
        rgba = bytes(0 if index % 4 == 3 else value for index, value in enumerate(rgba))
    rows=[bytes(v for x,v in enumerate(rgba[y*256:(y+1)*256]) if channels==4 or x%4!=3) for y in range(48)]
    encoded=bytearray();prior=bytes(64*channels)
    for row in rows:
        encoded.append(filter_type)
        for x,value in enumerate(row):
            left=row[x-channels] if x>=channels else 0
            up=prior[x];corner=prior[x-channels] if x>=channels else 0
            if filter_type==4:
                estimate=left+up-corner
                distances=[abs(estimate-v) for v in (left,up,corner)]
                predictor=(left,up,corner)[distances.index(min(distances))]
            else: predictor=(0,left,up,(left+up)//2)[filter_type] if filter_type<4 else 0
            encoded.append((value-predictor)%256)
        prior=row
    header=struct.pack('>IIBBBBB',64,48,8,6 if channels==4 else 2,0,0,0)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(encoded))+chunk(b'IEND',b'')


class QueueControlTests(unittest.TestCase):
    def test_reference_queue_script_exact_rgb_jobs_and_contained_cleanup(self):
        with tempfile.TemporaryDirectory(prefix='aehl-reference-queue-script-') as directory:
            root = Path(directory)
            binary = root / 'generate'
            compiler = shutil.which('clang++') or shutil.which('g++')
            self.assertIsNotNone(compiler)
            subprocess.run([compiler, '-std=c++17', '-Wall', '-Wextra', '-Werror',
                            str(ROOT / 'tests/queue_script_source.cpp'), '-o', str(binary)],
                           check=True, capture_output=True, timeout=45)
            scripts = [root / name for name in ('legacy.jsx', 'A.jsx', 'B.jsx', 'OFF.jsx', 'mfr.jsx')]
            for index, script in enumerate(scripts):
                args = ['--mfr'] if index == 4 else ['--reference', str(index)] if index else []
                script.write_bytes(subprocess.run([str(binary), *args], check=True,
                                                  capture_output=True, timeout=10).stdout)
            result = subprocess.run(['node', str(ROOT / 'tests/startup_queue_script.mjs'), *map(str, scripts)],
                                    check=True, capture_output=True, timeout=15)
            self.assertEqual(result.stdout, b'QUEUE_SCRIPT_CASES=40 PASS; model-only; Adobe_calls=0\n'
                             b'REFERENCE_QUEUE_SCRIPT_CASES=28 PASS; model-only; Adobe_calls=0\n'
                             b'MFR_QUEUE_SCRIPT_CASES=9 PASS; model-only; Adobe_calls=0\n')

    def reference_frames(self, revisions=(7, 11, 15, 19)):
        run = '345678' + 'a' * 26
        record = {'build_id': 'b' * 40 + ':' + run, 'run_id': run, 'seed': 0x345678}
        key = 796
        frames = {}
        for (state, time, effect, before, after), previous, revision in zip(
            (('A', '1/24', 'ON', 0, 1), ('B', '2/24', 'ON', 1, 4), ('OFF', '2/24', 'OFF', 4, 4)),
            revisions, revisions[1:],
        ):
            metadata = (f"AEHL-REFERENCE-1\nbuild={record['build_id']}\nkey={key}\nstate={state}\n"
                        f'request={run}-{state}\ncounter_before={before}\ncounter_after={after}\n'
                        f'working_space=NONE\nrevision_before={previous}\nrevision={revision}\n').encode()
            queue = (f'AEHL-CAL-QUEUE-1\nstatus=DONE\nstage=after-render\nstate={state}\neffect={effect}\n'
                     'format=PNG Sequence\nchannels=RGB\nwidth=64\nheight=48\n'
                     f'time={time}\nduration=1/24\nrevision={revision}\ninventory_complete=YES\n'
                     'templates=Frame:PNG%20Sequence:RGB;\nselected_template=Frame\n').encode()
            frames[state] = (metadata, queue, image(channels=3, state=state))
        spec = importlib.util.spec_from_file_location('reference_queue', ROOT / 'experiments/startup_calibration/reference.py')
        reference = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reference)
        return reference.verify_frames, record, key, frames

    def test_reference_receipts_bind_three_distinct_rgb_frames(self):
        verify, record, key, frames = self.reference_frames()
        self.assertEqual(verify(record, key, frames)['pixel_status'], 'PASS')
        a, _ = live.png.decode(frames['A'][2])
        b, _ = live.png.decode(frames['B'][2])
        different = [index for index, (left, right) in enumerate(zip(a, b)) if left != right]
        self.assertEqual(different, [4 * (row * 64 + column)
                                     for row in range(48) for column in range(1, 64, 2)])
        self.assertEqual(len(different), 1536)
        for state, wrong_image in (
            ('A', image(channels=4)),
            ('A', image(channels=4, transparent=True)),
            ('A', image(channels=3, seed=0x345679)),
            ('B', frames['A'][2]),
            ('B', b''),
            ('OFF', frames['B'][2]),
            ('OFF', frames['OFF'][2][:-1]),
        ):
            with self.subTest(state=state, length=len(wrong_image)):
                meta, queue, _ = frames[state]
                with self.assertRaises(ValueError):
                    verify(record, key, dict(frames, **{state: (meta, queue, wrong_image)}))

    def test_reference_accepts_unchanged_revision_without_accepting_replay(self):
        verify, record, key, frames = self.reference_frames((36, 36, 36, 36))
        self.assertEqual(verify(record, key, frames)['pixel_status'], 'PASS')
        meta, queue, png = frames['B']
        for broken, reason in (
            ((meta.replace(b'revision=36', b'revision=35'), queue.replace(b'revision=36', b'revision=35'), png),
             'discontinuous project history'),
            ((meta.replace(b'revision_before=36', b'revision_before=35'), queue, png),
             'discontinuous project history'),
            ((meta.replace(b'counter_before=1', b'counter_before=0'), queue, png), 'unexpected marker counter'),
            ((meta, queue, frames['A'][2]), 'unexpected marker pixels'),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                verify(record, key, dict(frames, B=broken))

    def test_reference_receipts_refuse_incomplete_or_replayed_provenance(self):
        verify, record, key, frames = self.reference_frames()
        with self.assertRaises(ValueError):
            verify(record, key, {k: v for k, v in frames.items() if k != 'OFF'})
        with self.assertRaises(ValueError):
            verify(dict(record, seed=0x345679), key, frames)
        for state, index, field, changed in (
            ('A', 0, b'key=796', b'key=797'),
            ('A', 0, record['build_id'].encode(), b'wrong-build'),
            ('B', 0, b'-B\ncounter_before', b'-A\ncounter_before'),
            ('A', 0, b'counter_after=1', b'counter_after=0'),
            ('B', 0, b'counter_before=1', b'counter_before=0'),
            ('OFF', 0, b'counter_after=4', b'counter_after=5'),
            ('OFF', 0, b'revision_before=15', b'revision_before=14'),
            ('B', 1, b'revision=15', b'revision=11'),
            ('B', 1, b'time=2/24', b'time=1/24'),
            ('B', 1, b'status=DONE', b'status=USER_STOPPED'),
            ('B', 1, b'stage=after-render', b'stage=render'),
            ('OFF', 1, b'effect=OFF', b'effect=ON'),
        ):
            with self.subTest(state=state, field=field):
                row = list(frames[state])
                self.assertIn(field, row[index])
                row[index] = row[index].replace(field, changed, 1)
                with self.assertRaises(ValueError):
                    verify(record, key, dict(frames, **{state: tuple(row)}))

    def test_reference_cannot_pass_without_confirmed_owned_exit_and_restoration(self):
        launcher = reference_launcher()
        complete = {'frames': {'pixel_status': 'PASS'}, 'registration': 'PASS', 'application': 'PASS',
                    'exit_code': 0, 'cleanup': 'RESTORED', 'absence': True, 'recovery_only': False}
        self.assertEqual(launcher.final_status(complete), 'PASS')
        for wrong in (
            {'frames': {'pixel_status': 'FAIL'}}, {'registration': 'UNKNOWN'}, {'application': 'FAIL'},
            {'exit_code': 1}, {'exit_code': None}, {'exit_code': False}, {'absence': False}, {'absence': 1},
            {'cleanup': 'PENDING'}, {'error': 'unknown state'}, {'cleanup_error': 'never restored'},
            {'recovery_only': True},
        ):
            with self.subTest(wrong=wrong):
                self.assertEqual(launcher.final_status(dict(complete, **wrong)), 'NOT_VERIFIED')
        for missing in ('exit_code', 'cleanup', 'absence'):
            with self.subTest(missing=missing):
                self.assertEqual(launcher.final_status({k: v for k, v in complete.items() if k != missing}),
                                 'NOT_VERIFIED')

    def test_reference_reports_owned_queue_refusal_without_cleanup_proof(self):
        launcher = reference_launcher()
        run = 'a' * 32
        build = 'b' * 40 + ':' + run
        record = {'run_id': run, 'build_id': build}
        result = (f'AEHL-CAL-RESULT-2\nbuild={build}\nstatus=PARTIAL_UNKNOWN\nstage=queue-control\n'
                  'key=796\ncleanup=PASS\ncleanup_safe=NO\nrender=NOT_RUN_OR_UNKNOWN\n').encode()
        refusal = (b'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage=after-render\nreason=revision\n'
                   b'inventory_complete=YES\ntemplates=Frame:PNG%20Sequence:RGB;\nselected_template=Frame\n')
        trace = (b'revision_before=7\nrevision_pre_render=8\n'
                 b'revision_post_render=INVALID\nrevision_post_remove=NOT_READ\n')
        ticket = (run + '-A\n').encode()
        observed = {'pid': 123, 'start': '456.000007'}
        for receipt, suffix in ((refusal, ''), (refusal.replace(b'inventory_complete=', trace + b'inventory_complete='),
                                               ' revision_before=7 revision_pre_render=8'
                                               ' revision_post_render=INVALID revision_post_remove=NOT_READ')):
            with self.subTest(trace=bool(suffix)), tempfile.TemporaryDirectory() as directory:
                control = Path(directory).resolve()
                live.write(control / 'result', result)
                live.write(control / 'started-A', ticket)
                live.write(control / 'response-A', receipt)
                with self.assertRaises(ValueError) as error:
                    launcher.verify_cleanup(record, control, observed)
                self.assertIn('REFUSED A stage=after-render reason=revision' + suffix, str(error.exception))

        for case, wrong_result, wrong_ticket, wrong_receipt in (
            ('missing response', result, ticket, None),
            ('foreign build', result.replace(build.encode(), b'foreign'), ticket, refusal),
            ('foreign ticket', result, (run + '-B\n').encode(), refusal),
            ('duplicate reason', result, ticket, refusal + b'reason=revision\n'),
            ('untrusted reason', result, ticket, refusal.replace(b'reason=revision', b'reason=untrusted payload')),
            ('partial trace', result, ticket, refusal + b'revision_before=7\n'),
        ):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                control = Path(directory).resolve()
                live.write(control / 'result', wrong_result)
                live.write(control / 'started-A', wrong_ticket)
                if wrong_receipt is not None:
                    live.write(control / 'response-A', wrong_receipt)
                with self.assertRaises((ValueError, OSError)) as error:
                    launcher.verify_cleanup(record, control, observed)
                self.assertNotIn('REFUSED A stage=after-render', str(error.exception))
                self.assertNotIn('untrusted payload', str(error.exception))

    def test_reference_success_still_requires_owned_cleanup_proof(self):
        launcher = reference_launcher()
        run = 'a' * 32
        build = 'b' * 40 + ':' + run
        record = {'run_id': run, 'build_id': build}
        observed = {'pid': 123, 'start': '456.000007'}
        result = (f'AEHL-CAL-RESULT-2\nbuild={build}\nstatus=LISTED_APPLIED_QUEUE_EXPORTED\n'
                  'stage=queue-control\nkey=796\ncleanup=PASS\ncleanup_safe=YES\n'
                  'render=QUEUE_PIXEL_CHECK_PENDING\n').encode()
        proof = (f'AEHL-CAL-CLEANUP-1\nbuild={build}\npid=123\nbirth=456000007\n'
                 'AEHL-CAL-OWNED-1\n15\n').encode()
        with tempfile.TemporaryDirectory() as directory:
            control = Path(directory).resolve()
            live.write(control / 'result', result)
            with self.assertRaises((ValueError, OSError)):
                launcher.verify_cleanup(record, control, observed)
            live.write(control / 'cleanup-safe', proof)
            launcher.verify_cleanup(record, control, observed)
            with self.assertRaises(ValueError):
                launcher.verify_cleanup(record, control, dict(observed, pid=124))

    def test_native_revision_field_with_capability_suffix_and_malformed_receipts(self):
        with tempfile.TemporaryDirectory(prefix='aehl-queue-revision-') as directory:
            binary=Path(directory)/'read'
            compiler=shutil.which('clang++') or shutil.which('g++')
            self.assertIsNotNone(compiler)
            subprocess.run([compiler,'-std=c++17','-Wall','-Wextra','-Werror',str(ROOT/'tests/queue_script_source.cpp'),'-o',str(binary)],
                           check=True,capture_output=True,timeout=45)
            receipt=b'AEHL-CAL-QUEUE-1\nstatus=DONE\nrevision=34\ninventory_complete=YES\ntemplates=png:PNG%20Sequence:RGB;\nselected_template=png\n'
            result=subprocess.run([str(binary),'--revision'],input=receipt,capture_output=True,timeout=10)
            self.assertEqual((result.returncode,result.stdout),(0,b'34\n'))
            for bad in [receipt.replace(b'revision=34',b'revision=0'),receipt.replace(b'revision=34',b'revision=034'),
                        receipt+b'revision=35\n',b'x\nrevision=34',b'x\nrevision=34x\n',b'x'*4096,
                        b'x\nrevision=9007199254740992\n']:
                self.assertNotEqual(subprocess.run([str(binary),'--revision'],input=bad,capture_output=True,timeout=10).returncode,0)

    def test_all_png_filters_rgb_rgba_match_independent_oracle(self):
        for channels in (3,4):
            for filter_type in range(5):
                pixels,metadata=live.png.decode(image(channels,filter_type))
                self.assertEqual(pixels,live.oracle.expected(64,48,0x345678,'RGBA8'))
                self.assertEqual(metadata['source_channels'],channels)

    def test_reject_corruption_truncation_trailing_duplicate_and_unknown_critical(self):
        good=image();bad=bytearray(good);bad[40]^=1
        for data in (bytes(bad),good[:-1],good+b'x',good[:8]+good[8:33]+good[8:],
                     good[:33]+chunk(b'ABCD',b'x')+good[33:],good[:33]+chunk(b'tRNS',b'\0'*6)+good[33:]):
            with self.assertRaises(ValueError):live.png.decode(data)

    def test_bounded_decompression_invalid_filter_depth_dimensions_and_stream(self):
        for width,depth,filter_type,raw in [(65,8,0,None),(64,16,0,None),(64,8,5,None),
                                           (64,8,0,b'x'*1000000),(64,8,0,b'x')]:
            header=struct.pack('>IIBBBBB',width,48,depth,6,0,0,0)
            pixels=raw if raw is not None else (bytes([filter_type])+b'\0'*256)*48
            data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b'')
            with self.assertRaises(ValueError):live.png.decode(data)

    def test_separate_queue_request_does_not_select_async(self):
        record={'token':'a'*32,'bundles':[{}, {'binary_sha256':'d'*64}]}
        observed={'pid':123,'start':'456.000007'}
        queue=live.request(record,observed,1000,True).decode().split()
        self.assertEqual(queue[5],'OWNED-STARTUP-QUEUE-CONTROL')
        self.assertEqual(live.request(record,observed,1000).decode().split()[5],'OWNED-STARTUP-APPLY-RENDER')

    def test_queue_completion_provenance_counter_and_pixels_are_separate(self):
        record={'build_id':'own-build','seed':0x345678}
        result=b'AEHL-CAL-RESULT-2\nbuild=own-build\nstatus=LISTED_APPLIED_QUEUE_EXPORTED\nrender=QUEUE_PIXEL_CHECK_PENDING\ncleanup=PASS\ncleanup_safe=YES\nkey=796\n'
        metadata=b'AEHL-CAL-QUEUE-FRAME-1\nbuild=own-build\nkey=796\ncounter_before=0\ncounter_after=1\nworking_space=NONE\nrevision=7\n'
        queue=b'AEHL-CAL-QUEUE-1\nstatus=DONE\nformat=PNG Sequence\nchannels=RGB + Alpha\nwidth=64\nheight=48\ntime=1/24\nduration=1/24\nrevision=7\ninventory_complete=YES\ntemplates=Frame:PNG%20Sequence:RGB%20%2B%20Alpha;\nselected_template=Frame\n'
        self.assertEqual(live.verify_queue(record,result,metadata,queue,image())['pixels']['pixel_status'],'PASS')
        for r,m,q,p in [(result.replace(b'own-build',b'other'),metadata,queue,image()),
                        (result,metadata.replace(b'counter_after=1',b'counter_after=0'),queue,image()),
                        (result.replace(b'cleanup_safe=YES',b'cleanup_safe=NO'),metadata,queue,image()),
                        (result,metadata,queue.replace(b'DONE',b'USER_STOPPED'),image()),
                        (result,metadata,queue,image(seed=0x345679)),(result,metadata,queue,image(channels=3)),
                        (result,metadata.replace(b'revision=7',b'revision=8'),queue,image()),
                        (result,metadata,queue.replace(b'selected_template=Frame',b'selected_template=Other'),image()),
                        (result,metadata,queue.replace(b'inventory_complete=YES',b'inventory_complete=NO'),image())]:
            with self.assertRaises(ValueError):live.verify_queue(record,r,m,q,p)

    def test_actual_generated_script_refusals_and_single_render(self):
        with tempfile.TemporaryDirectory(prefix='aehl-queue-script-') as directory:
            root=Path(directory);binary=root/'generate';script=root/'queue.jsx'
            compiler=shutil.which('clang++') or shutil.which('g++')
            self.assertIsNotNone(compiler)
            subprocess.run([compiler,'-std=c++17','-Wall','-Wextra','-Werror',str(ROOT/'tests/queue_script_source.cpp'),'-o',str(binary)],
                           check=True,capture_output=True,timeout=45)
            script.write_bytes(subprocess.run([str(binary)],check=True,capture_output=True,timeout=10).stdout)
            output=subprocess.run(['node',str(ROOT/'tests/startup_queue_script.mjs'),str(script)],
                                  check=True,capture_output=True,timeout=15)
            self.assertEqual(output.stdout,b'QUEUE_SCRIPT_CASES=40 PASS; model-only; Adobe_calls=0\n')

    def test_template_inventory_is_bounded_encoded_and_selects_first_observed_png(self):
        good={'inventory_complete':'YES','templates':'Movie:QuickTime:RGB;Frame%3A%3B:PNG%20Sequence:RGB;',
              'selected_template':'Frame%3A%3B','channels':'RGB'}
        self.assertEqual(live.queue_templates(good)['selected'],'Frame:;')
        for delta in [{'templates':'Frame:PNG%20Sequence:RGB;Frame:PNG%20Sequence:RGB;'},
                      {'templates':'Frame:PNG%ZZSequence:RGB;'}, {'templates':'x'*2601},
                      {'templates':'Frame:PNG%20Sequence:RGB'}, {'selected_template':'%ff'},
                      {'templates':'Frame:PNG%20Sequence:RGB;', 'selected_template':'Movie'},
                      {'inventory_complete':'NO'}, {'channels':'Alpha'}]:
            with self.assertRaises((ValueError,UnicodeError)):live.queue_templates(dict(good,**delta))
