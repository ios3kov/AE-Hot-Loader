# C1: restored continuation closure and prospective Idle witness — 2026-10-11

Baseline17fb8bf, research/ordinary-plugin-discovery. Adopted rules11.1.0 remain
04b606845e0f73ab28b9807bb45682eae4d6ce34. The sibling rules checkout has a different
HEAD; applicable AI_ENTRYPOINT/NATIVE were read from the adopted Git object, without
migrating the rules. Applied context-discipline and production-engineering native/
behavior workflow. Scope: owned closure correction plus protocol preparation;
no AE launch, no installed plugin changes, no push/merge/release.

## Acceptance and actual reconciliation

| ID | Task / observable acceptance | Result |
|---|---|---|
| IC01 | Recheck exact owned source/runtime and run corrected closure | First attempt REFUSED, second corrected attempt PASS; both retained |
| IC02 | Close identity/exit race without treating lookup failure as absence | PASS actual race path plus independent ESRCH; mismatch/failed absence controls refuse |
| IC03 | Original-PC continuation, natural return/next callback/exit | PASS one post-restoration c and paired status0; no Kill/live detach/register edit |
| IC04 | All owned target/backend/collector processes absent | PASS independent final ESRCH for both episodes; no signal sent |
| IC05 | Prepared whole-callback protocol and sticky failure/reentry rules | PASS pure protocol native tests with ASan/UBSan; NOT integrated in AE |
| IC06 | Exact selected SDK signatures and async wake boundary | PASS pinned header hash/lines; no post-return/nonreentry API guarantee inferred |
| IC07 | Finite AE callback/quit admission contract and remaining gates | PASS prepared explicit contract; runtime_allowed=false |
| IC08 | Separate source-bound review, checks and status reconciliation | PASS10 continuing+30 terminal+6 journal methods; native tests; runtime receipts |

## Actual closure defect and successful correction

First episode: build-ae-hot-loader/continue-integration-tkb7d8lo, target80920,
server80921, collector80919. It reached normal target exit but closure again refused
`test host is absent`: existence could succeed before the subsequent identity query
failed. The original REFUSED result is immutable. Collector was later independently
absent; its disappearance mechanism is UNKNOWN. No termination signal was sent.

NaturalExitClosure now handles failed identity lookup by requiring independently
confirmed absence before the original shutdown deadline. A successful mismatched
identity still refuses before debugger destruction; permission failure is not absence.
No Kill/live-detach or replacement-process termination is introduced. A fake regression
checks both genuine disappearance and lookup failure with unconfirmed absence.

Second, final corrected episode: build-ae-hot-loader/continue-integration-v8drnar8.
Exact source hashes checked before launch and after execution. Target81614 arm64,
server81615 arm64e. Captured q0=887766554433221100ffeeddccbbaa99; original003c084e
restored before one explicit Continue at unchanged PC. Paired RETURN, SCOPE_COMPLETE
and NEXT_CALLBACK all carried status0/value1122334455667788; W00 and process exit
were consumed. The actual closure receipt records identity_raced_with_exit=true,
independent target/backend absence, no Kill and no live detach. Worker returned0.
[Source-bound raw/runtime receipt](research/idle_completion_owned_receipt.json).
Final independent absence covers old/new target, backend and collector. This closes
one actual owned restore/continue/exit lifecycle, not the equivalent AE lifecycle.

## Prepared Idle protocol: implementation and limits

IdleCompletion.hpp is a persistent producer-thread-only state machine, unconnected
to CalibrationObserver.cpp. It guards every invocation; SelectCurrent chooses the actual Match-bearing invocation
immediately before that one-shot call, instead of selecting the first startup Idle.
It records one Match call ID,
requires status0 and completed cleanup, and refuses any nested entry with a sticky
failure. FinalLeave must be the last owned operation. The next eligible entry emits
an episode/previous/current/thread/call/status receipt; it cannot authorize a second
Match. Wrong thread, wrong/duplicate call, unfinished scope, wrong leave, failed cleanup
and exception-marked state refuse. Receipt storage is caller-owned POD; no allocation,
host call or transport is performed by the protocol. It is not synchronized for
cross-thread access; actual integration must verify producer/main-thread context.

