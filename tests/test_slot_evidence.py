"""Fixed on-disk records for the slot lifecycle and opacity comparison."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_simplest_reference as base
from test_compatibility_reference import write_completed_run, write_receipt, write_frames


class SlotEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        control = self.control = Path(self.tmp.name).resolve()
        sample = base.SimplestReferenceTests()
        sample.setUp()
        record = self.record = sample.record.copy()
        del record['simplest']
        run = record['run_id']
        spec = dict(match='Effect X', uuid='a'*32, sha256=base.REFERENCE.live.SIMPLEST_SHA,
                    entry='EntryX', flags=133, flags2=12, eVER=445)
        record.update(generic='opacity', generic_guest=spec, generic_auto=False,
                      match_name='AEHL.G.'+run[:24], explicit_terminal=True, reference_queue=True,
                      config=dict(calibration_name='AEHL Slot '+run[:12]))
        self.owner = dict(pid=1001, start='12345.234567')
        write_completed_run(control, record, self.owner, base.KEY, stage='queue-control',
                            project_revision=16, names_revision=1)
        frames = {}
        for state, (before, after) in dict(A=(0,1), B=(1,2), OFF=(2,2)).items():
            meta, queue, image = sample.frames[state]
            meta = meta.replace(b'counter_before=NA', f'counter_before={before}'.encode())
            meta = meta.replace(b'counter_after=NA', f'counter_after={after}'.encode())
            frames[state] = meta, queue, image
        write_frames(control, run, frames, dict(A=1, B=2, OFF=2))
        write_receipt(control, 'generic-started', (record['build_id'] + '\n').encode())
        write_receipt(control, 'generic-selection', ('CONNECT|0|' + spec['sha256'] + '\n').encode())
        fixed = dict(build=record['build_id'], key=base.KEY, pid=1001, birth=12345234567,
                     count=2, traversed=2, terminal='EXPLICIT_NONE', registry_sha256='b'*64,
                     guest_matches=0, sha256=spec['sha256'], uuid=spec['uuid'], entry='EntryX',
                     match_hex=spec['match'].encode().hex(), failures=0, error=0, command=0)
        fixed.update(dict.fromkeys(['global','parameters','sequences','params','renders',
                                    'pre_renders','smart_renders','flags','flags2','effect_version'], 0))
        for step in ('before','connected','after'):
            values = dict(fixed, image='ABSENT' if step=='before' else 'EXACT_RESIDENT_IMAGE',
                          phase=0 if step=='before' else 2)
            if step=='after':
                values.update({'global':1}, parameters=1, sequences=1, params=2, renders=2,
                              flags=133, flags2=12, effect_version=445)
            write_receipt(control, 'generic-'+step, base.receipt('AEHL-GENERIC-1', values))

    def check(self):
        with patch.object(base.REFERENCE.live, 'verify_generic') as verify:
            result = base.REFERENCE.evidence(self.record, self.control, self.owner)
            verify.assert_called_once_with(self.record, self.control.parent, installed=True)
            return result

    def test_selection_and_reference(self):
        result = self.check()
        self.assertEqual(result['selection'], 'MANUAL')
        self.assertEqual(result['frames']['native_comparison'], 'PASS')
        self.record['generic_auto'] = True
        self.assertEqual(self.check()['selection'], 'DIAGNOSTIC')

    def test_substitution_stale_counters_and_missing_callbacks(self):
        for leaf, old, new in [('selection', b'CONNECT|0', b'CONNECT|1'),
                               ('connected', b'phase=2', b'phase=3'),
                               ('before', b'ABSENT', b'EXACT_RESIDENT_IMAGE'),
                               ('after', b'pid=1001', b'pid=1002'),
                               ('after', b'flags=133', b'flags=134'),
                               ('after', b'sequences=1', b'sequences=0'),
                               ('after', b'failures=0', b'failures=1'),
                               ('after', b'renders=2', b'renders=3')]:
            with self.subTest(field=old):
                path = self.control / ('generic-'+leaf)
                original = path.read_bytes()
                self.assertIn(old,original)
                path.write_bytes(original.replace(old,new))
                with self.assertRaises(ValueError):
                    self.check()
                path.write_bytes(original)

    def test_opacity_rejects_existing_guest_even_if_all_snapshots_agree(self):
        for label in ('before', 'connected', 'after'):
            path = self.control / ('generic-' + label)
            path.write_bytes(path.read_bytes().replace(b'guest_matches=0', b'guest_matches=1'))
        with self.assertRaisesRegex(ValueError, 'invalid selected effect'):
            self.check()

    def test_motion_requires_fresh_counts_only_for_enabled_jobs(self):
        import test_compatibility_reference as motion
        sample = motion.RsmbCompatibilityTests()
        sample.setUp()
        record = dict(sample.record, generic='motion')
        del record['compatibility']
        frames = {}
        for state, (before, after) in dict(OFF_A=(0,0), OFF_B=(0,0), A=(0,1), B=(1,2)).items():
            meta, queue, image = sample.frames[state]
            meta = meta.replace(b'counter_before=NA', f'counter_before={before}'.encode())
            meta = meta.replace(b'counter_after=NA', f'counter_after={after}'.encode())
            frames[state] = meta, queue, image
        def check():
            return base.REFERENCE._motion_frames(record, base.KEY, frames, motion.RSMB, 14)
        self.assertEqual(check()['pixel_status'], 'PASS')
        meta, queue, image = frames['B']
        frames['B'] = meta.replace(b'counter_after=2', b'counter_after=1'), queue, image
        with self.assertRaisesRegex(ValueError, 'motion counter'):
            check()

    def test_sdk_count_is_pinned_independently_of_jsx_property_count(self):
        names = dict(count=2, installed_key=base.KEY, terminal='EXPLICIT_NONE')
        for scene, expected, rejected in [('motion', 14, (13, 15, 2)), ('opacity', 2, (1, 3, 14))]:
            record = dict(self.record, generic=scene)
            for count in (expected, *rejected):
                with self.subTest(scene=scene, count=count):
                    def read(name):
                        raw = (self.control / name).read_bytes()
                        return raw.replace(b'\nparams=2\n', f'\nparams={count}\n'.encode())
                    def verify():
                        return base.REFERENCE.verify_generic_registry(record, names, self.owner, read)
                    if count == expected:
                        self.assertEqual(verify()['after']['params'], str(expected))
                    else:
                        with self.assertRaisesRegex(ValueError, 'guest lifecycle'):
                            verify()
