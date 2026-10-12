# C1 — retained task contribution and independent terminal wait

Baseline `ac1ef69`, `research/ordinary-plugin-discovery`; Rules11.1.0/source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. User authorized the separate
TerminalSessionOwner implementation with injected API, preserving acquisition-only
code and all live gates. Production-engineering workflow/native/behavior/quality
review and context-discipline applied. No new AE or native-child episode authorized
or started. Prior acquisition-only trial/right remains completed/released.

**PASS_INJECTED_RETAINED_OWNER. Native association/death/collector admission
remain UNESTABLISHED.** This is a compiled C++17 owner with actual acquisition and
termination worker threads, actual joins, and injected task/wait effects. It is
not a native Mach adapter, target launcher, durable host controller or collector.
C1/DP07 PARTIAL; C2/DP08 NOT_RUN; AE_allowed=false.

## Requirements and evidence

| Criterion | Acceptance | Result |
|---|---|---|
| SO01 One contribution transfer | Successful acquisition/corroboration publishes one retained contribution; actual acquisition join with zero deallocation | PASS injected |
| SO02 Close PID-operation interval | Wait/disposition refused during acquisition/corroboration and before actual acquisition join | PASS injected |
| SO03 One termination attempt | Reserve before thread/effect; borrower uses retained name; no repeat on success/error/exception | PASS injected |
| SO04 Independent exact wait | Exact child wait proceeds during blocked termination; API result/reap/task death remain separate | PASS injected |
| SO05 Cleanup after joins | Borrowed task retained until actual termination join; mutated/control-attempt path also requires child reap and task death | PASS injected |
| SO06 Refusal/late result | Late acquisition transfers cleanup-only, skips unreserved PID check; ECHILD/foreign PID/interval loss refuse further control | PASS injected |
| SO07 Unknown accounting | Unknown acquisition/disposal remains unknown, no guessed release/retry; safe_to_destroy false | PASS classification only; durable native retention NOT_IMPLEMENTED |
| SO08 Preserve admission/history | Immutable inert adapter; no Mach/child-control imports;91 prior pins and exact preflight unchanged | PASS preservation; actual native effects NOT_RUN |

Source: `experiments/ordinary_discovery/TerminalSessionOwner.hpp`.
Checks: `tests/terminal_session_owner.cpp` and
`experiments/ordinary_discovery/build_terminal_session_owner.py`.
Tracked index: [terminal_session_owner.json](research/terminal_session_owner.json).

## Ownership and action boundaries

The lifecycle thread owns a separate API adapter, clock, original-child binding,
reference ledger and acquisition/termination threads. It borrows the child-wait
adapter; the outer supervisor must keep that adapter and the original-child
wait interval alive. No actor spawns/reaps a real child in this implementation.

`RetainedAcquireResult` carries an explicit contribution classification from an
adapter. Nonzero name alone is rejected. Only a returned-success, valid-name,
explicit-Owned result can become a known contribution. An error with zero name
and explicit-Absent result establishes no contribution. Other inconsistent or
ambiguous outcomes become Unknown, with no guessed cleanup.

The worker first owns the established contribution locally. Corroboration is
reserved only while capture eligibility and original-child authority remain
intact. PID equality is an association check inside that asserted original-child
interval; it is not image/task continuity. Under the owner's mutex, the worker
records acceptance or refusal, assigns the private retained name, clears its
local name and publishes transfer/completion. It never deallocates or creates
another reference. Completion publication does not imply worker exit: only
`join_acquisition()` supplies the real join. Diagnostic snapshots redact all
port-name result fields.

There are separate acquisition, contribution, termination, child-wait, task-death
and disposal states. `accept_interval()` consumes explicit external episode/birth/
generation and current-task/image-interval assertions after acquisition join.
Those assertions **are not authenticated evidence**. No native adapter in this
build supplies their continuity premise. `lose_interval()` irreversibly blocks
new control. Old late acquisition, generic dead-name observation or raw PID
equality cannot populate this interval legitimately.

`commit_terminal_disposition()` retires capture permanently after acquisition
join. `record_mutation()` only records an externally admitted effect; it performs
none, refuses expired arming and cannot run after a termination reservation.
No route/patch/state/reply operation exists here. Native arming permission remains
an independent gate.

`reserve_termination()` requires a retained contribution, accepted interval,
intact original-child authority and adapter-specific operation admission. The
attempt is reserved before thread creation. The worker borrows the private name,
executes at most one injected call and publishes the outcome. Expiry, error,
exception or thread-creation failure never make another reservation available.
No bounded return/cancellation guarantee is claimed. Creation failure is
accounted conservatively and has no retry; fault injection for this OS thread
creation failure was NOT_RUN.

