import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest

FILE = Path(__file__).resolve().parents[1]/'experiments/ordinary_discovery/scalar_step.py'
spec = importlib.util.spec_from_file_location('scalar_control_owner', FILE)
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)


class ControlOwner(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name)/'control.jsonl'
        self.control = module.ControlJournal(self.path)

    def tearDown(self):
        self.control.file.close()
        self.directory.cleanup()

    def test_pending_request_blocks_second_resume(self):
        self.control.begin('STEP')
        with self.assertRaises(ValueError): self.control.begin('CONTINUE')
        self.assertTrue(self.control.accept_stop(2))
        self.control.begin('CONTINUE')

    def test_duplicate_stop_cannot_complete_new_step(self):
        self.control.begin('LAUNCH'); self.control.accept_stop(2)
        self.control.begin('STEP')
        self.assertFalse(self.control.accept_stop(2))
        self.assertEqual(self.control.pending, 'STEP')
        self.assertTrue(self.control.accept_stop(5))

    def test_stop_without_request_refuses(self):
        with self.assertRaises(ValueError): self.control.accept_stop(1)

    def test_other_host_thread_cannot_issue_control(self):
        errors = []
        def work():
            try: self.control.begin('STEP')
            except ValueError as e: errors.append(str(e))
        thread = threading.Thread(target=work); thread.start(); thread.join()
        self.assertEqual(errors, ['control thread changed'])
        self.assertEqual(self.path.read_text(), '')
        self.assertIsNone(self.control.pending)

    def test_begin_is_durable_before_return(self):
        self.control.begin('STEP')
        rows = [json.loads(s) for s in self.path.read_text().splitlines()]
        self.assertEqual(rows[0]['operation'], 'STEP_BEGIN')
        self.assertEqual(rows[0]['pending'], 'STEP')


if __name__ == '__main__': unittest.main()