Final review found that ordinary leave without ReadyForReturn should poison the
witness, rather than merely wait forever. That was repaired and the affected native
ASan/UBSan matrix rerun. Final review also split guarded entry from explicit
selection; an ordinary Idle before selection remains eligible without manufacturing
a witness. A native control selects the second invocation and witnesses it on the
third. Fresh native evidence:
build-ae-hot-loader/idle-completion-3694560x/receipt.json. Test functions and protocol
operations reviewed for memory, count overflow, ownership, reentry and scalar units.
No AE frame/lifetime or final callback epilogue claim follows from these tests.

The current actual Idle callback uses IdleReset and marks match_call_reentry only
while Match is active. That is not the prospective whole-callback sticky guard.
Do not silently reinterpret that existing guard as sufficient. The protocol is not
yet inserted: doing so changes the plugin binary and requires fresh compiled dataflow,
ancestry and a no-call/no-fallible-cleanup path after guard clear. Destructor order,
catch logging, suite/lease releases and journal writes must all precede FinalLeave.

Pinned SDK25.6_61 AE_GeneralPlug.h SHA30d12ec3… was rechecked: Idle typedef2734–2737,
RegisterIdleHook2797–2800, async wake comments3009–3013. The header explicitly says
the wake call returns before Idle executes; it does not supply a previous-return
barrier. The public guide describes sporadic Idle callbacks:
https://ae-plugins.docsforadobe.dev/aegps/aegp-suites/#registering-with-after-effects
This maintained guide is secondary to the exact installed headers. No added wake call.

## AE admission contract and finite stopping boundary

[Prospective contract](research/ae_idle_completion_contract.json) keeps AE_allowed=false.
Future order: accept selected load → restore while stopped → Continue once at original
PC → paired Match/cleanup → later natural same-hook Idle witness → revalidate owned
PID/birth/executable, exclusivity and blank clean project → external normal quit while
still attached → consumed exit/independent target absence → debugger/backend closure.
The second Idle receipt proves only the previous callback's conditional completion;
it need not prove its own return at emission. Fixed phase deadlines and event budgets
remain distinct. Unexpected stops, save prompts, reentry or expiry preserve live state.

Still open: configured fresh plugin and final-return code; recalculated frame manifest;
same-run code/binding/anchor applicability; explicit AE backend-service operation scope;
real Idle witness and blank-project normal-quit contract. Ordinary synchronous execution,
no asynchronous handler reentry in the final epilogue, and no fabricated/nonlocal
completion are explicit premises. A source depth counter alone does not close that gap.
Stop before AE launch while these gates remain open; do not repeat generic fixtures or
reopen hardware-only research. C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.
C→D ownership, strong retain, live vector membership, generation continuity and startup
writer correspondence remain UNKNOWN.

## Checks and final review

46 Python test methods PASS. Native state tests built with warnings-as-errors and
ASan/UBSan PASS. Syntax/diff checks PASS. Ordinary-discovery scan74files, exit1 retains
the reviewed local-profile false positive at run_terminal_integration.py:21. Startup
scan8 supported files, exit0; C++/.hpp files are unsupported by this scanner, so that
exit does not review the new native code. Native source was reviewed separately and
compiled/tested. An initial single-file scanner invocation refused its directory-only
input (exit2); the directory run completed. Release readiness not assessed.
[Final review](research/idle_completion_review.json) preserves exact run/source identity,
failed first episode, prepared-vs-host scope and the remaining admission obligations.

## Targeted next question for Astra

Our owned restore/continue/normal-exit/debugger-closure episode now passes, including
an identity-query/exit race. The prepared Idle protocol guards every callback and
SelectCurrent chooses the active invocation immediately before one actual Match.
The existing plugin Idle uses IdleReset, PollFrame/PollNames, early returns and a
Match-only reentry flag. What is the smallest opt-in wrapper/body refactor that keeps
the guard active through all logging, suite/lease releases and catch cleanup, then
clears it only on a fresh compiled no-call return path? Identify the exact selection
point and required machine-code/ancestry checks; the later witness must issue no
second Match. Keep AE launch unadmitted, asynchronous epilogue reentry excluded only
as an explicit premise, and startup-writer/generation continuity UNKNOWN.
