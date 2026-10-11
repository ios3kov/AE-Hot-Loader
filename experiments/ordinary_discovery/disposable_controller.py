"""Offline disposable supervisor core. No OS process or debugger operations.

Injected adapters exercise a lifecycle contract; they cannot admit AE. The default
adapter refuses every effect. Real spawn/attach and topology admission are absent.
No PID-file recovery, finalizer, implicit detach or exception-path Continue exists.
"""
from dataclasses import dataclass, replace
from enum import Enum
import errno
import math
import os
import threading
from typing import Protocol


class Phase(str, Enum):
    PREPARED = 'PREPARED'
    CHILD_HELD = 'CHILD_HELD'
    BACKEND_BOUND = 'BACKEND_BOUND'
    OBSERVING = 'OBSERVING'
    RETURNING = 'RETURNING'
    CLOSING = 'CLOSING'
    CLOSED = 'CLOSED'
    CLOSURE_UNKNOWN = 'CLOSURE_UNKNOWN'


class Role(str, Enum):
    TARGET = 'target'
    BACKEND = 'backend'


class Authority(str, Enum):
    NONE = 'NONE'
    EXCLUSIVE_CHILD = 'EXCLUSIVE_UNREAPED_CHILD'
    UNKNOWN = 'UNKNOWN'
    RETIRED = 'RETIRED'


class Outcome(str, Enum):
    UNUSED = 'UNUSED'
    ATTEMPTED = 'ATTEMPTED'
    CONFIRMED = 'CONFIRMED'
    UNKNOWN = 'UNKNOWN'
    REFUSED = 'REFUSED'


class Patch(str, Enum):
    CLEAN = 'CLEAN'
    POSSIBLY_MODIFIED = 'POSSIBLY_MODIFIED'
    INSTALLED = 'INSTALLED'
    RESTORED = 'RESTORED'


class ResourceStatus(str, Enum):
    OWNED = 'OWNED'
    CLOSED = 'CLOSED'
    UNKNOWN = 'UNKNOWN'


class ResourceKind(str, Enum):
    LOCAL = 'LOCAL'
    CONTROL_CHANNEL = 'CONTROL_CHANNEL'


@dataclass(frozen=True)
class Resource:
    name: str
    owner: str
    status: ResourceStatus = ResourceStatus.OWNED
    kind: ResourceKind = ResourceKind.LOCAL


@dataclass(frozen=True)
class Child:
    pid: int | None = None
    authority: Authority = Authority.NONE
    spawn: Outcome = Outcome.UNUSED
    wait_terminal: str | None = None
    signal: Outcome = Outcome.UNUSED


@dataclass(frozen=True)
class State:
    phase: Phase = Phase.PREPARED
    target: Child = Child()
    backend: Child = Child()
    resources: tuple[Resource, ...] = ()
    release: Outcome = Outcome.UNUSED
    pre_continue: Outcome = Outcome.UNUSED
    post_continue: Outcome = Outcome.UNUSED
    attach_started: bool = False
    disposable_scope: bool = False
    topology: str = 'UNESTABLISHED'
    patch: Patch = Patch.CLEAN
    sample: str | None = None
    sample_assumptions: tuple[str, ...] = ()
    paired: bool = False
    cleanup: bool = False
    later_idle: bool = False
    normal_quit: Outcome = Outcome.UNUSED
    failed: bool = False
    deadline: float = 0.0
    reason: str = ''


@dataclass(frozen=True)
class Event:
    kind: str
    role: Role = Role.TARGET
    value: object = None


@dataclass(frozen=True)
class Receipt:
    sequence: int
    event: str
    role: Role
    phase: Phase
    target_pid: int | None
    backend_pid: int | None
    detail: str
    after_state: State


@dataclass(frozen=True)
class WaitReport:
    kind: str
    pid: int
    detail: str | None = None


