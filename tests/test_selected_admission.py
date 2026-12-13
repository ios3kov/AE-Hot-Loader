"""Verify that admission evidence always refuses registration and binds the live scope."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from addressed_agent_fds import load_launcher


OWNER = ':'.join(('4321', '1797189446742000', 'a'*32, 'b'*32, 'c'*40,
                  'true', 'aarch64-apple-darwin', '0.1.0', 'diagnostics-only-v1')) + '\n'
REQUEST = '1797189446751-1-424077447969'
REFERENCE = 'LOCAL_SNAPSHOT_READY:7666:NOT_RUN'


class SelectedAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.launch = load_launcher()
        self.spec = dict(selected_reference=REFERENCE, selected_admission=True)
        self.receipt = dict(status='REFUSED', reason='OWNERSHIP_READERS_ROLLBACK_UNPROVEN',
                            registration='NOT_RUN', queue='STOPPED', marker='ABSENT', installed=801,
                            owner=OWNER[:-1], request=REQUEST, selected_reference=REFERENCE)

    def verify(self, receipt=None, *, owner=OWNER, request=REQUEST, spec=None):
        raw = json.dumps(self.receipt if receipt is None else receipt).encode() + b'\n'
        return self.launch.verify_admission(raw, self.spec if spec is None else spec, owner, request)

    def test_complete_read_only_refusal_leaves_all_admission_conditions_open(self):
        actual = self.verify()
        self.assertEqual(actual['status'], 'REFUSED')
        self.assertEqual(actual['registration'], 'NOT_RUN')
        self.assertEqual(actual['installed'], 801)

    def test_conflict_timeout_or_incomplete_registry_cannot_be_reported_as_complete(self):
        for reason, queue, marker in (
            ('RENDERING', 'RENDERING', 'UNKNOWN'), ('PAUSED', 'PAUSED', 'UNKNOWN'),
            ('TIMED_OUT', 'UNKNOWN', 'UNKNOWN'), ('QUEUE_UNKNOWN', 'UNKNOWN', 'UNKNOWN'),
            ('REGISTRY_UNKNOWN', 'UNKNOWN', 'UNKNOWN'), ('ALREADY_PRESENT', 'UNKNOWN', 'PRESENT'),
            ('OWNER_CONFLICT', 'UNKNOWN', 'UNKNOWN'), ('INVALID_SELECTION', 'UNKNOWN', 'UNKNOWN'),
            ('RELEASE_FAILED', 'UNKNOWN', 'UNKNOWN'), ('SUITE_UNKNOWN', 'UNKNOWN', 'UNKNOWN'),
        ):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                self.verify(dict(self.receipt, reason=reason, queue=queue, marker=marker, installed=-1))

    def test_foreign_and_forged_final_evidence_refuse(self):
        for fields in (dict(owner=OWNER[:-1].replace('4321:', '9999:', 1)),
                       dict(request=REQUEST[:-1]+'8'), dict(selected_reference=REFERENCE+'x'),
                       dict(status='ALLOWED'), dict(registration='PASS'), dict(queue='PAUSED'),
                       dict(marker='PRESENT'), dict(installed=True), dict(installed=-1),
                       dict(installed=0), dict(installed=8193), dict(installed=801.0), dict(extra='field')):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.verify(dict(self.receipt, **fields))
        for field in self.receipt:
            with self.subTest(missing=field), self.assertRaises(ValueError):
                self.verify({k: v for k, v in self.receipt.items() if k != field})
        duplicate = json.dumps(self.receipt).encode().replace(b'"status":', b'"status":"REFUSED","status":', 1)
        with self.assertRaises(ValueError):
            self.launch.verify_admission(duplicate, self.spec, OWNER, REQUEST)

    def test_admission_record_requires_stable_file_before_completion(self):
        text = json.dumps(self.receipt).encode() + b'\n'
        clicked = int(REQUEST[:13]) * 1_000_000
        completion = (f'{REQUEST}|{OWNER[:-1]}|{REFERENCE}\n', 1, 2, clicked, clicked+10_000_000)
        with tempfile.TemporaryDirectory(prefix='aehl-admission-receipt-') as folder:
            path = Path(folder).resolve() / 'admission.json'
            path.write_bytes(text)
            os.utime(path, ns=(clicked, clicked + 1))
            first = self.launch.admission_record(path, self.spec, OWNER, completion)
            self.assertEqual(first['inode'], path.stat().st_ino)
            self.assertEqual(self.launch.admission_record(path, self.spec, OWNER, completion), first)
            for timestamp in (clicked - 1, completion[4] + 1):
                os.utime(path, ns=(timestamp, timestamp))
                with self.subTest(timestamp=timestamp), self.assertRaises(ValueError):
                    self.launch.admission_record(path, self.spec, OWNER, completion)
            os.utime(path, ns=(clicked, clicked + 1))

            def replace_identical(*args):
                replacement = path.with_suffix('.different-inode')
                replacement.write_bytes(text)
                os.utime(replacement, ns=(clicked, clicked + 1))
                replacement.replace(path)
                return text

            with patch.object(self.launch, 'read', side_effect=replace_identical), self.assertRaises(ValueError):
                self.launch.admission_record(path, self.spec, OWNER, completion)
