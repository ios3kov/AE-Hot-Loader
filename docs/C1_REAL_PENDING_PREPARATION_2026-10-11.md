# C1 — real pending-operation preparation

Baseline `492b8c1a4347cb5fad69046a997b45b02513fdb1`, branch
`research/ordinary-plugin-discovery`; Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Critical ownership/concurrency,
Development gate. Applied local production-engineering native review and
behavior-testing guidance, plus context-discipline evidence preservation.

## Scope and authority

User's “делай”, following the indefinite-retention choice, accepts retention of
pending worker/output/dependencies and an unreaped child record for one diagnostic
episode. [Exact policy](research/real_pending_retention_policy.json) replaces only
the prior unadopted-retention boundary. Expiry, EOF or shutdown refuses the episode
without retry, cancellation, automatic supervisor exit or consuming child wait
while acquisition is unaccounted. A late known reference gets one cleanup-only
attempt; an ambiguous result remains CLOSURE_UNKNOWN. No fixed complete shutdown
or cancellation guarantee is claimed.

This block prepares the adapter, clock and journal. No native task acquisition,
real Mach reference disposal, system authorization, AE/debugger or new control-child
trial occurred. The single disposable AE episode remains unconsumed. Standard
system-dialog permission remains accepted for a future admitted path. Caller
self-entitlement is not acquisition eligibility.

## Result and acceptance

| Requirement | Inspected result | Evidence boundary |
|---|---|---|
| RP01: cleanup independent of acquisition expiry/eligibility | PASS with injected API | known owned contribution only, once; actual Mach cleanup NOT_RUN |
| RP02: one-shot, worker identity and ambiguity | PASS with injected API | wrong name/thread, replay, nested cleanup and error/throw refuse; no termination route |
| RP03: exact ns→ticks and immutable continuous deadline | PASS for checked conversion and actual clock | 1008 independent integer-oracle cases per build; actual one-second deadline; sleep transition NOT_RUN |
| RP04: bounded diagnostic state/receipt journal | PASS for exercised local files | 12 JSONL files; invalid/duplicate/backward/thread/identity refusal; no final-reap claim |
| RP05: separate signed caller and inert native refusal | PASS for preparation | public self-query Boolean true and absent control; seven CLI refusals; native provider permanently unadmitted |
| RP06: preserved identity and separate final review | PASS in this scope | 11 source pins, three test binaries and helper;47 old anchors unchanged; nine old blockers retained |

Final candidate:
[build receipt](../build-ae-hot-loader/pending-native-m0ym7wrc/build-receipt.json)
and [exact review](research/real_pending_preparation_review.json).
New helper SHA256
`3b5491db047ed889042a1b9b017a38f083be86ae08fe550384773296cb732817`,
UUID `D749EAD3-37AE-420F-9F47-7A0FDBAF24AF`, arm64.
15 behavior cases in each of plain, ASan+UBSan and TSan builds:45 case executions;
1008 conversion vectors per build:3024 comparisons. Test/vector stderr is empty.
Sanitizers cover exercised instrumented code, not AE, kernel or real Mach effects.
Compiler, flags, exact SDK headers, command logs, journal rows, source and binary
hashes are retained in the receipt. Previous pending-owner/native-child evidence is
preserved and not rerun or presented as new host evidence.

The new Python builder snapshot scanner reports no findings in its one-file scope,
with release_readiness=not_assessed. C++/headers were separately reviewed; scanner
success does not certify them or host readiness. Existing disposable preflight
returns the expected STOP/exit2 with all nine blockers unchanged.

## Implementation and ownership

`PendingNativeOperations` is separate from the original protected inert adapter.
Its uniquely owned API receives persistent initialized output storage; one committed
acquire binds the worker. Success establishes one contribution only under the API's
ownership contract. PID corroboration and cleanup are one-shot; busy reservations
prevent reentry. Cleanup accepts only that worker and its recorded name, independently
of later acquisition admission. Nonnull error output, DEAD constant, thrown effects
and cleanup errors never become a speculative retry or arbitrary-name release.
Termination remains unavailable. The private real provider is compiled but
acquisition_admitted is immutable false; CLI/environment cannot activate it.

