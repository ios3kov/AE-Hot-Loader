"""Offline bridge receipt checks with synthetic registry and frame evidence."""
import hashlib
import importlib.util
import unittest

import test_queue_control as fixture


SPEC = importlib.util.spec_from_file_location(
    'bridge_reference', fixture.ROOT / 'experiments/startup_calibration/reference.py')
REFERENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REFERENCE)


class MarkerBridgeReferenceTests(unittest.TestCase):
    def setUp(self):
        run = '345678' + 'a' * 26
        self.record = dict(run_id=run, build_id='b' * 40 + ':' + run,
                           match_name='AEHL.B.' + run[:24], bridge_marker={}, seed=0x7666FB)
        self.key = 17
        self.observed = dict(pid=123, start='123.000001')
        self.names = dict(installed_key=self.key, count=2, terminal='EXPLICIT_NONE')
        registry = ('-1=third.party\0' + f'{self.key}={self.record["match_name"]}\0').encode()
        common = dict(build=self.record['build_id'], key=self.key, pid=123, birth=123000001,
                      count=2, traversed=2, terminal='EXPLICIT_NONE',
                      registry_sha256=hashlib.sha256(registry).hexdigest(),
                      bridge_matches=1, guest_matches=0,
                      guest_build='29a037f123d62e91a382f337b24fe689bfb9a298:7666fbbb5bc649d4bf87db9f53b8a738',
                      guest_match_hex=b'AEHL.M.7666fbbb5bc649d4bf87db9f'.hex(),
                      guest_sha256='81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b')
        self.before = dict(common, connected='NO', guest_image='ABSENT')
        self.after = dict(common, connected='YES', guest_image='EXACT_OWN_RESIDENT_IMAGE',
                          registration_started=0, registration_completed=0, callback_address=0,
                          context_ready=0, global_setup_calls=1, parameter_setup_calls=1,
                          metadata_entry_present=1)

    def read_bridge(self, before=None, after=None):
        def encode(receipt):
            return ('AEHL-BRIDGE-1\n' + ''.join(f'{key}={value}\n' for key, value in receipt.items())).encode()

        return REFERENCE.verify_bridge(
            self.record, self.key, self.observed, self.names,
            encode(self.before if before is None else before),
            encode(self.after if after is None else after),
        )

    def test_exact_receipts_pass(self):
        self.assertEqual(self.read_bridge()['status'], 'PASS')

    def test_refuses_changes_in_registry_or_guest_witness(self):
        for field, value in (
            ('registry_sha256', '2' * 64), ('count', 3), ('traversed', 1),
            ('bridge_matches', 2), ('guest_matches', 1), ('registration_started', 1),
            ('registration_completed', 1), ('context_ready', 1), ('callback_address', 123),
            ('global_setup_calls', 2), ('parameter_setup_calls', 0), ('metadata_entry_present', 0),
            ('pid', 124), ('birth', 123000002), ('guest_sha256', 'a' * 64),
            ('guest_image', 'ABSENT'), ('connected', 'NO'), ('terminal', 'ASSUMED_NONE'),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.read_bridge(after=dict(self.after, **{field: value}))
        with self.assertRaises(ValueError):
            self.read_bridge(before=dict(self.before, guest_image='EXACT_OWN_RESIDENT_IMAGE'))
        with self.assertRaises(ValueError):
            self.read_bridge(after=self.before)

    def test_bridge_frames_require_guest_seed_and_fresh_counts(self):
        verify, record, key, frames = fixture.QueueControlTests().reference_frames()
        bridge = dict(record, bridge_marker={}, seed=0x7666FB)
        frames = {
            state: (metadata, queue, fixture.image(channels=3, seed=bridge['seed'], state=state))
            for state, (metadata, queue, _) in frames.items()
        }
        self.assertEqual(verify(bridge, key, frames)['pixel_status'], 'PASS')
        for state, old, new in (
            ('A', b'counter_after=1', b'counter_after=0'),
            ('B', b'counter_before=1', b'counter_before=0'),
            ('OFF', b'counter_after=4', b'counter_after=5'),
        ):
            metadata, queue, png = frames[state]
            self.assertIn(old, metadata)
            with self.subTest(state=state), self.assertRaises(ValueError):
                verify(bridge, key, dict(frames, **{state: (metadata.replace(old, new), queue, png)}))
        with self.assertRaises(ValueError):
            verify(dict(bridge, seed=record['seed']), key, frames)
