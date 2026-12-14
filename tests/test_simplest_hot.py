"""Offline checks for exact Simplest publication and restoration."""

import hashlib
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('simplest_hot_kit', ROOT / 'experiments/marker_bridge/simplest.py')
KIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(KIT)


class SimplestHotFilesTests(unittest.TestCase):
    def setUp(self):
        workspace = self.enterContext(tempfile.TemporaryDirectory(prefix='aehl-simplest-hot-files-'))
        self.base = Path(workspace).resolve()
        self.source = self.base / 'offline-only' / KIT.BUNDLE
        self.destination = self.base / 'private' / KIT.BUNDLE
        self.source.parent.mkdir(mode=0o700)
        self.destination.parent.mkdir(mode=0o700)
        for directory in sorted(KIT.DIRS):
            (self.source / directory).mkdir(mode=0o700)
        files = {}
        for name in KIT.FILES:
            fixture = ('test bytes for ' + name).encode()
            path = self.source / name
            path.write_bytes(fixture)
            path.chmod(0o500 if name == KIT.BINARY else 0o400)
            files[name] = hashlib.sha256(fixture).hexdigest()
        self.enterContext(patch.object(KIT, 'FILES', files))
        self.enterContext(patch.object(KIT.subprocess, 'check_output', return_value=b''))
        self.enterContext(patch.object(KIT.subprocess, 'run'))
        self.enterContext(patch.object(KIT, 'compare'))
        self.moves = []
        self.pins = KIT.hot_identity(self.source)
        self.record = self.make_record()

    def make_record(self):
        run = 'a' * 32
        token = 'b' * 32
        build = 'c' * 40 + ':' + run
        stem = 'AEHLMarker' + run[:12]
        observer = 'AEHLCalibration' + run[:12]
        install = self.base / 'install-placeholder'
        sha = 'd' * 64
        match = 'AEHL.O.' + run[:24]
        name = 'AEHL Opacity ' + run[:12]
        flags = [f'-DAEHL_BUILD_ID="{build}"', '-DAEHL_MARKER_SEED=11184810u']
        profile = ['-DAEHL_REFERENCE_QUEUE=1', '-DAEHL_SIMPLEST=1', '-DAEHL_SIMPLEST_BRIDGE=1',
                   '-DAEHL_SIMPLEST_HOT=1']
        tests = dict.fromkeys(('inert', 'backend', 'request', 'frame', 'recorded_match', 'simplest_bridge'), '')
        tests.update(simplest_release='SETUP_RELEASE_REFUSED=PASS CLEANUP=PASS\n',
                     simplest_absence='ABSENCE=PASS\n', simplest_hot='HOT=PASS\n')
        record = dict.fromkeys(('leased_match', 'snapshot_match', 'selected_match', 'terminal_reader', 'guarded_idle',
                                'trace_identity', 'registration_route_discriminator', 'resource_only_marker'), False)
        record.update(simplest='hot', run_id=run, build_id=build, token=token, seed=int(run[:6], 16),
                      reference_queue=True, explicit_terminal=True, recorded_match=True, marker_version=0x8001,
                      match_name=match, resource_match_name=match, offline_tests=tests,
                      simplest_guest=dict(bundle=KIT.BUNDLE, files=KIT.FILES),
                      simplest_receipt_sha256=KIT.RECEIPT, simplest_source=self.pins,
                      simplest_directory=KIT.empty_directory(self.destination.parent),
                      resource_pipl_identity=dict(status='PASS', match=match, pipl_sha256=sha))
        record['config'] = dict(calibration_module=str(install / f'{observer}.plugin/Contents/MacOS/{observer}'),
                                calibration_marker_module=str(install / f'{stem}.plugin/Contents/MacOS/{stem}'),
                                calibration_guest_module=str(self.destination / KIT.BINARY),
                                calibration_marker_sha256=sha, calibration_guest_sha256=KIT.FILES[KIT.BINARY],
                                calibration_guest_match=KIT.MATCH, calibration_build=build, calibration_token=token,
                                calibration_name=name, calibration_match=match)
        record['bundles'] = [dict(bundle=f'{stem}.plugin', exports='\n'.join(KIT.EXPORTS),
                                  binary_sha256=sha, files={f'Contents/MacOS/{stem}': sha}, build_id=build,
                                  command=flags + [f'-DAEHL_MARKER_NAME="{name}"',
                                                   f'-DAEHL_MARKER_MATCH="{match}"'] + profile),
                             dict(build_id=build, command=flags + profile)]
        return record

    def rename_exclusive(self, source, destination):
        if os.path.lexists(destination):
            raise FileExistsError(destination)
        source.rename(destination)
        self.moves.append((source, destination))

    def install(self):
        KIT.install_hot(self.record, self.base, self.rename_exclusive)

    def restore(self):
        KIT.restore_hot(self.record, self.base, self.rename_exclusive)

    def test_exact_bundle_moves_only_after_admission_and_restores_original_inodes(self):
        self.restore()
        self.assertEqual(self.moves, [])
        self.install()
        self.assertFalse(self.source.exists())
        self.assertEqual(KIT.hot_identity(self.destination), self.pins)
        with self.assertRaises(ValueError):
            self.install()
        self.restore()
        self.assertEqual(KIT.hot_identity(self.source), self.pins)
        self.assertTrue(self.destination.parent.is_dir())
        self.assertEqual(list(self.destination.parent.iterdir()), [])
        self.assertEqual(self.moves, [(self.source, self.destination), (self.destination, self.source)])

    def test_link_at_destination_refuses_publication_and_remains_untouched(self):
        self.destination.symlink_to(self.base / 'missing')
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.moves, [])
        self.assertTrue(self.destination.is_symlink())
        self.assertEqual(KIT.hot_identity(self.source), self.pins)

    def test_same_byte_bundle_replacement_and_other_bundle_are_refused(self):
        other = self.base / 'Other.plugin'
        other.mkdir(mode=0o700)
        with self.assertRaisesRegex(ValueError, 'incompatible bundle'):
            KIT.select_hot(self.record, other)
        self.install()
        replaced = self.base / 'retained' / KIT.BUNDLE
        replaced.parent.mkdir(mode=0o700)
        self.destination.rename(replaced)
        shutil.copytree(replaced, self.destination)
        with self.assertRaisesRegex(ValueError, 'guest source replaced'):
            self.restore()
        self.assertTrue(self.destination.exists() and replaced.exists())
        self.assertEqual(KIT.hot_identity(replaced), self.pins)
        self.assertEqual(self.moves, [(self.source, self.destination)])

    def test_same_inode_incompatible_bytes_are_refused_in_place(self):
        self.install()
        binary = self.destination / KIT.BINARY
        original = binary.stat()
        binary.chmod(0o700)
        binary.write_bytes(b'incompatible package')
        binary.chmod(0o500)
        with self.assertRaises(ValueError):
            self.restore()
        self.assertTrue(os.path.samestat(original, binary.stat()))
        self.assertEqual(binary.read_bytes(), b'incompatible package')
        self.assertFalse(self.source.exists())
        self.assertEqual(self.moves, [(self.source, self.destination)])

    def test_only_reviewed_root_macl_follows_hot_move_and_recovery(self):
        def attrs(args, timeout):
            if args[1] == '-px':
                return b'01 02 03\n'
            return os.fsencode(args[-1]) + b': com.apple.macl\n'

        with patch.object(KIT, 'ROOT_MACL', hashlib.sha256(bytes((1, 2, 3))).hexdigest()), \
                patch.object(KIT.subprocess, 'check_output', side_effect=attrs):
            with self.assertRaisesRegex(ValueError, 'extended attributes'):
                KIT.verify_bundle(self.source)
            self.install()
            self.restore()
            self.restore()
            self.assertEqual(KIT.hot_identity(self.source), self.pins)

    def test_recovery_rejects_changed_nested_or_unknown_attributes(self):
        self.install()
        root = os.fsencode(self.destination)
        nested = os.fsencode(self.destination / KIT.BINARY)
        for attrs in ([root + b': com.apple.macl', b'00'],
                      [nested + b': com.apple.macl'], [root + b': com.apple.quarantine'],
                      [root + b': com.apple.macl.extra']):
            with self.subTest(attrs=attrs), patch.object(KIT.subprocess, 'check_output', side_effect=attrs), \
                    self.assertRaisesRegex(ValueError, 'root MACL|extended attributes'):
                self.restore()
            self.assertTrue(self.destination.is_dir())
            self.assertFalse(self.source.exists())
