# C1 — persistent session-owner integration preparation

The six authorized integration changes are implemented in a separate candidate.
**PASS for the scoped injected integration; real child/task/AE admission remains open.**
C1/DP07 PARTIAL; C2/DP08 NOT_RUN. No AE/debugger, new native-child fixture,
real acquisition, Mach cleanup, authorization dialog, signing or install change occurred.
The existing disposable episode remains unconsumed.

Baseline `1e90ece54e04442e0fe0408fe125d4bdc8697d31`, branch
`research/ordinary-plugin-discovery`; Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Indefinite pending retention is
already accepted for one diagnostic episode; no new permission is inferred here.

## Implemented behavior

- [SessionOwner](../experiments/ordinary_discovery/SessionOwner.hpp) retains the
  acquisition worker, I/O worker and sole child adapter in one lifecycle scope.
  Retirement is latched before reporting/cleanup; deadline, EOF and channel/journal
  faults cannot authorize a later experiment. `run_retention()` continues servicing
  while any pending worker or unreaped/uncertain child record remains.
- [AsyncStateJournal](../experiments/ordinary_discovery/AsyncStateJournal.hpp)
  uses a fixed16-cell SPSC queue and dedicated I/O worker. Queue/write-budget failure
  retires the episode without waiting for disk. A blocked write remains owned;
  queued status is distinct from a completed disk record.
- [SessionChannels](../experiments/ordinary_discovery/SessionChannels.hpp)
  owns two read-only control pipes, checks FIFO/nonblocking/CLOEXEC, handles bounded
  poll/read, removes failed endpoints, and accepts only shutdown. POLLNVAL discards
  the stale number without closing a potentially recycled descriptor.
- Known late references receive one cleanup-only attempt on the acquisition worker.
  Ambiguous output/disposal keeps final wait closed. Processing completion is
  followed by actual checked join; private exact-child nonblocking wait needs that
  prerequisite or a definite no-worker path. No `B`/bye/exit37 predicate remains.
- Terminal raw wait status retires child commands immediately. Running/stopped and
  EINTR are not terminal; ECHILD/identity ambiguity stay open without retry.
- [Inert executable](../experiments/ordinary_discovery/session_owner_preparation.cpp)
  exposes description/refusal only. The existing real acquisition provider remains
  immutable false; linked task symbols do not indicate an executed native call.

## Acceptance and actual checks

| Criterion | Result and evidence |
|---|---|
| SI01 | **PASS_INJECTED_INTEGRATION** — Deadline, both owned control EOFs, POLLNVAL, invalid input, writer error and queue/budget exhaustion retire before further acquisition; no recovery command. |
| SI02 | **PASS_REAL_THREADS_AND_OWNED_FILE_IO** — Fixed 16-cell SPSC queue; all sink calls on a separate I/O worker. Blocked open/write and four-cell pressure tested. In-flight write counts in budget; no disk wait on lifecycle. |
| SI03 | **PASS_INJECTED_BINDING** — Frozen identity, deadline and timebase verified at factories; malformed/unknown bindings refuse before workers. Actual native facts NOT_RUN. |
| SI04 | **PASS_INJECTED_API** — Known late reference disposed exactly once on acquisition worker; uncertain acquisition/failed disposal keep wait closed and do not retry. |
| SI05 | **PASS_INJECTED_CHILD_REAL_JOIN** — Private exact-child wait is reached only after processing and actual successful join plus known reference disposition, or confirmed no-worker path. No fixture B/bye/exit37 dependency. |
| SI06 | **PASS_INJECTED_WAIT** — Raw terminal exit17 and signal status accepted; EINTR/running/stopped are nonterminal, ECHILD is unknown without retry. Reap retires child commands in same transition. |
| SI07 | **PASS_PERSISTENT_DRIVER_WITH_INJECTED_RESOURCES** — Real lifecycle driver, both control pipes and acquisition/disposal/I/O barriers; driver remains alive until workers joined and model child reaped. Unknown record remains open; native owner not wired. |
| SI08 | **PASS_SCOPED_PREPARATION** — 18 cases on each of plain/ASan+UBSan/TSan; empty diagnostics. 62 preserved pins unchanged. Inert provider, five CLI refusals, Python-only scanner and independent native final review. |

