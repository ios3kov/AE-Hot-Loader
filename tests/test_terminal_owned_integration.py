"""Boundary controls, not a genuine debugger result."""
import errno,struct,unittest
from unittest.mock import patch
from experiments.ordinary_discovery.terminal_owned_lifecycle import absent,OwnedClosure
from experiments.ordinary_discovery.terminal_owned_adapter import validate_fixture

class OwnedTests(unittest.TestCase):
    def test_absence_requires_ESRCH_not_an_identity_read_error(self):
        with patch('os.kill',side_effect=ProcessLookupError):self.assertTrue(absent(123))
        with patch('os.kill',side_effect=PermissionError(errno.EPERM,'denied')):
            with self.assertRaises(ValueError):absent(123)
        with patch('os.kill',return_value=None):self.assertFalse(absent(123))
    def test_fixture_ancestry_uses_its_own_single_frame(self):
        anchor=[0x53575445524d3031,1,123,1,2,3,0x10100,0x10010,4]
        manifest={'profile':'OWNED_SW_TERMINAL','invoke_continuation':0x88}
        records=[(0x10000,struct.pack('<2Q',0x10100,0x30088))]
        validate_fixture(manifest,0x10000,{'OWN':0x30000},records,anchor)
        for bad in [records+records,[(0x10000,bytes(16))]]:
            with self.assertRaises(ValueError):validate_fixture(manifest,0x10000,{'OWN':0x30000},bad,anchor)
    def test_AE_is_not_a_disposable_fixture(self):
        with self.assertRaisesRegex(ValueError,'fixture only'):
            OwnedClosure(None,None,None,{'executable':'/Applications/Adobe After Effects'},None)
if __name__=='__main__':unittest.main()
