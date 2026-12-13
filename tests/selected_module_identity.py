"""Exercise selection identity against a private synthetic resource bundle."""
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch


PROBE = Path(__file__).resolve().parents[1] / 'experiments/ordinary_discovery'
RUN = '123456789abc'
STEM = 'AEHLPairEmbedded' + RUN
NAME = 'AEHL Embedded ' + RUN
MATCH = 'AEHL.Embedded.' + RUN


def digest(data):
    return hashlib.sha256(data).hexdigest()


def resource(pipl):
    data = struct.pack('>I', len(pipl)) + pipl
    header = struct.pack('>IIII', 256, 256 + len(data), len(data), 50)
    return (header.ljust(256, b'\0') + data + header + bytes(8) +
            struct.pack('>HHH4sHHHHII', 28, 50, 0, b'PiPL', 0, 10, 16000, 65535, 0, 0))


class SelectedModuleIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, 'path', [str(PROBE), *sys.path]):
            import build_registration_pair
            import selected_module
        cls.pipl = staticmethod(build_registration_pair.pipl)
        cls.inspect = staticmethod(selected_module.inspect)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='aehl-module-identity-')
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.fixture = self.base / 'selection'
        self.root = self.fixture / 'scan-root'
        self.bundle = self.root / (STEM + '.plugin')
        self.manifest = self.fixture / 'manifest.json'
        self.plist = self.bundle / 'Contents/Info.plist'
        self.rsrc = self.bundle / f'Contents/Resources/{STEM}.rsrc'
        self.binary = self.bundle / f'Contents/MacOS/{STEM}'
        self.seal = self.bundle / 'Contents/_CodeSignature/CodeResources'
        self.rsrc.parent.mkdir(parents=True)
        self.fixture.chmod(0o700)
        self.root.chmod(0o700)
        self.plist.write_bytes(plistlib.dumps({
            'CFBundleExecutable': STEM, 'CFBundleName': NAME,
            'CFBundleIdentifier': 'com.os3kov.AEHotLoader.Pair.Embedded' + RUN,
            'CFBundlePackageType': 'eFKT', 'CFBundleSignature': 'FXTC',
            'CFBundleVersion': '1', 'CFBundleInfoDictionaryVersion': '6.0',
        }))
        for file, data in ((self.binary, b'Mocked module bytes: never load'),
                           (self.seal, b'Mocked signature file: identity only')):
            file.parent.mkdir()
            file.write_bytes(data)
        self.pipl_bytes = self.pipl(NAME, MATCH)
        self.rsrc.write_bytes(resource(self.pipl_bytes))
        self.probe = {'bundle': f'scan-root/{STEM}.plugin', 'resource_representation': 'rsrc',
                      'name': NAME, 'match': MATCH, 'pipl_sha256': digest(self.pipl_bytes)}
        self.record = {'pair_kind': 'embedded', 'fixture_scope': 'single-owned-embedded-root',
                       'scan_root': 'scan-root', 'source_state': '', 'run_id': RUN,
                       'commit': 'f' * 40, 'probes': [self.probe]}
        self.repin()

    def save(self):
        data = json.dumps(self.record).encode()
        self.manifest.write_bytes(data)
        self.manifest.chmod(0o600)
        self.expected = digest(data)

    def repin(self):
        self.probe['files'] = {p.relative_to(self.bundle).as_posix(): digest(p.read_bytes())
                               for p in self.bundle.rglob('*') if p.is_file()}
        self.save()

    def check(self, *, sha=None, selected=None, match=MATCH, bundle_version='1', effect_version=0x8001):
        return self.inspect(self.manifest, self.base, self.expected if sha is None else sha,
                            self.bundle if selected is None else selected, match, bundle_version, effect_version)

    def test_exact_bundle_match_and_versions(self):
        receipt = self.check()
        self.assertEqual(receipt['status'], 'IDENTITY_VERIFIED')
        self.assertEqual(receipt['match'], MATCH)
        self.assertEqual(receipt['build_id'], RUN)
        self.assertEqual(receipt['files'], self.probe['files'])

    def test_other_selection_or_wrong_expected_identity_is_refused(self):
        foreign = self.base / self.bundle.name
        shutil.copytree(self.bundle, foreign)
        for different in ({'selected': foreign}, {'match': 'AEHL.Embedded.000000000001'},
                          {'bundle_version': '2'}, {'effect_version': 0x8002}, {'sha': '0' * 64}):
            with self.subTest(different=different), self.assertRaises((OSError, ValueError)):
                self.check(**different)

    def test_changed_binary_or_rewritten_manifest_is_refused(self):
        self.binary.write_bytes(b'replaced')
        with self.assertRaises((OSError, ValueError)):
            self.check()
        expected = self.expected
        self.repin()
        with self.assertRaises((OSError, ValueError)):
            self.check(sha=expected)

    def test_rehashed_payload_cannot_bypass_bundle_version_or_pipl_validation(self):
        metadata = plistlib.loads(self.plist.read_bytes())
        metadata['CFBundleVersion'] = '2'
        self.plist.write_bytes(plistlib.dumps(metadata))
        self.repin()
        with self.assertRaises((OSError, ValueError)):
            self.check()
        metadata['CFBundleVersion'] = '1'
        self.plist.write_bytes(plistlib.dumps(metadata))
        bad = self.pipl_bytes.replace(b'eVER' + b'\0'*7 + b'\4' + struct.pack('>I', 0x8001),
                                      b'eVER' + b'\0'*7 + b'\4' + struct.pack('>I', 0x8002))
        self.assertNotEqual(bad, self.pipl_bytes)
        self.rsrc.write_bytes(resource(bad))
        self.probe['pipl_sha256'] = digest(bad)
        self.repin()
        with self.assertRaises((OSError, ValueError)):
            self.check()

    def test_incomplete_or_extra_module_information_is_refused(self):
        self.probe.pop('pipl_sha256')
        self.save()
        with self.assertRaises((OSError, ValueError)):
            self.check()
        self.probe['pipl_sha256'] = digest(self.pipl_bytes)
        self.save()
        (self.root / 'Unselected.plugin').mkdir()
        with self.assertRaises((OSError, ValueError)):
            self.check()
