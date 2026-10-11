# C1: installed Apple LLDB diagnostic availability — 2026-10-11

Baseline9bff18e, research/ordinary-plugin-discovery. Rules11.1.0 unchanged. Applied
context-discipline/production-engineering bounded native review. Scope: file identities,
compiled diagnostic format strings,installed wrapper surfaces and no-target CLI logging
commands. No target creation,fixture/AE launch,attach,plugin installation,private call,
process signal,push/merge/release. Old ledger evidence retained unchanged.

## Result

**PARTIAL_DIAGNOSTICS_AVAILABLE_FULL_CAUSAL_JOIN_NOT_ESTABLISHED.**
The exact installed Apple2103 binary contains materially richer diagnostics than the
packet-only journal recorded before. The narrower claim that all useful diagnostics
are unavailable is not supported. Full generation/parent causality and an autonomous-
resume-free preserved boundary are still unestablished. No new target receipt exists.

[Availability/profile artifact](research/apple_lldb_diagnostic_availability.json).
Retained results: build-ae-hot-loader/diagnostic-availability-9bff18e. Exact runtime
files match continue-integration-v8drnar8/runtime.json before/after inspection.
Framework SHA59a092a94971b6282269ee2c7763e58e31c8a2819a51cce17c8813e64c934086;
CLI SHAae3f84177101eaf68de5746fbdb68ba50223d1199520b1c306fe6fd0e68ddbab.
LLDB2103.0.34.103 pin remains unchanged. Public upstream source correspondence is
not inferred from similar format strings. This inspection concerns installed bytes.

## Observed surfaces

| Needed field | Installed evidence | Limit |
|---|---|---|
| explicit API origin | api category; SBProcess::Continue signature | no emitted target API receipt or unique caller ID |
| site ID/address | ProcessGDBRemote enable/disable format | logical owner/image generation not guaranteed |
| step-over cause/completion | site ID+address single-step format; completed plan message | no plan generation/parent link established |
| PrivateResume context | m_stop_id,public/private state format | StopID is not parent API ID |
| auto-resume decision | ShouldBroadcastEvent should_resume/state/restarted/vote format | no stopped-preservation invariant follows |
| dyld role | shared-library-event and NotifyBreakpointHit diagnostics | positive creation/hit role receipt not captured |
| resume counter | m_resume_id dump format | trigger/channel and episode join unestablished |
| public stop identity | GetStopID/GetUniqueID/GetRestartedFromEvent,thread ID wrapper | per-internal-plan event join absent |
| complete plan-parent identity | not established by inspected wrapper/formats | cannot claim whole private API absence |

Installed SBThreadPlan exposes description,stop reasons,thread and completion/staleness
operations. No public GetPlanID/GetResumeID accessor found in the inspected wrapper;
that is a bounded surface search, not proof no mechanism exists elsewhere. Format
presence does not prove it executes for the selected branch, emits under these flags,
or covers every required transition. Actual event emission is NOT_RUN.

## No-target command checks

Pinned CLI --no-lldbinit --batch: log list and help log enable/disable exit0. Installed
channels include lldb api/break/dyld/event/process/state/step/thread and gdb-remote
packets/process/step/break. Options -F function/file,-T timestamps,-n thread name,-p
process/thread IDs,-s sequence were confirmed from local help. Exact category/option
setup plus disable accepted with exit0 and empty stderr. No run/attach/target argument
was supplied; both log outputs are empty. This verifies command acceptance only.

Minimal prepared profile records these channels before target setup,plus owned
session/API BEGIN/END IDs,process UID/birth/thread/phase,transition ID and public
StopID/restarted receipts. No all categories,-S stack-backtrace,expression/private-call
logging is enabled by default. Proposed16MiB per channel/32MiB combined bounds and
fixed phase budgets require actual safe sink enforcement before any target integration.
Logging must fail closed if required evidence is lost; enable-command success alone
is not a complete recording or AE service-operation admission.

Sequence/thread/timestamps corroborate order. They do not replace a demonstrated
API/plan/stop parent relationship. Do not subtract c counts to label internal resumes.
Do not claim retained SB objects freeze a target merely because these formats exist.

## Finite decision and alternate mechanism

The requested availability pass is complete. Do not expand it into whole-LLVM source
matching or another packet-only generic fixture. A future target diagnostic attempt
would have to show actual role/parent joins with this profile and a controllable
supervisor; it is not admitted by these no-target checks. If complete joins remain
unavailable in that bounded episode, stop this logging route rather than repeatedly
adding categories.

Concrete alternate candidate: launch only a fresh owned AE normally,let the actual
selected one-shot plugin call naturally publish READY and SIGSTOP,then attach the
observer to that exact PID/birth/executable. This removes debugged exec-entry→READY
startup from the observer interval. It does not remove plugin/SDK startup itself or
prove attachment inert. Installed SBAttachInfo has SetResumeCount/GetResumeCount;
no SetContinueOnceAttached wrapper was found,so do not invent that setting/API.
SetResumeCount0 is only an API candidate,not a proven zero-execution contract.

Before choosing this route,close the finite attach slice: internal service setup,
exception/stop semantics,actual resume count and zero-autonomous-execution boundary,
loaded mapping/thread/anchor validity,supervisor ownership and normal-quit disposition.
The compiled30s terminal and40s selection caps include attach/validation; they cannot
be renewed after stops. Current candidate is inert,so configure/rebuild/pin afresh if
code/layout changes. No existing unknown user session may be attached. No actual AE
run is authorized by this design artifact itself.

## Acceptance and separate review

| ID | Requirement | Result |
|---|---|---|
| DA01 | Exact installed files/source surfaces | PASS hashes before/after,local wrapper/compiled strings |
| DA02 | Minimal fields/category availability | PASS observed channels/options; full causal joins UNKNOWN |
| DA03 | No-target logging command acceptance | PASS3 command probes,exit0,stderr empty; emission NOT_RUN |
| DA04 | Distinguish log presence/API surface/runtime proof | PASS explicit limits; no readiness promotion |
| DA05 | Finite stop and concrete alternate path | PASS decision/design; attach/runtime NOT_ADMITTED |
| DA06 | Source-bound artifacts/status/final review | PASS file digests/JSON/unchanged source checks |

Separate final review checked exact hashes,command transcript target absence,
compiled-string versus emission distinction,scope/parent/generation ambiguity,
logging bytes/budget units,default exclusions and attach API naming. Found and kept
unresolved logging sink enforcement,actual causal joins and attach/no-resume/supervisor
closure gates. No production/native source changes; prior native/tests belong only
to their exact candidate. No new tests that pretend empty logs certify target behavior.
No scanner rerun for a documentation/file-inspection-only delta; JSON/diff/pin checks
are the performed evidence. C1 PARTIAL,C2 NOT_RUN,late registration BLOCKED; direct
D/C,ownership/generation/startup writer correspondence unchanged UNKNOWN.