def decode_wait_result(expected_pid, returned_pid, status):
    """Normalize injected waitpid results; never calls waitpid itself."""
    require(type(expected_pid) is int and expected_pid > 1, 'positive wait target')
    require(type(returned_pid) is int, 'returned wait PID')
    if returned_pid == 0:
        return WaitReport('pending', 0)
    require(returned_pid == expected_pid, 'foreign wait PID')
    require(type(status) is int and status >= 0, 'wait status encoding')
    if os.WIFEXITED(status):
        return WaitReport('terminal', returned_pid, 'exit:' + str(os.WEXITSTATUS(status)))
    if os.WIFSIGNALED(status):
        return WaitReport('terminal', returned_pid, 'signal:' + str(os.WTERMSIG(status)))
    if os.WIFSTOPPED(status):
        return WaitReport('stopped', returned_pid, 'stop:' + str(os.WSTOPSIG(status)))
    raise Refused('unsupported wait status')


class Refused(ValueError):
    pass


class RuntimeBlocked(Refused):
    pass


class SpawnRefused(OSError):
    """Adapter certifies spawn failed before any child was created."""


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def child(state, role):
    require(isinstance(role, Role), 'typed process role required')
    return state.target if role == Role.TARGET else state.backend


def set_child(state, role, record):
    return replace(state, **{role.value: record})


def update_resource(state, name, status):
    matches = [r for r in state.resources if r.name == name]
    require(len(matches) == 1, 'unknown resource')
    require(matches[0].status == ResourceStatus.OWNED, 'resource already disposed')
    return replace(state, resources=tuple(
        replace(r, status=status) if r.name == name else r for r in state.resources))


