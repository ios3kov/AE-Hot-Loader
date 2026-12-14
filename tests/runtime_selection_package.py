import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('runtime_generic', sys.argv.pop(1))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
FIXTURE = Path(sys.argv.pop(1)).resolve(strict=True)


class RuntimeSelection(unittest.TestCase):
    def setUp(self):
        workspace = self.enterContext(tempfile.TemporaryDirectory(prefix='runtime-regression-'))
        self.root = Path(workspace).resolve()
        self.source = self.root / 'source' / 'Simplest.plugin'
        self.source.parent.mkdir()
        shutil.copytree(FIXTURE, self.source)
        self.out = self.root / 'out'
        self.out.mkdir()
        self.host = self.root / 'temporary-install'
        self.run = 'b' * 32
        self.build = 'a' * 40 + ':' + self.run
        self.token = 'c' * 32
        self.match = 'AEHL.G.' + self.run[:24]
        self.capture = self.out / 'generic_capture-test'
        self.engine = self.out / 'GenericBridge.o'
        self.capture.write_bytes(b'test capture identity')
        self.capture.chmod(0o700)
        self.engine.write_bytes(b'test engine identity')
        self.base = dict(
            run_id=self.run, build_id=self.build, token=self.token,
            marker_version=0x8001, reference_queue=True, explicit_terminal=True,
            match_name=self.match, resource_match_name=self.match,
            config=dict(calibration_match=self.match, calibration_name='AEHL Slot ' + self.run[:12],
                        calibration_build=self.build, calibration_token=self.token,
                        calibration_module=str(self.host/'Observer.plugin/Contents/MacOS/Observer')),
            offline_tests=dict(generic_capture='PENDING'),
            generic_capture_sha256=hashlib.sha256(self.capture.read_bytes()).hexdigest(),
            generic_engine_sha256=hashlib.sha256(self.engine.read_bytes()).hexdigest(),
        )
        self.moves = []

    def prepare(self):
        with patch.object(kit, 'inspect_bundle', side_effect=AssertionError('pre-ready discovery')):
            profile = kit.prepare_runtime(self.out, 'opacity', False)
        return dict(self.base, **profile)

    def bind(self, record, source=None):
        return kit.bind_runtime(record, self.out, self.source if source is None else source)

    def install(self, bound):
        return kit.install(bound, self.out, self.move)

    def move(self, src, dst):
        self.assertFalse(dst.exists())
        self.moves.append((src, dst))
        src.rename(dst)

    def test_startup_is_guest_free_then_exact_signed_bundle_is_bound_once(self):
        record = self.prepare()
        self.assertTrue(record['generic_runtime'])
        self.assertFalse(any(k in record for k in ('generic_source', 'generic_guest')))
        self.assertNotIn(str(self.source), (self.out/'GenericConfig.hpp').read_text())
        self.assertEqual(list((self.out/'private').iterdir()), [])
        bound = self.bind(record)
        self.assertNotIn('generic_guest', record)
        self.assertNotIn('calibration_guest_module', record['config'])
        self.assertEqual(bound['generic_source'], str(self.source))
        self.assertEqual(bound['config']['calibration_guest_sha256'],
                         '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b')
        self.assertEqual(list((self.out/'private').iterdir()), [])
        self.assertEqual(self.moves, [])
        with self.assertRaises(ValueError):
            self.install(bound)
        bound['offline_tests']['generic_capture'] = 'GENERIC_CAPTURE=PASS\n'
        self.install(bound)
        self.assertEqual(len(self.moves), 1)
        self.assertTrue((self.out/'private'/self.source.name).is_dir())
        self.assertTrue(self.source.is_dir())
        with self.assertRaises(ValueError):
            self.bind(record)
        self.assertEqual(len(self.moves), 1)

    def test_changed_capture_and_noncanonical_or_staged_sources_refuse(self):
        record = self.prepare()
        alias = self.source.with_name('Alias.plugin')
        alias.symlink_to(self.source, target_is_directory=True)
        staged = self.out/'Other.plugin'
        staged.mkdir()
        escaped = self.source.with_name('Name%20Escape.plugin')
        escaped.mkdir()
        for path in (alias, staged, escaped):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.bind(record, path)
        self.capture.write_bytes(b'changed identity')
        with self.assertRaises(ValueError):
            self.bind(record)
        self.assertEqual(list((self.out/'private').iterdir()), [])
        self.assertEqual(self.moves, [])

    def test_source_mutation_after_binding_never_publishes(self):
        record = self.prepare()
        bound = self.bind(record)
        bound['offline_tests']['generic_capture'] = 'GENERIC_CAPTURE=PASS\n'
        changed = self.source/'Contents/MacOS/Simplest'
        changed.chmod(0o700)
        with changed.open('ab') as binary:
            binary.write(b'changed')
        with self.assertRaises((ValueError, OSError, subprocess.CalledProcessError)):
            self.install(bound)
        self.assertEqual(self.moves, [])
        self.assertEqual(list((self.out/'private').iterdir()), [])


if __name__ == '__main__':
    unittest.main()
