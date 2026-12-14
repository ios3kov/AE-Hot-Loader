"""Verify process-bound guest absence without launching AE."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_simplest_project import LAUNCHER

REF = LAUNCHER.reference
OWNER = dict(pid=42, start='100.15', executable='/owned/After Effects')
DEADLINE = 1100
BUILD = '1' * 40 + ':' + '2' * 32
TOKEN = '3' * 32
OBSERVER = '4' * 64
UUID = '5' * 32
REGISTRY = '6' * 64
SOURCE = '/test/Owned Effects/S_Glow.plugin'
IMAGE = '/owned/private/S_Glow.plugin/Contents/MacOS/S_Glow'


def record():
    return dict(isolated_glow=True, scene_pair=True, generic='universal', build_id=BUILD, token=TOKEN,
                bundles=[{}, {'binary_sha256': OBSERVER}], scene_records={
                    'glow': {'generic_source': SOURCE,
                             'generic_guest': {'module': IMAGE, 'match': 'S_Glow', 'uuid': UUID}}
                })


class IsolationPrefix(unittest.TestCase):
    def test_prefix_denies_only_exact_original_directory(self):
        with tempfile.TemporaryDirectory(prefix='isolation-profile-') as tmp:
            root = Path(tmp).resolve()
            original = root/'Vendor "Glow".plugin'
            original.mkdir()
            prefix = LAUNCHER.isolation_prefix(original)
            self.assertEqual(prefix[:2], ['/usr/bin/sandbox-exec', '-p'])
            policy = '(version 1)\n(allow default)\n(deny file-read* (subpath ' + json.dumps(str(original)) + '))\n'
            self.assertEqual(prefix[2:], [policy])
            self.assertNotIn(str(root/'private'), prefix[2])
            alias = root/'Other.plugin'
            alias.symlink_to(original, target_is_directory=True)
            for bad in (alias, original.with_name('missing.plugin'), Path('relative.plugin'), root):
                with self.subTest(path=bad), self.assertRaises(ValueError):
                    LAUNCHER.isolation_prefix(bad)

    def test_wrapper_must_exec_exact_host_without_changing_owner(self):
        wrapper = dict(OWNER, executable='/usr/bin/sandbox-exec')
        child = SimpleNamespace(pid=OWNER['pid'], poll=lambda: None)
        preflight = SimpleNamespace(HOST=Path(OWNER['executable']))
        for followed, allowed in ((OWNER, True), (dict(OWNER, start='100.16'), False),
                                  (dict(OWNER, executable='/untrusted/After Effects'), False)):
            with patch.object(LAUNCHER, 'ops', SimpleNamespace(preflight=preflight)) as ops, \
                    patch.object(LAUNCHER.time, 'sleep'), \
                    patch.object(ops, 'process_identity', create=True, side_effect=[wrapper, followed]):
                if allowed:
                    self.assertEqual(LAUNCHER.host_after_exec(child, ['/usr/bin/sandbox-exec']), OWNER)
                else:
                    with self.assertRaises(ValueError):
                        LAUNCHER.host_after_exec(child, ['/usr/bin/sandbox-exec'])

    def test_sandbox_apply_failure_is_not_absence_evidence(self):
        sources = {'retime': Path('/owned/Twixtor.plugin'), 'glow': Path('/owned/S_Glow.plugin')}
        kit = SimpleNamespace(selection=lambda source, parent: {'module': str(source/'Contents/MacOS/main')})
        oracle = SimpleNamespace(verify_source=lambda *args: None)
        ops = SimpleNamespace(preflight=SimpleNamespace(HOST=Path(OWNER['executable'])))
        fixture = {'config': {'calibration_module': '/owned/Observer'}}
        prefix = ['/usr/bin/sandbox-exec', '-p', 'fixture policy']
        with patch.object(LAUNCHER, 'ops', ops), patch.object(LAUNCHER, 'generic_package', return_value=kit), \
                patch.object(REF, 'scene_oracle', return_value=oracle), \
                patch.object(LAUNCHER, 'isolation_prefix', return_value=prefix):
            for code, stdout, stderr, ok in ((71, b'', b'sandbox_apply: Operation not permitted', False),
                                             (0, b'ISOLATED\n', b'warning', False),
                                             (0, b'ISOLATED\n', b'', True)):
                response = subprocess.CompletedProcess([], code, stdout, stderr)
                with patch.object(LAUNCHER.subprocess, 'run', return_value=response) as run:
                    if ok:
                        self.assertEqual(LAUNCHER.isolation_check(fixture, sources),
                                         hashlib.sha256(prefix[2].encode()).hexdigest())
                    else:
                        with self.assertRaises(ValueError):
                            LAUNCHER.isolation_check(fixture, sources)
                    argv = run.call_args.args[0]
                    self.assertEqual(argv[:3], prefix)
                    self.assertEqual(argv[-3:], [str(sources['glow']/'Contents/MacOS/main'),
                                                  str(sources['glow']/'Contents/Info.plist'),
                                                  str(sources['glow']/'Contents/Resources')])


class AbsenceProof(unittest.TestCase):
    def setUp(self):
        self.control = Path('/owned/control')
        self.record = record()
        self.fields = dict(build=BUILD, pid='42', birth='100000015', registry_sha256=REGISTRY,
                           count='17', traversed='17', terminal='EXPLICIT_NONE', guest_matches='0',
                           image='ABSENT', match_hex=b'S_Glow'.hex(), basename_hex=b'S_Glow'.hex(),
                           uuid=UUID, source_sha256=hashlib.sha256(SOURCE.encode()).hexdigest())
        self.request = (
            f"AEHL-CAL-REQUEST-2 {TOKEN} 42 100000015 {DEADLINE} OWNED-GENERIC-ABSENCE {OBSERVER} "
            f"{self.fields['match_hex']} {self.fields['basename_hex']} {UUID} {self.fields['source_sha256']}\n"
        ).encode()
        self.files = {}
        self.enterContext(patch.object(REF.live, 'common', SimpleNamespace(read=lambda path, limit: self.files[path])))
        self.files[self.control/'absence-request'] = self.request
        self.proof(self.fields)

    def proof(self, fields):
        self.files[self.control/'absence-proof'] = ('AEHL-ABSENCE-1\n' + ''.join(
            f'{key}={value}\n' for key, value in fields.items())).encode()

    def test_exact_request_and_complete_proof(self):
        self.assertEqual(REF.absence_request(self.record, OWNER, DEADLINE), self.request)
        self.assertEqual(REF.absence_proof(self.record, self.control, OWNER, DEADLINE), self.fields)
        for changed in (self.request.replace(b' 42 ', b' 43 '), self.request.replace(b' 1100 ', b' 1101 ')):
            self.files[self.control/'absence-request'] = changed
            with self.assertRaises(ValueError):
                REF.absence_proof(self.record, self.control, OWNER, DEADLINE)

    def test_registered_image_stale_process_or_incomplete_scan_refuses(self):
        for field, changed in (('guest_matches', '1'), ('image', 'EXACT_RESIDENT_IMAGE'),
                               ('pid', '43'), ('birth', '100000016'), ('build', 'b'*64),
                               ('count', '0'), ('traversed', '16'), ('terminal', 'ASSUMED_NONE'),
                               ('registry_sha256', 'short'), ('uuid', '7'*32), ('source_sha256', '8'*64)):
            self.proof(dict(self.fields, **{field: changed}))
            with self.subTest(field=field), self.assertRaises(ValueError):
                REF.absence_proof(self.record, self.control, OWNER, DEADLINE)

    def test_registry_and_ghost_record_are_rechecked_across_both_scenes(self):
        def checked():
            frames = {p: {'generic': {s: dict(self.fields) for s in ('before', 'connected', 'after')}}
                      for p in ('retime', 'glow')}
            frames['retime']['generic']['before']['guest_matches'] = '1'
            return frames
        current = checked()
        REF._pair_absence(self.record, self.control, OWNER, current, DEADLINE)
        self.assertEqual(current['glow']['absence_proof'], self.fields)
        for profile, stage, key, value in (
            ('retime', 'connected', 'registry_sha256', 'a'*64),
            ('glow', 'before', 'traversed', '16'),
            ('glow', 'after', 'guest_matches', '1'),
            ('glow', 'connected', 'uuid', '9'*32),
        ):
            current = checked()
            current[profile]['generic'][stage][key] = value
            with self.subTest(profile=profile, stage=stage, field=key), self.assertRaises(ValueError):
                REF._pair_absence(self.record, self.control, OWNER, current, DEADLINE)


class IsolatedGlowStatusTests(unittest.TestCase):
    def test_single_glow_requires_pinned_reference_and_process_bound_absence(self):
        fixture = LAUNCHER.fixture()
        kit = LAUNCHER.generic_package()
        slots = [dict(flags=f, flags2=f2, match=f'Slot {i}', sha256=str(i) * 64, pipl_sha256=str(i + 3) * 64)
                 for i, (f, f2) in enumerate(kit.SLOTSET, 1)]
        proof = dict(image='ABSENT', guest_matches='0', match_hex='S_Glow'.encode().hex(), uuid=UUID,
                     pid=str(OWNER['pid']), birth=str(LAUNCHER.live.birth(OWNER)), registry_sha256=REGISTRY,
                     count='12', traversed='12', terminal='EXPLICIT_NONE')
        report = dict(isolated_glow=True, application='PASS', registration='PASS', cleanup='RESTORED',
                      absence=True, exit_code=0, recovery_only=False, selection='DIAGNOSTIC',
                      registration_scope='BRIDGE_ONLY', generic_engine_sha256='a' * 64, owned_process=OWNER,
                      generic_capture='GENERIC_CAPTURE=PASS\n', isolation_policy_sha256='b' * 64,
                      generic_slot_index=2, slot_pins=slots, slot_sha256=slots[2]['sha256'],
                      pipl_sha256=slots[2]['pipl_sha256'], absence_proof=proof,
                      generic_guest=dict(match='S_Glow', uuid=UUID, flags=slots[2]['flags'], flags2=slots[2]['flags2']),
                      generic={stage: dict(proof) for stage in ('before', 'connected', 'after')},
                      native_reference_sha256=fixture.FIXTURE_REPORT_SHA,
                      frames=dict(scene_profile='glow', scope='BRIDGE_TEMPORAL', pixel_status='PASS',
                                  native_comparison='PASS', native_run_id=fixture.FIXTURE_RUN,
                                  native_report_sha256=fixture.FIXTURE_REPORT_SHA,
                                  jobs=dict.fromkeys(('OFF', 'CLIPPED', 'EXPANDED'))))
        self.assertEqual(LAUNCHER.final_status(report), 'PASS')
        for section, key, value in (
            ('absence_proof', 'pid', '43'), ('absence_proof', 'image', 'PRESENT'),
            ('absence_proof', 'guest_matches', '1'), ('absence_proof', 'uuid', 'd' * 32),
            ('frames', 'native_run_id', 'd' * 32), ('frames', 'native_report_sha256', 'd' * 64),
            ('frames', 'native_comparison', 'NOT_VERIFIED'), ('frames', 'jobs', {'OFF': None}),
            ('generic', 'connected', dict(proof, registry_sha256='d' * 64)),
        ):
            with self.subTest(section=section, field=key):
                changed = dict(report, **{section: dict(report[section], **{key: value})})
                self.assertEqual(LAUNCHER.final_status(changed), 'NOT_VERIFIED')
        self.assertEqual(LAUNCHER.final_status(dict(report, generic_slot_index=1)), 'NOT_VERIFIED')


if __name__ == '__main__':
    unittest.main()