def transition(state: State, event: Event) -> State:
    """Pure immutable transition. Facts supplied here are adapter/model receipts.

    No result from this function is evidence of a real OS topology or AE execution.
    """
    require(state.phase not in (Phase.CLOSED, Phase.CLOSURE_UNKNOWN), 'terminal controller')
    kind, role, value = event.kind, event.role, event.value
    record = child(state, role)
    if kind == 'resource_acquired':
        require(isinstance(value, Resource) and value.status == ResourceStatus.OWNED,
                'typed owned resource required')
        require(value.owner in ('supervisor', 'target', 'backend'), 'resource owner')
        require(isinstance(value.kind, ResourceKind), 'resource kind')
        require(not any(r.name == value.name for r in state.resources), 'duplicate resource')
        return replace(state, resources=state.resources + (value,))
    if kind in ('resource_closed', 'resource_unknown'):
        return update_resource(state, value, ResourceStatus.CLOSED if kind == 'resource_closed'
                               else ResourceStatus.UNKNOWN)
    if kind == 'spawn_attempt':
        require(state.phase in (Phase.PREPARED, Phase.CHILD_HELD), 'spawn phase')
        require(record.spawn == Outcome.UNUSED, 'spawn one-shot')
        return set_child(state, role, replace(record, spawn=Outcome.ATTEMPTED))
    if kind == 'spawn_result':
        require(record.spawn == Outcome.ATTEMPTED and
                state.phase in (Phase.PREPARED, Phase.CHILD_HELD) and not state.failed,
                'no pending spawn')
        require(type(value) is int and value > 1, 'positive child PID required')
        other = state.backend if role == Role.TARGET else state.target
        require(value != other.pid, 'child PID collision')
        next_state = set_child(state, role, Child(value, Authority.EXCLUSIVE_CHILD,
                                                Outcome.CONFIRMED))
        return replace(next_state, phase=Phase.CHILD_HELD)
    if kind in ('spawn_error', 'spawn_unknown'):
        require(record.spawn == Outcome.ATTEMPTED, 'no pending spawn')
        ambiguous = kind == 'spawn_unknown'
        return replace(set_child(state, role, replace(
            record, spawn=Outcome.UNKNOWN if ambiguous else Outcome.REFUSED,
            authority=Authority.UNKNOWN if ambiguous else Authority.NONE)),
            phase=Phase.CLOSING, failed=True,
            reason='spawn outcome unknown' if ambiguous else 'spawn refused')
    if kind == 'begin_attach':
        require(state.phase == Phase.CHILD_HELD and not state.attach_started,
                'attach phase or replay')
        require(state.target.authority == Authority.EXCLUSIVE_CHILD and
                state.backend.authority == Authority.EXCLUSIVE_CHILD, 'both children required')
        require(state.disposable_scope, 'blank exclusive scope not verified')
        # Revoke BEFORE attach could reparent/reap. PID/birth rechecks cannot restore it.
        return replace(state, attach_started=True, topology='UNESTABLISHED',
                       target=replace(state.target, authority=Authority.UNKNOWN))
    if kind == 'simulated_topology':
        require(state.phase == Phase.CHILD_HELD and not state.failed and
                state.topology == 'UNESTABLISHED' and state.attach_started and
                state.target.authority == Authority.UNKNOWN,
                'no pending topology boundary')
        require(value == 'MODEL_EXCLUSIVE_CHILD', 'unsupported topology model')
        return replace(state, topology=value, phase=Phase.BACKEND_BOUND,
                       target=replace(state.target, authority=Authority.EXCLUSIVE_CHILD))
    if kind == 'ownership_lost':
        require(record.pid is not None and record.authority != Authority.RETIRED,
                'no live lifecycle authority')
        result = set_child(state, role, replace(record, authority=Authority.UNKNOWN))
        if role == Role.BACKEND and state.attach_started and state.target.authority != Authority.RETIRED:
            result = replace(result, target=replace(state.target, authority=Authority.UNKNOWN))
        return replace(result,
                       phase=Phase.CLOSING, failed=True, reason='ownership lost', topology='LOST')
    if kind == 'disposable_scope_verified':
        require(state.phase == Phase.CHILD_HELD and not state.attach_started and not state.failed
                and state.target.authority == Authority.EXCLUSIVE_CHILD and
                value == 'FRESH_BLANK_EXCLUSIVE', 'initial owned scope required')
        return replace(state, disposable_scope=True)
    if kind == 'scope_lost':
        return replace(state, disposable_scope=False, phase=Phase.CLOSING,
                       failed=True, reason='unknown or foreign work')
    if kind in ('wait_pending', 'wait_stopped', 'wait_terminal'):
        require(record.pid is not None and record.authority == Authority.EXCLUSIVE_CHILD,
                'wait ownership unestablished')
        if kind != 'wait_terminal':
            return state
        require(isinstance(value, str) and value, 'terminal receipt required')
        # Atomic with receipt consumption, before a queued watchdog can signal.
        result = set_child(state, role, replace(record, authority=Authority.RETIRED,
                                               wait_terminal=value))
        if role == Role.BACKEND and state.attach_started and state.target.authority != Authority.RETIRED:
            result = replace(result, target=replace(state.target, authority=Authority.UNKNOWN))
        resources = tuple(replace(r, status=ResourceStatus.CLOSED)
                          if r.owner == role.value and r.status == ResourceStatus.OWNED else r
                          for r in result.resources)
        unexpected = state.phase != Phase.CLOSING
        return replace(result, resources=resources, phase=Phase.CLOSING,
                       failed=state.failed or unexpected,
                       reason='early child exit' if unexpected else state.reason)
    if kind == 'patch_attempt':
        require(state.phase == Phase.BACKEND_BOUND and state.patch == Patch.CLEAN,
                'patch phase')
        return replace(state, patch=Patch.POSSIBLY_MODIFIED)
    if kind == 'patch_installed':
        require(state.phase == Phase.BACKEND_BOUND and not state.failed and
                state.patch == Patch.POSSIBLY_MODIFIED and value == 'RAW_INSTALL_VALIDATED',
                'raw install receipt required')
        return replace(state, patch=Patch.INSTALLED, phase=Phase.OBSERVING)
    if kind == 'release_attempt':
        require(state.phase == Phase.OBSERVING and state.patch == Patch.INSTALLED and
                state.release == Outcome.UNUSED and not state.failed, 'RELEASE phase/replay')
        require(state.target.authority == Authority.EXCLUSIVE_CHILD, 'target authority')
        writer = [r for r in state.resources if r.name == 'release_write']
        require(len(writer) == 1 and writer[0].owner == 'supervisor' and
                writer[0].status == ResourceStatus.OWNED, 'sole RELEASE writer ledger')
        return replace(state, release=Outcome.ATTEMPTED)
    if kind == 'release_result':
        require(state.release == Outcome.ATTEMPTED and type(value) is bool, 'RELEASE result')
        result = update_resource(state, 'release_write', ResourceStatus.CLOSED if value
                                 else ResourceStatus.UNKNOWN)
        return replace(result, release=Outcome.CONFIRMED if value else Outcome.UNKNOWN,
                       phase=state.phase if value else Phase.CLOSING,
                       failed=state.failed or not value, reason='' if value else 'RELEASE unknown')
    if kind == 'continue_attempt':
        require(value in ('pre', 'post') and not state.failed, 'Continue purpose')
        field = value + '_continue'
        require(getattr(state, field) == Outcome.UNUSED, 'Continue replay')
        if value == 'pre':
            require(state.phase == Phase.OBSERVING and state.release == Outcome.CONFIRMED,
                    'Continue before RELEASE')
        else:
            require(state.phase == Phase.RETURNING and state.patch == Patch.RESTORED,
                    'Continue before restoration')
        return replace(state, **{field: Outcome.ATTEMPTED})
    if kind == 'continue_result':
        require(isinstance(value, tuple) and len(value) == 2, 'Continue result shape')
        purpose, confirmed = value
        require(purpose in ('pre', 'post') and type(confirmed) is bool, 'Continue result')
        field = purpose + '_continue'
        require(getattr(state, field) == Outcome.ATTEMPTED, 'no pending Continue')
        return replace(state, **{field: Outcome.CONFIRMED if confirmed else Outcome.UNKNOWN},
                       phase=state.phase if confirmed else Phase.CLOSING,
                       failed=state.failed or not confirmed, reason='' if confirmed else 'Continue unknown')
    if kind == 'sample':
        require(state.phase == Phase.OBSERVING and state.pre_continue == Outcome.CONFIRMED
                and state.sample is None, 'sample phase/replay')
        require(value == 'CONDITIONAL_ATTRIBUTED_READER_LOAD', 'unsupported sample grade')
        return replace(state, sample=value, sample_assumptions=('A01', 'A02', 'A03', 'A04'),
                       phase=Phase.RETURNING)
    if kind == 'restored':
        require(state.phase == Phase.RETURNING and state.patch == Patch.INSTALLED
                and value == 'RAW_RESTORE_CONTEXT_VALIDATED', 'raw restoration/context required')
        return replace(state, patch=Patch.RESTORED)
    if kind == 'completion':
        require(state.phase == Phase.RETURNING and state.post_continue == Outcome.CONFIRMED
                and value == 'PAIRED_CLEANUP_LATER_IDLE', 'paired completion required')
        return replace(state, paired=True, cleanup=True, later_idle=True)
    if kind == 'quit_attempt':
        require(state.phase == Phase.RETURNING and state.paired and state.cleanup and
                state.later_idle and state.normal_quit == Outcome.UNUSED and
                value == 'FRESH_BLANK_EXCLUSIVE', 'normal quit prerequisites')
        return replace(state, normal_quit=Outcome.ATTEMPTED, phase=Phase.CLOSING)
    if kind == 'refuse':
        require(isinstance(value, str) and value, 'refusal reason')
        return replace(state, phase=Phase.CLOSING, failed=True, reason=value,
                       release=Outcome.REFUSED if state.release == Outcome.UNUSED else state.release)
    if kind == 'signal_attempt':
        require(state.phase == Phase.CLOSING and state.failed, 'exceptional termination only')
        require(state.disposable_scope, 'disposable scope absent or lost')
        require(record.authority == Authority.EXCLUSIVE_CHILD and record.pid is not None
                and record.signal == Outcome.UNUSED, 'termination authority absent or retired')
        if role == Role.BACKEND and state.attach_started:
            require(state.target.authority in (Authority.EXCLUSIVE_CHILD, Authority.RETIRED),
                    'backend termination may affect unbound target')
        require(value == 'OWNED_DISPOSABLE_FAILURE', 'owned termination scope')
        return set_child(state, role, replace(record, signal=Outcome.ATTEMPTED))
    if kind == 'signal_result':
        require(record.signal == Outcome.ATTEMPTED and type(value) is bool, 'signal result')
        return set_child(state, role, replace(record, signal=Outcome.CONFIRMED if value else Outcome.UNKNOWN))
    if kind == 'finalize':
        require(state.phase == Phase.CLOSING, 'closure phase')
        terminal = all(c.authority == Authority.RETIRED or
                       (c.pid is None and c.spawn in (Outcome.UNUSED, Outcome.REFUSED))
                       for c in (state.target, state.backend))
        resources_closed = all(r.status == ResourceStatus.CLOSED for r in state.resources)
        complete = terminal and resources_closed
        return replace(state, phase=Phase.CLOSED if complete else Phase.CLOSURE_UNKNOWN)
    raise Refused('unknown event')


