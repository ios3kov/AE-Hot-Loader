"""Run explicitly against the preserved MFR receipt and the private data archive."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

from test_mfr_reference import ROOT


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load():
    spec = importlib.util.spec_from_file_location(
        'independent_mfr_recheck', ROOT / 'experiments/addressed_agent/recheck_mfr.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MFRArtifactRecheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verifier = load()
        cls.kit = Path(os.environ['AEHL_MFR_LIVE_KIT']).resolve(strict=True)
        cls.evidence = Path(os.environ['AEHL_MFR_EVIDENCE']).resolve(strict=True)
        cls.report = Path(os.environ['AEHL_MFR_LIVE_REPORT']).resolve(strict=True)
        cls.report_hash = os.environ['AEHL_MFR_REPORT_SHA256']
        cls.receipt_hash = os.environ['AEHL_MFR_RECEIPT_SHA256']

    def check_summary(self, result, source):
        self.assertEqual(result['status'], 'OFFLINE_VERIFIED')
        self.assertEqual(result['source'], source)
        self.assertEqual(result['live_visibility'], 'NOT_VERIFIED')
        self.assertEqual(result['post_frame_live_check'], 'NOT_RUN')
        self.assertEqual(result['frame_count'], 23)
        self.assertEqual(result['pixel_status'], 'PASS')
        self.assertEqual(len(set(result['png_sha256'].values())), 23)
        self.assertCountEqual(result['read_overlap'], [1, 2])

    def test_original_evidence_and_independent_input_pins(self):
        receipt = self.kit / 'run/mfr.json'
        paths = [self.report, receipt, *sorted((self.kit / 'frames').glob('*.png'))]
        before = {path: digest(path) for path in paths}
        result = self.verifier.recheck(self.kit, self.report, self.report_hash, self.receipt_hash)
        self.check_summary(result, 'ORIGINAL')
        for report_hash, receipt_hash in (
            ('0' * 64, self.receipt_hash), (self.report_hash, '0' * 64),
        ):
            with self.assertRaises((ValueError, OSError)):
                self.verifier.recheck(self.kit, self.report, report_hash, receipt_hash)
        self.assertEqual({path: digest(path) for path in paths}, before)

    def test_archive_copy_and_modified_image(self):
        index = json.loads((self.evidence / 'source-index.json').read_bytes())
        with tempfile.TemporaryDirectory(prefix='aehl-mfr-archive-') as directory:
            root = Path(directory).resolve()
            kit = root / 'kit'
            for name, entry in index['files'].items():
                if name.startswith('selected-reference-data/'):
                    relative = name.removeprefix('selected-reference-data/')
                    target = kit / 'selected-reference' / relative.removesuffix('.bytes')
                else:
                    target = root / name
                source = self.evidence / name
                self.assertEqual(digest(source), entry['sha256'])
                target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                target.write_bytes(source.read_bytes())
                target.chmod(0o600)
                stamp = entry['source_mtime_ns']
                os.utime(target, ns=(stamp, stamp))
            # pathlib's intermediate directories use mode 0777 and the umask.
            for folder in (p for p in root.rglob('*') if p.is_dir()):
                folder.chmod(0o700)
            report = root / 'launcher-evidence' / self.report.name
            result = self.verifier.recheck(kit, report, self.report_hash, self.receipt_hash, archive=True)
            self.check_summary(result, 'ARCHIVE')
            image = kit / 'frames/control00002.png'
            image.write_bytes((kit / 'frames/control00001.png').read_bytes())
            with self.assertRaises((ValueError, OSError)):
                self.verifier.recheck(kit, report, self.report_hash, self.receipt_hash, archive=True)


if __name__ == '__main__':
    unittest.main()
