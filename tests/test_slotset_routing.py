"""Guest-free slot manifests and post-ready selection. No AE or guest code."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.marker_bridge import generic
from experiments.ordinary_discovery.build_registration_pair import pipl
from test_effect_discovery import resource, SHARED
from test_simplest_project import LAUNCHER


CONTRACTS = ((0x06400013, 0x08BA1489), (0x06400013, 0x08B01489), (0x02008254, 0x08F0148F))
RUN = 'a' * 32
BUILD = 'b' * 40 + ':' + RUN
TOKEN = 'c' * 32
HOST = dict(pid=17, start='99.45')


def manifest(out):
    profile = generic.prepare_runtime(out, 'universal', False)
    engine = out / 'GenericBridge.o'
    engine.write_bytes(b'engine')
    (out / 'generic_capture-test').write_bytes(b'capture')
    shared = ['-DAEHL_BUILD_ID="' + BUILD + '"', '-DAEHL_MARKER_SEED=11184810u']
    mode = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_GENERIC_BRIDGE=1',
            '-DAEHL_GENERIC_UNIVERSAL=1', '-DAEHL_GENERIC_SLOTSET=1']
    observer = 'AEHLCalibration' + RUN[:12]
    host = out / 'host'
    slots = []
    for index, (f, g) in enumerate(CONTRACTS):
        suffix = str(index) if index else ''
        stem = 'AEHLMarker' + RUN[:12] + suffix
        name = 'AEHL Slot ' + RUN[:12] + suffix
        match = ('AEHL.G.', 'AEHL.H.', 'AEHL.I.')[index] + RUN[:24]
        bundle = stem + '.plugin'
        binary = 'Contents/MacOS/' + stem
        image = sha256(stem.encode()).hexdigest()
        payload = pipl(name, match, out_flags=f, out_flags2=g)
        data = resource([(16000, payload)])
        relative = 'Contents/Resources/' + stem + '.rsrc'
        dest = out / bundle / relative
        dest.parent.mkdir(parents=True)
        dest.write_bytes(data)
        command = shared + ['-DAEHL_MARKER_NAME="' + name + '"', '-DAEHL_MARKER_MATCH="' + match + '"']
        command += mode + [str(engine), f'-DAEHL_GENERIC_FLAGS={f}u', f'-DAEHL_GENERIC_FLAGS2={g}u',
                           '-DAEHL_GENERIC_VERSION=0x8001']
        item = dict(bundle=bundle, binary_sha256=image, build_id=BUILD, command=command,
                    files={binary: image, relative: sha256(data).hexdigest()})
        slots.append(dict(flags=f, flags2=g, name=name, match=match, sha256=image,
                          module=str(host / bundle / binary), bundle=item, pipl_sha256=sha256(payload).hexdigest()))
    bundles = [s['bundle'] for s in slots]
    bundles.insert(1, dict(bundle=observer + '.plugin', build_id=BUILD, command=shared + mode +
                           ['-DAEHL_RSMB_MOTION=1', '-DAEHL_GENERIC_RUNTIME=1']))
    s = slots[0]
    config = dict(calibration_build=BUILD, calibration_token=TOKEN, calibration_match=s['match'],
                  calibration_name=s['name'], calibration_marker_module=s['module'], calibration_marker_sha256=s['sha256'],
                  calibration_module=str(host / (observer + '.plugin') / 'Contents/MacOS' / observer))
    return dict(profile, run_id=RUN, build_id=BUILD, token=TOKEN, seed=int(RUN[:6], 16), config=config,
                marker_version=0x8001, explicit_terminal=True, reference_queue=True, match_name=s['match'],
                resource_match_name=s['match'], slotset=slots, bundles=bundles,
                generic_engine_command=mode[:2][::-1] + mode[2:] + ['-o', str(engine)],
                generic_engine_sha256=sha256(b'engine').hexdigest(), generic_capture_sha256=sha256(b'capture').hexdigest(),
                resource_pipl_identity=dict(status='PASS', match=s['match'], pipl_sha256=s['pipl_sha256']),
                offline_tests=dict(generic_capture='PENDING', generic_capability_matrix='GENERIC_CAPABILITY_MATRIX=PASS\n',
                                   generic_class_matrix='GENERIC_CLASS_MATRIX=PASS\n'))


class Routing(unittest.TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.out = tmp / 'out'
        self.out.mkdir()
        self.source = tmp / 'Unknown.plugin'
        self.source.mkdir()
        self.record = manifest(self.out)

    def choose(self, flags, flags2):
        bundle = self.out / 'private' / self.source.name
        guest = dict(flags=flags, flags2=flags2, name='Other', match='Other effect', version='2.1', entry='Other',
                     uuid='e' * 32, eVER=1, bundle=str(bundle), module=str(bundle / 'Contents/MacOS/Other'),
                     sha256='f' * 64, files={'Contents/MacOS/Other': 'f' * 64})
        with patch.object(generic, 'selection', return_value=guest):
            return generic.bind_runtime(self.record, self.out, self.source)

    def test_routing_uses_only_flags_and_preserves_manifest_and_actual_guest_words(self):
        original = deepcopy(self.record)
        generic.verify_slotset(self.record, self.out)
        for index, pair in [*enumerate(CONTRACTS), (0, (0x06400013, 0x08B21489))]:
            with self.subTest(index=index, pair=pair):
                result = self.choose(*pair)
                self.assertEqual(result['generic_slot_index'], index)
                self.assertEqual(result['match_name'], self.record['slotset'][index]['match'])
                lines = generic.descriptor(result, HOST, 500).decode().splitlines()
                self.assertEqual(lines[14:16], list(map(str, pair)))
                self.assertEqual(original, self.record)
                with self.assertRaises(ValueError):
                    generic.bind_runtime(result, self.out, self.source)

    def test_mismatch_and_unreviewed_contract_never_fall_back(self):
        for pair in ((0x02400010, 0x08B01489), (0x02008254, 0x08B01489), (True, 0), (0x02008254, 0x08F0148F + 2**32)):
            with self.assertRaises(ValueError):
                self.choose(*pair)
        bound = self.choose(*CONTRACTS[1])
        for changes in (dict(generic_slot_index=0), dict(generic_slot_index=True), dict(scene_profile='glow'),
                        dict(config=self.record['config']), dict(resource_pipl_identity=self.record['resource_pipl_identity'])):
            with self.assertRaises(ValueError):
                generic.descriptor(dict(bound, **changes), HOST, 500)
        self.assertFalse(any((self.out / 'private').iterdir()))

    def test_wrong_engine_or_unselected_resource_blocks_all_slots(self):
        for change in (lambda m: m['bundles'][3]['command'].pop(),
                       lambda m: m['slotset'].reverse(),
                       lambda m: m['generic_engine_command'].pop(0),
                       lambda m: m['offline_tests'].pop('generic_class_matrix')):
            mutated = deepcopy(self.record)
            change(mutated)
            with self.assertRaises(ValueError):
                generic.verify_slotset(mutated, self.out)
        next((self.out / self.record['bundles'][3]['bundle']).rglob('*.rsrc')).write_bytes(b'bad')
        with self.assertRaises(ValueError):
            generic.verify_slotset(self.record, self.out)

    def manual(self):
        self.record.update(pick_render=True)
        self.record['bundles'][1].update(binary_sha256='8' * 64)
        self.record['bundles'][1]['command'].extend(('-DAEHL_REQUIRE_ABSENCE=1', '-DAEHL_PICK_RENDER=1'))
        LAUNCHER.live.verify_generic(self.record, self.out)
        folder = self.out / 'control'
        folder.mkdir()
        return folder

    def test_manual_choice_uses_actual_guest_flags_and_verified_slot(self):
        ref = LAUNCHER.reference
        folder = self.manual()
        for index, pair in [*enumerate(CONTRACTS), (0, (0x06400013, 0x08B21489))]:
            bound = self.choose(*pair)
            self.assertEqual(bound['scene_profile'], 'pick')
            self.assertNotIn('generic_guest', self.record)
            request = ref.absence_request(bound, HOST, 500)
            self.assertTrue(request.endswith(f' {pair[0]} {pair[1]}\n'.encode()))
            (folder / 'absence-request').write_bytes(request)
            proof = dict(build=BUILD, pid=17, birth=99000045, registry_sha256='a'*64, count=7,
                         traversed=7, terminal='EXPLICIT_NONE', guest_matches=0, image='ABSENT',
                         match_hex=b'Other effect'.hex(), basename_hex=b'Other'.hex(), uuid='e'*32,
                         source_sha256=sha256(str(self.source).encode()).hexdigest(),
                         flags=pair[0], flags2=pair[1], slot=index)

            def receipt(fields):
                raw = 'AEHL-ABSENCE-1\n' + ''.join(f'{k}={v}\n' for k, v in fields.items())
                (folder / 'absence-proof').write_text(raw)
                return ref.absence_proof(bound, folder, HOST, 500)

            self.assertEqual(receipt(proof)['slot'], str(index))
            for mutation in (dict(slot=(index + 1) % 3), dict(flags2=pair[1] ^ 1), dict(guest_matches=1),
                             dict(uuid='4'*32), dict(source_sha256='b'*64)):
                with self.subTest(pair=pair, mutation=mutation), self.assertRaises(ValueError):
                    receipt(dict(proof, **mutation))
        for changes in (dict(generic_auto=True), dict(isolated_glow=True), dict(scene_profile='pick'),
                        dict(native_reference='archive'), dict(pick_render=False)):
            with self.assertRaises(ValueError):
                generic.verify_slotset(dict(self.record, **changes), self.out)
        self.record['bundles'][1]['command'].pop()
        with self.assertRaises(ValueError):
            generic.verify_slotset(self.record, self.out)

    def test_catalog_and_external_path_are_distinct_choices(self):
        ref = LAUNCHER.reference
        folder = self.manual()
        ready = f'AEHL-CAL-READY-1\nbuild={BUILD}\npid=17\nbirth=99000045\n'
        (folder / 'ready').write_text(ready)
        for external in (False, True):
            original = self.source.parent / 'catalog' if external else self.source.parent
            path = original / self.source.name
            data = (str(path).encode().hex() + '\n').encode()
            digest = sha256(data).hexdigest()
            bound = dict(self.choose(*CONTRACTS[2]), generic_catalog_sha256=digest, generic_catalog_root=str(original))
            if external:
                bound['generic_browse'] = True
            candidate = generic.descriptor(bound, HOST, 500)
            prefix = f'AEHL-CAL-REQUEST-2 {TOKEN} 17 99000045 500 OWNED-GENERIC-'
            observer = '8' * 64
            (folder / 'generic-catalog').write_bytes(data)
            (folder / 'generic-choice').write_text(str(self.source) + '\n')
            (folder / 'generic-pick').write_text(prefix + f'PICK {observer} {digest}\n')
            (folder / 'generic-candidate').write_bytes(candidate)
            (folder / 'request').write_text(prefix + f'PICK-RENDER {observer} {sha256(candidate).hexdigest()}\n')
            result = ref.verify_runtime_selection(bound, folder, HOST)
            self.assertIs(result['external_choice'], external)
            if not external:
                original.chmod(0o700)
                refreshed = dict(bound, external_folder=True, catalog_identity=generic.private_identity(original))
                refresh = prefix + f'RELOAD {observer}\n'
                for leaf in ('pick-reload', 'pick-refreshed'):
                    (folder / leaf).write_text(refresh)
                self.assertTrue(ref.verify_runtime_selection(refreshed, folder, HOST)['external_folder'])
                for invalid in (bound, dict(refreshed, catalog_identity={'dev': 0, 'ino': 0})):
                    with self.assertRaises(ValueError):
                        ref.verify_runtime_selection(invalid, folder, HOST)
                (folder / 'pick-refreshed').write_text(refresh.replace(' 500 ', ' 501 '))
                with self.assertRaises(ValueError):
                    ref.verify_runtime_selection(refreshed, folder, HOST)
                for leaf in ('pick-reload', 'pick-refreshed'):
                    (folder / leaf).unlink()
            for changes in (dict(generic_browse=not external), dict(generic_catalog_root='/wrong'),
                            dict(generic_catalog_sha256='b'*64), dict(generic_slot_index=1)):
                with self.assertRaises(ValueError):
                    ref.verify_runtime_selection(dict(bound, **changes), folder, HOST)
            (folder / 'ready').write_text(ready.replace('pid=17', 'pid=18'))
            with self.assertRaises(ValueError):
                ref.verify_runtime_selection(bound, folder, HOST)
            (folder / 'ready').write_text(ready)
            (folder / 'generic-choice').write_text('/other.plugin\n')
            with self.assertRaises(ValueError):
                ref.verify_runtime_selection(bound, folder, HOST)

    def test_installed_metadata_only(self):
        sources = [SHARED / 'Twixtor8AE/TwixtorAE64.plugin',
                   SHARED / 'BorisFX/Sapphire Plug-ins/Sapphire Lighting/S_Glow.plugin']
        if not all(path.is_dir() for path in sources):
            self.skipTest('Optional macOS effect fixtures unavailable')
        for index, source in enumerate(sources, 1):
            bound = generic.bind_runtime(self.record, self.out, source)
            self.assertEqual(bound['generic_slot_index'], index)
            self.assertEqual(bound['generic_guest']['runtime'], 'NOT_RUN')
            bound['scene_profile'] = ('retime', 'glow')[index - 1]
            generic.descriptor(bound, HOST, 500)