## Wait and disposal deliberately do not share the old gate

`wait_exact()` requires terminal disposition, intact original-parent authority,
actual acquisition join and no prior terminal/unknown wait. Acquisition join
closes all pending and future PID-based acquisition/corroboration operations.
Neither task deallocation nor termination join is required.

The injected nonblocking wait is called outside the owner mutex with a pending
guard. Reentrant wait/disposal is refused. Zero, EINTR and stopped status are not
reap. Wrong PID, ECHILD, ambiguous result or invalid status produce wait_unknown;
subsequent wait and new termination are refused. Exact terminal raw status is
stored independently of the termination outcome; future child-directed calls
are refused. A previously reserved object-bound call can still return later,
and its contribution remains held until its actual join.

`record_task_death()` separately requires exact child reap and applicable
same-generation association/cessation assertions. It implements no dead-name
notification or native death query. API success, terminal wait and task death
cannot substitute for each other.

`dispose_task()` runs on the lifecycle thread after acquisition join and no
outstanding termination worker. For a recorded mutation or termination attempt,
it also requires exact child reap and the separate task-death assertion. For
unmutated cleanup-only late/refused acquisition, those death gates are not
needed: this releases only the known own contribution, without target control.
Capture expiry does not block this local cleanup. Reservation clears the callable
name before the effect and permits at most one release. Error/exception leaves
Unknown with no automatic destructor retry.

This component accounts for **only its task contribution**. A future collector
requires a separate, concrete envelope/endpoint ledger and real receiver joins
before this final release. No external collector borrow or full resource-closure
claim is supported yet.

## Retention limitation and final review

The destructor performs no native action, implicit join, cancellation or detach.
As with std::thread, destroying a joinable worker fails fast; that is not an
approved AE failure disposition. `safe_to_destroy()` checks thread quiescence
and settled local reference state. It is an explicit **caller obligation**, not
a persistent daemon: a future supervisor must retain this object, API output
storage and dependencies while the predicate is false. Joined Unknown records
also require retention. The three mocked Unknown cases inspect that refusal and
then discard fabricated scalar records at test end; they do not demonstrate
actual indefinite native-resource retention. No native owner driver exists here.

Separate final review corrected three concrete gaps before final checks:

- Lost original-child authority on acquisition return now prevents PID
  corroboration/acceptance, while preserving cleanup-only known contribution.
- Snapshot classification now redacts names instead of exporting the retained
  callable scalar.
- First mutation record checks the fixed capture deadline; termination/cleanup
  duties remain independent of that expired capture deadline.

A build-driver failure was also retained: direct compiler invocation initially
omitted the SDK root and could not locate `<array>`. Adding the explicit selected
SDK restored the existing toolchain contract; no compiler/security setting changed.

## Executed checks and stopping boundary

Final receipt:
`build-ae-hot-loader/terminal-session-owner-38vi6lws/build-receipt.json`.
All raw commands, imports and scanner output retained beside it; earlier attempts
remain preserved.30 injected cases on plain, ASan+UBSan and TSan builds:
**90 case executions PASS**, final diagnostics empty. Real std::thread workers,
mutex handoffs and joins were exercised; all task/wait/deallocation outputs and
IDs were synthetic.17 original acquisition-only injected cases and19 offline
terminal-ledger methods PASS.91 protected source/artifact pins unchanged; original
preflight returns the identical nine blockers. Scanner exit0/zero findings for
the three new source files. New test binaries import no task_for_pid,
pid_for_task, task_terminate, mach_port_deallocate, mach_msg, mach_port_mod_refs,
waitpid, fork or posix_spawn. This import check is not a proof about arbitrary
library-internal operations or a live Mach service envelope.

**Native task acquisition, termination, deallocation, real child wait, Mach IPC,
collector integration and AE launch: NOT_RUN.** No authorization consumed, no
old live admission/provider/approval file altered, no push/merge/release.

Finite next work: review a concrete adapter that establishes the newly retained
task↔original-child interval and a specific task-death predicate, plus a durable
outer owner enforcing retention. Do not integrate the collector until those
facts are applicable. Subsequent envelope disposition, global patch exposure,
remote cache arming and selected invocation/q0 attribution gates remain open.
No direct reader D/C, ownership generation or startup-writer bridge gained.
