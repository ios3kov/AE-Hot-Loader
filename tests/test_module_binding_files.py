"""Admission tests for the file-only module binding packet."""
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experiments/ordinary_discovery'))
import collect_module_binding_files as collector


class ModuleBindingFilesTests(unittest.TestCase):
    def test_fixed_scope_uses_only_offline_commands(self):
        self.assertEqual(len(collector.WINDOWS), 10)
        self.assertEqual({row[1] for row in collector.WINDOWS},
                         {'PLUG', 'PluginSupport', 'ASLFoundation'})
        for _, image, start, end in collector.WINDOWS:
            script = collector.abi.lldb_script(collector.abi.INPUTS[image][0], start, end)
            self.assertIn('--no-dependents --arch arm64', script)
            self.assertNotRegex(script, r'process|expression|attach|launch|breakpoint')

    def test_dirty_source_refuses_before_tool_or_output(self):
        with mock.patch.object(collector.sys, 'platform', 'darwin'), \
                mock.patch.object(collector.abi, 'source_identity', side_effect=ValueError('dirty')), \
                mock.patch.object(collector.abi, 'run_tool') as tool, \
                mock.patch.object(collector.tempfile, 'mkdtemp') as output:
            with self.assertRaisesRegex(ValueError, 'dirty'):
                collector.collect()
            tool.assert_not_called()
            output.assert_not_called()

    def test_mismatched_image_refuses_before_tool_or_output(self):
        with mock.patch.object(collector.sys, 'platform', 'darwin'), \
                mock.patch.object(collector.abi, 'source_identity', return_value='a' * 40), \
                mock.patch.object(collector.abi, 'profile_agrees'), \
                mock.patch.object(collector.abi, 'validate_input', side_effect=ValueError('SHA-256')), \
                mock.patch.object(collector.abi, 'run_tool') as tool, \
                mock.patch.object(collector.tempfile, 'mkdtemp') as output:
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                collector.collect()
            tool.assert_not_called()
            output.assert_not_called()
