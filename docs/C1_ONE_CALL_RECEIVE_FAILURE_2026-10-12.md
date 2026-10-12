# C1 — R1 one-call receive failure preparation

Baseline c3b64c2, branch research/ordinary-plugin-discovery, Rules 11.1.0 source
04b606845e0f73ab28b9807bb45682eae4d6ce34. User authorized this scoped implementation
with “делай”. Production-engineering and context-discipline applied.

## Scope and acceptance fixed before implementation

Separate adapter over the pinned TerminalEnvelopeSession. No edits to previous
owner/provider/evidence. Implement at most one public receive invocation, permanent
capture retirement on all unsuccessful results and a concrete transition into the
existing object-bound termination reservation, independent of message authentication.
All effects injected; no native Mach/AE launch, ports, target state, installation,
push or release. Neither a policy Boolean nor this report grants live permission.

| ID | Observable criterion |
|---|---|
| R101 | Private inner owner; receive budget forces max_attempts=1; timeout/interruption never retry or renew deadline |
| R102 | Episode/birth/generation-bound destructive-error scope assertions required before start; missing/stale assertions have zero receive/termination effects |
| R103 | Each destructive/partial/queued/invalid/unknown or late completion permanently rejects capture; raw result and shortage bits retained; no fabricated held envelope or sender identity |
| R104 | Lifecycle thread resolves completed receive, retires capture before reserving existing termination once, using retained task rather than message task/thread; missing admission or identity retains dependencies |
| R105 | Pending/late/ambiguous receive and termination maintain actual joins, independent exact-child wait and existing cessation/endpoint/task cleanup order |
| R106 | Successful structural input remains CandidateNeedsAttribution, never accepted sample; duplicate/foreign-thread/cleanup calls cannot bypass failure or replay effects |
| R107 | Actual-thread injected tests in plain/ASan+UBSan/TSan; previous receiver and task regressions, protected pins/preflight unchanged; separate final defect review |

## Prepared failure contract — injected adoption only

For this proposed one-call terminal profile: receive failure may destroy the
exception request or some rights before user-space accounting, and may change
exception disposition. It rejects the sample permanently and requests the existing
terminal-failure path. It does not establish suspension, cessation or cleanup.
The scope tuple/flags are external assertions in tests, not authenticated permission.
Actual native destructive-error consequences are NOT_ADMITTED by this preparation;
receive and cleanup provider policies remain literal false. Existing broad disposable
permission does not silently establish the new endpoint/sender/receive-specific scope.

One invocation means one public ReceiveApi call; no claim of one underlying trap,
bounded return, cancellation or finite shutdown. Fixed 256-byte alignas(16) storage,
original absolute deadline, fixed nonzero timeout and selected audit options remain
those of the unchanged receiver. Timeout/interruption end selection.

## Source and next boundary

Apple published mach_msg contract describes BODY_ERROR partial imports, HEADER_ERROR
and INVALID_DATA destruction, LARGE oversized queue retention and interrupted retry
behavior. This is public contract context, not installed kernel/libsystem matching.
R1 implementation may pass injected checks while native R1 acceptance remains open.
R2 sender/subject identity and R3 endpoint queue/in-flight consequences remain separate.
No repeated generic fixture, acquisition trial or broad kernel expansion.

## Implemented result

R101–R107 **PASS_INJECTED_PREPARATION_ONLY**. Added `OneCallReceiveSession.hpp`,
`tests/one_call_receive_failure.cpp` and a separate build driver. The prior receiver,
terminal owner/provider and their evidence are unchanged. The new facade hides the
inner session and forces `{original_deadline, fixed_timeout, 1}`; it has no retry,
resize, deadline-renewal, sender-acceptance, raw-port export or native enable switch.

Explicit completion transition:

```text
completed receive (not a timeout inferred from elapsed clock)
→ preserve raw/base/shortage classification and existing ledger
→ successful structural input: CandidateNeedsAttribution, sample_accepted=false
OR
→ permanently FailureRetired
→ retire the task/envelope capture state
→ reserve one termination using the independently retained original task
→ record reservation result, including Refused/NotAdmitted/Unknown
```

