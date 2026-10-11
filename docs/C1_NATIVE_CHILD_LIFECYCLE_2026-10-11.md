# C1 — real owned-child lifecycle with injected acquisition

Development block on `research/ordinary-plugin-discovery`, baseline
`d7c31c81860fe5fc0871c5eb8f8b4bddc57ead10`. Accepted Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`: Process §1/§11, Native §23,
Engineering ownership/concurrency and behavior-testing guidance; Critical risk,
Development gate. The user's “делай” authorizes the described owned control-child
block. Production-engineering and context-discipline applied through scoped
requirements, actual child tests, separate final review and retained checkpoint.

## Implementation and scope

[Native fixture](../experiments/ordinary_discovery/native_child_fixture.cpp)
spawns only its own executable, using posix_spawn with explicit argv/environment,
signal mask/defaults and descriptor actions. One supervisor lifecycle thread owns
spawn, child record, commands and the sole selected-child waitpid site. A joinable
worker uses the existing PendingAcquisition with injected acquisition/disposal and
an injected absolute-tick clock. Fake name42 is never a Mach right.

The parent blocks SIGCHLD before worker creation, retains SIG_DFL without
SA_NOCLDWAIT, and has no wait handler. Its child resets the mask/defaults. A
PID/PPID/default/mask handshake and one deliberately inheritable sentinel test the
selected inheritance case; this is not a runtime census of all possible FDs.
Both supervisor and child diagnostics are retained. PATH is fixed to
`/usr/bin:/bin`; unrelated environment and dynamic-loader variables are not passed.

The launcher's primary EOF retires acceptance; its original recovery channel
remains owned from launch. Neither EOF, expiry nor attempted shutdown destroys or
cancels the blocked acquisition owner. Only the fixture can release the injected
barrier. Final cleanup accounting and an actual worker join precede the selected
child's consuming wait. No WNOHANG wait occurs on that child while pending.

A nonconsuming `proc_pid_rusage(RUSAGE_INFO_V0)` query records actual child start
and exit absolute times. Matching birth plus the retained exclusive unreaped
relationship qualify this controlled fixture's observations. The API is declared
in the installed SDK's libproc.h, explicitly covering live/zombie targets; exact
headers are hashed in the build receipt. These timestamps are identifiers/status
observations, not the fixture's deadline units or a general kernel-lifetime proof.
[Apple's published header](https://github.com/apple-oss-distributions/xnu/blob/main/libsyscall/wrappers/libproc/libproc.h)
is public context, not installed-kernel source correspondence.
[Apple wait documentation](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait.2.html)
provides the exact-child/terminal-status boundary used here. Actual wait receipts,
not EOF, metadata, ECHILD or reference cleanup, establish final reap.

No task API, debugger, authorization service, signing mutation, AE path or signal
termination is implemented. Artifact import checks reject the selected direct
task/exception/kill/ptrace imports; this does not characterize every OS-library
internal operation. The old native adapter remains permanently unadmitted.

## Acceptance and actual results

| Requirement | Actual check | Result |
| --- | --- | --- |
| NC01: one original lifecycle owner | real child handshake, only selected-PID wait, terminal authority retirement | PASS exercised fixture paths |
| NC02: exit while acquisition pending | nonzero exit timestamp before injected release; no early wait; later exit37 | PASS |
| NC03: deadline/EOF/shutdown preserve pending owner | late_success, client_disconnect, pending_shutdown; one late fake disposal, no corroboration, actual join | PASS |
| NC04: distinct outcomes and one-shot actions | no_right, ambiguity retains false production gate, duplicate release refused | PASS |
| NC05: early exit/spawn refusal | immediate_exit retains status37; failed spawn creates no child/worker/wait authority | PASS |
| NC06: explicit inheritance/signal contract | worker blocked mask, child defaults/unblocked mask, inherited sentinel absent | PASS selected case |
| NC07: identity/refusal preserved | five source pins, three binary SHA/UUIDs,39 protected anchors, nine original preflight blockers | PASS |

Eight fresh scenarios each on plain arm64, ASan/UBSan and TSan builds:24 case
receipts,21 selected children reaped with exit37 and24 supervisors reaped with
exit0. Final supervisor and child diagnostic files are empty. Sanitizers cover
executed instrumented code; OS libraries are uninstrumented and child `_exit`
bypasses normal leak-check teardown. No leak/crash-recovery certification follows.

Ambiguous acquisition keeps Reference::Unknown and final_reap_prerequisite=false.
The explicitly labelled fixture-only administrative drain can collect our child
because this fixture never created a native right. It does not repair the core
state, open a production gate or define a real-right failure policy.

[Exact source/artifact review](research/native_child_fixture_review.json)
links every native ledger, both diagnostic files, source hashes, builds, compiler,
SDK headers, protected anchors, scanner and unchanged preflight. Canonical builder:
[build_native_child_fixture.py](../experiments/ordinary_discovery/build_native_child_fixture.py).
It runs only this fixture; native fixture execution has no timeout-kill wrapper.
Scanner PASS covers the two new Python files; C++ is unsupported and separately
reviewed. Prior21 pending-core,26 old-native and42 Python checks are retained
historical evidence with unchanged sources; they were not rerun in this block.

## Defects, negative evidence and separate final review

The pending-SIGCHLD assumption failed in the first candidate. The proc_pidinfo
zombie assumption failed in the second: ESRCH did not mean status was gone; the
real child remained waitable with exit37. Both failures and original sources are
preserved; cooperative cleanup collected each child and supervisor exit77.

A third candidate missed the five-second worker-ready inspection in the restricted
execution environment. Its cooperative cleanup reaped child37/supervisor0; exact
PID absence was checked. The unchanged binary subsequently passed all eight cases
outside that environment. The precise source of the delay remains UNKNOWN.

Final review of the first complete three-build run found symbolizer warnings and
missing child stderr capture. Those receipts remain preserved, but their sanitizer
claim is superseded by the new candidate retaining both diagnostics and fixed PATH.

Separate review inspected numeric/buffer bounds, pipe/action ownership, worker and
reference state, metadata identity, command retirement, replay, exact wait and
failure cleanup. Corrections moved fake dependency allocation before spawn,
drained no-worker start refusal, made metadata refusal one-shot, bounded journal
integer conversions and recorded cooperative cleanup without duplicate exit.
The corrected final source was rebuilt; all24 cases and both diagnostics rechecked.

Allocation/thread-creation and journal/device failures were reviewed locally, not
executed. Loss of both channels, permanently blocked real operations, supervisor
crash, external reapers and privileged interference remain untested. No fixed
complete-shutdown bound or recovery authority is established. A real adapter
cannot borrow the fixture's barrier-release or administrative-drain privileges.

## Current disposition and finite next step

PASS for this owned-child/injected-acquisition block. C1/DP07 remains PARTIAL;
C2/DP08 NOT_RUN. Native acquisition, real returned-right cleanup, authorization
interaction and actual continuous-clock integration NOT_RUN. AE/debugger observer,
direct D/C, ownership, generation continuity and startup-writer bridge unchanged.
All nine existing preflight blockers remain; AE_allowed=false, runtime_allowed=false,
profile_v2 not adopted, disposable episode unconsumed. No push/merge/release/install.

The next concrete preparation is the signed supervisor's real pending-operation
contract: who retains the worker and unreaped child when authorization never
returns, how late real rights are accounted, and which permitted disposition
closes that state. Standard authorization permission already exists; it is not a
cancellation guarantee or adoption of indefinite real pending retention. Do not
repeat these generic fixtures or begin an AE acquisition trial from this PASS.

Focused question for Astra (English):

> Our native owned-child fixture now passes: exclusive unreaped child, no early
> wait, irreversible deadline/EOF retirement, late fake-right disposal, actual
> worker join, then exact-child exit37. Real task_for_pid and authorization remain
> unrun. Under permitted standard system authorization, what is the smallest
> concrete real-operation policy for a call that never returns? Separate pending
> supervisor/child retention from termination, late-right accounting and final
> reap. Identify the single required user policy choice and any documented Apple
> mechanism that can enforce it; do not assume cancellation or a fixed shutdown
> bound, propose another generic fixture, or infer AE eligibility from this PASS.
