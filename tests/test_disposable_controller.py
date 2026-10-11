"""Contract/fault-injection checks only; never spawn, attach or signal a process."""
from dataclasses import FrozenInstanceError
import errno
import signal
import threading
import unittest

from experiments.ordinary_discovery.disposable_controller import (
    Authority, Event, Outcome, Patch, Phase, Refused, Resource, ResourceStatus,
    Role, ResourceKind, SpawnRefused, State, Supervisor, WaitReport,
    decode_wait_result, transition,
)


class ModelAdapter:
    offline_model = True

    def __init__(self):
        self.calls = []
        self.outcomes = {}

    def answer(self, name, args, default):
        self.calls.append((name, *args))
        result = self.outcomes.get(name, default)
        if isinstance(result, BaseException):
            raise result
        if callable(result):
            return result()
        return result

    def spawn(self, role):
        return self.answer('spawn', (role,), 101 if role == Role.TARGET else 202)

    def wait(self, role, pid):
        result = self.answer('wait', (role, pid), ('pending', None))
        if isinstance(result, tuple) and len(result) == 2:
            return WaitReport(result[0], 0 if result[0] == 'pending' else pid, result[1])
        return result

    def signal(self, role, pid):
        return self.answer('signal', (role, pid), True)

    def release_once(self, frame):
        return self.answer('release', (frame,), True)

    def continue_once(self, purpose):
        return self.answer('continue', (purpose,), True)

    def close(self, name):
        return self.answer('close', (name,), True)


def ready():
    adapter = ModelAdapter()
    owner = Supervisor(100, adapter)
    owner.observe(Event('resource_acquired', value=Resource('release_write', 'supervisor')), 1)
    owner.observe(Event('resource_acquired', value=Resource('child_read_original', 'target')), 1)
    owner.observe(Event('resource_acquired', value=Resource('child_read_duplicate', 'target')), 1)
    owner.effect('spawn', 1)
    owner.effect('spawn', 1, role=Role.BACKEND)
    owner.observe(Event('disposable_scope_verified', value='FRESH_BLANK_EXCLUSIVE'), 1)
    owner.observe(Event('begin_attach'), 1)
    owner.observe(Event('simulated_topology', value='MODEL_EXCLUSIVE_CHILD'), 1)
    owner.observe(Event('patch_attempt'), 1)
    owner.observe(Event('patch_installed', value='RAW_INSTALL_VALIDATED'), 1)
    return owner, adapter


def sample():
    owner, adapter = ready()
    owner.effect('release', 2, value=b'bounded-model-frame')
    owner.effect('continue', 2, value='pre')
    owner.observe(Event('sample', value='CONDITIONAL_ATTRIBUTED_READER_LOAD'), 2)
    return owner, adapter