class Adapter(Protocol):
    """Boundary contract, intentionally without a real POSIX/debugger binding."""
    offline_model: bool

    def spawn(self, role: Role) -> int: ...
    def wait(self, role: Role, pid: int) -> WaitReport: ...
    def signal(self, role: Role, pid: int) -> bool: ...
    def release_once(self, frame: bytes) -> bool: ...
    def continue_once(self, purpose: str) -> bool: ...
    def close(self, name: str) -> bool: ...


class RefusingAdapter:
    offline_model = False

    def __getattr__(self, name):
        raise RuntimeBlocked('STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY: no live adapter')


class Supervisor:
    """One serialized command owner; watchdogs must only post events to that owner.

    Injected offline adapters are test contracts, never installed-backend evidence.
    A real adapter cannot be enabled by flipping profile/admission JSON flags.
    """
    runtime_allowed = False
    AE_allowed = False

    def __init__(self, deadline, adapter=None):
        require(type(deadline) in (float, int) and math.isfinite(deadline) and deadline > 0,
                'fixed continuous-clock deadline')
        self._state = State(deadline=deadline)
        self._adapter = adapter if adapter is not None else RefusingAdapter()
        self._receipts: tuple[Receipt, ...] = ()
        self._owner = threading.get_ident()
        self._busy = False
        self._last_now = 0.0

    @property
    def state(self):
        return self._state

    @property
    def receipts(self):
        return self._receipts

    def _enter(self, now, cleanup=False, classify=False):
        require(threading.get_ident() == self._owner and not self._busy, 'serialized owner required')
        require(type(now) in (float, int) and math.isfinite(now) and now >= 0, 'clock value')
        require(now >= self._last_now, 'clock moved backwards')
        require(self._state.phase not in (Phase.CLOSED, Phase.CLOSURE_UNKNOWN), 'terminal controller')
        self._last_now = now
        if now >= self._state.deadline and not classify:
            if self._state.phase != Phase.CLOSING or not self._state.failed:
                self._commit(Event('refuse', value='fixed deadline expired'))
            # Fixed cap, not renewed by a late watchdog or by a debugger stop.
            if not cleanup or now >= self._state.deadline + 10:
                raise Refused('fixed deadline expired')
        self._busy = True

    def _commit(self, event):
        next_state = transition(self._state, event)
        self._state = next_state
        self._receipts += (Receipt(len(self._receipts)+1, event.kind, event.role, next_state.phase,
                                  next_state.target.pid, next_state.backend.pid,
                                  next_state.reason, next_state),)

    def observe(self, event, now):
        cleanup = event.kind in ('wait_terminal', 'resource_closed', 'resource_unknown', 'finalize')
        # Final classification stays possible after the cleanup deadline, without IO.
        self._enter(now, cleanup=cleanup,
                    classify=event.kind == 'finalize' and self._state.phase == Phase.CLOSING)
        try:
            self._commit(event)
        finally:
            self._busy = False

    def effect(self, action, now, role=Role.TARGET, value=None):
        self._enter(now, cleanup=action in ('wait', 'signal', 'close'))
        try:
            require(getattr(self._adapter, 'offline_model', False) is True,
                    'STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY: runtime adapter disabled')
            if action == 'spawn':
                self._commit(Event('spawn_attempt', role))
                try:
                    pid = self._adapter.spawn(role)
                    self._commit(Event('spawn_result', role, pid))
                except SpawnRefused:
                    self._commit(Event('spawn_error', role))
                    raise
                except BaseException:
                    self._commit(Event('spawn_unknown', role))
                    raise
            elif action == 'wait':
                record = child(self._state, role)
                require(record.authority == Authority.EXCLUSIVE_CHILD and record.pid is not None,
                        'wait ownership unestablished')
                try:
                    report = self._adapter.wait(role, record.pid)
                    require(isinstance(report, WaitReport), 'typed wait receipt')
                    require(report.kind in ('pending', 'stopped', 'terminal'), 'wait status')
                    require(type(report.pid) is int and report.pid ==
                            (0 if report.kind == 'pending' else record.pid), 'foreign wait PID')
                    self._commit(Event('wait_'+report.kind, role, report.detail))
                except ChildProcessError:
                    self._commit(Event('ownership_lost', role))
                    raise
                except OSError as exc:
                    if exc.errno != errno.EINTR:
                        self._commit(Event('ownership_lost', role))
                    raise
                except BaseException:
                    self._commit(Event('ownership_lost', role))
                    raise
            elif action == 'signal':
                self._commit(Event('signal_attempt', role, value))
                record = child(self._state, role)
                try:
                    success = self._adapter.signal(role, record.pid)
                    self._commit(Event('signal_result', role, success))
                except BaseException:
                    self._commit(Event('signal_result', role, False))
                    raise
            elif action == 'release':
                require(isinstance(value, bytes) and 0 < len(value) <= 1024, 'RELEASE extent')
                self._commit(Event('release_attempt'))
                try:
                    success = self._adapter.release_once(value)
                    self._commit(Event('release_result', value=success))
                except BaseException:
                    self._commit(Event('release_result', value=False))
                    raise
            elif action == 'continue':
                self._commit(Event('continue_attempt', value=value))
                try:
                    success = self._adapter.continue_once(value)
                    self._commit(Event('continue_result', value=(value, success)))
                except BaseException:
                    self._commit(Event('continue_result', value=(value, False)))
                    raise
            elif action == 'close':
                found = [r for r in self._state.resources if r.name == value]
                require(len(found) == 1 and found[0].owner == 'supervisor' and
                        found[0].status == ResourceStatus.OWNED, 'local resource ownership')
                if found[0].kind == ResourceKind.CONTROL_CHANNEL and self._state.attach_started:
                    require(self._state.target.authority == Authority.RETIRED or
                            (self._state.disposable_scope and self._state.target.authority ==
                             Authority.EXCLUSIVE_CHILD), 'control close may affect unknown target')
                try:
                    success = self._adapter.close(value)
                    self._commit(Event('resource_closed' if success is True else 'resource_unknown', value=value))
                except BaseException:
                    self._commit(Event('resource_unknown', value=value))
                    raise
            else:
                raise Refused('unknown effect')
        finally:
            self._busy = False

    def result(self):
        s = self._state
        success = (s.phase == Phase.CLOSED and not s.failed and s.sample is not None and
                   s.paired and s.cleanup and s.later_idle and s.patch == Patch.RESTORED and
                   s.normal_quit == Outcome.ATTEMPTED)
        return {'episode': 'MODEL_SUCCESS' if success else
                'MODEL_FAILED' if s.phase == Phase.CLOSED else 'CLOSURE_UNKNOWN',
                'sample': s.sample, 'sample_assumptions': list(s.sample_assumptions),
                'phase': s.phase.value, 'runtime_allowed': False, 'AE_allowed': False,
                'scope': 'offline adapter/model receipts only'}
