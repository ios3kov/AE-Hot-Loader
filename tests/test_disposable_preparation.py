"""Transport and offline admission controls; no AE/debugger operations."""
import copy
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from experiments.ordinary_discovery.disposable_preflight import evaluate, REQUIRED
from experiments.ordinary_discovery.disposable_release_channel import ParentReleaseChannel

ROOT = Path(__file__).resolve().parents[1]


class PreparationTests(unittest.TestCase):
    def real_pin_errors(self):
        result = evaluate(ROOT)
        self.assertEqual(result['status'], 'STOP_BEFORE_AE_LAUNCH')
        self.assertFalse(result['AE_allowed'])
        self.assertFalse(result['runtime_allowed'])
        self.assertFalse(result['approval_consumed'])
        self.assertTrue(any('service unresolved' in x for x in result['blockers']))
        pins = json.loads((ROOT / 'docs/research/disposable_service_envelope.json').read_text())['file_pins']
        self.assertCountEqual([p['role'] for p in pins if Path(p['path']).is_absolute()],
                              ['configured observer', 'debugserver', 'LLDB framework', 'AE host file'])
        self.assertIn('docs/research/release_guarded_ancestry.json', [p['path'] for p in pins])
        expected = []
        for pin in pins:
            path = Path(pin['path'])
            if not path.is_absolute():
                # A missing or changed repository input must always fail CI.
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), pin['sha256'])
                continue
            digest = hashlib.sha256()
            try:
                with open(path, 'rb') as stream:
                    for block in iter(lambda: stream.read(65536), b''):
                        digest.update(block)
            except OSError:
                expected.append('pin unavailable: ' + pin['role'])
            else:
                if digest.hexdigest() != pin['sha256']:
                    expected.append('pin mismatch: ' + pin['role'])
        actual = [x for x in result['blockers'] if x.startswith('pin ')]
        self.assertCountEqual(actual, expected)
        return actual

    def test_real_preflight_refuses(self):
        self.real_pin_errors()

    def check_real_pins(self):
        # Separate mandatory host check, never permission to launch AE:
        # PYTHONPATH=. python3 -B tests/test_disposable_preparation.py PreparationTests.check_real_pins
        self.assertEqual(self.real_pin_errors(), [])

    def fixture(self, transform):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = root / 'docs/research'; folder.mkdir(parents=True)
            envelope = {'file_pins': [], 'operations': [
                {'id': name, 'status': 'CLOSED_INSTALLED_PROFILE'} for name in sorted(REQUIRED)]}
            approval = {'approval_received': True, 'authorization': {'AE_episodes_started': 0, 'consumed': False}}
            transform(envelope, approval)
            (folder / 'disposable_service_envelope.json').write_text(json.dumps(envelope))
            (folder / 'disposable_session_proposal.json').write_text(json.dumps(approval))
            return evaluate(root)

    def test_status_labels_never_admit_runtime(self):
        result = self.fixture(lambda *_: None)
        self.assertFalse(result['runtime_allowed'])
        self.assertIn('live disposable launcher/controller not implemented or reviewed', result['blockers'])

    def test_missing_duplicate_inventory_and_consumed_authority(self):
        for change in ('missing', 'duplicate', 'consumed', 'bool_count', 'consumed_flag'):
            def transform(envelope, approval):
                if change == 'missing': envelope['operations'].pop()
                if change == 'duplicate': envelope['operations'].append(copy.copy(envelope['operations'][0]))
                if change == 'consumed': approval['authorization']['AE_episodes_started'] = 1
                if change == 'bool_count': approval['authorization']['AE_episodes_started'] = False
                if change == 'consumed_flag': approval['authorization']['consumed'] = True
            result = self.fixture(transform)
            self.assertTrue(any('inventory' in x or 'authorization unavailable' in x for x in result['blockers']))

    def test_external_pin_missing_mismatch_and_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'observer'
            def transform(envelope, _):
                envelope['file_pins'] = [{'role': 'test', 'path': str(path),
                                          'sha256': hashlib.sha256(b'original').hexdigest()}]
            for data, expected in [(None, ['pin unavailable: test']),
                                   (b'modified', ['pin mismatch: test']), (b'original', [])]:
                with self.subTest(data=data):
                    if data is not None:
                        path.write_bytes(data)
                    result = self.fixture(transform)
                    self.assertEqual([x for x in result['blockers'] if x.startswith('pin ')], expected)
                    self.assertFalse(result['AE_allowed'])
                    self.assertFalse(result['runtime_allowed'])
                    self.assertFalse(result['approval_consumed'])

    def test_parent_end_flags_and_single_child(self):
        with ParentReleaseChannel() as channel:
            self.assertFalse(os.get_inheritable(channel.write_fd))
            self.assertFalse(os.get_inheritable(channel.read_fd))
            self.assertEqual(channel.pass_fds, (channel.read_fd,))
            self.assertTrue(fcntl.fcntl(channel.write_fd, fcntl.F_GETFL) & os.O_NONBLOCK)
            read = os.dup(channel.read_fd)
            try:
                channel.child_launched()
                with self.assertRaises(ValueError): channel.child_launched()
                with self.assertRaises(ValueError): _ = channel.pass_fds
                channel.send_once(b'frame')
                self.assertEqual(os.read(read, 32), b'frame')
                self.assertEqual(os.read(read, 32), b'')
                with self.assertRaises(ValueError): channel.send_once(b'frame')
            finally:
                os.close(read)

    def test_refusal_empty_extent_and_no_child(self):
        for payload in (b'', b'x' * 1025, None):
            with ParentReleaseChannel() as channel:
                read = os.dup(channel.read_fd)
                try:
                    channel.child_launched()
                    with self.assertRaises(ValueError): channel.send_once(payload)
                    self.assertEqual(os.read(read, 32), b'')
                finally: os.close(read)
        with ParentReleaseChannel() as channel:
            with self.assertRaises(ValueError): channel.send_once(b'frame')
            with self.assertRaises(ValueError): _ = channel.pass_fds

    def test_broken_reader_no_retry(self):
        with ParentReleaseChannel() as channel:
            channel.child_launched()
            with self.assertRaises(BrokenPipeError): channel.send_once(b'frame')
            self.assertIsNone(channel.write_fd)
            with self.assertRaises(ValueError): channel.send_once(b'frame')

    def test_failed_or_partial_write_consumes_channel(self):
        for outcome in (BlockingIOError(), InterruptedError(), 1):
            with ParentReleaseChannel() as channel:
                read = os.dup(channel.read_fd)
                try:
                    channel.child_launched()
                    options = ({'side_effect': outcome} if isinstance(outcome, Exception)
                               else {'return_value': outcome})
                    with patch('experiments.ordinary_discovery.disposable_release_channel.os.write', **options) as write:
                        with self.assertRaises((OSError, ValueError)): channel.send_once(b'frame')
                        self.assertEqual(write.call_count, 1)
                    self.assertIsNone(channel.write_fd)
                    with self.assertRaises(ValueError): channel.send_once(b'frame')
                finally: os.close(read)

    def test_refusal_closes_writer_without_release(self):
        channel = ParentReleaseChannel(); read = os.dup(channel.read_fd)
        try:
            channel.child_launched(); channel.close(); channel.close()
            self.assertEqual(os.read(read, 32), b'')
        finally: os.close(read)

    def test_direct_child_inherits_read_only_and_receives_eof(self):
        # Child reports every fd pointing at this pipe; a hidden inherited writer
        # would either violate the direction check or prevent EOF completion.
        script = '''import os,sys,json,fcntl
fd=int(sys.argv[1]); target=os.fstat(fd); matches=[]
for name in os.listdir('/dev/fd'):
 try:
  other=int(name); st=os.fstat(other)
  if (st.st_dev,st.st_ino)==(target.st_dev,target.st_ino):
   matches.append([other,fcntl.fcntl(other,fcntl.F_GETFL)&os.O_ACCMODE])
 except (OSError,ValueError): pass
data=b''
while True:
 chunk=os.read(fd,1024)
 if not chunk: break
 data+=chunk
os.close(fd)
print(json.dumps({'matches':matches,'data':data.decode('ascii'),'eof':True}))
'''
        with ParentReleaseChannel() as channel:
            read = channel.read_fd
            child = subprocess.Popen([sys.executable, '-c', script, str(read)],
                                     close_fds=True, pass_fds=channel.pass_fds,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                channel.child_launched(); channel.send_once(b'owned transport control')
                out, err = child.communicate(timeout=5)
                self.assertEqual(child.returncode, 0, err)
                result = json.loads(out)
                self.assertEqual(result['matches'], [[read, os.O_RDONLY]])
                self.assertEqual(result['data'], 'owned transport control')
                self.assertTrue(result['eof'])
            finally:
                if child.poll() is None:
                    child.kill(); child.communicate()


if __name__ == '__main__': unittest.main()