class ControllerTests(unittest.TestCase):
    def test_default_and_forged_profile_never_enable_runtime(self):
        owner = Supervisor(100)
        with self.assertRaises(Refused): owner.effect('spawn', 1)
        self.assertIsNone(owner.state.target.pid)
        self.assertFalse(owner.result()['AE_allowed'])
        adapter = ModelAdapter(); adapter.offline_model = 'CLOSED_INSTALLED_PROFILE'
        with self.assertRaises(Refused): Supervisor(100, adapter).effect('spawn', 1)
        self.assertEqual(adapter.calls, [])

    def test_spawn_error_never_uses_output_pid(self):
        adapter = ModelAdapter(); adapter.outcomes['spawn'] = SpawnRefused(errno.EACCES, 'refused')
        owner = Supervisor(100, adapter)
        with self.assertRaises(SpawnRefused): owner.effect('spawn', 1)
        self.assertIsNone(owner.state.target.pid)
        owner.observe(Event('finalize'), 1)
        self.assertEqual(owner.result()['episode'], 'MODEL_FAILED')
        self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))

    def test_invalid_spawn_and_interrupt_remain_unknown(self):
        for result in (0, -1, 1, True, 2.0, KeyboardInterrupt()):
            with self.subTest(result=result):
                adapter = ModelAdapter(); adapter.outcomes['spawn'] = result
                owner = Supervisor(100, adapter)
                with self.assertRaises(BaseException): owner.effect('spawn', 1)
                self.assertIsNone(owner.state.target.pid)
                owner.observe(Event('finalize'), 1)
                self.assertEqual(owner.state.phase, Phase.CLOSURE_UNKNOWN)

    def test_no_second_spawn_or_pid_reconstruction(self):
        owner, adapter = ready()
        before = len(adapter.calls)
        with self.assertRaises(Refused): owner.effect('spawn', 2)
        with self.assertRaises(Refused): owner.observe(Event('spawn_result', value=999), 2)
        self.assertEqual(len(adapter.calls), before)

    def test_attach_revokes_old_child_authority_before_reparenting(self):
        adapter = ModelAdapter(); owner = Supervisor(100, adapter)
        owner.effect('spawn', 1); owner.effect('spawn', 1, role=Role.BACKEND)
        owner.observe(Event('disposable_scope_verified', value='FRESH_BLANK_EXCLUSIVE'), 1)
        owner.observe(Event('begin_attach'), 1)
        owner.observe(Event('refuse', value='topology missing'), 1)
        with self.assertRaises(Refused): owner.effect('signal', 1, value='OWNED_DISPOSABLE_FAILURE')
        self.assertEqual(owner.state.target.authority, Authority.UNKNOWN)
        self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))

    def test_echild_and_malformed_wait_revoke_signaling(self):
        for result in (ChildProcessError(errno.ECHILD, 'lost'), OSError(errno.ECHILD, 'lost'),
                       ('unrecognized', None), ('terminal', None), KeyboardInterrupt()):
            owner, adapter = ready(); adapter.outcomes['wait'] = result
            with self.assertRaises(BaseException): owner.effect('wait', 2)
            with self.assertRaises(Refused): owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
            self.assertEqual(owner.state.target.authority, Authority.UNKNOWN)
            self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))

    def test_wait_pending_stopped_and_eintr_do_not_reap(self):
        for result in (('pending', None), ('stopped', 'SIGSTOP'), InterruptedError(errno.EINTR, 'interrupt')):
            owner, adapter = ready(); adapter.outcomes['wait'] = result
            try: owner.effect('wait', 2)
            except InterruptedError: pass
            self.assertEqual(owner.state.target.authority, Authority.EXCLUSIVE_CHILD)
            self.assertIsNone(owner.state.target.wait_terminal)

    def test_terminal_wait_retires_before_delayed_watchdog_signal(self):
        owner, adapter = ready(); adapter.outcomes['wait'] = ('terminal', 'exit0')
        owner.effect('wait', 2)
        owner.observe(Event('refuse', value='late watchdog'), 3)
        with self.assertRaises(Refused): owner.effect('signal', 3, value='OWNED_DISPOSABLE_FAILURE')
        self.assertEqual(owner.state.target.authority, Authority.RETIRED)
        self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))
        self.assertTrue(all(r.status == ResourceStatus.CLOSED for r in owner.state.resources
                            if r.owner == 'target'))

    def test_backend_exit_cannot_preserve_target_parenthood_assumption(self):
        owner, adapter = ready(); adapter.outcomes['wait'] = ('terminal', 'backend-exit')
        owner.effect('wait', 2, role=Role.BACKEND)
        with self.assertRaises(Refused): owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
        self.assertEqual(owner.state.target.authority, Authority.UNKNOWN)

    def test_signal_is_request_not_termination(self):
        owner, adapter = ready()
        owner.observe(Event('refuse', value='owned failure'), 2)
        owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
        self.assertEqual(owner.state.target.signal, Outcome.CONFIRMED)
        self.assertIsNone(owner.state.target.wait_terminal)
        owner.observe(Event('finalize'), 2)
        self.assertEqual(owner.state.phase, Phase.CLOSURE_UNKNOWN)

    def test_signal_errors_do_not_close_or_retry(self):
        for error in (ProcessLookupError(errno.ESRCH, 'gone'), PermissionError(errno.EPERM, 'denied'),
                      KeyboardInterrupt()):
            owner, adapter = ready(); adapter.outcomes['signal'] = error
            owner.observe(Event('refuse', value='owned failure'), 2)
            with self.assertRaises(BaseException): owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
            with self.assertRaises(Refused): owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
            self.assertEqual(len([c for c in adapter.calls if c[0] == 'signal']), 1)
            self.assertIsNone(owner.state.target.wait_terminal)

    def test_release_does_not_continue_and_is_one_shot(self):
        owner, adapter = ready()
        owner.effect('release', 2, value=b'frame')
        self.assertFalse(any(c[0] == 'continue' for c in adapter.calls))
        with self.assertRaises(Refused): owner.effect('release', 2, value=b'frame')
        self.assertEqual(len([c for c in adapter.calls if c[0] == 'release']), 1)
        writer = next(r for r in owner.state.resources if r.name == 'release_write')
        self.assertEqual(writer.status, ResourceStatus.CLOSED)

    def test_partial_epipe_and_interrupted_release_never_replay(self):
        for result in (False, 1, BrokenPipeError(errno.EPIPE, 'pipe'), KeyboardInterrupt()):
            owner, adapter = ready(); adapter.outcomes['release'] = result
            try: owner.effect('release', 2, value=b'frame')
            except BaseException: pass
            with self.assertRaises(Refused): owner.effect('release', 2, value=b'frame')
            with self.assertRaises(Refused): owner.effect('continue', 2, value='pre')
            self.assertEqual(len([c for c in adapter.calls if c[0] == 'release']), 1)
            self.assertFalse(any(c[0] == 'continue' for c in adapter.calls))

    def test_continue_requires_release_and_ambiguous_send_never_replays(self):
        owner, adapter = ready()
        with self.assertRaises(Refused): owner.effect('continue', 2, value='pre')
        owner.effect('release', 2, value=b'frame')
        adapter.outcomes['continue'] = ConnectionError('lost response')
        with self.assertRaises(ConnectionError): owner.effect('continue', 2, value='pre')
        with self.assertRaises(Refused): owner.effect('continue', 2, value='pre')
        self.assertEqual(len([c for c in adapter.calls if c[0] == 'continue']), 1)

    def test_possible_patch_never_implies_restoration_or_continue(self):
        owner, adapter = ready()
        owner.observe(Event('refuse', value='restoration absent'), 2)
        with self.assertRaises(Refused): owner.effect('continue', 2, value='post')
        self.assertEqual(owner.state.patch, Patch.INSTALLED)
        self.assertFalse(any(c[0] == 'continue' for c in adapter.calls))

    def test_pure_patch_attempt_conservatively_records_possible_mutation(self):
        # Independent interrupted-write scenario before an install receipt.
        state = transition(State(phase=Phase.BACKEND_BOUND), Event('patch_attempt'))
        self.assertEqual(state.patch, Patch.POSSIBLY_MODIFIED)
        with self.assertRaises(Refused): transition(state, Event('restored', value='RAW_RESTORE_CONTEXT_VALIDATED'))

    def test_late_install_or_spawn_receipt_cannot_reopen_refusal(self):
        state = transition(State(phase=Phase.BACKEND_BOUND), Event('patch_attempt'))
        state = transition(state, Event('refuse', value='expired'))
        with self.assertRaises(Refused): transition(state, Event('patch_installed', value='RAW_INSTALL_VALIDATED'))
        state = transition(State(), Event('spawn_attempt'))
        state = transition(state, Event('refuse', value='expired'))
        with self.assertRaises(Refused): transition(state, Event('spawn_result', value=101))

    def test_sample_never_upgrades_to_direct_certification(self):
        owner, _ = sample()
        result = owner.result()
        self.assertEqual(result['sample_assumptions'], ['A01', 'A02', 'A03', 'A04'])
        self.assertFalse(result['runtime_allowed'])
        with self.assertRaises(Refused): owner.observe(Event('sample', value='DIRECT_READER_LOAD_CERTIFIED'), 2)

    def test_close_uncertainty_never_retries_and_foreign_resources_not_closed(self):
        owner, adapter = ready(); adapter.outcomes['close'] = InterruptedError('close unknown')
        with self.assertRaises(Refused): owner.effect('close', 2, value='child_read_original')
        with self.assertRaises(InterruptedError): owner.effect('close', 2, value='release_write')
        with self.assertRaises(Refused): owner.effect('close', 2, value='release_write')
        self.assertEqual(len([c for c in adapter.calls if c[0] == 'close']), 1)

    def test_deadline_never_renews_but_bounded_cleanup_remains_possible(self):
        owner, adapter = ready()
        with self.assertRaises(Refused): owner.effect('release', 100, value=b'frame')
        self.assertEqual(owner.state.deadline, 100)
        owner.effect('close', 101, value='release_write')
        with self.assertRaises(Refused): owner.effect('signal', 110, value='OWNED_DISPOSABLE_FAILURE')
        owner.observe(Event('finalize'), 111)
        self.assertEqual(owner.state.phase, Phase.CLOSURE_UNKNOWN)
        self.assertFalse(any(c[0] in ('release', 'signal') for c in adapter.calls))

    def test_clock_values_and_backwards_time_refused(self):
        for now in (True, float('nan'), float('inf'), -1):
            owner, _ = ready()
            with self.assertRaises(Refused): owner.observe(Event('refuse', value='x'), now)
        owner, _ = ready(); owner.observe(Event('refuse', value='failure'), 5)
        with self.assertRaises(Refused): owner.effect('signal', 4, value='OWNED_DISPOSABLE_FAILURE')

    def test_cross_thread_and_reentrant_commands_do_not_signal(self):
        owner, adapter = ready(); errors = []
        def watchdog():
            try: owner.effect('signal', 2, value='OWNED_DISPOSABLE_FAILURE')
            except Refused as exc: errors.append(str(exc))
        thread = threading.Thread(target=watchdog); thread.start(); thread.join()
        self.assertEqual(len(errors), 1)
        def recursive():
            owner.effect('continue', 2, value='pre')
        adapter.outcomes['release'] = recursive
        with self.assertRaises(Refused): owner.effect('release', 2, value=b'frame')
        self.assertFalse(any(c[0] in ('continue', 'signal') for c in adapter.calls))

    def test_receipts_and_ledger_are_immutable(self):
        owner, _ = ready(); before = owner.receipts
        with self.assertRaises(FrozenInstanceError): owner.state.phase = Phase.CLOSED
        with self.assertRaises(FrozenInstanceError): before[0].detail = 'forged'
        owner.observe(Event('refuse', value='failure'), 2)
        self.assertEqual(owner.receipts[:-1], before)

    def test_full_model_success_requires_target_backend_and_resource_closure(self):
        owner, adapter = sample()
        owner.observe(Event('restored', value='RAW_RESTORE_CONTEXT_VALIDATED'), 2)
        owner.effect('continue', 2, value='post')
        owner.observe(Event('completion', value='PAIRED_CLEANUP_LATER_IDLE'), 2)
        owner.observe(Event('quit_attempt', value='FRESH_BLANK_EXCLUSIVE'), 2)
        adapter.outcomes['wait'] = ('terminal', 'normal-exit')
        owner.effect('wait', 2)
        owner.effect('wait', 2, role=Role.BACKEND)
        owner.observe(Event('finalize'), 2)
        self.assertEqual(owner.result()['episode'], 'MODEL_SUCCESS')
        self.assertFalse(owner.result()['AE_allowed'])
        self.assertEqual([c[1] for c in adapter.calls if c[0] == 'continue'], ['pre', 'post'])

    def test_local_sample_survives_episode_failure_without_overall_success(self):
        owner, _ = sample()
        owner.observe(Event('refuse', value='later restore failure'), 3)
        owner.observe(Event('finalize'), 3)
        self.assertEqual(owner.result()['sample'], 'CONDITIONAL_ATTRIBUTED_READER_LOAD')
        self.assertEqual(owner.result()['episode'], 'CLOSURE_UNKNOWN')

    def test_no_overall_success_for_one_surviving_process(self):
        for terminal_role in (Role.TARGET, Role.BACKEND):
            owner, adapter = ready(); adapter.outcomes['wait'] = ('terminal', 'exit')
            owner.effect('wait', 2, role=terminal_role)
            owner.observe(Event('finalize'), 2)
            self.assertEqual(owner.state.phase, Phase.CLOSURE_UNKNOWN)

    def test_ownership_loss_cannot_be_repaired_by_topology_label(self):
        owner, adapter = ready()
        owner.observe(Event('ownership_lost'), 2)
        with self.assertRaises(Refused): owner.observe(Event('simulated_topology', value='MODEL_EXCLUSIVE_CHILD'), 2)
        with self.assertRaises(Refused): owner.effect('signal', 2, role=Role.BACKEND,
                                                    value='OWNED_DISPOSABLE_FAILURE')
        self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))

    def test_foreign_work_blocks_target_backend_and_control_channel_close(self):
        owner, adapter = ready()
        owner.observe(Event('resource_acquired', value=Resource(
            'debugger_transport', 'supervisor', kind=ResourceKind.CONTROL_CHANNEL)), 2)
        owner.observe(Event('scope_lost'), 2)
        for role in Role:
            with self.assertRaises(Refused): owner.effect('signal', 2, role=role,
                                                        value='OWNED_DISPOSABLE_FAILURE')
        with self.assertRaises(Refused): owner.effect('close', 2, value='debugger_transport')
        with self.assertRaises(Refused): owner.observe(Event('disposable_scope_verified', value='FRESH_BLANK_EXCLUSIVE'), 2)
        owner.effect('close', 2, value='release_write')
        self.assertEqual([c[0] for c in adapter.calls if c[0] in ('close', 'signal')], ['close'])

    def test_wrong_wait_pid_is_ownership_failure(self):
        owner, adapter = ready()
        adapter.outcomes['wait'] = WaitReport('terminal', 999, 'foreign-exit')
        with self.assertRaises(Refused): owner.effect('wait', 2)
        self.assertEqual(owner.state.target.authority, Authority.UNKNOWN)
        self.assertIsNone(owner.state.target.wait_terminal)

    def test_pure_wait_result_adapter_distinguishes_terminal_and_stop(self):
        self.assertEqual(decode_wait_result(101, 0, None).kind, 'pending')
        self.assertEqual(decode_wait_result(101, 101, 0).detail, 'exit:0')
        self.assertEqual(decode_wait_result(101, 101, 9).detail, 'signal:9')
        self.assertEqual(decode_wait_result(101, 101, (signal.SIGSTOP << 8) | 0x7f).kind, 'stopped')
        for returned in (999, -1, True):
            with self.assertRaises(Refused): decode_wait_result(101, returned, 0)

    def test_backend_ownership_loss_revokes_target_disposition(self):
        owner, adapter = ready()
        adapter.outcomes['wait'] = ChildProcessError()
        with self.assertRaises(ChildProcessError): owner.effect('wait', 2, role=Role.BACKEND)
        self.assertEqual(owner.state.target.authority, Authority.UNKNOWN)
        with self.assertRaises(Refused): owner.effect('signal', 2,
                                                    value='OWNED_DISPOSABLE_FAILURE')
        self.assertFalse(any(c[0] == 'signal' for c in adapter.calls))

    def test_receipts_keep_process_role_and_immutable_result_without_release_bytes(self):
        owner, adapter = sample()
        release = next(r for r in owner.receipts if r.event == 'release_result')
        self.assertEqual(release.after_state.release, Outcome.CONFIRMED)
        self.assertEqual(release.after_state.pre_continue, Outcome.UNUSED)
        owner.observe(Event('refuse', value='done'), 3)
        adapter.outcomes['wait'] = ('terminal', 'exit:0')
        owner.effect('wait', 3, role=Role.TARGET)
        receipt = owner.receipts[-1]
        self.assertEqual(receipt.role, Role.TARGET)
        self.assertEqual(receipt.after_state.target.wait_terminal, 'exit:0')
        self.assertEqual(release.after_state.phase, Phase.OBSERVING)
        with self.assertRaises(FrozenInstanceError): release.after_state.failed = True
        self.assertNotIn("b'", repr(owner.receipts))


if __name__ == '__main__':
    unittest.main()
