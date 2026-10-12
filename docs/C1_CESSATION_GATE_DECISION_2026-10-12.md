# C1 — execution cessation and finite gate decision

Baseline `bcf14b0`, branch `research/ordinary-plugin-discovery`; Rules11.1.0,
source `04b606845e0f73ab28b9807bb45682eae4d6ce34`. User authorized the finite
gate check and scoped criterion correction. Production-engineering workflow,
native/behavior review and context-discipline apply. No AE episode, real-child
launch, debugger, task/IPC operation or new live authorization is part of this
block. C1/DP07 PARTIAL; C2/DP08 NOT_RUN.

## Requirements and finite scope

| ID | Acceptance/check |
|---|---|
| EC01 | Inspect the existing Invoke/RELEASE integration, allowed predicate, dedicated refusal and outer Idle epilogue; establish only their actual scope |
| EC02 | Replace the latest owner's misnamed task-death gate with associated-target execution cessation; exact terminal wait and an applicable process-wide same-task/no-exec interval are both required |
| EC03 | Refuse missing, foreign, partial or lost interval evidence; neither termination success nor terminal wait alone supplies the conclusion |
| EC04 | Pending termination borrower still blocks disposal until actual join; no port-death query, release retry or native admission is introduced |
| EC05 | Preserve old source/evidence pins, gate integration, offline ledger and immutable live preflight; compile the revised injected owner in plain/ASan+UBSan/TSan and review the actual diff |
| EC06 | End this gate path if no concrete process-wide interval contract is established; do not run another gate fixture or expand kernel analysis |

## Gate finding

The reviewed source is `TerminalReaderGate.hpp`, `IndependentRelease.hpp` and
the selected integration in `CalibrationObserver.cpp`. The historical owned
`InvokeGate.hpp` supplies only a local producer-thread gate.

`TerminalReaderGate::Scope` installs a **thread_local** context. `Invoke` freezes
one anchor, publishes it, invokes the configured stop operation, consumes RELEASE,
rechecks thread/SP/FP/context/deadline and invokes the selected function once.
Its predicate is supplied by the caller. The plugin supplies
`MainThread() && OperationAllowed() && !match_call_reentry`; `OperationAllowed`
checks its deadlines and selected project identity. These are selected-call
conditions, not a process-wide task/image continuity contract.

The RELEASE pipe compares one producer-bound frame through EOF. It governs this
call's authorization; no host-wide exclusion is established by its descriptor,
digest or EOF. The dedicated refusal branch retires/cleans plugin-owned state and
returns through the guarded Idle wrapper. The normal route also returns to host
dispatch. Neither route establishes what every host/runtime thread may do from
acquisition through terminal wait. A temporary SIGSTOP cannot cover the ensuing
running interval, and no process-wide registration/lease supplies that coverage
in these reviewed components.

The existing contract explicitly states **no process-wide zero-execution claim**
and lists that boundary under `does_not_close`. Zero execution and no exec/image
replacement are different properties; absence of either contract is not evidence
that AE actually performs exec. This bounded review establishes insufficiency of
the proposed gate, not an inventory of all host behavior.

**STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE.** Gate controls remain useful for selected
call authorization. They cannot populate the owner interval evidence. Do not
repeat gate controls, treat PID/birth/path equality as continuity, add a port-death
sensor to repair the missing premise, or reopen a broad kernel proof.

## Corrected cessation criterion

