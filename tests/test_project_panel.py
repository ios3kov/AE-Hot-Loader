"""Verify the project-palette protocol without starting After Effects."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'experiments/startup_calibration/project_panel.py'
SPEC = importlib.util.spec_from_file_location('project_panel_gate', SOURCE)
PANEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PANEL)

FIRST = Path('/owned dir/A.plugin')
SECOND = FIRST.with_name('B.plugin')
SHA = 'a' * 64
GUESTS = {
    SECOND: dict(name='Second', version='1.1', match='B.Match', sha256='b' * 64),
    FIRST: dict(name='First', version='1.0', match='A.Match', sha256=SHA),
}
REQUEST = f"AEHL-CAL-REQUEST-2 {'1' * 32} 19 1000221 200 OWNED-GENERIC-PROJECT {'2' * 64} {'3' * 64}\n".encode()
RELOAD = b'RELOAD|1|0|41\n'
CONNECT = f'CONNECT|2|1|41|0|{SHA}\n'.encode()
APPLY = f'APPLY|3|1|41|0|{SHA}|29|47\n'.encode()


class ProjectPanel(unittest.TestCase):
    def choose(self):
        session = PANEL.Session()
        self.assertEqual(session.accept(RELOAD, GUESTS), 'RELOAD')
        self.assertEqual(session.accept(CONNECT, GUESTS), 'CONNECT')
        self.assertEqual(session.source, FIRST)
        return session

    def test_catalog_order_and_acknowledgement_bind_exact_bytes(self):
        payload = PANEL.catalog(GUESTS)
        rows = [row.split(b'|') for row in payload.splitlines()]
        self.assertEqual([bytes.fromhex(row[3].decode()).decode() for row in rows], [str(FIRST), str(SECOND)])
        self.assertEqual([row[4].decode() for row in rows], [SHA, 'b' * 64])
        expected = REQUEST[:-1].replace(b'OWNED-GENERIC-PROJECT', b'OWNED-GENERIC-ACK')
        for event, data in ((RELOAD, payload), (CONNECT, b'candidate\n'), (APPLY, REQUEST)):
            with self.subTest(event=event.split(b'|', 1)[0]):
                self.assertEqual(PANEL.ack(REQUEST, event, data), expected + b' ' +
                                 hashlib.sha256(event).hexdigest().encode() + b' ' +
                                 hashlib.sha256(data).hexdigest().encode() + b'\n')
        self.assertEqual(PANEL.catalog({}), b'\n')

    def test_apply_preserves_target_and_refuses_replay(self):
        session = self.choose()
        self.assertEqual(session.accept(APPLY, GUESTS), 'APPLY')
        self.assertEqual((session.comp, session.layer), (29, 47))
        with self.assertRaises(ValueError):
            session.accept(APPLY, GUESTS)

    def test_invalid_command_closes_session_before_connect(self):
        for bad in (RELOAD, RELOAD.replace(b'|1|', b'|2|'), CONNECT.replace(b'|1|41', b'|2|41'),
                    CONNECT.replace(b'|41|', b'|42|'), CONNECT.replace(b'|0|', b'|32|'),
                    CONNECT.replace(SHA.encode(), b'b' * 64), CONNECT + b'trailing'):
            session = PANEL.Session()
            session.accept(RELOAD, GUESTS)
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    session.accept(bad, GUESTS)
                self.assertIsNone(session.source)
                with self.assertRaises(ValueError):
                    session.accept(CONNECT, GUESTS)

    def test_change_in_unselected_catalog_entry_invalidates_connect(self):
        session = PANEL.Session()
        session.accept(RELOAD, GUESTS)
        changed = dict(GUESTS)
        changed[SECOND] = dict(GUESTS[SECOND], sha256='c' * 64)
        with self.assertRaises(ValueError):
            session.accept(CONNECT, changed)

    def test_apply_refuses_illegal_layer_and_comp_ids(self):
        for target in (b'0|47', b'29|-1', b'029|47', b'29', b'29|47|extra', b'29|2147483648', b'2147483648|47'):
            session = self.choose()
            with self.subTest(target=target), self.assertRaises(ValueError):
                session.accept(APPLY.replace(b'29|47', target), GUESTS)


class ProjectPanelOrchestration(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(tempfile.TemporaryDirectory(prefix='panel-protocol-'))
        self.root = Path(temporary).resolve()
        self.out = self.root / 'out'
        self.out.mkdir()
        self.source = self.root / 'source.aep'
        self.source.write_bytes(b'owned project bytes')
        self.pin = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.enterContext(patch.object(PANEL, 'INPUT_SHA', self.pin))
        self.control = self.out / 'control'
        self.trace = []
        self.clock = 100
        self.panel_events = [RELOAD, CONNECT, APPLY.replace(b'29|47', b'1|17')]
        self.expire_at = None
        self.record = dict(generic_project=True, generic_auto=False, build_id='test-build')
        self.report = {}

        def read(path, limit):
            data = path.read_bytes()
            if len(data) > limit:
                raise ValueError('oversized fixture')
            return data

        def write(path, data):
            with path.open('xb') as handle:
                handle.write(data)

        def stamp(path):
            return (path.stat().st_ino, path.read_bytes()) if path.is_file() else tuple(
                (item.name, stamp(item)) for item in sorted(path.iterdir())
            )

        def publish(folder, data, name='request'):
            self.trace.append(name)
            write(folder / name, data)

        def wait(name, stop):
            if name == self.expire_at:
                self.clock = stop
            if name.startswith('panel-event-'):
                index = int(name.rsplit('-', 1)[-1]) - 1
                write(self.control / name, self.panel_events[index])
            elif name == 'result':
                write(self.control / 'result', b'fixture result')
                write(self.control / 'panel-applied', b'fixture apply')
            else:
                self.fail('unexpected wait: ' + name)

        def exit_child():
            self.trace.append('exit')
            return 0

        def launch(record, control):
            self.trace.append('ready')
            self.assertEqual(control, self.control)
            self.assertEqual((control / 'Project.aep').read_bytes(), self.source.read_bytes())
            return SimpleNamespace(pid=19, wait=exit_child), {'pid': 19}, lambda: None, wait

        def scan(record, folder, guard, allow_empty):
            guard()
            self.assertTrue(allow_empty)
            self.trace.append('scan')
            return GUESTS

        def bind(record, out, source):
            return dict(record, generic_source=str(source), generic_guest=GUESTS[source])

        def install(record, out, rename):
            self.trace.append('install')
            self.assertEqual(record['generic_source'], str(FIRST))
            return 'installed pin'

        def evidence(api, record, control, observed, session):
            self.trace.append('evidence')
            self.assertEqual((session.comp, session.layer), (1, 17))
            return {'frame_tests': 'NOT_RUN'}

        self.enterContext(patch.object(PANEL, 'evidence', side_effect=evidence))
        self.enterContext(patch.object(PANEL.time, 'time', side_effect=lambda: self.clock))
        self.enterContext(patch.object(PANEL.time, 'monotonic', side_effect=lambda: self.clock))
        kit = SimpleNamespace(bind_runtime=bind, install=install,
                              descriptor=lambda *args: b'candidate descriptor\n',
                              verify=lambda *args, **kwargs: 'installed pin')
        ops = SimpleNamespace(
            OUT=self.out, MEDIA=self.root/'media', BUNDLE='owned',
            read=read, fingerprint=stamp, installed=lambda: None,
            private_directory=lambda p, empty: p.mkdir(mode=0o700),
            record=lambda *args: None, rename_exclusive=lambda *args: None, check_absent=lambda: None,
        )
        request = REQUEST.replace(b'OWNED-GENERIC-PROJECT', b'OWNED-STARTUP-QUEUE-CONTROL')
        live = SimpleNamespace(write=write, publish=publish,
                               request=lambda *args, **kwargs: request.rsplit(b' ', 1)[0] + b'\n')
        self.api = SimpleNamespace(
            ops=ops, live=live, manifest=lambda: dict(self.record), generic_package=lambda: kit,
            launch_host=launch, runtime_catalog=scan, verify_pair=lambda *args, **kwargs: None,
            inspect_runtime=lambda *args: self.trace.append('inspect'),
        )

    def run_panel(self):
        PANEL.run(self.api, self.report, FIRST.parent, self.source)

    def test_publish_then_ack_and_apply_only_success(self):
        self.run_panel()
        self.assertEqual(self.trace, ['ready', 'request', 'scan', 'panel-catalog-1', 'panel-ack-1',
                                     'scan', 'inspect', 'install', 'generic-candidate', 'panel-ack-2',
                                     'panel-ack-3', 'evidence', 'exit'])
        for seq, event, payload in (
            (1, RELOAD, (self.control/'panel-catalog-1').read_bytes()),
            (2, CONNECT, (self.control/'generic-candidate').read_bytes()),
            (3, self.panel_events[2], (self.control/'request').read_bytes()),
        ):
            ack = (self.control/f'panel-ack-{seq}').read_bytes()
            self.assertTrue(ack.endswith(hashlib.sha256(event).hexdigest().encode() + b' ' +
                                         hashlib.sha256(payload).hexdigest().encode() + b'\n'))
        self.assertEqual((self.report['application'], self.report['render']), ('APPLY_ONLY', 'NOT_RUN'))

    def test_target_outside_owned_scene_prevents_apply_ack(self):
        self.panel_events[2] = self.panel_events[2].replace(b'1|17', b'1|16')
        with self.assertRaises(ValueError):
            self.run_panel()
        self.assertFalse((self.control/'panel-ack-3').exists())
        self.assertNotIn('exit', self.trace)

    def test_timeout_between_intent_and_apply_ack(self):
        self.expire_at = 'panel-event-3'
        with self.assertRaises(ValueError):
            self.run_panel()
        self.assertFalse((self.control/'panel-ack-3').exists())
        self.assertNotIn('exit', self.trace)


if __name__ == '__main__':
    unittest.main()
