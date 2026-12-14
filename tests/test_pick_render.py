"""Check the manual render launch and report without starting After Effects."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from experiments.marker_bridge import generic
from test_runtime_selection_launch import launch


class PickCatalog(unittest.TestCase):
    def test_catalog_offers_unknown_names_in_all_three_classes(self):
        with TemporaryDirectory() as path:
            root = Path(path).resolve()
            out, folder = root / 'out', root / 'source'
            out.mkdir()
            folder.mkdir()
            sources = [folder / (name + '.plugin') for name in ('Independent', 'Sample One', 'Third Example')]
            for source in sources:
                source.mkdir()
            (folder / 'Linked.plugin').symlink_to(sources[0])
            (folder / 'Unknown Class.plugin').mkdir()
            record = dict(pick_render=True, generic='universal', generic_auto=False, slotset=list(generic.SLOTSET))
            original = deepcopy(record)
            events = []

            def probe(current, output, source):
                self.assertEqual(current, original)
                self.assertEqual(output, out)
                self.assertEqual(events[-1], 'ready guard')
                events.append(source.name)
                if source not in sources:
                    raise ValueError('unsupported PiPL')
                index = sources.index(source)
                flags, flags2 = generic.SLOTSET[index]
                return dict(generic_slot_index=index,
                            generic_guest=dict(name='Unrecognized ' + str(index), match='New.Effect.' + str(index),
                                               flags=flags, flags2=flags2, sha256=str(index+1) * 64))

            with patch.object(launch, 'ops', SimpleNamespace(OUT=out)), \
                 patch.object(launch, 'generic_package', return_value=SimpleNamespace(bind_runtime=probe)):
                choices = launch.runtime_catalog(record, folder, lambda: events.append('ready guard'))
            self.assertEqual(set(choices), set(sources))
            self.assertEqual(len(events), 8)
            self.assertEqual(record, original)


class PickIsolation(unittest.TestCase):
    def test_sandbox_probe_checks_original_binary_before_private_copy_exists(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            original = root / 'Unseen.plugin'
            original.mkdir()
            private = root / 'private' / original.name
            executable = Path('Contents/MacOS/CustomBinary')
            candidates = {original: dict(bundle=str(private), module=str(private / executable))}
            record = dict(config={'calibration_module': '/observer'},
                          slotset=[dict(module='/slot0'), dict(module='/slot1'), dict(module='/slot2')])
            with patch.object(launch, 'ops', SimpleNamespace(preflight=SimpleNamespace(HOST='/host'))), \
                 patch.object(launch.subprocess, 'run', return_value=SimpleNamespace(
                     returncode=0, stdout=b'ISOLATED\n', stderr=b'')) as run:
                launch.pick_isolation(record, candidates)
            args = run.call_args.args[0]
            self.assertIn(str(original / executable), args)
            self.assertIn(str(original / 'Contents/Info.plist'), args)
            self.assertNotIn(str(private / executable), args)


class PickReady(unittest.TestCase):
    def test_external_choices_wait_for_authenticated_ready(self):
        for ready in (False, True):
            with self.subTest(ready=ready), TemporaryDirectory() as directory:
                out = Path(directory).resolve()
                folder = out / 'new-choices'
                folder.mkdir(mode=0o700)
                identity = generic.private_identity(folder)
                catalog = {out / 'Installed.plugin': dict(sha256='a'*64)}
                record = dict(pick_render=True, generic_auto=False, generic_runtime=True, generic='universal', slotset=[])
                events = []

                def launched(*args, **kwargs):
                    self.assertFalse(list(folder.iterdir()))
                    self.assertEqual(kwargs['isolated_bundle'], tuple(catalog))
                    if not ready:
                        raise ValueError('unverified ready')
                    events.append('ready')
                    return object(), {}, lambda: events.append('guard'), None

                def reload(*args):
                    args[-2]()
                    events.append('reload')
                    raise ValueError('stop after ready')

                ops = SimpleNamespace(OUT=out, private_directory=lambda p, **_: p.mkdir(),
                                      record=lambda name, _: events.append(name), installed=lambda: None)
                with patch.object(launch, 'ops', ops), patch.object(launch, 'manifest', return_value=record), \
                     patch.object(launch, 'pick_isolation', return_value='b'*64), \
                     patch.object(launch, 'launch_host', side_effect=launched), \
                     patch.object(launch, 'reload_choices', side_effect=reload):
                    with self.assertRaisesRegex(ValueError, 'stop after ready' if ready else 'unverified ready'):
                        launch.run_host({}, runtime_folder=folder, catalog=catalog,
                                        external=dict(identity=identity, stage=True))
                expected = ['choices-before.json']
                if ready:
                    expected.extend(('ready','guard','reload'))
                self.assertEqual(events, expected)


class PickReload(unittest.TestCase):
    def test_refresh_receipt_and_reloaded_inventory_are_both_bound(self):
        for failure in (None, 'receipt', 'inventory'):
            with self.subTest(failure=failure), TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                control = root / 'control'
                control.mkdir()
                ready = control / 'ready'
                ready.write_bytes(b'owned ready\n')
                folder = root / 'choices'
                folder.mkdir(mode=0o700)
                identity = generic.private_identity(folder)
                expected = {folder / 'Unknown.plugin': dict(sha256='a'*64)}
                updated = expected if failure != 'inventory' else {folder / 'Other.plugin': dict(sha256='b'*64)}
                report = dict(choice_origin=dict(empty_before_launch_ns=ready.stat().st_mtime_ns-1))

                def publish(_control, raw, leaf):
                    (control / leaf).write_bytes(raw)

                def wait(leaf, stop):
                    request = (control / 'pick-reload').read_bytes()
                    self.assertIn(b'OWNED-GENERIC-RELOAD', request)
                    (control / leaf).write_bytes(request + b'bad' if failure == 'receipt' else request)

                ops = SimpleNamespace(sha=lambda _: 'a'*64, record=lambda *_: None, read=lambda p,_: p.read_bytes())
                with patch.object(launch, 'ops', ops), patch.object(launch, 'generic_package', return_value=generic), \
                     patch.object(launch.live, 'publish', side_effect=publish), \
                     patch.object(launch, 'runtime_pick', return_value=b' OWNED-GENERIC-PICK observer\n'), \
                     patch.object(launch, 'stage_choices', return_value=expected), \
                     patch.object(launch, 'runtime_catalog', return_value=updated):
                    args = ({}, folder, {}, dict(identity=identity, stage=True), report, control,
                            dict(pid=42), 1000, 1100, lambda: None, wait)
                    if failure:
                        with self.assertRaises(ValueError):
                            launch.reload_choices(*args)
                        self.assertNotIn('choice_refreshed', report)
                    else:
                        self.assertEqual(launch.reload_choices(*args), expected)
                        self.assertEqual(report['choice_refreshed']['candidates'], {str(next(iter(expected))): 'a'*64})


class PickStage(unittest.TestCase):
    def test_new_choices_publish_only_the_pinned_inventory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            folder, out, source = root / 'choices', root / 'out', root / 'Unlisted.plugin'
            folder.mkdir(mode=0o700)
            out.mkdir(mode=0o700)
            binary = Path('Contents/MacOS/Unlisted')
            original = source / binary
            original.parent.mkdir(parents=True)
            original.write_bytes(b'original')
            pinned = out / 'private' / source.name
            guest = dict(bundle=str(pinned), module=str(pinned / binary),
                         files={str(binary): launch.hashlib.sha256(b'original').hexdigest()})
            identity = generic.private_identity(folder)
            kit = SimpleNamespace(private_identity=generic.private_identity, private_root=lambda *_: out / 'private',
                                  selection=lambda *_: guest, copy_bundle=generic.copy_bundle,
                                  inventory=lambda p: (p / binary).read_bytes())
            ops = SimpleNamespace(OUT=out, rename_exclusive=lambda src,dst: src.rename(dst))
            with patch.object(launch, 'ops', ops), patch.object(launch, 'generic_package', return_value=kit):
                original.write_bytes(b'tampered')
                with self.assertRaisesRegex(ValueError, 'source changed'):
                    launch.stage_choices({}, folder, {source: guest}, identity, lambda: None)
                self.assertFalse(list(folder.iterdir()))
                original.write_bytes(b'original')
                moved = out / 'choice-stage-0'
                moved.rename(out / 'failed-stage')
                staged = launch.stage_choices({}, folder, {source: guest}, identity, lambda: None)
                self.assertEqual(staged, {folder / source.name: guest})
                self.assertEqual((folder / source.name / binary).read_bytes(), b'original')


class PickSelection(unittest.TestCase):
    def setUp(self):
        self.out = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.control = self.out / 'control'
        self.control.mkdir()
        self.listed = self.out / 'Listed.plugin'
        self.source = self.out / 'Unlisted.plugin'
        self.record = dict(pick_render=True, generic='universal', generic_auto=False,
                           build_id='a'*40+':'+'b'*32, token='c'*32,
                           bundles=[{}, dict(binary_sha256='d'*64)])
        self.observed = dict(pid=43, start='101.15')
        self.guest = dict(sha256='e'*64, match='Unseen.Effect')
        self.catalog = {self.listed: self.guest}
        self.events = []
        self.proof = {'image': 'ABSENT', 'guest_matches': '0'}
        self.change = False

        def publish(control, data, name):
            self.events.append('publish:' + name)
            (control / name).write_bytes(data)

        def bind(record, out, source):
            self.events.append('bind')
            return dict(record, generic_source=str(source), generic_guest=self.guest, generic_slot_index=0)

        def proof(*_):
            self.events.append('proof')
            if self.proof['image'] != 'ABSENT':
                raise ValueError('resident guest')
            return self.proof

        def wait(name, _stop):
            self.events.append('wait:' + name)
            if name == 'generic-choice':
                (self.control / name).write_text(str(self.source)+'\n', encoding='utf-8')
            if name == 'absence-proof' and self.change:
                (self.control / 'generic-choice').write_text(str(self.listed)+'\n', encoding='utf-8')

        self.wait = wait
        kit = SimpleNamespace(bind_runtime=bind)
        ops = SimpleNamespace(OUT=self.out, read=lambda p, _: p.read_bytes(),
                              record=lambda name,_: self.events.append(name),
                              private_directory=lambda *args, **opts: None)
        self.enterContext(patch.object(launch, 'manifest', return_value=self.record))
        self.enterContext(patch.object(launch, 'ops', ops))
        self.enterContext(patch.object(launch, 'generic_package', return_value=kit))
        self.enterContext(patch.object(launch, 'isolation_prefix', return_value=['policy']))
        self.enterContext(patch.object(launch.live, 'publish', side_effect=publish))
        self.enterContext(patch.object(launch, 'inspect_runtime', side_effect=lambda *_: self.events.append('inspect')))
        self.enterContext(patch.object(launch.reference, 'absence_request', return_value=b'absence\n'))
        self.enterContext(patch.object(launch.reference, 'absence_proof', side_effect=proof))

    def select(self):
        return launch.runtime_selection(self.record, None, self.control, self.observed, 550, 560,
                                        lambda: None, self.wait, self.catalog)

    def test_unseen_choice_requires_absence_before_capture(self):
        selected = self.select()
        self.assertEqual(selected['generic_source'], str(self.source))
        self.assertTrue(selected['generic_browse'])
        self.assertEqual(selected['initial_absence'], self.proof)
        self.assertEqual(self.events, ['publish:generic-catalog', 'publish:generic-pick', 'wait:generic-choice', 'bind',
                                       'absence-intent.json', 'publish:absence-request', 'wait:absence-proof',
                                       'proof', 'inspect'])

    def test_resident_guest_refuses_before_capture(self):
        self.proof['image'] = 'PRESENT'
        with self.assertRaisesRegex(ValueError, 'resident guest'):
            self.select()
        self.assertNotIn('inspect', self.events)

    def test_changed_catalog_identity_refuses_before_absence(self):
        self.source = self.listed
        self.catalog[self.listed] = dict(self.guest, sha256='f'*64)
        with self.assertRaisesRegex(ValueError, 'изменился'):
            self.select()
        self.assertNotIn('publish:absence-request', self.events)

    def test_changed_choice_cannot_authorize_staging(self):
        self.change = True
        with self.assertRaises(ValueError):
            self.select()
        self.assertFalse((self.control / 'generic-candidate').exists())


class PickReport(unittest.TestCase):
    def test_manual_render_rejects_missing_or_unbound_evidence(self):
        slots = [dict(flags=f, flags2=f2, match='Slot ' + str(i), sha256=str(i) * 64, pipl_sha256=str(i+3) * 64)
                 for i, (f, f2) in enumerate(generic.SLOTSET, 1)]
        owner = dict(pid=133, start='100.15')
        match = 'UnseenVendor.One'
        proof = dict(image='ABSENT', guest_matches='0', count='14', traversed='14', terminal='EXPLICIT_NONE',
                     registry_sha256='a' * 64, slot='0', flags=str(slots[0]['flags']), flags2=str(slots[0]['flags2']),
                     pid=str(owner['pid']), birth=str(launch.live.birth(owner)),
                     match_hex=match.encode().hex(), uuid='b' * 32)
        frames = dict(scope='BRIDGE_PICK_RENDER', scene_profile='pick', pixel_status='PASS',
                      native_comparison='NOT_RUN', different_pixels=12, visual_change=True, license='UNKNOWN',
                      repeat_identical=True, render_only=True,
                      jobs={state: {'rgba_sha256': rgba * 64} for state, rgba in (('OFF','a'), ('ON','b'), ('REPEAT','b'))})
        report = dict(pick_render=True, selection='MANUAL', registration_scope='BRIDGE_ONLY',
                      registration='PASS', application='PASS', render='PASS', frames=frames, license='UNKNOWN',
                      generic_slot_index=0, slot_pins=slots, slot_sha256=slots[0]['sha256'],
                      pipl_sha256=slots[0]['pipl_sha256'], absence_proof=proof, owned_process=owner,
                      generic_capture='GENERIC_CAPTURE=PASS\n', generic_engine_sha256='c'*64,
                      isolation_policy_sha256='e'*64, generic_catalog_sha256='f'*64,
                      generic_guest=dict(match=match, uuid=proof['uuid'], flags=slots[0]['flags'],
                                         flags2=slots[0]['flags2'], sha256='d'*64),
                      generic={stage: dict(proof) for stage in ('before','connected','after')},
                      absence=True, cleanup='RESTORED', recovery_only=False, exit_code=0)
        self.assertTrue(launch.pick_status(report))
        self.assertEqual(launch.final_status(report), 'PASS')
        for key, value in (
            ('selection','DIAGNOSTIC'), ('generic_capture','NOT_RUN'), ('generic_slot_index',1),
            ('native_reference_sha256','f'*64),
        ):
            with self.subTest(key=key):
                self.assertFalse(launch.pick_status(dict(report, **{key: value})))
        for key, value in (
            ('different_pixels',0), ('different_pixels',True), ('visual_change',False), ('jobs',{'OFF':None}),
            ('pixel_status','NOT_VERIFIED'), ('native_comparison','PASS'), ('license','PASS'),
            ('repeat_identical', False),
            ('jobs', dict(frames['jobs'], REPEAT=dict(rgba_sha256='c'*64))),
            ('jobs', dict.fromkeys(frames['jobs'])),
        ):
            with self.subTest(frame_key=key):
                self.assertFalse(launch.pick_status(dict(report, frames=dict(frames, **{key: value}))))
        for key, value in (('guest_matches','1'), ('image','PRESENT'), ('uuid','d'*32), ('pid','134'), ('flags','0'), ('flags2','0')):
            with self.subTest(proof_key=key):
                self.assertFalse(launch.pick_status(dict(report, absence_proof=dict(proof, **{key: value}))))


if __name__ == '__main__':
    unittest.main()