[Builder](../experiments/ordinary_discovery/build_session_owner_integration.py) and
[18-case checks](../tests/session_owner_integration.cpp) produced **54 case executions**
in plain, ASan+UBSan and TSan builds, all PASS with empty diagnostics. The
persistent driver test held acquisition, disposal and disk barriers independently;
EOF/deadline retirement proceeded and the driver did not return early. Fixed-queue
pressure, controlled partial file write, invalid/throwing sink, unknown-reference,
EINTR/stopped/ECHILD and post-reap refusal cases passed. Three real normal journals
retain frozen identity/deadline and consecutive sequence; their final core record is
`READY_FOR_SEPARATE_FINAL_WAIT`, not session closure. Partial-write files contain
exactly three bytes and are not replayed. Five live CLI forms refuse; environment
flags cannot enable native acquisition.

Final receipt: `build-ae-hot-loader/session-owner-do2yvdsy/build-receipt.json`.
[Committed review](research/session_owner_integration_review.json) retains all12
source pins, three test binary hashes/UUIDs, helper hash, ABI-header pins and62
unchanged protected source/artifact anchors. Apple clang21.0.0, C++17 arm64,
installed MacOSX SDK; separate sanitizer builds. Python-only scanner exit0 with
no findings; native headers/C++ separately reviewed. Original preflight exit2 still
reports the same nine blockers and `AE_allowed=false`.

## Separate final review and corrections

Reviewed actual source against SI01–SI08 after verification, covering ownership,
FFI/wait results, fixed-buffer/atomic bounds, deadline units, concurrency/reentry,
cleanup/join and final-wait authority. Corrected no-worker tracking, integrated
owned controls into the persistent driver, sized the normal queue separately from
pressure controls, latched initial journal failure, and tightened pipe validation.
The corrected final candidate passed affected checks in all three builds.

Earlier failures remain retained: SDK wait-macro temporary compile failure;
normal queue exhaustion; stale revision assertion abort in an owned mock test;
and nested `open` name-resolution compile failure. Earlier17/18-case passing
builds are superseded by the final review candidate. See review JSON for paths.
No native child or Mach right existed in those failed tests.

## Boundaries and next step

- Native SessionChild spawn/binding/image continuity/signaling/exclusive wait adapter is not implemented or admitted. Test child records and flags are injected contracts, not observed native identity.
- No task_for_pid, actual Mach contribution cleanup, task termination, new system authorization, AE/debugger or new native-child fixture run.
- Persistent retention depends on surviving lifecycle process and exclusive ownership. A caller that destroys a joinable worker violates its contract; no crash recovery, cancellation or finite completion guarantee.
- Queue acceptance is not disk completion. A blocked I/O worker stays retained; no fsync/power-loss durability guarantee.
- Controlled partial sink writes an actual three-byte owned file then reports failure: integration retirement/no replay tested. Protected PendingStateJournal raw partial-syscall loop not fault-injected.
- Actual std::thread creation failure and join failure paths reviewed, not physically fault-induced. Factory/start refusal and thrown open tested.
- Unknown-model teardown occurs only after mock workers joined; it is not claimed as production child/right closure.
- No direct reader D/C observation, C-to-D binding, strong ownership completion, generation continuity or startup-writer correspondence.

The next concrete implementation is the **actual exclusive SessionChild adapter**
inside an acquisition-inert persistent supervisor: observed direct-child binding,
image continuity, one-shot commands and exact consuming wait under one owner.
The old native fixture remains evidence, not a production adapter. Connect this
adapter to the tested driver, then review exact caller/service admission before any
real task acquisition. Do not repeat generic pending fixtures or treat this PASS
as executable AE admission.

A useful narrow consultation question, if needed after the adapter draft:

> Review this acquisition-inert native SessionChild adapter and persistent owner.
> Does one lifecycle owner demonstrably preserve direct-child PID/birth/image
> continuity and exclusive consuming-wait authority from spawn through final reap?
> Identify one concrete violated invariant or missing executed edge; distinguish
> injected tests from actual child evidence. Do not reopen debugger or kernel slices.