`ContinuousDeadline` converts nanoseconds using the actual Mach timebase, rounds
up, checks multiplication/addition overflow and leaves outputs unchanged on refusal.
It supplies an absolute mach_continuous_time deadline without renewal. Clock and
one-second expiry were exercised; [Apple's continuous-clock contract](https://developer.apple.com/documentation/kernel/1646199-mach_continuous_time)
and exact local header supply sleep-inclusive semantics. An actual laptop sleep
transition was not tested.

`PendingStateJournal` is lifecycle-thread-owned, newly created exclusive regular
storage with mode0600/CLOEXEC/NOFOLLOW. It records frozen identity/deadline/timebase,
synchronized revision/state, raw outcomes and closure status in bounded lines.
Duplicate revisions do not append; stale, malformed and wrong-thread snapshots
refuse. Successful partial writes advance known offsets; an I/O error poisons the
journal without replay. A joined/accounted Absent or Released state says only
READY_FOR_SEPARATE_FINAL_WAIT. It never says CLOSED or grants recovery authority
from a PID/name. No child wait occurs in these new components.

The journal is diagnostic: real owner/snapshot correspondence remains the caller's
contract. Writes may block; no fixed retirement latency or power-loss durability is
claimed. A real controller must retire on journal failure while retaining pending
ownership. That integration is not implemented or tested here.

## Separate final review and retained failures

Review checked output lifetime, unique provider ownership, FFI declarations,
worker/callback reservations, cleanup after expiry, numeric bounds, journal format,
closure separation, signing/CLI boundaries and protected evidence. It found a
missing no-right case and weak journal identity validation. Both were corrected,
an inconsistent-receipt refusal test added, and affected three-build verification
repeated on the final candidate. Preservation checks now include the previous
native-child sources, binaries, review and build receipt.

Retained negative evidence:
- `pending-native-86zeqk96/failure-review.json`: missing task-local compiler temp
  environment; no native test started. Repaired with dedicated TMPDIR.
- `pending-native-a31yti07/failure-review.json`: format-security compile rejection
  in zero-argument formatting; no native test started. Repaired with literal `%s`.
- `pending-native-4h_b49qv/build-receipt.json`: initial14-case PASS, superseded by
  the final review corrections above. It is not the final candidate.

No material defect remains in the exercised preparation scope under its explicit
API/lifecycle premises. Real pending calls, Mach ownership/cleanup, authorization,
process-failure handling, live child integration and sleep transition remain NOT_RUN.
The protected original deadline-gated adapter is unchanged; this candidate does not
silently replace its operational role.

## Current frontier and next step

C1/DP07 PARTIAL; C2/DP08 NOT_RUN. AE_allowed=false, runtime_allowed=false,
profile_v2_adopted=false, approval_consumed=false. Direct D/C capture, actual C→D
ownership, generation continuity and startup-writer correspondence remain UNKNOWN.

Next concrete work is integration of these separate components into the durable
signed supervisor with actual exclusive child/wait ownership and journal-failure
retention. Before any real task_for_pid invocation, review that exact combined
caller and its acquisition/service and independent observer/closure gates. No new
generic fixture, unchanged entitlement check or broad kernel search is justified by
this preparation PASS. Do not destroy a live PendingAcquisition owner: its joinable
worker must survive until actual accounting and join; no cancellation is provided.

Focused English question if consultation is needed at integration review:

> Given the pinned PendingAcquisition and new ownership-checked Mach adapter,
> what concrete integration defect could violate single-worker cleanup or
> exclusive final-wait ownership when the signed supervisor retains one pending
> task_for_pid indefinitely? Review the actual combined source, especially
> journal failure and EOF; do not propose another generic fixture or infer
> target eligibility from the self-entitlement receipt.
