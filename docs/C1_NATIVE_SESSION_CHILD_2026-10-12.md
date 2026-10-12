# C1 — native control-child adapter

**PASS for the authorized native control-child block.** The actual child/wait
adapter now runs inside the persistent SessionOwner. Acquisition/AE admission is
still open: C1/DP07 PARTIAL, C2/DP08 NOT_RUN. No task call, Mach cleanup,
authorization, signing, installation, AE or debugger operation occurred.

Baseline `2d8d930`, branch `research/ordinary-plugin-discovery`; Rules11.1.0
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Skills: production-engineering,
native review, behavior testing and context-discipline. User authorized the five
scoped implementation/verification steps; existing disposable AE episode unconsumed.

## Changes and state boundaries

[NativeSessionChild](../experiments/ordinary_discovery/NativeSessionChild.hpp)
([implementation](../experiments/ordinary_discovery/NativeSessionChild.cpp)) is a
noncopyable lifecycle-thread-owned record. It reserves one direct spawn, records
successful PID before post-spawn work, retains original child wait authority, and
progresses readiness with one bounded nonblocking pipe read plus a version-pinned
birth query. Expected control-artifact hash and absolute path are frozen before
spawn. Owned high descriptors, CLOEXEC-default actions, explicit signal mask/defaults,
argv/environment and private handshake constrain this cooperative test topology.

[SessionOwner](../experiments/ordinary_discovery/SessionOwner.hpp) now separates
wait identity/authority from acquisition eligibility. Pending, refused and control-only
binding are separate outcomes. Image/handshake refusal leaves exact cleanup wait
available for the known no-worker child; uncertain references and lost wait authority
still close that gate. Acquisition eligibility loss retires its worker without
silently discarding the original child's cleanup relationship.

ControlBound **never creates the acquisition core or I/O worker**. The actual native
adapter always reports acquisition authority false and image_continuous false.
The existing immutable-false Mach provider is preserved. Thus these tests establish
native child ownership/wait behavior without asserting a general executable invariant.

Cooperative Q shutdown is one-shot, nonblocking and reserved before writing; no
PID signal, resend, cancellation or force termination. Native terminal wait retires
commands inside the adapter before returning its receipt. The owner confirms that
transition idempotently. The normal test uses explicit Q after observing wait0;
failure/refusal tests opt into automatic cooperative Q. EOF is an explicit child
protocol outcome, not a success substitute. No bye/B/exit37 prerequisite is used.

## Acceptance and checks

| Criterion | Actual result |
|---|---|
| NS01 | **PASS_SCOPED_NATIVE_AND_REGRESSION** — Wait identity is cached separately from acquisition binding. Actual early EOF and controlled exec refusal still collect terminal status; injected invalid-image test now closes exact wait without creating workers. |
| NS02 | **PASS_REAL_PENDING_CHILD** — Pending readiness uses bounded nonblocking read and one libproc query per service. Actual delayed child has no consuming wait before EOF/continuous deadline retirement. No hard bound claimed for spawn/metadata syscalls. |
| NS03 | **PASS_COOPERATIVE_CONTROL_SCOPE** — Successful spawn PID, RUSAGE_INFO_V0 birth and private 40-byte PID/PPID/marker/token receipt; frozen exact path and expected file digest. Normal implementation no fork/exec/handoff. General image continuity remains UNKNOWN, image_continuous stays false. |
| NS04 | **PASS_ACTUAL_TERMINAL_REAP** — One nonblocking cooperative Q write reserved before effect; no signal/kill/retry. Adapter retires immediately inside exact terminal wait branch, owner confirms idempotently. Post-reap/wrong-thread calls dispatch no child operations. |
| NS05 | **PASS_EXECUTED_SCOPE** — Six actual native cases per build: normal running wait then Q, early exit23, actual nonzero spawn failure, delayed EOF, delayed continuous deadline, same-PID controlled reexec refused.18 previous integration cases per build also PASS. |
| NS06 | **PASS_SCOPED_REVIEW** — Separate final ownership/memory/numeric/concurrency/units review;14 candidate source pins,72 protected pins, SDK ABI headers, three child/driver artifacts and18 stderr files. No actual acquisition/AE/authorization; nine original blockers remain. |

[Builder](../experiments/ordinary_discovery/build_native_session_child.py) and
[native tests](../tests/native_session_child.cpp) produced six scenarios on each of
plain, ASan+UBSan and TSan: **18 native case executions, 15 actual control children
reaped**, plus **54 prior integration case executions**, all PASS.18 per-case child
stderr files and all driver/regression diagnostics are empty. Exact terminal raw
status is retained: normal17, early23. Wrong-thread and post-reap methods dispatch
no further child operations. Caller CLI rejects any path other than its compiled,
expected-hash control artifact before native start.