No task/thread taken from a failed or unauthenticated message is used for termination.
Destructive errors cannot manufacture a held exception. Partial/unknown resources
remain with the previous owner. Receiver completion publication is still not a join.
Exact-child wait can progress while termination is pending; termination success/error
is not cessation evidence. Existing cleanup requires receiver/termination joins,
conditional original-task cessation and separately supplied sender/endpoint scope.
Unknown accounting or cleanup retains all remaining groups. An unstarted receiver
can prove quiescence with zero receive calls. No implicit destructor effects added.

`start_receiver()` validates the external scope tuple and both destructive-error
clauses before reserving start. Missing/stale clauses have zero receive/termination
effects. `resolve_receive()` is an explicit lifecycle-thread effect boundary;
inspection has none. Failed termination reservations cannot be retried by this
profile. Successful structural input has only a refusal path; cleanup through the
facade also requires permanent capture retirement.

## Checks and retained evidence

Final receipt: `build-ae-hot-loader/one-call-failure-kha5yudp/build-receipt.json`.
**23 scenarios × plain/ASan+UBSan/TSan = 69 PASS executions**; runtime stderr empty.
Counts are outer scenario executions, not instruction/branch coverage. Cases include
multiple scope variants. Actual C++ threads exercise receive/termination barriers;
all task/receive/disposal/wait resources and policy assertions remain injected.

**80 unchanged plain C++ regressions PASS:** previous receiver 28, retained adapter
18, terminal owner 34. **19 existing offline ledger unittest methods PASS.**
**121 protected source/evidence hashes** and older source snapshot remain unchanged.
Original debugserver preflight still exit 2 with the same nine blockers; this verifies
preservation of that historical profile, not native admission of this new mechanism.
Compiler/SDK/header/settings, binaries, imports, commands and source snapshot retained.
Scanner exit 0/no findings for one supported Python driver; the two C++/header files
are excluded from scanner coverage and reviewed/tested separately.

First compile attempt failed in our OOL negative test: SDK descriptor `type` is a
bit-field, so offsetof(type) is invalid. Fixed by constructing/copying the complete
SDK descriptor. Failure retained at
`build-ae-hot-loader/one-call-failure-t903qqy3/commands.json`; it is not a passing run.
The fresh final run passed after the repair.

## Separate final review

Reviewed the actual facade and effect ordering against R101–R107 after the passing
run: one-call reservation, immutable scope tuple, wrong-thread access, late outcomes,
unknown resource retention, failed/non-admitted termination, ECHILD/interval loss,
actual join versus done, candidate refusal and private task-disposal path. The facade
has no acceptance entrypoint and uses only the inner owner's retained task for failure.
Retirement precedes the termination reservation in the executed source path; the
blocked termination test confirms retired state while termination remains pending.
No additional defect identified within the declared injected/provider contracts.
No broad audit, new process fixture or repeating old acquisition/kernel trial.

## Exact remaining boundary

**R1 behavior is implemented and verified; native R1 admission is NOT_ADMITTED.**
The actual destructive-error scope/admission provider and receive-wrapper applicability
are not supplied by external test assertions. An implementation PASS is not consent
to destructive native receive, and native eligibility remains independent of A01.
R2 exception origin, descriptor capability/subject identity and Invoke attribution
remain **UNKNOWN**. R3 endpoint queue/in-flight/backup disposition remains **UNKNOWN**.
General OOL closure and durable indefinite native retention driver are not implemented.
The tests may destroy fabricated unknown records after actual joins; this is not proof
that a real unresolved native session can be safely destroyed.

Native receive, rights disposal, task acquisition/termination, actual child wait,
ports/routing, target-memory/register access, AE/debugger **NOT_RUN**. No live authority
consumed. Real receive/cleanup policies are unchanged literal false. Direct D/C load
**NOT_OBSERVED**; startup-writer bridge **UNKNOWN**; C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

Next bounded work: review the concrete endpoint creation/distribution/registration
history and proposed exception-origin/subject-identity procedure for R2, alongside
explicit prospective R1/R3 failure clauses. Stop at the first missing named artifact;
do not enable native receive from these tests. A future concrete live episode must
resolve the remaining scope/admission conditions before execution.

## Primary-source context

[Apple mach_msg contract](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_msg.html)
provides the published outcome/interruption context. Local SDK declarations and the
previous pinned classifier/provider remain the exact compilation boundary. These do
not establish installed kernel/libsystem correspondence or one underlying trap.
