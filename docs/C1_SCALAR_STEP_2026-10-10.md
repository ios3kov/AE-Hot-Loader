# C1 owned hardware instruction windows — 2026-10-10

## Scope and acceptance

Continuation authorized by the user's request for the largest useful bounded
block. Rules11.1.0/source04b6068, baseline d77dec4, research branch. Product goal
unchanged: absent ordinary effect → genuine late installed key → ApplyEffect →
marked frame in one AE process. C1 PARTIAL / private append BLOCKED / C2 NOT_RUN.
This block implements an owned executable control, not an Adobe capture admission.

The collector forbids explicit private-field/payload reads and expression calls.
Internal debugger code/stack reads are recorded separately, never described as
register-only execution. No literal zero-backend-memory claim is made. Two own
breakpoints must originate as hardware points; no own software fallback.

| Task | Observable acceptance | Result / Evidence |
| --- | --- | --- |
| SW01 restore context | Clean baseline, accepted rules and existing runtime bounds | d77dec4 restored; production-engineering/context-discipline and native/testing references applied |
| SW02 owned fixture | Exact PLUG2 instructions and FLT7 instructions; both branches; worker present | scalar_fixture.cpp; fixture file words verified; normal output PASS |
| SW03 bounded observer | Only2 hardware points, exact window successors/GPR scope, deadlines and private output | scalar_step.py; fixture-only admission; no AE target accepted |
| SW04 actual stepping | Completed store paths and normal instruction-step reasons | Final328d0c0:4 visits/15 edges PASS_OWNED_ONLY |
| SW05 branch/atomic | Null branch skips RMW; nonnull branch returns old41; fixture verifies42 | Both natural owned calls observed; uint32 zero-extension checked; no debugger read-back |
| SW06 worker isolation | Per-edge one step packet for selected thread, no default continue; workers suspended/restored | 15 exact vCont;s:tid segments PASS for this run |
| SW07 breakpoint restoration | Distinguish API enabled metadata from actual backend reinsertion | Repeat visits observed; exact Z1/ACK timing remains PROTOCOL_REVIEW_REQUIRED |
| SW08 negatives | Reject wrong PC/register mutation/default continue/wrong thread/multiple step packets | 8 focused unit tests PASS; replay/model only, not injected host faults |
| SW09 final regression/review | Changed behavior plus existing file/transport controls; scoped scanner; separate code review | 163 tests PASS/40.884s; scanner4 textual files0 findings0 omissions; native.cpp reviewed separately |
| SW10 lifecycle/Evidence | Detach, fixture values and independent process absence; preserve all attempts | Final detach/absence/fixture values PASS; archive integrity PASS |
| SW11 Adobe observation | Independently admitted Adobe mapping, bounded scope and physical breakpoint coverage | NOT_RUN; no new Adobe profile implemented/admitted |

## Actual findings and fixes

First sandbox launch failed before observation (remote attach E96/no such process);
it is not a stepping result. Escalated execution of only the owned fixture then
reported successful instruction stepping as PlanComplete(8), not Trace(2). The
original observer refused that event. It detached safely and the fixture completed.
The fix accepts either reason only with verified successor and protocol evidence.

Intermediate b94fc1d observed all4 visits but lacked per-edge protocol validation.
The stronger6ffbf88 run refused an unexpected successor at the third visit. Its
console displayed a stale frame address alongside an arrow at the next instruction;
the exact cause remains UNKNOWN. That run has no fixture stdout certificate.
The correction reacquires the thread and resolves PC from the current PC register,
preserves last-step diagnostics, and retains failed supervisor results.2cbdff2 then
passed;328d0c0 adds stricter profile/source validation and safe launcher retention
when detach is unproven. The final exact implementation run also passed.

Final run: build-ae-hot-loader/scalar-step-s59ex65a, source
328d0c0f05d381b75a2c39a620371559cf45a212, Apple LLDB2103.0.34.103.
The exact owned PID/birth/executable is in supervisor.json.
Receipts include process identity, thread/index ID, stop ID/reason, pre/post GPRs,
actual successor and a remote-log byte interval for each edge. No scalar equality
joins PLUG and FLT; object generation and lifetime remain UNKNOWN.

The final15 step intervals include15 explicit remote memory requests,90 unsolicited
memory records and4 software-breakpoint request packets. These are debugger
activities, not collector data reads. They must not be hidden or called zero-memory
observation. Own initial point insertion uses Z1; service Z0 requests also exist.
IsEnabled/IsHardware alone does not establish immediate physical reinsertion.
No PASS is assigned to the strict no-internal-software/no-internal-memory mode.

## Final review and next action

Review covered exact branch destinations, register clobbers, atomic width, bounded
profile/source scope, image bytes, process/event identity, worker suspension,
cleanup failures and the supervisor's refusal status. Native fixture uses atomic
worker coordination; assembly stores into owned adequately sized/aligned buffers.
The scanner does not support.cpp directly: an exact textual copy was scanned for
credentials, and native correctness remains a separate manual/runtime review.

The fixture intentionally has no nested calls inside either window. It proves no
general call/return pairing, ownership retain semantics, destructor coverage,
allocation generations, race absence, Adobe loader behavior or startup-writer bridge.
Hardware exhaustion, signal/unwind and restoration-failure paths are NOT_RUN as
actual fault injections.8 unit tests cover their applicable input/protocol boundaries
only; no claim of exhaustive recovery validation.

Next implement a protocol receipt for physical own-point reinsertion: correlate
Z1/z1 or jMultiBreakpoint request order, responses and subsequent resume actions.
Determine whether reinsertion happens immediately after the entry instruction or
only before the next resume. A local linear no-call window with all other threads
held may have a narrower valid coverage contract; do not silently replace the
previous immediate-restoration claim with that contract. Then admit the two Adobe
windows against fresh image mappings and selected hardware behavior. No permission
question is pending; this is an implementation/verification dependency.

No AE launch/attach, effect apply/render, install, private call, push, CI, merge or
release in this block. Existing Adobe/Carbon transport remains unchanged.

## Evidence receipt

Final review: build-ae-hot-loader/scalar-step-review-328d0c0/{regression.log,
regression-command.json,scanner.json,sources.json,archive.json}.
All six attempt folders remain preserved, including refusals.

Private archive:
/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-scalar-step-328d0c0.zip

SHA2565e63fa6a012fdfca5b095a42ef436cebef26494b6d3b8676935aa0890ea9f180;
448312 bytes/167 members; ZIP CRC and every manifest member digest PASS.