The normal child stays blocked on Q while an exact wait0 is observed; no timed
sleep is needed. Delayed handshake never consumes status before EOF/deadline
retirement. The controlled reexec emits pre/post receipts for the same PID;
binding is refused while legitimate cleanup wait survives. This is one observed
exec case, not universal exec detection.

Final receipt: `build-ae-hot-loader/native-session-gapd2mmo/build-receipt.json`.
[Committed review](research/native_session_child_review.json) pins14 candidate
sources,72 preserved anchors, installed SDK headers and exact three child/driver
artifacts. Old SessionOwner/test bytes are preserved from baseline Git in the
receipt directory; only those two existing sources intentionally changed. Original
native-child fixture, pending core, signed caller and operational profiles unchanged.
Python-only scanner exit0, native source review separate. Original preflight exit2
retains all nine blockers, AE_allowed=false and unconsumed approval.

## Separate final review

Reviewed affected memory/storage and partial-read bounds, numeric/ABI/status fields,
resource ownership/destruction, thread/handler/reentry constraints, immutable deadline
units, spawn/refusal and cleanup ordering. Corrections: separate wait authority,
checked explicit child stderr, add PATH for sanitizer symbolizer discovery, preserve
peer IDs as separate fields, and eliminate the timed running-window assumption.
The corrected final candidate passed all affected checks across three builds.

Negative evidence is retained: initial compile/test-type failure; child ASan
symbolizer warning discovered after stderr capture; historical normal acceptance
assertions with no certified failed conjunct; and superseded passing timed-window
builds. Do not label the old unlocalized assertion as a proven adapter failure or
invent its cause. The final test replaces that timing premise with explicit Q order.
No sanitizer warning was suppressed to obtain the final PASS.

## Remaining limits

- Control-child acceptance never grants general image continuity or task eligibility. Native adapter returns ControlBound, authority_intact=false and image_continuous=false; no operations factory or journal worker is created on this native control route.
- HELLO token identifies a protocol revision, not a unique Mach-O hash. Exact file hash/path evidence is separate; no independently measured live-image hash is claimed.
- Expected hash and controlled directory/no external replacement are launch premises. Path-based spawn does not atomically execute an already hashed file descriptor. PID/birth equality does not detect every exec; controlled exec mode is only one refusal witness.
- Exclusive consuming-wait authority is a dedicated-process design invariant: SIGCHLD default/no SA_NOCLDWAIT, blocked before worker creation, no other reaper or external tracing/interference. It is not a privilege conferred by thread identity.
- No fixed bound for posix_spawn, file inspection, metadata syscalls, final join or complete retained shutdown. Protocol reads and Q write are nonblocking; blocked/uncertain state must remain owned. Destructor is not recovery; abandoning an unreaped/uncertain native record is a contract violation.
- Native EINTR, ECHILD, stopped/unexpected-result and ambiguous spawn wrappers were not manufactured. Existing injected integration edge checks remain distinct; physical syscall/resource failure paths were source-reviewed only.
- Fixed in-memory event buffer retains selected raw results and counts; it is not durable crash-recovery authority or a complete syscall trace. Transient read/running wait repetition is counted or compressed. Unknown normal assertions in historical runs are retained without inventing a failed conjunct.
- Actual task_for_pid, Mach-right cleanup, authorization, AE/debugger, direct D/C load capture, C-to-D ownership, generation continuity and startup-writer correspondence NOT_RUN.

## Next boundary

The control-child ownership/wait block is closed. Next review the exact caller-only
acquisition variant using the existing signed caller and accepted standard system
authorization scope, retaining the new separate wait authority and persistent owner.
Actual AE image binding, acquisition eligibility and observer service admission
remain independent. No new generic fixture, kernel slice or debugger analysis is
justified by this PASS; do not enable the immutable-false provider by a flag.

## Sources

The public spawn boundary is described by [Apple posix_spawn](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/posix_spawn.2.html).
Exact wait semantics come from [Apple wait](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait.2.html).
Controlled reexec descriptor/environment rules use [Apple execve](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/execve.2.html).
These archived pages are public API context, not installed-kernel attribution. Installed
libproc.h/resource.h declarations are separately pinned in the review. Supplied POSIX
links returned403 during this block and are not claimed independently read.