Apple's archived [wait(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait.2.html)
distinguishes exact-child terminal status, stopped status, wait0 and ECHILD.
[execve(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/execve.2.html)
describes process-image replacement while preserving PID/PPID. These are public
contract context, checked for this pass; they are not a matched-kernel proof of
task generation continuity. The latter remains an explicit missing premise.

The local inference is conditional:

```text
retained task associated with the original child
+ process-wide same-task/no-exec interval through exact terminal wait
+ recorded exact terminal original-child status
= associated target execution ceased
```

`TerminalCessationInterval` represents the full post-reap interval assertion,
beginning before acquisition/corroboration. `record_execution_cessation()` checks
the already recorded terminal wait, previously accepted association, episode,
birth, generation, current-task/image assertions and full interval assertion,
while the contribution is still owned and no disposal has been attempted.
There is no native authentication provider. Setting test booleans is not evidence
about AE. Losing the interval invalidates an earlier inferred cessation record.

The snapshot is now `target_execution_ceased`, not `task_death`. No task-port
death, kernel teardown, queue drainage, causal termination success or reply-right
death follows. Exact child wait remains independent of a pending termination
result. An actual termination join still precedes task contribution disposal.
Per-envelope sender association, receiver joins and endpoint accounting are
separate and remain unimplemented here.

The earlier offline ledger and `terminal_session_owner.json` are historical
evidence and remain unchanged. Their stronger task-death assertion is superseded
only for the latest owner component by this explicitly conditional cessation
criterion; it is not silently populated by a dead-name event or terminal wait.

## Verification and final review

Final receipt:
`build-ae-hot-loader/terminal-session-owner-3_dwse5t/build-receipt.json`, indexed in
[cessation_gate_decision.json](research/cessation_gate_decision.json).

| Criterion | Result and retained evidence |
|---|---|
| EC01 | PASS scoped source/spec review; five unchanged gate/contract pins and the source ranges below |
| EC02–EC04 | PASS injected:34 cases on plain/ASan+UBSan/TSan,102 case executions, diagnostics empty |
| EC05 | PASS:99 protected pins unchanged, three historical source snapshots verified,17 original injected cases and19 offline ledger methods; preflight still returns identical nine blockers |
| EC06 | Finite decision recorded: STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE; no new gate fixture or kernel expansion |

Reviewed ranges: `TerminalReaderGate.hpp:34–96`, `IndependentRelease.hpp:45–85`,
`InvokeGate.hpp:36–131`; `CalibrationObserver.cpp:407–415,570–591,610–642,1211–1220,1240–1284`;
the complete `independent_match_release_contract.json`.

Scoped scanner exit0/zero findings; native safety remains separately reviewed.
New binaries import none of the forbidden native task/child-control operations.
The build used C++17 arm64 and the selected Xcode SDK, preserving the prior
toolchain. No target operation is authenticated by these injected outputs.

Separate final review found that cessation could be recorded after an unmutated
local release. The retained-association premise then had no owned contribution.
Added an Owned/no-disposal guard and a regression, reran the affected builds and
adjacent checks. Also reviewed missing interval/foreign generation, pre-reap and
nonterminal waits, retrospective interval loss, lifecycle-thread confinement,
pending termination join and one-attempt disposal. No direct native operations,
automatic cleanup, restoration or live switches were added.

Four tests finish with fabricated unresolved records and verify refusal only;
they do not establish durable native retention. The actual outer driver, sender
attribution, receiver/endpoint accounting and interval authentication remain
NOT_IMPLEMENTED/UNKNOWN. Native thread-construction failure injection NOT_RUN.
AE/native Mach/collector execution NOT_RUN; no new live authorization consumed.
The executable adapter remains immutable and unadmitted.

## Concrete next decision

There is no further supported gate-only path to this process-wide premise.
An eventual one-run experiment needs either an actually established process-wide
contract or a separately approved **conditional experiment** that names this
continuity premise as an assumption. The latter can test a local reader receipt
under that assumption; it cannot claim unconditional safe cleanup, production
readiness or startup-writer continuity. It must first name the exact binary/site,
remaining routing/patch/cache/attribution gates, authorized failure disposition,
resource-retention behavior and receipt acceptance. No such live experiment is
enabled or authorized by this preparation block.

### Reviewable alternative: one conditional terminal reader episode

This is the selected **design proposal**, not an installable runner or approval.
It uses the external exact-thread Mach candidate already reviewed in
`C1_MACH_COLLECTOR_PROTOCOL_2026-10-12.md`, with terminal disposition rather than
restoring/continuing the reader. It avoids reopening the rejected LLDB/debugserver
profile. A future native implementation has independent admission gates.

| Item | Proposed boundary |
|---|---|
| A01 — explicit assumption | The freshly spawned, exclusive disposable AE remains the same process image/task from before acquisition through exact original-child terminal wait. This is assumed for this one episode; the callback gate does not prove it. No unknown project or unrelated AE instance belongs to it. |
| Target | Exact locally pinned AE/FLT and owned plugin candidate; fresh launch, signing, hash/UUID/mapping receipts mandatory. Historical candidate evidence is reference only. |
| Selected operation | One normally acquired Effect Suite, unique own-marker enumeration and one typed Match invocation with the frozen anchor and independently consumed RELEASE. |
| Observation | One breakpoint site immediately before `FLT+0x4c00`; validate the exception/thread/invocation and completed `4bfc` load, then capture q0 and only the admitted scalar/frame/anchor evidence. No D/C dereference. |
| Disposition | Commit terminal disposition, issue at most one admitted object-bound termination attempt, independently wait for exact original-child terminal status. No reader continuation or private rollback call. |
| Pending/ambiguous case | Keep the actual owner/worker/output storage and known contributions while unresolved. No timeout disposal, guessed reap, alternate PID kill, retry or substitution of another session. |
| Local completion | Applicable associated-child cessation plus actual borrowing/receiver joins and separately authenticated per-envelope/endpoint contribution disposition. Child exit alone is not full closure. |
| Useful result | One executed, attributed reader-load D/C receipt **conditional on A01 and the validated code/attribution premises**. Generation continuity and startup-writer correspondence remain UNKNOWN. |

Before a launch, the exact native driver must demonstrate original-child wait
authority, acquisition/transfer/join, real receiver/envelope ownership, routing
and other-thread consequences, executable patch/protection/cache operations,
fresh plugin ancestry/anchor lifetime, and the terminal success/refusal path.
These are currently open gates, not additional assumptions silently bundled
into A01. A01 adoption alone does not grant a live run. The next product decision
is whether to accept **this labelled conditional experiment** or keep requiring
an established process-wide contract. Further gate testing cannot decide it.
