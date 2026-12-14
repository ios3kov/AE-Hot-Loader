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

    def test_runtime_selection_is_bound_to_source_request_and_process(self):
        ref = base.REFERENCE
        record = dict(self.record, generic_runtime=True, token='f'*32, generic_source='/Input/Test.plugin',
                      bundles=[{}, dict(binary_sha256='1'*64)])
        descriptor = b'test descriptor\n'
        import hashlib
        deadline = 4000000000
        raw = ref.live.request(record, self.owner, deadline, queue_mode=True)
        mode = b' OWNED-STARTUP-QUEUE-CONTROL '
        leaves = {
            'request': raw.replace(mode, b' OWNED-GENERIC-OPACITY ')[:-1] + b' ' +
                       hashlib.sha256(descriptor).hexdigest().encode() + b'\n',
            'generic-candidate': descriptor,
            'generic-pick': raw.replace(mode, b' OWNED-GENERIC-PICK '),
            'generic-choice': b'/Input/Test.plugin\n',
        }
        for leaf, data in leaves.items():
            write_receipt(self.control, leaf, data)

        def verify(owner=self.owner):
            return ref.verify_runtime_selection(record, self.control, owner)

        with patch.object(ref.live, 'generic_package') as loader:
            loader.return_value.descriptor.return_value = descriptor
            self.assertEqual(verify()['source'], record['generic_source'])
            loader.return_value.descriptor.assert_called_once_with(record, self.owner, deadline)
            for leaf, data in leaves.items():
                with self.subTest(leaf=leaf):
                    path = self.control / leaf
                    path.write_bytes(data+b'x')
                    with self.assertRaises(ValueError):
                        verify()
                    path.write_bytes(data)
            with self.assertRaises(ValueError):
                verify(dict(self.owner, pid=1002))
            catalog = self.control / 'generic-catalog'
            write_receipt(self.control, catalog.name, b'x')
            pick = self.control / 'generic-pick'

            def bind(data):
                catalog.write_bytes(data)
                digest = hashlib.sha256(data).hexdigest().encode()
                pick.write_bytes(leaves['generic-pick'][:-1] + b' ' + digest + b'\n')

            first = b'/Input/A.plugin'.hex().encode() + b'\n'
            chosen = leaves['generic-choice'][:-1].hex().encode() + b'\n'
            for invalid in (first, chosen + first, chosen * 2, chosen[:-1], chosen.upper(),
                            b'00\n' + chosen, b'/Bad/A.plugin'.hex().encode() + b'\n' + chosen,
                            b'/Input/../Test.plugin'.hex().encode() + b'\n' + chosen):
                bind(invalid)
                with self.assertRaises(ValueError):
                    verify()
            bind(first + chosen)
            self.assertEqual(verify()['catalog_count'], 2)
            catalog.write_bytes(chosen)
            with self.assertRaises(ValueError):
                verify()
            record['generic_auto'] = True
            with self.assertRaises(ValueError):
                verify()
            (self.control / 'generic-choice').unlink()
            (self.control / 'generic-pick').unlink()
            with self.assertRaises(ValueError):
                verify()
            catalog.unlink()
            self.assertEqual(verify()['deadline'], deadline)
            loader.return_value.descriptor.return_value = b'changed\n'
            with self.assertRaises(ValueError):
                verify()

    def test_unbound_observer_and_runtime_profile_cannot_be_interchanged(self):
        live = base.REFERENCE.live
        run, build = self.record['run_id'], self.record['build_id']
        match, label = 'AEHL.G.' + run[:24], 'AEHL Slot ' + run[:12]
        engine = str(self.control / 'GenericBridge.o')
        shared = ['-DAEHL_BUILD_ID="' + build + '"', '-DAEHL_MARKER_SEED=' + str(self.record['seed']) + 'u']
        mode = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_GENERIC_BRIDGE=1']
        marker = shared + ['-DAEHL_MARKER_NAME="' + label + '"', '-DAEHL_MARKER_MATCH="' + match + '"'] + mode
        marker += [engine, '-DAEHL_GENERIC_FLAGS=133u', '-DAEHL_GENERIC_FLAGS2=12u', '-DAEHL_GENERIC_VERSION=0x8001']
        observer = shared + mode + ['-DAEHL_SIMPLEST=1', '-DAEHL_GENERIC_RUNTIME=1']
        config = dict(calibration_match=match, calibration_name=label, calibration_build=build, calibration_token='token')
        unbound = dict(self.record, generic_runtime=True, generic_flags=133, generic_flags2=12, token='token',
                       marker_version=0x8001, config=config, generic_engine_command=mode[::-1]+['-o',engine],
                       bundles=[dict(build_id=build, command=c) for c in (marker, observer)])
        guest = unbound.pop('generic_guest')
        bound = dict(unbound, generic_guest=guest, generic_source='/Input/Test.plugin')
        with patch.object(live, 'generic_package') as package:
            live.verify_generic(unbound, self.control)
            live.verify_generic(bound, self.control, installed=True)
            with self.assertRaises(ValueError):
                live.verify_generic(bound, self.control)
            with self.assertRaises(ValueError):
                live.verify_generic(dict(bound,generic_flags=134), self.control, installed=True)
            observer.pop()
            with self.assertRaises(ValueError):
                live.verify_generic(unbound, self.control)
            self.assertEqual(package.return_value.verify.call_count, 2)

    def test_runtime_publication_rejects_unknown_leaves_and_oversized_requests(self):
        for leaf, size in [('generic-pick', 1025), ('generic-candidate', 600*1024+1),
                           ('generic-catalog', 65569), ('generic-candidate', 0), ('generic-choice', 10), ('../outside', 10)]:
            with self.subTest(leaf=leaf, size=size), self.assertRaises(ValueError):
                base.REFERENCE.live.publish(self.control, b'x' * size, leaf)


class DispatchTests(unittest.TestCase):
    def test_universal_callback_accounting(self):
        valid = dict(build='b', query_enter=2, query_exit=2, query_error=0, pre_enter=4,
                     pre_exit=4, pre_error=0, stage='PRE_EXIT', error=0)

        def verify(**changes):
            raw = base.receipt('AEHL-GENERIC-DISPATCH-1', dict(valid, **changes))
            return base.REFERENCE.verify_dispatch('b', {'pre_renders': '4'}, raw)

        self.assertEqual(verify()['pre_exit'], '4')
        self.assertEqual(verify(stage='QUERY_EXIT')['stage'], 'QUERY_EXIT')
        self.assertEqual(verify(query_enter=0, query_exit=0)['query_enter'], '0')
        for change in (dict(build='other'), dict(stage='PRE_ENTER'), dict(query_exit=0),
                       dict(stage='QUERY_EXIT', query_enter=0, query_exit=0),
                       dict(pre_enter=5, pre_exit=5), dict(pre_error=1), dict(query_error=1),
                       dict(pre_exit=0), dict(error=-1), dict(extra=0), dict(pre_enter='04')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(**change)
