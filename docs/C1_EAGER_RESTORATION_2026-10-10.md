# C1 — owned eager-restoration experiment — 2026-10-10

## Scope and acceptance

Baseline clean2f3bdde on research/ordinary-plugin-discovery. Rules11.1.0 source
04b606845e0f73ab28b9807bb45682eae4d6ce34, helper/FFI diagnostics, Development gate.
Production-engineering/context-discipline applied. C1 PARTIAL; append BLOCKED;
C2 NOT_RUN. No AE launch/install/private call/security change/release.

Retain the standalone default profile and its Evidence. Add a separate eager
profile, setting target.process.use-delayed-breakpoints false before launch and
requiring exact successful readback. Refuse unsupported/failed/unhonored setting.
Use the existing two hardware sites and four visits/15 scalar steps.

At the first executed edge of each visit, while stopped and before any later
resume, save the remote-log prefix and a controller checkpoint. Query only the
exact owned fixture PID/birth/executable through an observer helper:
task_for_pid, task_get_state(ARM_DEBUG_STATE64), task_threads,
thread_info(THREAD_IDENTIFIER_INFO), thread_get_state(ARM_DEBUG_STATE64).
No target-memory reads, state writes, extra target calls, or security weakening.
Capture full BVR/BCR widths/counts and release observer rights. A rights refusal
is READBACK_BLOCKED, not permission to obtain the debugserver port by guessing.

Acceptance is split: configuration; complete control/cleanup; protocol
restoration before controller checkpoint; thread-identified raw readback;
interpretation of A/B configuration; task template; subsequent handoff.
Neither equal censuses nor LLVM main establishes installed Apple inheritance or
absence of software fallback. A prefix collected after public stop establishes
ordering before the controller marker, not an atomic pre-return API guarantee.

## Tasks

ER01 baseline/rules; ER02 acceptance/profile; ER03 setting discovery;
ER04 separate eager implementation; ER05 negative tests/native compilation;
ER06 owned15-edge run; ER07 restoration ordering; ER08 rights query;
ER09 thread/template evidence; ER10 continuation/cleanup; ER11 regression/scanner
and separate review; ER12 archive/status reconciliation and next question.

## Results

Pending owned run. Earlier no-target setting query recognized the property with
value true; this does not establish its behavior. Installed SDK defines
ARM_DEBUG_STATE64=15 and complete arm_debug_state64_t; output layout derives
from these headers rather than guessed offsets. Native helper compilation and
26 focused tests PASS on development working tree; exact clean run to follow.
