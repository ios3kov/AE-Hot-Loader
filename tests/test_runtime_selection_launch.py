"""Exercise only launcher orchestration, with no process or installation actions."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

clone = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('launch_runtime', clone/'experiments/startup_calibration/reference_launch.py')
launch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launch)


class StopAfterPublish(Exception):
    pass


class ReadyRuntime(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory(prefix='aehl-ready-regression-'))
        self.out = Path(tmp).resolve()
        self.control = self.out/'control'
        self.source = self.out.parent/'approved source'/'Exact.plugin'
        self.observed = dict(pid=73, start='55.221')
        self.raw = b'fixture descriptor\n'
        self.clock = 1000
        self.events = []
        self.ready = True
        self.host = True
        self.choice = str(self.source).encode() + b'\n'
        self.expire_during_record = False
        self.change_manifest = False
        self.lose_host_after_inspection = False
        self.change_descriptor = False
        self.change_catalog = False
        self.change_catalog_during_intent = False
        self.bound_guest = {'sha256': '7' * 64}
        self.record = dict(generic='opacity', generic_runtime=True, generic_auto=False, token='c'*32,
                           build_id='a'*40+':'+'b'*32, bundles=[{}, dict(binary_sha256='e'*64)])
        self.current = self.record

        def guard():
            if not self.host:
                raise ValueError('different AE process')
        def wait(name, deadline):
            self.events.append('wait:'+name)
            if name == 'generic-choice':
                if self.choice is None:
                    raise ValueError('cancelled')
                (self.control/name).write_bytes(self.choice)
            else:
                raise StopAfterPublish()
        def started(_record, _control):
            if not self.ready:
                self.events.append('not-ready')
                raise ValueError('ready identity rejected')
            self.events.append('ready')
            return SimpleNamespace(pid=73), self.observed, guard, wait
        def bind(record, _out, source):
            self.events.append('bind')
            self.assertIn('ready', self.events)
            if record['generic_auto'] is False:
                self.assertIn('wait:generic-choice', self.events)
            self.assertEqual(source, self.source)
            return dict(record, generic_source=str(source), generic_guest=self.bound_guest)
        def inspect(_record, _kit):
            self.events.append('inspect')
            if self.lose_host_after_inspection:
                self.host = False
            if self.change_manifest:
                self.current = dict(self.record, token='0'*32)
        def install(_record, _out, _rename):
            self.events.append('install')
            self.assertIn('inspect', self.events)
            return 'private fingerprint'
        def publish(control, data, leaf='request'):
            self.events.append('publish:'+leaf)
            with (control/leaf).open('xb') as stream:
                changed = (leaf == 'generic-candidate' and self.change_descriptor or
                           leaf == 'generic-catalog' and self.change_catalog)
                stream.write(data + b'changed' if changed else data)
        def record_intent(_name, _data):
            self.events.append('intent')
            if self.expire_during_record:
                self.clock += 601
            if self.change_catalog_during_intent:
                (self.control/'generic-catalog').write_bytes(b'changed\n')
        def read(path, maximum=1024):
            data = path.read_bytes()
            if len(data) > maximum:
                raise ValueError('oversized')
            return data

        self.kit = SimpleNamespace(bind_runtime=bind, install=install, descriptor=lambda *_: self.raw,
                                   verify=lambda *args, **kwargs: 'private fingerprint')
        self.enterContext(patch.object(launch, 'manifest', side_effect=lambda: self.current))
        self.enterContext(patch.object(launch, 'launch_host', side_effect=started))
        self.enterContext(patch.object(launch, 'inspect_runtime', side_effect=inspect))
        self.enterContext(patch.object(launch, 'generic_package', return_value=self.kit))
        self.enterContext(patch.object(launch, 'verify_pair'))
        self.enterContext(patch.object(launch.live, 'publish', side_effect=publish))
        mock_ops = SimpleNamespace(OUT=self.out, MEDIA=self.out/'media', BUNDLE='fixture',
            private_directory=lambda p, empty: p.mkdir(mode=0o700), read=read,
            installed=lambda: None, rename_exclusive=lambda *_: None, record=record_intent)
        self.enterContext(patch.object(launch, 'ops', mock_ops))
        self.enterContext(patch.object(launch.time, 'time', side_effect=lambda: self.clock))
        self.enterContext(patch.object(launch.time, 'monotonic', side_effect=lambda: self.clock))

    def test_ready_refusal_prevents_discovery_and_publication(self):
        self.ready = False
        with self.assertRaisesRegex(ValueError, 'ready identity'):
            launch.run_host({})
        self.assertEqual(self.events, ['not-ready'])
        self.assertFalse((self.control/'request').exists())

    def test_manual_choice_and_descriptor_precede_one_bound_request(self):
        with self.assertRaises(StopAfterPublish):
            launch.run_host({})
        self.assertEqual(self.events, ['ready', 'publish:generic-pick', 'wait:generic-choice', 'bind',
            'inspect', 'install', 'publish:generic-candidate', 'intent', 'publish:request', 'wait:result'])
        self.assertEqual((self.control/'generic-pick').read_bytes().split()[3], b'55000221')
        request = (self.control/'request').read_bytes()
        self.assertTrue(request.endswith(b' ' + hashlib.sha256(self.raw).hexdigest().encode() + b'\n'))

    def test_cancel_never_enters_bind(self):
        self.choice = None
        with self.assertRaisesRegex(ValueError, 'cancelled'):
            launch.run_host({})
        self.assertNotIn('bind', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_ambiguous_choice_never_enters_bind(self):
        self.choice += self.choice
        with self.assertRaisesRegex(ValueError, 'однозначного'):
            launch.run_host({})
        self.assertNotIn('bind', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_manifest_change_after_inspection_refuses_before_install(self):
        self.change_manifest = True
        with self.assertRaisesRegex(ValueError, 'манифест'):
            launch.run_host({})
        self.assertEqual(self.events[-1], 'inspect')
        self.assertFalse((self.control/'request').exists())

    def test_host_loss_after_inspection_refuses_before_install(self):
        self.lose_host_after_inspection = True
        with self.assertRaisesRegex(ValueError, 'different AE'):
            launch.run_host({})
        self.assertNotIn('install', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_descriptor_change_prevents_request_publication(self):
        self.change_descriptor = True
        with self.assertRaisesRegex(ValueError, 'описание'):
            launch.run_host({})
        self.assertNotIn('publish:request', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_auto_choice_skips_ui_exchange(self):
        self.record['generic_auto'] = True
        with self.assertRaises(StopAfterPublish):
            launch.run_host({}, self.source)
        self.assertEqual(int((self.control/'request').read_bytes().split()[4]), self.clock + 110)
        self.assertNotIn('publish:generic-pick', self.events)
        self.assertTrue((self.control/'request').exists())

    def test_expiration_during_intent_never_publishes_request(self):
        self.expire_during_record = True
        with self.assertRaises(ValueError):
            launch.run_host({})
        self.assertNotIn('publish:request', self.events)

    def run_folder(self, candidates=None):
        if candidates is None:
            candidates = {self.source: dict(self.bound_guest)}
        def catalog(record, folder, check_host):
            self.assertEqual(self.events, ['ready'])
            self.assertEqual(folder, self.source.parent)
            check_host()
            self.events.append('catalog')
            return candidates
        with patch.object(launch, 'runtime_catalog', side_effect=catalog):
            launch.run_host({}, runtime_folder=self.source.parent)

    def test_folder_lists_sorted_pinned_candidates_and_binds_pick_digest(self):
        second = self.source.with_name('AAA.plugin')
        with self.assertRaises(StopAfterPublish):
            self.run_folder({self.source: self.bound_guest, second: {'sha256': '8'*64}})
        payload = (self.control/'generic-catalog').read_bytes()
        expected = ''.join(str(path).encode('ascii').hex() + '\n' for path in (second, self.source))
        self.assertEqual(payload, expected.encode('ascii'))
        pick = (self.control/'generic-pick').read_bytes().split()
        self.assertEqual(int(pick[4]), self.clock + 590)
        self.assertEqual((self.control/'request').read_bytes().split()[4], pick[4])
        self.assertEqual(pick[-1], hashlib.sha256(payload).hexdigest().encode('ascii'))
        self.assertEqual(self.events[:5], ['ready', 'catalog', 'publish:generic-catalog',
                                         'publish:generic-pick', 'wait:generic-choice'])
        self.assertEqual(self.events.count('install'), 1)

    def test_folder_rejects_unlisted_choice_without_rebinding(self):
        self.choice = (str(self.source.with_name('Unlisted.plugin')) + '\n').encode('ascii')
        with self.assertRaises(ValueError):
            self.run_folder()
        self.assertNotIn('bind', self.events)
        self.assertNotIn('install', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_folder_rechecks_candidate_inventory_before_inspection(self):
        with self.assertRaises(ValueError):
            self.run_folder({self.source: {'sha256': '8'*64}})
        self.assertIn('bind', self.events)
        self.assertNotIn('inspect', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_folder_rejects_catalog_substitution_before_rebinding(self):
        self.change_catalog = True
        with self.assertRaises(ValueError):
            self.run_folder()
        self.assertNotIn('bind', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_folder_rechecks_catalog_after_intent(self):
        self.change_catalog_during_intent = True
        with self.assertRaises(ValueError):
            self.run_folder()
        self.assertIn('intent', self.events)
        self.assertFalse((self.control/'request').exists())

    def test_catalog_scans_only_direct_visible_real_directories(self):
        folder = self.out/'plugins'
        folder.mkdir()
        good = folder/'Good.plugin'
        good.mkdir()
        bad = folder/'Incompatible.plugin'
        bad.mkdir()
        (folder/'.Hidden.plugin').mkdir()
        (folder/'File.plugin').write_bytes(b'not a directory')
        (folder/'Alias.plugin').symlink_to(good, target_is_directory=True)
        (folder/'nested'/'Nested.plugin').mkdir(parents=True)
        seen = []
        def probe(record, out, path):
            seen.append(path)
            if path == bad:
                raise ValueError('unsupported slot')
            return {'generic_guest': self.bound_guest}
        with patch.object(self.kit, 'bind_runtime', side_effect=probe):
            found = launch.runtime_catalog(self.record, folder, lambda: None)
        self.assertCountEqual(seen, [good, bad])
        self.assertEqual(found, {good: self.bound_guest})


if __name__ == '__main__':
    unittest.main()
