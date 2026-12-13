"""Offline checks for selected Agent FD evidence and failure recovery."""
from contextlib import ExitStack
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from binding_probe_run_once import BindingProbeRunOnceTests


ROOT = Path(__file__).resolve().parents[1]
PID = 4321


def load_launcher():
    spec = importlib.util.spec_from_file_location(
        'addressed_agent_fd_launch', ROOT / 'experiments/addressed_agent/launch.py')
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    return launcher


class AddressedAgentFDTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.launch = load_launcher()

    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix='aehl-lsof-fixture-')
        self.addCleanup(work.cleanup)
        root = Path(work.name).resolve()
        self.files = {}
        for index, label in enumerate(('Info.plist', 'Executable', 'PiPL.rsrc', 'CodeResources')):
            path = root / label
            data = f'owned dummy file {index}'.encode()
            path.write_bytes(data)
            info = path.stat()
            self.files[path] = dict(name=label, device=info.st_dev, inode=info.st_ino, size=info.st_size,
                                    sha256=hashlib.sha256(data).hexdigest())
        self.rows = [b'p' + str(PID).encode() + b'\0\n']
        for descriptor, (path, current) in enumerate(self.files.items(), 4):
            self.rows.append(b'\0'.join((f'f{descriptor}'.encode(), b'ar', b'tREG',
                f"D{current['device']:#x}".encode(), f"s{current['size']}".encode(),
                f"i{current['inode']}".encode(), b'n' + os.fsencode(path))) + b'\0\n')
        self.raw = b''.join(self.rows)

    def test_parses_four_exact_readonly_regular_files(self):
        result = self.launch.parse_selected_fds(self.raw, PID, self.files)
        expected = [dict(values, fd=descriptor, access='r')
                    for descriptor, values in enumerate(self.files.values(), 4)]
        self.assertEqual(result, sorted(expected, key=lambda item: item['name']))

    def test_refuses_incomplete_or_unrelated_fd_inventory(self):
        initial_device = next(iter(self.files.values()))['device']
        wrong = [
            self.raw[1:], self.raw[:-1], self.raw.replace(f'p{PID}'.encode(), b'p9999', 1),
            b''.join(self.rows[:-1]), self.raw + self.rows[0], self.raw + self.rows[-1],
            self.raw.replace(b'f5\0', b'f4\0', 1), self.raw.replace(b'f4\0', b'ftxt\0', 1),
            self.raw.replace(b'ar\0', b'aw\0', 1), self.raw.replace(b'ar\0', b'au\0', 1),
            self.raw.replace(b'tREG\0', b'tDIR\0', 1),
            self.raw.replace(f'D{initial_device:#x}'.encode(), f'D{initial_device + 1:#x}'.encode(), 1),
            self.raw.replace(b'\0i', b'\0I', 1), self.raw.replace(b'\0s', b'\0S', 1),
            self.raw.replace(b'\0n', b'\0n/no/such', 1),
        ]
        for payload in wrong:
            with self.subTest(payload=payload[:64]), self.assertRaises(ValueError):
                self.launch.parse_selected_fds(payload, PID, self.files)

    def test_probe_refuses_tool_error_identity_change_and_file_change(self):
        identity = dict(pid=PID, start='123.000007', executable='/owned/host')
        success = subprocess.CompletedProcess([], 0, stdout=self.raw, stderr=b'')
        for failure in (subprocess.CompletedProcess([], 1, stdout=b'', stderr=b''),
                        subprocess.CompletedProcess([], 0, stdout=self.raw, stderr=b'permission denied'),
                        subprocess.TimeoutExpired('lsof', 1), PermissionError('lsof refused')):
            with self.subTest(failure=repr(failure)), ExitStack() as patches:
                patches.enter_context(patch.object(self.launch, 'selected_files', return_value=self.files))
                patches.enter_context(patch.object(self.launch.ops, 'process_identity', return_value=identity))
                behavior = {'side_effect': failure} if isinstance(failure, Exception) else {'return_value': failure}
                patches.enter_context(patch.object(self.launch.subprocess, 'run', **behavior))
                with self.assertRaises((ValueError, OSError, subprocess.SubprocessError)):
                    self.launch.sample_selected({}, identity)
        mutated = {path: dict(fields) for path, fields in self.files.items()}
        mutated[next(iter(mutated))]['inode'] += 1
        for identities, files in (
            ([identity, dict(identity, start='124.000007')], [self.files, self.files]),
            ([identity, identity], [self.files, mutated]),
        ):
            with self.subTest(identities=identities), ExitStack() as patches:
                patches.enter_context(patch.object(self.launch, 'selected_files', side_effect=files))
                patches.enter_context(patch.object(self.launch.ops, 'process_identity', side_effect=identities))
                patches.enter_context(patch.object(self.launch.subprocess, 'run', return_value=success))
                with self.assertRaises(ValueError):
                    self.launch.sample_selected({}, identity)

    def test_selected_samples_complete_and_probe_failure_preserves_recovery(self):
        fixture = BindingProbeRunOnceTests()
        fixture.setUpClass()
        for phase in ('before_ready', 'after_completed', 'changed_after', 'wait_timeout',
                      'mfr_refusal', 'admission_ok', 'admission_refused', 'admission_replaced',
                      'both_ok', 'ordinary'):
            with self.subTest(phase=phase), fixture.workspace() as workspace, ExitStack() as patches:
                work, media, panels, original_bundle, original_panel, bundle, panel, state = workspace
                ops = self.launch.ops
                self.assertIs(ops, fixture.runner)
                before = {path: ops.fingerprint(path) for path in ops.originals()}
                if phase == 'mfr_refusal':
                    reader = media / 'AEHLMFR-test.plugin'
                    patches.enter_context(patch.object(ops, 'MFR_BUNDLE', reader.name, create=True))
                    reader_fixture = self.launch.copies()[reader]
                    reader_fixture.mkdir(parents=True)
                    (reader_fixture / 'reader').write_bytes(b'owned diagnostic effect')
                    deployment = dict(ops.copies())
                    deployment[reader] = reader_fixture
                    patches.enter_context(patch.object(ops, 'copies', return_value=deployment))
                ops.install()
                if phase == 'mfr_refusal':
                    self.assertTrue(reader.is_dir())
                child = Mock(pid=PID)
                child.poll.return_value = None
                child.wait.return_value = 0
                if phase == 'wait_timeout':
                    def wait_timeout(*args, **kwargs):
                        state.return_value = 'PRESENT'
                        raise subprocess.TimeoutExpired('owned diagnostic process', 300)
                    child.wait.side_effect = wait_timeout
                identity = dict(pid=PID, start='123.000007', executable=str(ops.preflight.HOST))
                commit = 'b' * 40
                receipt = 'LOCAL_SNAPSHOT_READY:7666:NOT_RUN'
                token = f'{PID}:123000007:' + 'd'*32 + f':{ops.BUILD}:{commit}:true:aarch64-apple-darwin:0.1.0:diagnostics-only-v1'
                control = ops.OUT / 'run'
                home = work.parent

                def spawn(*args, **kwargs):
                    (control / 'owner.txt').write_text(token + '\n')
                    bridge = home / 'Library/Application Support/AE Hot Loader/bridge'
                    bridge.mkdir(parents=True)
                    (bridge / f'diagnostic-{PID}-123000007.owner').write_text(token + '\n')
                    return child

                move = ops.rename_exclusive

                def ready(src, dst):
                    move(src, dst)
                    if Path(dst) == control / 'ready.json':
                        record = json.loads(dst.read_bytes())
                        request = f"{record['started_ms']}-1-1"
                        tail = token if phase == 'ordinary' else token + '|' + receipt
                        if phase.startswith('admission_'):
                            refused = phase == 'admission_refused'
                            admission = dict(status='REFUSED', registration='NOT_RUN',
                                reason='RENDERING' if refused else 'OWNERSHIP_READERS_ROLLBACK_UNPROVEN',
                                queue='RENDERING' if refused else 'STOPPED',
                                marker='UNKNOWN' if refused else 'ABSENT', installed=-1 if refused else 801,
                                owner=token, request=request, selected_reference=receipt)
                            (control / 'admission.json').write_text(json.dumps(admission) + '\n')
                        (control / 'completed.txt').write_text(f"{request}|{tail}\n")

                if phase == 'admission_replaced':
                    def replace_on_exit(*, timeout):
                        path = control / 'admission.json'
                        original = path.stat()
                        replacement = control / 'other.json'
                        replacement.write_bytes(path.read_bytes())
                        os.utime(replacement, ns=(original.st_atime_ns, original.st_mtime_ns))
                        replacement.replace(path)
                        return 0
                    child.wait.side_effect = replace_on_exit

                patches.enter_context(patch.object(Path, 'home', return_value=home))
                spec = dict(commit=commit)
                if phase != 'ordinary':
                    spec['selected_reference'] = receipt
                if phase.startswith('admission_'):
                    spec['selected_admission'] = True
                if phase == 'mfr_refusal':
                    spec['mfr'] = True
                    render = patches.enter_context(patch.object(self.launch, 'run_mfr',
                        side_effect=ValueError('injected MFR queue refusal')))
                patches.enter_context(patch.object(self.launch, 'manifest',
                    return_value=spec))
                patches.enter_context(patch.object(self.launch, 'loaded'))
                patches.enter_context(patch.object(ops, 'only_host'))
                patches.enter_context(patch.object(ops, 'process_identity', return_value=identity))
                patches.enter_context(patch.object(ops, 'rename_exclusive', side_effect=ready))
                patches.enter_context(patch.object(self.launch.subprocess, 'Popen', side_effect=spawn))
                first = dict(pid=PID, start=identity['start'], files=[], marker_mapping='NOT_OBSERVED')
                samples = {
                    'before_ready': [PermissionError('injected FD failure')],
                    'after_completed': [first, PermissionError('injected FD failure')],
                    'changed_after': [first, dict(first, files=[{'fd': 8}])],
                    'wait_timeout': [PermissionError('injected FD failure')],
                    'mfr_refusal': [first, first],
                    'admission_ok': [first, first],
                    'admission_refused': [first, first],
                    'admission_replaced': [first, first],
                    'both_ok': [first, first],
                    'ordinary': [],
                }[phase]
                probe = patches.enter_context(patch.object(self.launch, 'sample_selected',
                    side_effect=samples))
                report = {}
                if phase in ('both_ok', 'ordinary', 'admission_ok'):
                    self.launch.run_host(report)
                    self.assertEqual(report['visibility'], 'DIAGNOSTIC_CONFIRMED')
                    if phase == 'admission_ok':
                        self.assertEqual(report['admission']['installed'], 801)
                        self.assertEqual(report['registration'], 'NOT_RUN')
                else:
                    with self.assertRaises((ValueError, OSError, subprocess.SubprocessError)):
                        self.launch.run_host(report)
                    self.assertNotEqual(report.get('visibility'), 'DIAGNOSTIC_CONFIRMED')
                self.assertEqual(probe.call_count, len(samples))
                if phase == 'mfr_refusal':
                    render.assert_called_once()
                if phase == 'ordinary':
                    child.wait.assert_called_once_with()
                    self.assertNotIn('selected_observations', report)
                else:
                    child.wait.assert_called_once_with(timeout=300)
                if phase == 'both_ok':
                    self.assertEqual(report['selected_observations'], dict(before_ready=first, after_completed=first))
                    self.assertEqual(report['registration'], 'NOT_RUN')
                    observed = report['selected_observed_ns']
                    self.assertEqual(set(observed), {'before_ready', 'after_completed'})
                    self.assertLessEqual(observed['before_ready'], observed['after_completed'])
                child.terminate.assert_not_called()
                child.kill.assert_not_called()
                child.send_signal.assert_not_called()
                self.assertEqual((control / 'ready.json').exists(), phase not in ('before_ready', 'wait_timeout'))
                if phase == 'wait_timeout':
                    with self.assertRaises(ValueError):
                        ops.recover()
                    self.assertTrue((work / 'journal.json').is_file())
                    self.assertEqual({path: ops.fingerprint(work / 'backup' / path.name) for path in before}, before)
                state.return_value = 'ABSENT'
                ops.recover()
                self.assertEqual({path: ops.fingerprint(path) for path in ops.originals()}, before)
                fixture.assert_original(media, panels, original_bundle, original_panel)
                self.assertFalse((media / bundle).exists())
                self.assertFalse((panels / panel).exists())
                if phase == 'mfr_refusal':
                    self.assertFalse(reader.exists())
                    self.assertEqual(ops.fingerprint(work / 'stage' / reader.name)[2],
                                     ops.fingerprint(reader_fixture)[2])


