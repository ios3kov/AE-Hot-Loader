"""Compatibility request and result checks without starting an AE process."""
import unittest
from test_simplest_project import LAUNCHER


class CompatibilityLaunch(unittest.TestCase):
    def setUp(self):
        self.owner = dict(pid=100, start='321.000456')
        self.common = dict(token='1' * 32, bundles=[{}, dict(binary_sha256='c' * 64)])
        self.rsmb = dict(self.common, compatibility='rsmb', rsmb_guest={})
        self.pipl = dict(self.common, compatibility='pipl', bridge_marker={})

    def test_exact_request_includes_owner_and_observer(self):
        for record, command in ((self.rsmb, 'OWNED-RSMB-MOTION'), (self.pipl, 'OWNED-PIPL-BRIDGE'),
                                (dict(self.common, bridge_marker={}), 'OWNED-BRIDGE-QUEUE'),
                                (self.common, 'OWNED-REFERENCE-QUEUE')):
            request = LAUNCHER.queue_request(record, self.owner, 987)
            self.assertEqual(request, ('AEHL-CAL-REQUEST-2 ' + '1' * 32 +
                                       ' 100 321000456 987 ' + command + ' ' + 'c' * 64 + '\n').encode())

    def test_rejects_cross_profile_requests(self):
        for record in (dict(self.rsmb, bridge_marker={}), dict(self.rsmb, compatibility='pipl'),
                       dict(self.rsmb, simplest='hot'), dict(self.pipl, skeleton='bridge'),
                       dict(self.pipl, compatibility='unknown'), dict(self.common, rsmb_guest={})):
            with self.subTest(record=record), self.assertRaises(ValueError):
                LAUNCHER.queue_request(record, self.owner, 987)

    def test_keeps_native_motion_separate_from_bridge_success(self):
        common = dict(application='PASS', registration='PASS', absence=True, exit_code=0,
                      cleanup='RESTORED', recovery_only=False)
        native = dict(common, compatibility='rsmb', registration_scope='NATIVE', license='UNKNOWN',
                      bridge_refusal='PIPL_RSMB_REFUSAL=PASS', rsmb=dict(before={}, after={}, saved={}),
                      frames=dict(pixel_status='PASS', jobs=dict(OFF_A={}, OFF_B={}, A={}, B={})))
        bridge = dict(common, compatibility='pipl', registration_scope='BRIDGE_ONLY', bridge={'after': {}},
                      frames=dict(pixel_status='PASS', jobs=dict(A={}, B={}, OFF={})))
        for case in (native, bridge):
            self.assertEqual(LAUNCHER.final_status(case), 'PASS')
        for case in (dict(native, bridge_refusal='UNKNOWN'), dict(native, frames=bridge['frames']),
                     dict(native, registration_scope='BRIDGE_ONLY'), dict(bridge, registration_scope='NATIVE'),
                     dict(bridge, bridge={}), dict(bridge, cleanup='UNKNOWN')):
            self.assertEqual(LAUNCHER.final_status(case), 'NOT_VERIFIED')