class AddressedAgentFDRealTests(unittest.TestCase):
    def test_lsof_observes_actual_agent_fds_without_ae(self):
        kit = Path(os.environ['AEHL_SELECTED_FD_AGENT_KIT']).resolve(strict=True)
        launch = load_launcher()
        launch.ops.OUT = kit
        launch.ops.MANIFEST_SHA = hashlib.sha256((kit / 'manifest.json').read_bytes()).hexdigest()
        spec = launch.manifest()
        binary = kit / 'kit/AEHotLoaderAgent.plugin/Contents/MacOS/AEHotLoaderAgent'
        child_code = r"""
import ctypes, sys
lib = ctypes.CDLL(sys.argv[1])
getter = lib.AEHotLoader_AgentSelectedReference
getter.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
getter.restype = ctypes.c_int
expected = sys.argv[2].encode()
print('loaded', flush=True)
for command in sys.stdin:
    if command != 'capture\n':
        break
    out = ctypes.create_string_buffer(512)
    assert getter(out, len(out)) == 0 and out.value == expected
    print('captured', flush=True)
"""
        with subprocess.Popen([sys.executable, '-IBS', '-c', child_code, str(binary), spec['selected_reference']],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as child:
            def receive(expected):
                self.assertTrue(select.select([child.stdout], [], [], 5)[0], 'agent child did not reply')
                self.assertEqual(child.stdout.readline().strip(), expected)

            def capture():
                child.stdin.write('capture\n')
                child.stdin.flush()
                receive('captured')

            receive('loaded')
            identity = launch.ops.process_identity(child.pid)
            with self.assertRaises(ValueError):
                launch.sample_selected(spec, identity)
            capture()
            first = launch.sample_selected(spec, identity)
            self.assertEqual(first['pid'], child.pid)
            self.assertEqual(first['start'], identity['start'])
            self.assertEqual(first['marker_mapping'], 'NOT_OBSERVED')
            self.assertEqual(len({item['fd'] for item in first['files']}), 4)
            self.assertTrue(all(item['access'] == 'r' for item in first['files']))
            self.assertEqual(sum(item['size'] for item in first['files']), 58913)
            marker = kit / 'selected-reference/AEHLMarker7666fbbb5bc6.plugin/Contents/MacOS/AEHLMarker7666fbbb5bc6'
            mappings = ['/usr/sbin/lsof', '-nP', '-a', '-p', str(child.pid), '-d', 'txt', '-Ffn']
            agent = subprocess.run([*mappings, str(binary)], capture_output=True, check=True, timeout=10)
            self.assertEqual(agent.stdout.splitlines(), [
                f'p{child.pid}'.encode(), b'ftxt', b'n' + os.fsencode(binary)])
            absent = subprocess.run([*mappings, str(marker)], capture_output=True, timeout=10)
            self.assertIn(absent.returncode, (0, 1))
            self.assertEqual((absent.stdout, absent.stderr), (b'', b''))
            capture()
            self.assertEqual(launch.sample_selected(spec, identity), first)
            with self.assertRaises(ValueError):
                launch.sample_selected(spec, dict(identity, start='1.000001'))
            child.stdin.close()
            self.assertEqual(child.wait(timeout=10), 0)
