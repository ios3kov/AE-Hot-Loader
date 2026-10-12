# AE Hot Loader — current development and release plan

Latest installed-client review — 2026-10-12: [Exact swap-client failure/output accounting](C1_SWAP_CLIENT_ACCOUNTING_2026-10-12.md). Complete arm64/arm64e client plus five local helpers inspected, UUID/raw-byte/hash pins retained. Transport-error returns hide the local reply buffer; checker errors attempt destruction without public per-right cleanup receipts. Caller count is not a capacity input; successful copies can contain 32 entries, and installed bodies have no reachable MIG_ARRAY_TOO_LARGE. STOP_NATIVE_SWAP_REPLY_ACCOUNTING_UNESTABLISHED; no native provider changes, no leak/denial claim. 142 current and 133 historical pins unchanged; Python preparation syntax/scoped scanner PASS only. Runtime binding NOT_OBSERVED, generated-source correspondence NOT_ESTABLISHED. Native Mach/AE NOT_RUN, no authority consumed, A02 PROPOSED_NOT_ADOPTED, A01 unchanged, AE_allowed=false, C1/DP07 PARTIAL, C2/DP08 NOT_RUN. SC01–SC06 reconciled in checkpoint/index. Next distinct offline caller-owned retained RPC-envelope contract; no native trial or kernel expansion. Earlier milestones remain historical.

## Endpoint setup implementation reconciled — 2026-10-12

[Checkpoint and acceptance/Evidence table](C1_ENDPOINT_SETUP_SESSION_2026-10-12.md),
[machine-readable evidence index](research/endpoint_setup_session.json):

- ES01–ES02: move-only EndpointGrant, prepared unbound constructors and one private
  ownership commit; failed handoff retains setup contribution. Implemented and injected PASS.
- ES03–ES04: registration route and per-handler journal, actual worker borrow/join,
  known output/closure prerequisites before any disposal. Implemented and injected PASS.
- ES05–ES06: private destruction and rooted unresolved sessions preserve full dependencies;
  capacity refusal never evicts history or acquires rights. Implemented and injected PASS.
- ES07: 31 new/51 migrated cases across plain, ASan+UBSan, TSan plus 52 unchanged
  C++ regressions: 298 executions PASS; 19 offline ledger methods and original
  nine-blocker preflight checked. 133 historical pins/129 unchanged current pins preserved;
  four current-source migrations have saved historical bytes.
- ES08: native policies remain false. Native setup, registration, receive, task,
  cleanup, child and AE NOT_RUN; no live authority consumed or sample acceptance added.

This completes only the authorized ownership/journal implementation block.
C1/DP07 remains PARTIAL; C2/DP08 NOT_RUN, AE_allowed=false. A01 remains the explicit
conditional assumption; A02 remains PROPOSED_NOT_ADOPTED. Next finite work is the
concrete native endpoint/selected-thread provider and returned-output contract,
R2 producer/subject attribution and R3 endpoint closure. Do not enable native
operations, repeat the kernel/acquisition survey, or infer startup-writer/generation
identity from these tests. Earlier milestones below remain historical.

Latest finite gate decision —2026-10-12: [Execution cessation and gate scope](C1_CESSATION_GATE_DECISION_2026-10-12.md). Current callback RELEASE gate has no established process-wide same-task/no-exec contract: STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE; no further gate-only tests. Latest TerminalSessionOwner now derives target_execution_ceased from exact terminal child wait plus explicit full-interval evidence, with an owned contribution and no disposal; interval loss invalidates the inference.34 injected cases per plain/ASan+UBSan/TSan build PASS (102 executions),17 original cases/19 offline methods PASS,99 pins and historical source snapshots unchanged; nine-blocker preflight unchanged. This supersedes the latest component's misnamed task-death gate only; older ledgers/receipts are historical. Conditional one-episode Mach terminal-reader proposal is DESIGN_ONLY_NOT_ADOPTED, not live admission. Native process/IPC/AE NOT_RUN, no authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next resolve explicit A01 adoption and concrete remaining native gates; do not infer continuity from callback/PID equality or repeat an acquisition/gate trial.

Latest retained-owner implementation —2026-10-12: [TerminalSessionOwner](C1_TERMINAL_SESSION_OWNER_2026-10-12.md). Separate contribution transfer and actual acquisition join with zero release; pending object-bound termination does not block exact-child wait.30 injected cases in plain/ASan+UBSan/TSan PASS;17 original cases and19 offline ledger methods PASS;91 protected pins and nine-blocker preflight unchanged. Inert adapter only, no Mach/real-child/AE operation or collector integration. safe_to_destroy is an outer-supervisor obligation; UNKNOWN mock records are not proof of durable native retention. First remaining facts: applicable retained task-child interval, specific death evidence and concrete durable adapter/driver. Do not enable old provider, repeat an AE acquisition trial or connect collector based on these tests. C1/DP07 PARTIAL, C2/DP08 NOT_RUN; no authority consumed.

Latest terminal-only preparation —2026-10-12: [Separate terminal disposition](C1_TERMINAL_DISPOSITION_2026-10-12.md). Offline causal ledger separates termination result, exact original-child terminal wait, same-task death, worker joins and per-contribution disposal.19 unittest methods and arm64 SDK API syntax PASS;87 preserved pins and original nine-blocker preflight unchanged. Late imports accounted; reply output aliases one contribution; type-specific receive removal avoids destroy-all/coalesced-name double cleanup. Older acquisition owner releases too early; older wait gate requires prior release; do not connect them or enable NativeTaskControl. This new terminal candidate is BLOCKED_BEFORE_MUTATION; normal continuation remains STOP. Native transaction/AE NOT_RUN, no new authorization consumed. Next concrete retained-binding/termination/receive ownership adapter review, then independent patch exposure/cache gates; no generic trial or old approval reuse. C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

Latest direct-collector review —2026-10-12: [Mach routing/message protocol](C1_MACH_COLLECTOR_PROTOCOL_2026-10-12.md). External exact-thread candidate selected; local SDK/MIG default+audit generation, dispatcher imports and34 synthetic cases across plain/ASan+UBSan PASS after own packed-code alignment repair. Full52-byte audit trailer and owned-buffer bounds required; generated dispatch builds but does not send reply, callback does not receive reply port. 85 protected pins unchanged; original preflight still nine blockers. STOP_BEFORE_ROUTE_MUTATION: no concrete routing exclusivity/restoration interval, unexpected-message closure, remote patch/cache or other-thread disposition. No actual receiver/acquisition/route/patch/register read/AE run or new authority consumption. C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Next needs a concrete routing/closure contract, not another generic fixture or RSP retry.

Latest acquisition-only block —2026-10-12: [Original-child candidate and actual late-return trial](C1_ORIGINAL_CHILD_ACQUISITION_2026-10-12.md). Separate identity/worker/veneer preserve older image-bound gates.51 injected checks+63 regressions in three builds PASS;79 prior pins unchanged. Exact combined supervisor signed/strictly verified/self-entitlement true. One blank/exclusive original-child AE trial: supervisor94685, AE94693; same-caller CDHash and direct parent/birth checked. task_for_pid returned success/name4099 after fixed120s deadline; pid_for_task correctly skipped, one deallocate returned0; actual join, normal UI quit, exact child raw status0 and supervisor exit0/independent absence PASS. Authorization UI details UNKNOWN; no continuous image/task claim. Trial authorization consumed; older offline unconsumed fields are not another permission. No debugger, task control, target-memory read, observer/D-C or bridge. Observer's nine preflight blockers unchanged; C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next separate observer capability review; do not repeat acquisition-only trials without a new concrete need and authorization. Earlier NOT_RUN/acquisition-review-next summaries below are historical for this completed narrow block.


## Control-child adapter closed; acquisition variant review next — 2026-10-12

[Native adapter and evidence](C1_NATIVE_SESSION_CHILD_2026-10-12.md) close the
authorized control-child implementation. Actual direct spawn, pending readiness,
cooperative shutdown and exact terminal wait now exercise the persistent owner;
18 native cases/54 regressions across three builds,15 children reaped. This
supersedes the missing-control-adapter milestone only. General AE image binding,
caller eligibility and observer service admission remain open. Next review the
concrete caller-only acquisition variant with the existing signed caller and
accepted standard system interaction, preserving separate wait authority and
retention on pending/unknown rights. Do not populate AE binding from control-child
flags, flip the immutable-false provider, or repeat generic fixtures. All nine
preflight blockers, C1/DP07 PARTIAL, C2/DP08 NOT_RUN and unconsumed episode remain.

## Session owner integrated; actual child adapter next — 2026-10-11

[Scoped integration and final review](C1_SESSION_OWNER_INTEGRATION_2026-10-11.md)
close the six authorized preparation changes, with54 case executions over three
builds. This supersedes the previous integration-next milestone only. The actual
native child/spawn/binding/exclusive-wait backend is still missing: implement it
inside the acquisition-inert supervisor and bind it to the persistent driver.
Establish observed image/child continuity, authority retirement and exact terminal
wait; injected records are not native evidence. Then review concrete caller/service
admission before any real task acquisition. Do not repeat pending fixtures or infer
eligibility from signing. All independent observer/capture/exit gates remain;
nine preflight blockers, C1/DP07 PARTIAL, C2/DP08 NOT_RUN and the unconsumed AE
episode are unchanged. No fixed completion/cancellation or recovery guarantee.

## Separate real-pending preparation closed; supervisor integration next — 2026-10-11

[Adapter/clock/journal and evidence](C1_REAL_PENDING_PREPARATION_2026-10-11.md)
close this preparation block. Indefinite pending retention for one diagnostic
episode is accepted; earlier unadopted-retention statements below are historical.
Next combine the separate components with actual exclusive supervisor child/wait
ownership, including journal-failure retention and EOF retirement. Review the
exact combined caller and acquisition/service scope before any task_for_pid call;
all observer/capture/exit gates remain independent. Do not repeat fixtures or infer
target eligibility from cs.debugger=true. Current real provider stays permanently
unadmitted; nine preflight blockers, C1/DP07 PARTIAL, C2/DP08 NOT_RUN and unconsumed
AE episode remain. No cancellation or fixed complete shutdown is promised.

## Native child fixture closed; real pending policy next — 2026-10-11

[Native lifecycle evidence](C1_NATIVE_CHILD_LIFECYCLE_2026-10-11.md) closes the selected owned-child test gap: delayed consuming wait, late fake cleanup, worker join and exact terminal reap. Next prepare the signed supervisor real-operation lifetime/failure contract; no cancellation or fixed complete shutdown established. Indefinite real pending retention remains unadopted. Standard authorization permission persists, but native task eligibility and all independent observer/closure gates remain open. No further generic fixture or AE trial justified by this PASS; C1/DP07 PARTIAL.

## Acquisition-owner offline block closed; live lifecycle next — 2026-10-11

[PA01–PA08 and exact verification](C1_PENDING_ACQUISITION_OWNER_2026-10-11.md)
cover dedicated worker ownership, responsive retirement, deadline/late cleanup,
ambiguity/ref-accounting and join/reap separation. Next requires concrete durable
supervisor/direct-child ownership and a chosen pending-cleanup failure policy.
Standard-dialog permission does not imply indefinite pending retention; fixed-time
complete cleanup remains STOP. Native eligibility and later attach/observer/exit
gates stay independent. No AE experiment/admission or publication; C1/DP07 PARTIAL.

## Signed caller prepared; direct acquisition lifecycle next — 2026-10-11

[Exact separate helper](C1_SIGNED_CALLER_PREPARATION_2026-10-11.md) closes the
missing signing/self-entitlement artifact. Standard system authorization is now
allowed for a future applicable acquisition path; strict no-dialog continuity is
not a requirement of this variant. Next prepare exclusive direct-child identity/
wait ownership, pending-dialog deadline/error handling and returned-right cleanup.
No Authorization Services preflight substitution, root fallback, AE/security change
or admission from Boolean entitlement alone. Acquisition/AE remain NOT_RUN and
current immutable adapter/profile refusal stays intact; later attach/final-reap/
capture/normal-closure requirements remain. C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

## Exact caller/service contract required — 2026-10-11

[Completed bounded plan](C1_AUTHORIZATION_SERVICE_PLAN_2026-10-11.md): remaining
artifact is applicable caller-only signing eligibility plus authorization continuity
to taskgated's task_for_pid decision. Empty target entitlements are not a denial
proof; an Authorization Services success is not a demonstrated no-dialog handoff.
No more unchanged trials or file-only policy expansion. Separate caller-signing
and standard-dialog variants are unadopted; current adapter stays disabled and
all independent child/final-wait/capture/closure obligations remain.

## Current caller route stopped; authorization delta unadopted — 2026-10-11

[Finite eligibility decision and proposed scope](C1_CALLER_ELIGIBILITY_STOP_2026-10-11.md):
STOP before acquisition on the unchanged caller/AE pair. A prospective own-caller
debugger entitlement/standard authorization plan must establish target eligibility
and actual signing/service applicability first. The fresh selected AE file has no
returned entitlement payload; adding caller rights alone is not a confirmed remedy.
No more generic build/signature/acquisition trials; no AE/system security changes.
Reopen only on concrete eligibility evidence or an explicitly reviewed scope delta.
Direct-child lifecycle and independent final-wait/normal closure gates remain;
runtime/profile/approval unchanged, C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

## Native caller prepared; acquisition remains unadmitted — 2026-10-11

[Bounded implementation](C1_NATIVE_TASK_CONTROL_PREPARATION_2026-10-11.md) closes
the missing native source/binary artifact as offline preparation. Next gate is a
concrete caller eligibility/service route under unchanged security and an actual
exclusive direct-child lifecycle adapter; no switch enables the current executable.
Task identity must remain separate from independent target/backend terminal and
final-wait evidence. Stop this candidate if a concrete admission route cannot be
established; do not repeat generic rights trials or reopen broad retention analysis.
Normal-success/capture/quit criteria remain intact; CLOSURE_UNKNOWN reports failure.
No existing live adapter/profile changed; preflight still refuses with nine blockers.
DP07 PARTIAL/DP08 NOT_RUN; AE_allowed=false/runtime_allowed=false; episode unconsumed.

## Task-control candidate — actual caller artifact next — 2026-10-11

[Finite acquisition contract](C1_TASK_CONTROL_CONTRACT_2026-10-11.md) is design
preparation only. Next artifact: exact native supervisor/signing/entitlements,
unchanged-security eligibility/service scope, direct-child pre-attach binding and
owned-right failure cleanup, plus independent terminal/resource closure design.
Do not repeat the historical observer-helper query, reuse its PID/birth guard as
exclusive-child proof, or reopen broad kernel retention analysis. Stop this
candidate if concrete eligibility/service/identity premises remain unavailable.
CLOSURE_UNKNOWN already reports exceptional failure; it does not admit launch or
replace normal-success closure. Existing disposition approval is unconsumed and
need not be requested again for its same scope. New concrete authorization
interactions, if actually required, must be resolved separately. No live adapter,
profile adoption or task-port call is enabled by this document.
STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY remains; AE_allowed=false/runtime_allowed=false.

## Retention route closed; alternative contract only — 2026-10-11

[Reviewed correction and stop](C1_SELECTED_WAIT_HANDBACK_2026-10-11.md#review-correction-and-finite-closure--2026-10-11):
STOP_NO_NEW_SPANNING_RETENTION_EDGE; STOP_BEFORE_CONTINUOUS_CHILD_RETENTION and
STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY remain. Do not expand nearby notification
calls as a retention proof without a concrete spanning-owner connection.
The smallest proposed alternative artifact is a supervisor-owned task-control-right
acquisition/identity/failure/resource-disposition contract, combined with an
independently admitted terminal-status/final-reaping evidence path. This is design
preparation only: no acquisition API/operational capability or revised closure
scope has been established/adopted. Backend status/dead-name alone must not replace
existing closure acceptance. Live adapters stay disabled; profile v2 unchanged,
AE_allowed=false/runtime_allowed=false; disposable episode unconsumed.

## Selected wait witness — finite retention stop — 2026-10-11

[Completed bounded pass](C1_SELECTED_WAIT_HANDBACK_2026-10-11.md) adds a positive
conditional hand-back and local cleanup-bypass witness. It does not establish
continuous child retention or same-original-parent identity across saved-PID lookup.
STOP_BEFORE_CONTINUOUS_CHILD_RETENTION and STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY
remain. Do not automatically expand detach/tracer-death/competing-reaper routes,
repeat attach fixtures, relax ECHILD, or interpret endpoint PID equality as a
spanning owner. Reopen only with a concrete new bounded continuity/callee-effect
witness or a permitted identity-bound alternative; no such candidate is admitted
by this block. Controller/live adapters and profile v2 unchanged; disposable
episode unconsumed. DP07 PARTIAL/DP08 NOT_RUN, C1 PARTIAL/C2 NOT_RUN; AE_allowed=false.

## Installed attach entry attributed — next retention contract — 2026-10-11

[Finite installed-byte pass](C1_INSTALLED_ATTACH_ROUTE_2026-10-11.md) supersedes
the missing-handler-attribution frontier only. Selected request14 saves the old
parent PID and conditionally replaces the parent/list relationship.
STOP_BEFORE_CONTINUOUS_CHILD_RETENTION; do not infer generation protection from numeric PID,
list membership or a counter. Any next bounded continuation must identify a concrete
installed terminal-status/reap edge that prevents final disposal before original-
parent final wait. No automatic wider kernel expansion or repeated fixture.
STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY remains; ECHILD/controller/live adapters
unchanged, v2 not adopted, episode unconsumed. DP07 PARTIAL/DP08 NOT_RUN;
C1 PARTIAL/C2 NOT_RUN; no runtime admission or direct AE D/C.

## Original-parent hand-back — finite analysis stopped — 2026-10-11

[Backend roles and first missing contract](C1_ORIGINAL_PARENT_HANDBACK_2026-10-11.md):
prefer kqueue callback, fall back to waitpid callback; both have waitpid import
calls. Published hand-back branch is a candidate, not installed correspondence.
STOP_BEFORE_INSTALLED_ORIGINAL_PARENT_RETENTION. Reopen option2 only with an
installed-attributed original-parent retention/hand-back contract, or choose a
concrete permitted identity-bound alternative. Do not repeat symbol lookup or
attach fixtures, relabel ECHILD expected, assume backend death returns ownership,
or interpret backend status as supervisor final reap. Controller/live adapters
remain unchanged/disabled. DP07 PARTIAL/DP08 NOT_RUN, profile v2 not adopted,
approved episode unconsumed; C1 PARTIAL/C2 NOT_RUN.

## Disposable supervisor — offline core complete, DP07 partial — 2026-10-11

[Implemented model boundary](C1_DISPOSABLE_CONTROLLER_2026-10-11.md): state/resource
ledger, serialized command owner, irreversible attempts and refusal tests are
implemented. Next finite gate: selected launcher/backend parent and wait ownership
across attach/teardown, or a concrete permitted identity-bound action mechanism.
STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY; do not recover authority from PID/birth
checks, repeat a generic fixture or expand kernel trees. No real adapter may be
attached merely by changing profile labels. Actual OS/LLDB/clock/phase-cap/capture/
restoration/shutdown integration remains NOT_IMPLEMENTED; DP08 NOT_RUN. Profile v2
not adopted; approved episode unconsumed. AE_allowed=false/runtime_allowed=false;
C1 PARTIAL/C2 NOT_RUN; full ownership/writer/generation requirements retained.

## Practical disposable reader profile v2 — next offline implementation — 2026-10-11

[Proposed delta and acceptance](C1_DISPOSABLE_PROFILE_V2_2026-10-11.md): DP01–DP03/
DP06 replace advance service-footprint/continuous-stop proof with role allowance
and explicit assumptions for a conditional sample; not adopted or runtime-admitted.
DP04 preserves existing approved disposable consequences; DP05 preserves actual
raw install/restore. DP07 prepares one dedicated launcher with separate pipe RELEASE
and Continue, implemented owned-child identity/disposition, sleep-inclusive deadlines
and targeted offline checks. DP08 actual AE episode needs adopted delta plus reviewed
launcher/adapter/pins and successful prelaunch prerequisites. No second generic
fixture, automatic target run or broad kernel/tree analysis. C1 PARTIAL/C2 NOT_RUN;
AE_allowed=false; runtime_allowed=false; authority unconsumed. Full writer/member/
ownership/generation requirements stay open.

## Registration refusal — finite stop before observer admission — 2026-10-11

[Five-step file-only result](C1_REGISTRATION_REFUSAL_2026-10-11.md): normal
pre-update refusal is conditional; global no-side-effect/normal-completion closure
is not established. Success0 requires separate selected-mask coverage. Stop before
implementation, fixture or AE trial; do not expand kernel wait/lifetime/policy
call trees or repeat similar tests. Reopen only for concrete applicable endpoint/
guard and completion/rights/routing disposition evidence, or an explicit operational
contract change. Existing disposable authorization remains unconsumed; no duplicate
approval requested. AE_allowed=false; runtime_allowed=false; C1 PARTIAL/C2 NOT_RUN;
hot registration BLOCKED; main startup-writer/D/C/lifetime obligations retained.

## Self-process continuity — finite stop and next decision — 2026-10-11

[Reconciliation](C1_SELF_PROCESS_CONTINUITY_DECISION_2026-10-11.md): stop deriving
guaranteed lookup success from self-process intent. No automatic lifetime-mutator
expansion, similar fixture or trial. Recommended next design review: distinguish
ordinary refusal from fatal guards, waits and partial routing changes; establish
permissible ownership/routing closure without assuming all failures return normally.
This recommendation does not amend the failure profile or admit implementation.
Existing endpoint/provider/delivery/reply/restoration/closure gates stay open.
AE_allowed=false; runtime_allowed=false; approval unconsumed; C1 PARTIAL/C2 NOT_RUN;
hot registration BLOCKED; main writer/D/C/lifetime obligations retained.

## Callback ABI — finite target-validation boundary — 2026-10-11

[File-only result](C1_CALLBACK_ABI_TARGET_FRONTIER_2026-10-11.md) establishes
conditional scalar passage and reaches the target-identity validation boundary.
Do not infer resolution from self-thread intent, cast the unmatched public identity
encoding, or expand every policy. Any further analysis needs a bounded success/
lifetime invariant for this dispatcher-produced identity or an explicitly
conditional downstream claim. Actual AE resolution, provider applicability,
registered set and whole-operation permission remain UNKNOWN; observer delivery/
reply/restoration/closure remains unadmitted. AE_allowed=false;
runtime_allowed=false; disposable approval unconsumed. C1 PARTIAL/C2 NOT_RUN;
hot registration BLOCKED; main startup-writer/D/C/lifetime obligations retained.

## Preboot provider arguments — next bounded decision — 2026-10-11

[File-only result](C1_PREBOOT_POLICY_PROVIDERS_2026-10-11.md) closes the
prior concrete-provider frontier with a separate arm64e Preboot artifact,
registration arguments and conditional file targets. Historical x86_64
collection rejection remains valid. Stop at the applicable registered set and
selected callback input/result: a subsequent bounded proof must address one
concrete callback and its actual request inputs, with provider applicability.
No automatic all-policy expansion or registration trial. Observer message/reply,
restoration and closure remain independent gates. AE_allowed=false;
runtime_allowed=false; disposable approval unconsumed. C1 PARTIAL/C2 NOT_RUN;
hot registration BLOCKED; D/C and writer/lifetime obligations unchanged.

## Policy-table roots — finite provider boundary — 2026-10-11

[File-only result](C1_POLICY_TABLE_ROOTS_2026-10-11.md) identifies the two
registration publication mechanisms. Stop at concrete provider arguments:
the checked local collections are x86_64, not applicable arm64e providers.
Reopen only for an applicable provider artifact plus its actual registration
caller/table/slot fixup; no automatic broad policy scan or registration trial.
AE_allowed=false; eligibility and observer lifecycle remain open. C1 PARTIAL,
C2 NOT_RUN; startup-writer/lifetime goals unchanged.

## Installed exception-registration route — finite boundary — 2026-10-11

[File-only result](C1_INSTALLED_EXCEPTION_POLICY_2026-10-11.md) establishes the
MIG3615 route despite missing symbols. Permission remains UNKNOWN at endpoint
policy, applicable indirect callbacks and effective AE inputs. Stop before
registration/arming; no automatic collector implementation or broad policy audit.
Reopen for a concrete bounded callback/input attribution artifact; otherwise
retain AE_allowed=false. C1 PARTIAL/C2 NOT_RUN; writer/lifetime goals unchanged.

## Sole-owner Mach exception candidate — API feasibility — 2026-10-11

[Bounded candidate review](C1_MACH_SOLE_OWNER_FEASIBILITY_2026-10-11.md): local SDK
PASS: 14 compile-only type/count/size assertions; no executable or Mach operation.
Owned AEGP self-thread handler swap is an API-level access hypothesis requiring
no pre-capture task-right export. AE success, message/reply ownership, global trap
safety and race-safe routing closure remain unestablished. API_FEASIBLE_CANDIDATE_NOT_ADMITTED;
STOP_BEFORE_LIVE_RIGHTS_DELIVERY_AND_REPLY_LIFECYCLE. Prior RSP profile remains stopped.
No collector implementation, fixture, AE/debugger launch or installation; approval
unconsumed. C1 PARTIAL/C2 NOT_RUN; D/C/generation/startup-writer bridge unchanged.
Next consultation: bound self-thread routing, MIG reply ownership and restoration
before any implementation, without repeating prior guarded capability transfers.

## Stopped publication to register read — finite profile stop — 2026-10-11

[Installed ordering review](C1_RSP_PUBLICATION_READ_2026-10-11.md): PASS: 18 new +
8 context bodies /5072 words, 2 constant tables/72 bytes, 15 selected words,
7 conditional targets and 20 direct edges. When enabled, notification ACK checks cleared event bits;
it does not guard the interval through q0 completion. The exception thread can return to
Receive; a later stopped bundle can invalidate the cache without a new stop-count.
This is a structural gap, not an observed race/stale capture. Single-client RSP
sequencing does not establish the required spanning guard:
STOP_CURRENT_SINGLE_CLIENT_ALL_STOP_CAPTURE_PROFILE. No client/backend/gate
implementation or AE/debugger/fixture run; disposable approval unconsumed.
C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED; direct D/C/generation/writer
identity unchanged. Reopen only for a distinct concrete serialization mechanism
or an explicitly narrower conditional claim; no further equivalent fixture.

## Pending exception and NEON cache — finite stop — 2026-10-11

[Installed bounded review](C1_PENDING_EXCEPTION_NEON_2026-10-11.md): PASS 10 new +
8 reused functions /1876 instruction words, 17 fixed words, 5 branch targets,
8 direct calls and 4 compile-only SDK assertions. Reply send and queue reset are
separate; bundle handling can internally resume before a client Continue. A recognized
breakpoint conditionally forces ShouldStop=true, but interrupt auto-resume can override.
The q0 getter releases thread-list locking and may use a cached state; selected unanswered
exception/current cache-epoch serialization remains UNKNOWN. This does not demonstrate
stale capture or release of our reader. STOP_AT_PENDING_EXCEPTION_AND_CACHE_EPOCH_SERIALIZATION.
No client/gate integration or AE/debugger/fixture run; approval unconsumed. C1 PARTIAL,
C2 NOT_RUN, hot registration BLOCKED; direct D/C/generation/writer identity unchanged.
Reopen only for a concrete sequencing/serialization mechanism and explicit service/closure
profile, without another equivalent fixture or automatic all-mutator/kernel expansion.

## Next boundary after the reserve summary — 2026-10-11

[Reserve continuation](C1_BUILDER_RESERVE_2026-10-11.md) closes the local helper
conditionally. Preserve the actual service/failure footprint; do not turn it into
all-failure resume or fresh-register acceptance. Stop further helper expansion.
Next bounded decision: whether the concrete RSP profile establishes reader-stop
freshness through provider metadata work and permissible closure. No client/gate
integration or AE run until that boundary and remaining service gates are admitted.

## Builder failure/unwind delta — finite stop reached — 2026-10-11

[File-only delta](C1_BUILDER_FAILURE_DELTA_2026-10-11.md): three new helper bodies
PASS: 3 functions / 175 words; 12 reused context bodies rechecked. PASS: 15 unwind scopes,
4 DWARF FDE/CIE joins, 3 cleanup-only LSDA tables and 4 selected callsite joins.
INIT/new REFRESH call rows have no landing pad; legacy REFRESH has object cleanup.
None supplies an established fallback task-resume guarantee. Local constructor calls
mandatory capacity helper `0x241717b98`; it was not automatically expanded.
STOP_AT_BUILDER_RESERVE_CALLEE; local failure summary PARTIAL, service admission BLOCKED.
AE/debugger NOT_RUN; approval unconsumed; C1 PARTIAL/C2 NOT_RUN; D/C/generation and
startup-writer correspondence unchanged. No further fixture or attach under this profile.


## Installed Dyld methods and suspend/resume fallback identified — 2026-10-11

[File-only method review](C1_DYLD_METHOD_SCOPE_2026-10-11.md): installed `_DYProcess`
class and both selected own IMPs identified. Init takes a task-port reference and
immediately creates a snapshot; its returned receiver supplies the next message.
PASS26 bounded ranges /2965 instruction words, 80 distinct v5 pointer records,
9 fixed-word/7 branch/9 direct-call/11 service-import checks. SDK compile-only
checks correct the fallback predicates to timestamp/compact-info size, not image count.
The fallback includes task_suspend/task_resume for a foreign task and thread
suspend/resume for self. Normal cleanup does not prove all-error restoration.
STOP_AT_SNAPSHOT_FALLBACK_EFFECTS; transitive service summary PARTIAL_NOT_ADMITTED.
AE/debugger NOT_RUN; approval unconsumed; C1 PARTIAL/C2 NOT_RUN; direct D/C,
ownership/generation and startup-writer correspondence unchanged. Next: finite
fallback builder/cleanup and service-role decision, not another attach fixture.

## Installed providers and raw patch verifier identified — 2026-10-11

[File-only provider/patch review](C1_RSP_PROVIDER_PATCH_2026-10-11.md): both dyld API
families can forward from installed libdyld into Dyld.framework. PASS10 cache v5
chain entries and36 bounded ranges /2102 instruction words. Internal raw trap/restore
comparisons and distinct success-log sites identified; generic OK remains insufficient.
Framework method/service scope and protection/cache/causal runtime receipts remain open.
SERVICE_PROFILE_PROPOSED_NOT_ADMITTED; AE/debugger NOT_RUN; approval unconsumed.
C1 PARTIAL/C2 NOT_RUN; direct D/C and startup-writer correspondence unchanged.

## RSP service scope separated; dyld boundary remains open — 2026-10-11

[Bounded service review](C1_RSP_SERVICE_PROFILE_2026-10-11.md):31 installed extracts /
2871 instruction words rechecked. Notifier cold lookup conditionally invokes named dyld snapshot
families; warm cache is server-global. Unexpected notifier stop has count-driven reads
before client rejection. Memory responses can remove traps from the returned buffer;
responses on that route cannot certify raw patch bytes. FP/NEON service allowance proposed,
not admitted. STOP_AT_DYLD_SERVICE_BOUNDARY; no client/AE/debugger run. Approval
unconsumed; C1 PARTIAL/C2 NOT_RUN; direct D/C/writer correspondence unchanged.

## Minimal RSP candidate reviewed and stopped — 2026-10-11

[Five-point file review](C1_MINIMAL_RSP_DECISION_2026-10-11.md): installed debugserver
stop reply calls ReadStackMemory(limit2) and a conditional dyld helper. q0-related
VFP acquisition requests up to528-byte state capacity; cache may skip it. PASS10
raw branch/4 constant checks and13 retained extract hashes. Required first-stop,
service/resume/closure scope remains open: STOP_CURRENT_MINIMAL_RSP_READER_PROFILE.
No RSP client, fixture, AE or debugger run. Approval unconsumed; C1 PARTIAL/C2 NOT_RUN.

## Disposable service route stopped; parent RELEASE channel prepared — 2026-10-11

[Current bounded block](C1_DISPOSABLE_PREPARATION_2026-10-11.md): parent one-shot
read-only-inherited pipe transport implemented; offline preflight verifies fresh
candidate/ancestry/backend/host file hashes and refuses live operations. PASS10
preparation +4 typed-call regression methods. Eight service/closure obligations remain
unclosed; STOP_BEFORE_AE_SERVICE_ENVELOPE. No executable AE launcher or new debugger
trial. Approval unconsumed, AE NOT_RUN; C1 PARTIAL, C2 NOT_RUN; direct D/C unchanged.
Earlier dated proposal/STOP descriptions below are historical under their stated scope.

## RELEASE candidate built; fresh ancestry verified — 2026-10-11

[Fresh candidate](C1_RELEASE_CANDIDATE_2026-10-11.md): all17 offline builder checks PASS;
new guarded12-record ancestry PASS file-only, anchor FP S+0x370. Positive argument
transfer identifies Match among3 BLR sites; 4 decoder methods, 26 corrupted frame/
anchor cases and historical exact-hash compatibility checked. One-session failure
approval unconsumed. Actual AE launcher/channel ownership and backend service/observer
admission remain open; AE NOT_RUN, C1 PARTIAL, C2 NOT_RUN; no direct D/C sample.


## Independent RELEASE implemented; one-session disposition approved — 2026-10-11

[IR01–IR07](C1_INDEPENDENT_RELEASE_2026-10-11.md): stop return alone cannot authorize
Match; exact producer-bound EOF-terminated pipe RELEASE and dedicated guarded refusal.
PASS 12 native gate modes, 19 pipe paths, ASan/UBSan, 4 inherited-pipe processes and
launcher/snapshot regressions. Fresh configured plugin/ancestry PENDING.
User accepted disposable failure consequences for one owned blank AE episode;
unconsumed. AE/service/channel admission remains BLOCKED; AE NOT_RUN, C1 PARTIAL.


## One disposable observation episode proposed — 2026-10-11

[DS01–DS10 proposal](C1_DISPOSABLE_SESSION_PROPOSAL_2026-10-11.md) prepared for explicit
user decision: accept backend kill/detach/resume and identity-bound failure termination
only in one fresh verified blank owned session. NOT APPROVED / NOT IMPLEMENTED.
Existing backend STOP and all AE/runtime flags remain false. Independent RELEASE,
fresh candidate/ancestry and bounded service envelope still required after approval.
Docs/spec review PASS; AE NOT_RUN; C1 PARTIAL; C2 NOT_RUN; no new D/C observation.


## Exact debugserver preservation profile stopped — 2026-10-11

PASS file-only arm64e policy/default/disconnect inspection and retained policy0/OK logs.
Running transport loss: policy0 calls Kill; policy1 calls Detach, whose route requests
resume. Stopped/policy0 whole teardown and full initial-attach preservation UNKNOWN.
STOP_CURRENT_DEBUGSERVER_PRESERVATION_PROFILE under current no-kill/no-live-detach
requirements. No repeated attach or plugin-gate integration. [DP01–DP06](C1_DEBUGSERVER_PRESERVATION_2026-10-11.md).
Next: one concrete alternative with permissible failure disposition; RELEASE alone
is insufficient. AE NOT_RUN/NOT_ADMITTED; C1 PARTIAL; C2 NOT_RUN; direct D/C unchanged.


## Async READY attach candidate stopped — 2026-10-11

PASS installed async-selector/API-route inspection: synchronous Destroy block bypassed.
Backend attach calls SetDetachOnError without checking its result; failure disposition
and attach-completion service effects remain unestablished. STOP_CURRENT_ASYNC_READY_ATTACH_PROFILE.
Independent RELEASE now explicitly uses producer-owned activation and dedicated refusal
cleanup; DESIGN_ONLY. [AA01–AA05](C1_ASYNC_READY_ATTACH_2026-10-11.md).
AE NOT_RUN/NOT_ADMITTED; C1 PARTIAL; C2 NOT_RUN; no new D/C/writer witness.


## READY attach route stopped — 2026-10-11

Installed arm64 Target::Attach has a synchronous unexpected-state branch calling
Process::Destroy(false) before API return; external SB retention does not prevent it.
PASS bounded file/opcode/SHA inspection; failure preservation BLOCKED. Independent
controller RELEASE specified, DESIGN_ONLY; stop return is not authorization.
STOP_CURRENT_SYNCHRONOUS_READY_ATTACH_ROUTE; async profile unreviewed. No further
similar attach test or kernel-proof expansion. AE NOT_RUN/NOT_ADMITTED, C1 PARTIAL,
C2 NOT_RUN; D/C and startup-writer identity unchanged.
[RA01–RA05](C1_READY_ATTACH_DECISION_2026-10-11.md).


## Installed Apple diagnostics partially available — 2026-10-11

PASS exact-file diagnostic/category/option inspection and no-target command acceptance.
Installed Apple2103 has site ID,StopID,step-over and auto-resume formats. Full API/plan/
resume/public-event causal joins NOT_ESTABLISHED; target emission NOT_RUN. Narrow
logging profile prepared; no whole-LLVM/generic packet-only expansion. Alternate
candidate: normal own startup→natural READY→attach only there; attach behavior and
supervisor/quit gates remain NOT_ADMITTED. [DA01–DA06](C1_LLDB_DIAGNOSTICS_2026-10-11.md).
C1 PARTIAL; no new D/C or generation witness; C2 NOT_RUN; late registration BLOCKED.


## Startup ledger extracted; causal gap stopped — 2026-10-11

PASS existing exec-entry→READY ordered extraction:12 installation episodes/6 addresses,
7 c+5 steps; later selected-site episode excluded. Responsible API/plan/site roles
remain UNKNOWN because retained logs lack causal IDs; image-list text malformed.
STOP_RETAINED_LEDGER_ATTRIBUTION: no repeat fixture or endless same-log analysis.
Preserved-owner channel specified; stopped state cannot be inferred from retained SB
objects. [CL01–CL08](C1_STARTUP_CAUSAL_LEDGER_2026-10-11.md). Next: pure supervised channel
and exact missing-diagnostic availability. AE NOT_RUN/NOT_ADMITTED; C1 PARTIAL;
C2 NOT_RUN; late registration BLOCKED; no new D/C or startup-generation witness.


## AE launcher/service specification prepared — 2026-10-11

PASS source-bound episode/access/failure-handoff specification; exact AE25.6.0.101
and retained LLDB files rechecked. Journal exposes13 Z0,9 c,5 internal step occurrences;
three controller Continues must be distinguished from backend transitions. Collector
264 capture bytes imply480 planned anchor/frame full-path requests, not all service
traffic. Existing fixture sleep/closure cannot be reused as AE handoff/quit.
[LE01–LE08](C1_AE_LAUNCHER_ENVELOPE_2026-10-11.md). Next: bounded service-role attribution
and controllable supervisor handoff. AE admission BLOCKED; no AE run; C1 PARTIAL,
C2 NOT_RUN; late registration BLOCKED.


## Guarded Idle integrated; fresh ancestry prepared — 2026-10-11

PASS opt-in guarded callback implementation, native own controls and exact inert build
at a22da12. Fresh file-only final-return proof and12-record/264-byte ancestry replace
historical8-record profile; two PollNames callers retained.29 focused Python methods
PASS; native/snapshot builder checks PASS. [GI01–GI10](C1_GUARDED_IDLE_2026-10-11.md).
Next: define the AE launcher/backend service envelope and failure handoff first:
startup-to-READY transitions separately from post-capture Continue, all debugger
service operations separately from264-byte collector capture, and attached normal
quit/exit behavior. Then admit collector lifetime/access and configure one episode.
No generic fixture repeat or hardware-route reopening. AE NOT_RUN/NOT_ADMITTED;
C1 PARTIAL; C2 NOT_RUN; late registration BLOCKED; startup generation UNKNOWN.


## Owned closure complete; Idle completion prepared — 2026-10-11

PASS final corrected restore/continue episode: actual backend exit/identity race handled,
normal target return/next callback/exit, debugger and collector closure; all old/new
owned PIDs independently absent. First attempt REFUSED remains retained.46 Python
methods and native Idle state tests with ASan/UBSan PASS. New whole-callback protocol
is prepared separately, NOT integrated in plugin; fresh epilogue/ancestry and actual
host/service/quit admission remain open. [IC01–IC08](C1_IDLE_COMPLETION_2026-10-11.md).
Next: integrate guarded Idle only under explicit prospective profile, build/review the
final no-call return path and fresh ancestry; finish AE service/access/normal-quit
admission before launch. No generic fixture repeat or hardware-route reopening.
AE NOT RUN/NOT ADMITTED; C1 PARTIAL; C2 NOT RUN; late registration BLOCKED.


## Restore-and-continue owned profile — 2026-10-11

One actual owned episode PASS for q0/restoration, single original-PC continuation,
RETURN→subsequent callback and normal zero exit. Overall REFUSED: debugserver had
already exited and the closure check demanded live identity; collector77180 initially preserved; later independently absent.
Target77187/backend77188 independently absent. Repair: absence-first backend closure,
PID reuse refusal and all-event budget;9 new +30 terminal +6 journal methods PASS.
Corrected candidate prepared, runtime NOT RUN. [RC01–RC08](C1_RESTORE_CONTINUE_2026-10-11.md).
Next: one corrected closure check, then
actual host callback/quit boundaries and remaining AE admission. No AE launch,
no plugin gate integration, no hardware-only restart. C1 PARTIAL; C2 NOT RUN;
late registration BLOCKED; startup-writer identity/generation UNKNOWN.


## Corrected event and restoration integration — 2026-10-11

PASS one genuine owned episode: corresponding non-restarted stopped event, full q0,
fixture-specific ancestry and online restoration before terminal closure. Exact
fixture75074/backend75075 absence confirmed.30 terminal methods +6 journal tests
PASS. [ER01–ER08](C1_EVENT_RESTORATION_2026-10-11.md). Earlier refusal unchanged.
Next: AE-specific configured artifact, mapping/binding/access/service admission and
safe host disposition; fixture Kill authority does not transfer to AE. No generic
fixture repeat. AE NOT RUN / NOT ADMITTED; C1 PARTIAL, C2 NOT RUN.


## Genuine controller integration — 2026-10-11

Separated phase gates and implemented retained-fixture launcher/identity plus exact
terminal closure on success/failure. One actual SB episode verified READY, software
activation and RELEASE, but refused stop attribution; no q0 accepted. Failure closure
confirmed target/backend absence. Later full-log restoration does not replace online
refusal. Matching-process event correction passes23 offline methods +6 journal checks;
corrected runtime NOT RUN. [TI01–TI07](C1_TERMINAL_INTEGRATION_2026-10-11.md).
Next: resolve corresponding stop-event/reason and queued-removal boundary using this
run; corrected genuine integration before AE. AE NOT RUN, C1 PARTIAL, C2 NOT RUN.


## Terminal controller implementation — 2026-10-11

Implemented one-shot controller, strict READY decoder and SB adapter for an already
admitted stopped process.17 simulated/offline controller/frame tests and6 journal
checks PASS. Actual candidate preflight: BLOCKED_BEFORE_LAUNCH; no AE installation,
launch, attach or RELEASE. [TC01–TC07](C1_TERMINAL_CONTROLLER_2026-10-11.md).
Actual launcher, configured host binding, backend service allowance and safe closure
remain open; booleans in controller tests are not runtime admission evidence.
Next: separate prospective pre-RELEASE requirements from stop/cleanup receipts,
then close the minimal genuine integration scope. C1 PARTIAL; C2 NOT RUN.

## AE software observer preparation — 2026-10-11

Prepared opt-in selected-Match terminal gate, complete native candidate and fresh
8-frame ancestry. Full offline builder14 checks, strict/ASan/UBSan gate controls,
frame/refusal regressions PASS. Normal launcher rejects the profile; candidate is
UNCONFIGURED_INERT and uninstalled. AE NOT RUN / PREPARED_NOT_ADMITTED.
[AS01–AS07, fresh candidate and remaining gates](C1_AE_SW_PREPARATION_2026-10-11.md).
Next: dedicated controller with explicit backend operation scope, same-run identity,
READY-before-site activation, fresh frames and safe disposable cleanup. Missing gate
refuses before RELEASE. C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.

## Owned terminal software observation — 2026-10-11

**PASS (owned fixture, reconciled):** direct executed 128-bit q0 load, exact
Invoke/thread attribution, raw trap installation and original restoration before
terminal Kill. Target/backend absence confirmed. Actual server slice: arm64e.
The online restoration checker read the asynchronous journal too early; preserved
full-log reconciliation closes this run, without rewriting its refusal receipt.
Corrected waiting adapter passes offline checks; its runtime is NOT RUN.
[ST01–ST07 and evidence](C1_OWNED_SW_TERMINAL_2026-10-11.md).
AE NOT RUN / NOT ADMITTED; historical HW route remains stopped. C1 PARTIAL,
late registration BLOCKED, C2 NOT RUN. Next: bounded AE-specific software observer
admission and fresh gate/ancestry preparation, before any AE capture. No repeat
owned fixture merely to restate the demonstrated q0 capability.

## Software observer backend and candidate profile — 2026-10-11

Reviewed32 exact installed-file excerpts across two slices. Confirmed on-file SW
opcode, ordinary readback substitution, lower raw-read candidate, separate VM/cache
errors and restoration comparisons. Reused12 historical service-Z0 sequences;
no new capture. Prepared an independent owned-terminal contract, **PREPARED_NOT_ADMITTED**;
raw receipt/register/identity/frame adapters remain open. Test and AE NOT RUN.
[SW01–SW07 and exact candidate boundary](C1_SW_BACKEND_PROFILE_2026-10-11.md).
HW route remains STOP_CURRENT_HW_OBSERVER_ROUTE. C1 PARTIAL; late registration
BLOCKED; C2 NOT RUN. Next: prepare one owned terminal collector with lower raw
receipts; refuse it if activation/cleanup cannot be verified, then change backend.

## Exact debugger path: stop decision — 2026-10-11

Completed the finite installed-file/log review. Historical runtime slice remains
UNKNOWN;32 excerpts from both slices verified. arm64 file trace shows hardware
failure can enter a software-patch success path, including for Z1; historical
fallback was not demonstrated. Thread-result zero and protocol restoration do
not close selected-thread coverage through resume. **STOP_CURRENT_HW_OBSERVER_ROUTE**;
RELEASE false, no repeat fixture, no AE gate integration or reader capture.
[DP01–DP05 and reviewed evidence](C1_DEBUGGER_PATH_STOP_2026-10-11.md).
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN. Future runtime work requires
separate admission of another mechanism/profile; none admitted in this block.

## Reader observer activation decision — 2026-10-11

Current LLDB observer activation is BLOCKED under the existing profile. Rechecked
installed2103 stack and historical packet/backend evidence; software Z0/internal
memory are present, four physical-readback requests refused. Selected installed
arm64 slice shows SetDBGState log reports thread result separately from conditional
task-state failure. No runtime implication from this file-only finding.
[OA01–OA06, traffic inventory, ACK contract and finite alternative](C1_ACTIVATION_DECISION_2026-10-11.md).
Next: exact installed debugger slice/enable/resume analysis, not more gate fixtures.
AE NOT RUN; C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.

## Owned Invoke gate — 2026-10-11

Implemented a fixture-only READY/RELEASE gate inside exact Invoke with immutable
72-byte anchor, thread/FP/SP and deadline recheck. Strict compile,17 native cases,
ASan/UBSan, retained Match C++ and14 Python receipt regressions PASS. New fixture
frame/call verified; prospective AE ancestry NOT REBUILT. AE/debugger NOT RUN.
[IG01–IG07, protocol limits and exact evidence](C1_INVOKE_GATE_2026-10-11.md).
C1 PARTIAL; observer NOT ADMITTED; generation/retention UNKNOWN; C2 NOT RUN.
Next: admissible hardware activation/read/attribution contract, not another gate run.

## Reader-load reference manifest — 2026-10-11

Prepared one fixed4c00-site reference manifest: q0 D/C, exact7-frame saved FP/LR
chain (112 bytes), and a proposed72-byte own Invoke anchor. Reference machine
code and offline arithmetic/refusals verified. Actual anchor/activation rendezvous
are unimplemented; physical/backend/read-admission gates remain open. No AE run.
[RL01–RL07, numeric ranges and exact remaining gates](C1_READER_LOAD_MANIFEST_2026-10-11.md).
C1 PARTIAL; observer NOT ADMITTED; generation/retention UNKNOWN; C2 NOT RUN.
Next: review exact attribution and choose an admissible PRE_CALL activation mechanism.

## Vector-owner bridge feasibility — 2026-10-11

Revalidated71 selected original words and current callback source. Candidate
C→D owning family is conditional; actual own writer binding and a natural scope
spanning publication→SDK remain UNKNOWN. The existing Match snapshot profile
cannot capture those missing facts. Selected search stopped; no repeated AE run.
[VB01–VB06 and next bounded observation-capability decision](C1_VECTOR_BRIDGE_FEASIBILITY_2026-10-11.md).
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN; AE NOT RUN in this block.

## Selected nonempty-slot dataflow — 2026-10-11

Reused and revalidated own-marker run d6bad373/Match796,status0. Bounded reader,
checker catch and wrapper analysis identifies mandatory f7b4 receiver use.
Necessary4bfc load with D!=0 is CONDITIONAL under explicit local-storage
noninterference and invalid-null-receiver/no-recovery premises, beyond the earlier
entry-only result. No direct slot/value observation; C/retention/member/writer
identity UNKNOWN. [SL01–SL07 and exact premise boundary](C1_NONEMPTY_SLOT_DATAFLOW_2026-10-11.md).
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN; AE NOT RUN in this block.
Next: bounded review of this implication, then positive writer/member identity.

## Selected own marker Match — 2026-10-10

Actual owned AE96270/run d6bad373 completed discovery and separate typed Match
of the SDK-returned own marker key796: status0, expected run-specific identity,
complete37/3340 PRE/POST and3 bindings validate. Conditional indexed-reader entry
is DERIVED for that selected key under explicit execution/applicability premises.
Own session normally closed, exact bundles retained, other plugins unchanged.
[SM01–SM09, source/bundle/runtime identities and remaining frontier](C1_SELECTED_MARKER_MATCH_2026-10-10.md).
C1 PARTIAL; retention/member continuity/startup writer identity UNKNOWN; late
append BLOCKED; C2 NOT RUN. Next: bounded successful-output→selected slot-load
analysis, then the smallest positive writer/member identity witness.

## Opt-in Match PRE/POST integration — 2026-10-10

Implemented and exercised bounded PRE/typed-Match/POST in owned AE93088/run90746d0.
All37 ranges/3340 bytes and three runtime bindings validate against unchanged
receipts with the corrected phase-aware decoder. Selected key703/status0 is
CINEMA4D Effect; own marker796 remains separate. Conditional necessary reader
entry is DERIVED under explicit CFG/applicability premises; retention and own
startup-writer identity remain UNKNOWN. Own session normally closed and exact
bundles retained; other plugins unchanged. [SI01–SI09 and exact Evidence](C1_MATCH_SNAPSHOT_INTEGRATION_2026-10-10.md).
C1 PARTIAL; late append BLOCKED; C2 NOT RUN. Next: bounded selection of the
SDK-returned own key, then a positive writer/member identity witness.

## Exact Match manifest review — 2026-10-10

Fresh file verification covers all36 original ranges. Shared personality reference
resolves to GOTcd578: chained import __gxx_personality_v0/libc++.1, ordinal35.
Generator now includes the one8-byte slot:37 ranges/3340 bytes, with unchanged
original36 rows. Eleven focused tests PASS. Astra supports only the bounded
conditional entry implication; no further action/type decoding is required under
its stated premises. Actual live
binding and action/type interpretation remain unverified; no AE run/integration.
[Exact rows, outgoing edges and assumptions](C1_MATCH_MANIFEST_REVIEW_2026-10-10.md).
C1 PARTIAL; necessary runtime entry UNKNOWN; late append BLOCKED; C2 NOT RUN.

## Match snapshot preparation — 2026-10-10

Exact FLT export flags0/f674 and absence of variant commands verified. Prepared
36 ranges/3332 bytes and bounded self-copy utility. Clean source14a41c1 passed
native ASan/UBSan copy/change/8 refusals and11 Python tests. Dyld disk1387 recorded;
loaded identity/correspondence UNKNOWN. AE integration NOT IMPLEMENTED.
[SP01–SP10 and next integration](C1_MATCH_SNAPSHOT_PREPARATION_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN.

## Exact Match import slot — 2026-10-10

Pinned stub98c40 loads slotb4500. Raw chain traversal establishes format6 bind,
import160 → FLT_InqPFInfo/library18, consistent with the indirect table and
independent dyld_info output. Runtime target/later-writer interval remains UNKNOWN.
[BS01–BS07 and bounded extract](C1_MATCH_IMPORT_SLOT_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN.

## Selected Match control-flow frontier — 2026-10-10

File-only analysis confirms the selected ordinary Match → checker → indexed
reader route. Local catch covers GetInstance/reader; the complete GetInstance
leaf has no calls. Actual necessary entry still requires same-run loaded bytes,
bindings and applicability premises. Reader entry does not prove retain.
[CF01–CF08 and finite next packet](C1_MATCH_CONTROL_FLOW_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN in this block.

## Bounded provider lease — 2026-10-10

Actual AE run passed NOLOAD provider lease, loaded UUID/range and captured
Match key703 → CINEMA 4D Effect. Suite/lease cleanup, ordinary quit and exact
own installation retirement passed. Downstream FLT execution remains UNKNOWN.
[LP01–LP08 and premises](C1_PROVIDER_LEASE_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

## Strict Match decoder and actual receipt — 2026-10-10

One owned AE run passed genuine Next key703 → captured typed Match → paired
result, plus three own-marker samples key796/count787. These selections are
separate. Normal quit and exact own installation retirement passed.
[ML01–ML08 and exact limits](C1_RECORDED_MATCH_LIVE_2026-10-10.md).
Loaded UUID/continuity and private reader/lifetime remain UNKNOWN.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

## Captured typed Match receipt — 2026-10-10

Implemented one finite captured-pointer Match journal; exact own binary uses the
recorded local in its indirect call. Offline native/build and33 Python checks
passed. Live new receipt/decoder and loaded UUID/continuity remain unverified.
[RM01–RM06 and exact scope](C1_RECORDED_MATCH_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN.

## Historical suite attribution reuse — 2026-10-10

Original same-run Next/Match values reconcile with dladdr receipts and pinned
AEGPDriver entries. Loaded UUID/generation and per-call pointer provenance were
not recorded; downstream FLT execution remains UNKNOWN. No new AE run.
[SA01–SA08 and exact limits](C1_SUITE_ATTRIBUTION_REUSE_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

## Selected SDK callback: stop decision — 2026-10-10

Finished the promised bounded callback/handoff search. Do not expand to every
mutator or inject a pin. Next reassess admitted observation for separate natural
writer/publication and genuine SDK reader receipts; partial receipts do not close
the continuity gap. Existing observer gates remain open; allocator deferred.
[Scope and six-step outcome](C1_CALLBACK_SCOPE_DECISION_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Natural owner overlap frontier — 2026-10-10

Completed bounded natural-owner scope check. Do not use AddEffect internal copy
as a post-writer pin. Next examine the existing map contribution and its bounded
lifecycle interval to the genuine SDK lookup; preserve generation, member identity
and descriptor-state obligations separately. Allocator remains deferred.
[OO01–OO12 and limits](C1_OWNER_OVERLAP_FRONTIER_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Writer input → indexed reader — 2026-10-10

Current target supersedes allocator-first capture: completed writer owner → owning
vector publication → genuine SDK-driven indexed acquisition. Next close selected
owner binding and the bounded publication/lookup mutation interval; construction
history and own-module identity remain separate. No AE observer admission yet.
[WR01–WR12 and limits](C1_WRITER_READER_CAPTURE_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Enclosing construction capture preparation — 2026-10-10

Completed bounded caller/frame mapping. Next: close the selected allocator
return/pairing and relevant reentry contract before advancing the capture schedule.
Seven skipped intervals, physical state and internal-operation admission remain open.
[EC01–EC06 and limits](C1_ENCLOSING_CAPTURE_SPEC_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Distinct sites / pinned outer continuation — 2026-10-10

Completed the requested distinct-site, logically pinned-RA, blind child-outcome
control and previous runtime regression. Next: map one actual construction→writer
episode to exact call/continuation sites and explicit refusal gaps; retain physical
debug-state and internal-operation admission gates. [PO01–PO12](C1_PINNED_OUTER_CONTROL_2026-10-10.md).
C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Owned two-slot retargeting control — 2026-10-10

Completed owned normal/reentry/planned-unwind controls, two logical hardware
slots, worker-progress and receipt checks. Next: distinct-site/unplanned-unwind
control and explicit construction-window schedule. Physical state and internal
debugger-operation admission are separate unresolved gates before Adobe transfer.
[RT01–RT12](C1_RETARGET_CONTROL_2026-10-10.md). C1 PARTIAL; ordinary append BLOCKED;
C2 NOT RUN. No release, install or AE validation claim.

## Finite construction capture windows — 2026-10-10

Eighteen local windows have exact conditional instruction counts; three AddEffect
alternatives and first unresolved PiPL target8d300 are separated. Full skipped
interval contracts and revised observer admission remain open.
[NW01–NW12 and limits](C1_NUMERIC_CAPTURE_WINDOWS_2026-10-10.md).
File-only; C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Writer-input construction candidates — 2026-10-10

Fresh FiltSetup and Notify construction branches now bind candidate managed D
and owning C to local writer argument transfers. The actual AE episode and
intervening call effects remain UNKNOWN. [IC01–IC12 and limits](C1_INPUT_OWNER_CONSTRUCTION_2026-10-10.md).
File-only; C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Vector-owner lifetime frontier — 2026-10-10

Concrete vector slot replacement, missing-instance pop/replacement and registry
teardown routes identified; successful relocation has a conditional pair-move
route. Actual incoming control ownership and uninterrupted writer→SDK-reader
survival remain UNKNOWN. [VO01–VO12 and exact coverage](C1_VECTOR_OWNER_LIFETIME_2026-10-10.md).
File-only; C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Conditional normal completion bridge — 2026-10-10

Fast append and normal writer operations now join the selected indexed reader
through the same slot/owner pair, under explicit state/lifetime premises.
Descriptor index is zero-based; reader input is one-based. Duplicate name-map
replacement and the reader's B.HI boundary are retained, not generalized away.
[NC01–NC10, 950 verified words and exact limits](C1_NORMAL_COMPLETION_BRIDGE_2026-10-10.md).
Live writer→acquired Effect Suite remains NOT RUN; exceptional compensation
UNKNOWN. C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Cached pthread targets and footprint — 2026-10-10

Three libc++ authenticated slots match original cached pthread exports. Captured
28 bounded bodies/1408 words, plus constructor and direct owner ledgers. Named
external primitive frontier remains; no contract-only memory frame guarantee.
Full null preservation UNKNOWN; bindings and object validity in AE NOT RUN.
[PF01–PF18 and exact limits](C1_PTHREAD_FOOTPRINT_2026-10-10.md).
C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN.

## Installed cache unlock backend — 2026-10-10

Original cache image and five libc++ function windows are pinned; 71 instruction
words independently verified. Incoming x19 is saved, then replaced by the mutex
receiver; direct writes are frame/receiver fields. Pthread target closure,
valid receiver separation and prior alias escape remain UNKNOWN.
[UC01–UC14 and exact limits](C1_UNLOCK_CACHE_BACKEND_2026-10-10.md).
File-only; AE NOT RUN; C1 PARTIAL/ordinary append BLOCKED/C2 NOT RUN.

## Null-preservation footprint ledger — 2026-10-10

First explicit lookup-owner address, direct output uses and SP store ranges
captured. Ordinary flag/version getters are leaves; flags-zero Enforce path
has only the version getter. Full null preservation remains UNKNOWN at
transitive access/escape boundaries, notably post-zero Unlock4f50.
[NP01–NP14 and exact limits](C1_NULL_PRESERVATION_2026-10-10.md).
File-only; AE NOT RUN; C1 PARTIAL/ordinary append BLOCKED/C2 NOT RUN.


## Lookup owner and empty release — 2026-10-10

Cleanup8cbbc destroys the earlier FindFilterPtr output, whereas RegisterNewFilter
receives AddEffect's incoming owner. Successful lookup miss writes two zeros;
zero-control destructor branch excludes both callbacks. Preservation through
intervening calls/unwind remains UNKNOWN; no global rollback conclusion.
[W1–W7 and bounded checks](C1_LOOKUP_OWNER_CLEANUP_2026-10-10.md).
File-only; AE NOT RUN; C1 PARTIAL/ordinary append BLOCKED/C2 NOT RUN.


## Conditional allocator failure route — 2026-10-10

Pinned files establish ordinary getter binding and a conditional malloc NULL →
std::bad_alloc branch. AddEffect LSDA selects cleanup8cbbc: shared_ptr release
then resume. Virtual disposal/system unlock/enclosing handler remain UNKNOWN;
postfailure genuine SDK visibility is not established.
[FW01–FW08 and evidence](C1_ALLOCATOR_FAILURE_WITNESS_2026-10-10.md).
File-only; AE NOT RUN; C1 PARTIAL/ordinary append BLOCKED/C2 NOT RUN.


## First post-insertion exception edge — 2026-10-10

Pinned FLT LSDA maps postinsert50a8/511c to cleanup51e8. Local cleanup releases
ScopedLock and resumes the exception, with no local vector rollback. Effective
throwing target, allocator failure and transitive Unlock/caller compensation
remain UNKNOWN; no postfailure reader reachability is claimed.
[PF01–PF08 and exact failure-edge evidence](C1_PUBLICATION_FAILURE_EDGE_2026-10-10.md).
File-only block; AE NOT_RUN; C1 PARTIAL/ordinary append BLOCKED/C2 NOT_RUN.

## Mach rendezvous closure — 2026-10-10

Three clean9ffcb51 exact LLDB2103/debugserver controls validate ordinary channel
inheritance, omitted registration refusal and wrong-nonce rejection; each has
15 scalar edges, exit0/oracle/absence and native cleanup PASS. The original self
TASK_READ send hit EXC_GUARD and remains BLOCKED; channel success is not a read
capability or physical hardware-state proof. No AE launch or security change.
[MR01–MR12, exact attempts, final verification and remaining gate](C1_MACH_RENDEZVOUS_2026-10-10.md).
C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN. Next: establish the exact guard
cause and a supported observation route; writer→Effect Suite remains UNKNOWN.

## Advertised registers and self read capability — 2026-10-10

Owned Apple2103 metadata survey at515054d:164 advertised entries/165 paired
queries, no BVR/BCR names;15 scalar edges and bounded exit0/oracle PASS.
Two self-only TASK_READ_PORT probes return0 and capture unarmed thread/template
state; observer transfer and access to AE NOT_RUN. Final30f82f4:196 tests and
10-Python scoped scanner PASS; native helper separately built/reviewed.
Refreshed25-site/3-image writer packet is file-only; next assess early cooperation
from the existing owned AEGP before building a general IPC launcher.
[RC01–RC12, exact receipts and limits](C1_REGISTER_CAPABILITY_2026-10-10.md).
AE NOT_RUN; C1 PARTIAL/append BLOCKED/C2 NOT_RUN.

## Owned eager restoration — 2026-10-10

Apple2103 accepts delayed-breakpoints=false. One clean a0f55d2 standalone control
passed15 edges and bounded exit0/oracle; four first-edge packet prefixes show
restoration Z1/OK before the stopped controller marker. Observer task_for_pid
returned5 at all four checkpoints: physical thread/template readback BLOCKED,
resume preservation/inheritance UNKNOWN.192 tests and scoped Python scanner PASS;
C++ helper separately reviewed/compiled. All observed owned processes absent.
AE NOT_RUN; C1 PARTIAL/append BLOCKED/C2 NOT_RUN.
[ER01–ER12, preserved failures and exact Evidence](C1_EAGER_RESTORATION_2026-10-10.md).

## Standalone single-owner control — 2026-10-10

Two independent exact-Xcode standalone controls at9bedb28 passed15 edges each,
both branches/atomic41→42, detach and process absence. Mapped Python3.9.6/LLDB
and actual debugserver identities verified; complete journals have one public
owner and zero observed DefaultEventHandler records.183 tests and7-file scanner
PASS at06e62b1. Earlier CLI crash cause remains UNKNOWN; all-thread hardware
restoration/fallback prevention still open. AE NOT_RUN; C1 PARTIAL/append BLOCKED/C2 NOT_RUN.
[SC01–SC14, setup refusals and bounded next step](C1_STANDALONE_CONTROL_2026-10-10.md).

## Installed debugserver operation journal — 2026-10-10

Actual Apple debugserver2103 monitor mask/logfile responses OK and ten zero
SetDBGState results observed in two owned logs. Full control INCOMPLETE: LLDB
crashed after six edges in WillPublicStop/DoOnRemoval/DefaultEventHandler.
Owned processes verified absent. Seven new negative tests and four-file scanner
PASS; all-thread physical restoration and fallback prevention UNKNOWN. No AE
operation. C1 PARTIAL/append BLOCKED/C2 NOT_RUN.
[SJ01–SJ12, attempts and next event-ownership control](C1_DEBUGSERVER_HW_LOG_2026-10-10.md).

## Owned hardware instruction windows — 2026-10-10

Exact clean328d0c0 owned control:4 visits/15 executed edges, both branches and
LDADD41→42 observed; per-step isolated-thread remote packets verified.163 tests
and scoped scanner PASS. Debugger internal memory and service software-point
requests actually observed; API enabled flags do not certify immediate physical
reinsertion. Adobe profile remains NOT_RUN/BLOCKED pending that protocol receipt.
C1 PARTIAL/append BLOCKED/C2 NOT_RUN.
[SW01–SW11, attempts and Evidence](C1_SCALAR_STEP_2026-10-10.md).

## Minimal scalar handoff preparation — 2026-10-10

Selected arguments are owner wrappers, not direct provider/routine pointers.
File review identifies natural unwrapping registers and104-byte routine allocation
before constructor/Boost handoff. New25-site fixed word/register packet on3 pinned
images PASS_FILE_BYTES_ONLY;88 tests and scoped2-file scanner PASS. No live capture:
step/hardware/call-pairing and preselection scope need implementation/admission.
Natural resolver absence must remain UNKNOWN. C1 PARTIAL/append BLOCKED/C2 NOT_RUN.
[MS01–MS08 and next short same-process survey](C1_SCALAR_HANDOFF_2026-10-10.md).

## Module/provider binding — 2026-10-10

Priority now shifts to provider/routine→ordinary writer; Carbon fd archaeology
remains a preserved fallback. Exact file review10 bodies/1722 instructions and
refreshed handoff17 bodies/4707 instructions PASS_FILE_ONLY. Routine constructor
can retain its provider with entry slot0; normal ASL lookup uses CFBundle and
PluginImpl has a competing shared entry table. Actual first-resolution order and
own live identity remain UNKNOWN. New pinned offline packet, stdin transport fix,
80+3 tests PASS and scoped scanner0 findings/omissions. No AE operation;
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[MB01–MB08, hypotheses and next continuous trace](C1_MODULE_BINDING_2026-10-10.md).

## Natural Carbon candidate survey — 2026-10-10

Natural pread is now observed under FSReadFork; pathname getattrlist is observed
inside FSOpenFork. Next connect these in one own lifetime through the actual
open/dup/transfer and descriptor storage, then establish documented identity and
output bounds. Existing separate surveys and repeated fd 3 do not prove this
bridge. Event-gated launch/cleanup verified in four own runs; no AE execution.
C1 PARTIAL, private append BLOCKED, C2 NOT_RUN.
[ND01–ND06 and exact receipts](C1_CARBON_DISCOVERY_2026-10-10.md).

## FSRef initializer and cross-exec identity — 2026-10-10

Own initialized prefill/reuse observation implemented; cross-exec comparison
produced wrong file identity in reverse/creation-order controls. Previous narrow
IPC receipts remain historical; raw IPC is BLOCKED as an AE source selector.
Clean a67341a ordinary + ASan/UBSan reproduce 43/86 wrong ordered identities;
40 prefill calls and failed-call stale bytes observed, 10 focused tests PASS.
Exact final regression/CI/archive receipts separate. AE NOT_RUN;
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[IN01–IN06 checkpoint](C1_FSREF_INITIALIZER_2026-10-10.md).

## Owned FSRef IPC and nested capture — 2026-10-10

FI01–FI06: clean e8ae60e ordinary and ASan/UBSan IPC/debugger/nested/unwind
controls PASS_OWNED_ONLY. FI07 exact source/Evidence/review closure separate;
prior owned exception cause UNKNOWN. FI08 remains actual ASL output
admission; fixture success cannot replace its initializer/frame/return contract.
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN; no AE operation.
[Single FI01–FI08 checkpoint](C1_FSREF_IPC_2026-10-10.md).

## Source anchor and concrete ASL producer — 2026-10-10

SA01–SA04: own fd/dup2/content-mutation and FSRef controls, plus selected
file-only Carbon producer/byte-count/allocation/copy/release slice. SA05 final
candidate regression/source/Evidence closure separate. Next admit natural FSRef
output identity, then one scoped allocation/read/copy interval. Existing actual
AE writer→reader, late context, lifetime/read-set and failure gates remain open.
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[Single source-anchor checkpoint](C1_SOURCE_ANCHOR_2026-10-10.md).

## Owned resource debugger transport — 2026-10-10

Actual source112485c:10 owned LLDB controls PASS (3complete traces/7intended
refusals), detach and independent absence confirmed for all. Twin/ABA generations
cannot join the wrong reader; unrelated debugger refusal cannot count as PASS.
12borrow/18model/4oracle tests PASS.18 original bodies/13 candidate sites refreshed
file-only. Old metadata collector unchanged. Exact regression/CI receipts separate.
Actual Adobe borrow/load-context/invocation/site admission remains BLOCKED;
C1 PARTIAL/C2 NOT_RUN. No AE operation.
[RT01–RT08 results, corrections and next dependency](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#owned-resource-debugger-transport--2026-10-10).

## Resource-first correlation preparation — 2026-10-10

RF01–RF07 bounded preparation/review complete: resource-first model contract,
native copy/retained-reader controls and terminal refusals; old collector intact.
RF08–RF09 exact-source regression/CI/publication/Evidence receipts separate.
Next implement reviewed resource-site/borrowed-name capture and verify actual
debugger transport before any known-good startup run. Model-labelled producer /
owner tokens are not actual Adobe provenance/lifetime. C1 PARTIAL; safe private
append BLOCKED; C2 NOT_RUN. No late private call/Apply/render or main merge/release.
[Single RF01–RF09 checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-first-correlation-preparation--2026-10-10).

## Resource-to-writer mechanism — 2026-10-10

Exact SDK/original-file research resolves selected PiPL getter→copied FCSpec name→
writer lookup. Cache and alternative resource producers require discrimination;
compound records reach the same writer.18 bodies/4700 instructions +4 vtable slots
independently verified; prior23 bodies rechecked. No new AE run/native changes.
C1 PARTIAL; safe private append BLOCKED; C2 NOT_RUN. Next: resource-first provenance
collector with exact own-identity/fixture admission; legal late context, lifetime /
reader coverage and partial-failure recovery remain UNKNOWN.
[RW01–RW16 findings, hypotheses and limits](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-to-writer-mechanism--2026-10-10).

## Resource-only startup result — 2026-10-10

Source aab0d40 actual3sample PASS: resource key796 present without metadata entry
implementation/export; exact own resident ABI4 zero-registration witness,
GLOBAL_SETUP0/PARAM_SETUP0. Blank project unchanged, Apply/render NOT_RUN.
Normal quit/absence/exact-pair retirement PASS.597Python/62Node/22stages + SDK74
pins PASS. Default bounded context code/native fixtures PASS; actual strings NOT_RUN.
This proves metadata-entry non-necessity for this owned startup control; prioritize
own R→IPiPL→FCSpec→writer provenance. C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[RO01–RO12 result, limits and next step](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-only-export-control--2026-10-10).

## Current resource/context packet — 2026-10-10

The corrected startup3sample name-route criterion is PASS on unchanged734c0a1.
Next prioritize R resource-to-FCSpec/AddEffect provenance; own host-context and
resource-only metadata-export A/B variants are DESIGN_ONLY/NOT_RUN. Live writer,
lifetime/readset/partial-failure contracts remain open. C1 PARTIAL, private append
BLOCKED, C2 late-add NOT_RUN. [Single BR01–BR14 checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-route-and-context-discrimination--2026-10-10).

## Current competing route block — 2026-10-09

Rules11.1.0/source04b6068. ONE actual debugger-free S2 eaec31e startup is PARTIAL:
callback M completed once/mainthread/result0, but one complete SDK5 traversal lists
resource R at key796, M absent, count787/revision1. Old M-only guard REFUSED before
samples1/2; missing-file supervisor reason was secondary. No Apply/render/mutation.
Normal owned quit/absence/exact pair retirement PASS; no fresh SDK cleanup receipt.
Corrected S3 734c0a1:595Python/62Node/22stages and SDK74pins PASS; actual observer
M-only/R-only/both controls and direct mutation refusals PASS. S3 AE NOT_RUN.
Separate final critical review/scanner findings reviewed;750member private Evidence
verified. Source publication/CI closeout stays separate from S2 runtime evidence.
C1 PARTIAL / private append BLOCKED / C2 late-add NOT_RUN. New constraint: successful
metadata callback does not establish its unmodified identity in installed effects.
Next: corrected three-sample resource contrast, then resource identity→spec/writer;
exclusive resource call graph and live descriptor/lifetime/commit remain UNKNOWN.
[Single checkpoint and RH01–RH12 reconciliation](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#competing-route-hypotheses-and-discriminator--2026-10-09).

## Current decisive research block — 2026-10-09

Historical original evidence re-audited: dynamic match appeared in the same
process through `app.effects`; direct SDK-key proof is absent from that old run.
ONE new debugger-free SDK baseline PASS: exact own key796 in three complete
samples; actual AEGPDriver readers and PluginSupport registration callback mapped.
GLOBAL_SETUP/PARAMS_SETUP counters0 at listing. Enabled-first restoration control
PASS; pre-disabled exception controls PARTIAL, AE BRK cause UNKNOWN.
Normal owned quit/absence/exact pair retirement PASS. Native sourcebf01606 unchanged;
fresh SDK74 pins/offline controls PASS; inherited exact native CI separate from docs CI.
C1 PARTIAL / private append BLOCKED / C2 NOT_RUN. Next: actual reader index→own
startup descriptor/writer, preserving strict binding and product goal.
[Single three-question reconciliation](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#three-decisive-questions-debugger-free-sdk-baseline--2026-10-09).

## Current request timeline packet — 2026-10-09

Rules 11.1.0/source 04b6068. Native S2 1bbbbf3: 584 Python/62 Node/22 stages,
SDK 74 pins, scanner review, debugger control and exact research/macOS CI PASS.
ONE actual AE run: request processed in ~84 s, within deadline; no measured sleep
or wall shift. SDK REFUSED resident-text-mismatch at own TraceReaderBoundary;
BRK/address correlation found, restoration/cause UNKNOWN. Enumeration NOT_RUN.
Safe detach/normal owned quit/absence/exact pair retirement PASS; other plugins unchanged.
Primary private Evidence verified; documentation E/CI closure retained separately.
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN. Next: owned disabled-versus-deleted
reader breakpoint restoration, preserving strict code/time/identity checks.
[Single checkpoint and 16-task reconciliation](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#request-deadline-timeline--2026-10-09).

## Current own-code classification packet — 2026-10-09

Rules11.1.0/source04b6068. NativeS1:2e3ecb2; collector correctionS2:f0706ba.
Own first-byte/instruction and breakpoint-removal controls PASS. S2 fixes omitted
reader metadata label; corrected AE inventory NOT_RUN.576Python/62Node/22stages,
S1SDK74pins and exact Linux/macOS CI PASS. ONE AE observation REFUSED at
request-deadline before binding/enumeration; actual byte cause UNKNOWN. Safe
detach/normal owned quit/absence/exact pair retirement PASS. Primary private
Evidence verified; final documentation E CI retained separately.
C1PARTIAL/private append BLOCKED/C2NOT_RUN. Next: paired wall/monotonic publish/
first Idle timeline, preserving strict deadline/code checks. Exact16-task limits:
[single checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#own-text-mismatch-classification--2026-10-09).

## Current binding predicate packet — 2026-10-09

Rules11.1.0/source04b6068. NativeS1b7a95c5 gives precise AE refusal:
resident-text-mismatch, before Backend/suite/enumeration. Current snapshot/file/
parser/base/header checks passed; byte-difference cause UNKNOWN. One own run,
4events/4stops reach PiPL, writer/key UNKNOWN. Safe detach, normal owned quit and
exact pair retirement PASS; other plugins unchanged. S1SDK74pins/19request-Suite
cases and complete13event/18stop debugger control PASS; one earlier exception
stop retained separately. S2test-only10453f1:570Python/62Node/22stages PASS;
fixes Ubuntu unused-argument check, native implementation unchanged. Exact CI and
private Evidence in the [single checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#binding-predicate-packet--2026-10-09).
C1PARTIAL/private append BLOCKED/C2NOT_RUN. Next: identify the own-code mismatch
without weakening byte validation; no native retry in this packet.

## Current refusal diagnosis packet — 2026-10-09

Rules11.1.0/source04b6068; sourceS d578835:565Python/62Node/22stages, exact SDK74pins,
17 actual request/Suite controls, owned debugger13events/18stops and separate review
PASS. ONE own AE startup PID98223 gives SDK REFUSED at request-resident-binding;
current request/auth/PID/birth/deadline/module/executable passed, enumeration was
not reached.4events/4stops reach PiPL; adapter/writer/key UNKNOWN. No retry,
Apply/render/project mutation/private call. Normal owned-session quit and absence
PASS; exact pair retired, other plugins unchanged. Own control now proves conditional software-breakpoint/code-check interference;
the actual internal predicate of the AE refusal remains UNKNOWN.
C1PARTIAL/private append BLOCKED/C2NOT_RUN. Evidence/research CI closeout separate.
[RF01–RF16 and exact limits](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#refusal-diagnosis-packet--2026-10-09).

## Current debugger lifecycle packet — 2026-10-09

Rules11.1.0/source04b6068; context-discipline and production-engineering applied.
Source6a2457d:557Python/62Node/22stages, SDK74pins, separate review, complete and
early-exit debugger controls PASS; exact-source research/macOS CI PASS. One own
AE run PID86960 preserved observation/final journals and detached safely.
Four events reach PiPL; no adapter event before deadline, writer/key UNKNOWN.
SDK request REFUSED; saved idle-registration label is stale, actual failed
predicate UNKNOWN. Missing names-0 parser error is not the root cause. No
Apply/render/project mutation, retry or second launch. User closure and exact
pair retirement pending. 509member final S Evidence verified; preparation archive retained. Docs E/CI separate.
C1PARTIAL, private append BLOCKED, C2/late-add NOT_RUN. Next: precise refusal stages
and refusal-first parsing, then verify actual adapter path with strict identity.
[DL01–DL14 and native reconciliation](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#debugger-lifecycle-packet--2026-10-09).

## Current metadata adapter packet — 2026-10-09

Rules11.1.0/source04b6068; necessary local context-discipline and
production-engineering skills applied. Source5901b9f adds one exact own-PiPL
adapter observation; bounded file forwarding established, live correspondence
UNKNOWN.543Python/62Node/22stages, actual SDK74pins, own debugger13events/18stops
and separate review PASS. One native attempt stopped after4events: running-state
snapshot refused, debugger exited without final receipt. Request sent, no response;
detach/exit cause UNKNOWN. Host absent; exact pair retained outside discovery,
other plugins unchanged.502member private Evidence verified. C1PARTIAL, private
append BLOCKED, C2/late-add NOT_RUN. Next: stabilize debugger stop/report lifecycle,
then prove own adapter→writer→reader. Research publication/CI in final closeout.
[Current15-stage acceptance and Evidence](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#metadata-adapter-discriminator--2026-10-09).


## Active PiPL-route packet — 2026-10-09

Rules11.1.0/source04b6068 and new local Codex skills reconciled. Exact source
422007c: bounded stop diagnostics and strict identity counters PASS;540Python,
62Node,22stages, fresh own debugger fixture and actual SDK offline controls PASS.
Private629member Evidence verified; research publication/exact-head CI recorded
in closeout. Own metadata/resource PiPL bridge remains UNKNOWN: conditional new
AE writer/reader run BLOCKED / NOT_RUN. C1 PARTIAL, private append BLOCKED,
C2/late-add NOT_RUN. Detailed acceptance, scope, review, digests and next prerequisite:
[PiPL route checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#pipl-route-and-stop-classification--2026-10-09).

## Active passive-trace closeout — 2026-10-09

Approved16-step PT01–PT16 packet under rules11.0.1 reached one own startup trace:
main-thread callback→conversion→PiPL confirmed, FCSpec/writer/reader UNKNOWN.
The ambiguous stop was refused and debugger detached. User closed AE; exact pair
retired outside discovery. Corrected-source tests, SDK build, fresh owned fixture,
bounded review and private Evidence PASS; research-branch exact-head CI is recorded
separately after publication. No second AE startup,
Apply/frame/private call, main/merge/release in this packet.

Next packet must resolve actual PiPL-to-FCSpec dataflow and the stop classification
before any new conditional owned startup. Preserve strict own identity; no pointer
adjacency or guessed descriptor. Lifetime/render-readset/partial compensation,
C1PARTIAL/C2NOT_RUN and release obligations remain open. Acceptance and current
states live in the [single checkpoint](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#passive-owned-startup-trace--2026-10-09).

## Current startup-operation chain — 2026-10-09

Fourteen-step packet: bounded file verification/reconciliation and concrete
identity-only diagnostic plan prepared. Actual callback4b194 binds to the metadata
consumer; its temporary context is not a retained publication token. Resource/
provider writer lanes and selected reader/apply/render/partial-error boundaries
are reused, not counted as new findings.23 bodies/6094 instructions; independent
1712 branch targets verified. Native d7225b4 unchanged. Own live descriptor,
complete affected readset/lifetime and partial compensation remain UNKNOWN.
C1 PARTIAL; private append BLOCKED; C2 NOT RUN. Conditional startup trace NOT RUN:
reviewed bounded collector and own-record correlation are still required. No AE,
installation, private reads/calls, frame, signals or release in this packet.
Next: implement bounded passive register-site collector/admission controls, then
one own normal-startup identity trace only if checks pass. Historical Evidence
retained. [SC01–SC14 and exact limits](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#startup-operation-chain-packet--2026-10-09).


## Current acquired reader bridge — 2026-10-09

Same owned d7225b4 session reached late READY; first read-only query PASS:
three own key796 samples, blank unchanged project and SDK cleanup. Six actual
Effect Suite5 slots map to AEGPDriver, own callback to PluginSupport. Fresh
original-file dataflow links acquired readers to the FLT singleton/writer;
saved c28 pointer mismatch reconciled. Live record/owner/render readset/commit/
partial rollback remain open. C1 PARTIAL; private late-add BLOCKED; C2 NOT RUN.
No restart, Apply/render, private calls/reads or signals. User closed PID41222;
absence confirmed, exact pair retained outside discovery, other entry metadata
unchanged. Old timeout/Evidence remain immutable.
See [single current checkpoint and LC01–LC05](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#late-ready-continuation--2026-10-09).



## Current reader/publication packet — 2026-10-08

Exact code d7225b4: read-only provenance mode prepared; offline/build and both CI
PASS. One owned startup timed out before READY; observation request NOT SENT.
C1 PARTIAL, late-add/C2 NOT RUN; PID41222 preserved pending owned-session handling.
See the [single current checkpoint and LB01–LB14 mapping](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#current-continuation--2026-10-08).
Earlier completed PNG control and exit incident below remain historical.

## Current follow-up — 2026-10-08

Twelve-step control: testedc28cb38 produced complete native receipt/counter0→1
and matching64x48 RGB8 PNG (0differences), PASS. Own PID36671 exit incident:
SIGTERM timeout/crash handling, FAIL_OR_UNKNOWN; user closed, exact pair retained.
Controller9c010e5 removes signaling; fresh519Python/62Node/22steps PASS;
new-policy AE validation NOT RUN. C1PARTIAL; late-add/C2NOT RUN; async lifetime
UNKNOWN. See [single checkpoint](C1_QUEUE_CONTROL_2026-10-08.md).
Previous candidate/failure/cleanup below remain historical.

## Current packet — 2026-10-08

User approved ten-step independent Render Queue control and rules **v11.0.0 /
`e8b763ad2fefd0c5d79f865f7f017ff714cf7c23`**. See the single
[current task/adoption/acceptance checkpoint](C1_QUEUE_CONTROL_2026-10-08.md).
Current code547bd6d:515Python/62Node/22stages and rebuilt SDK checks PASS.
One owned AE run reached key796/apply, then refused the exact PNG template name
before render; pixels NOT RUN. User closed PID29208; exact owned pair retained
outside discovery, other plugin entries unchanged. Next: observe actual local
PNG output templates, then a separate fresh control run. C1 PARTIAL; async
receipt lifetime UNKNOWN; late-add/C2 NOT RUN. Both exact-code CI runs PASS.
Historical records below retain their original rules and Evidence.


## Receipt-order preparation; live lifetime gate blocked — 2026-10-07

Baseline `122f22252d5786445945fd57c28d8c6cb2b7d1e3`; user «делай» authorized
the fourteen-step conditional packet. Atomic submit-return observation added;
callback still has no SDK/filesystem work, no receipt/route/guard/timeout change.
Code `ca196807908aaa8ce46e96de0f440484785e904d`: 21 actual-SDK frame
ASan/UBSan cases and 21 TSan cases PASS; deferred caller/worker and reentrant
refusal covered. New signed inert pair, 13 backend/3 inert cases and pixel oracle
PASS. Full 509 Python / 62 Node / 22 stages PASS, no macOS skips; archive CRC and
all member hashes verified. Scanner raw exit1 retained: unchanged local CLI
heuristic `e2999cfe8b5b3a6bd27f0a62`, manually false positive; C++ reviewed
separately. Exact final source/CI publication is tracked separately.

Live **BLOCKED / NOT RUN**: SDK25.6_61 does not explicitly establish post-callback
receipt lifetime. Timing instrumentation is not a reason to repeat the known
null-world path or assume SDK calls are permitted in any callback. This follows
the packet's agreed conditional gate, not a request for another permission.
No install/launch/project/window/shutdown action. Last live failure and all
historical evidence retained. C1 PARTIAL; real pixels UNKNOWN; late-add NOT RUN.
See [requirements, sources and RO01–RO14 mapping](C1_OWNED_STARTUP_FRAME_2026-10-04.md).

User-reported screenshot during this offline packet says "Unable to execute
script. Scripting Plugin is not installed." Screenshot SHA256
`b8949089675b9b6e34c6ae7525335bd4a0638f852628c9b9b62f45b8226e5269`.
No PID/build/request linkage supplied; this is not attributed to the new inert
candidate or the earlier null-world failure. No session/window/project read or
dialog action. Existing Script guard checks public AEGP_IsScriptingAvailable
before ExecuteScript; no guard change/bypass. Read-only app filenames show
scripting frameworks/palette on disk; completeness/loading/cause remain UNKNOWN.
Attribution clarified on the user's instruction: this screenshot is
NOT_ATTRIBUTED / OUT_OF_SCOPE for AEHL and is not a blocker. The AEHL packet did
not install or launch its inert candidate. Read-only comparison found concurrent
other-development startup scripting timeout immediately before the screenshot,
followed by successful scripting after readiness. This favors another test,
but the image has no PID/build/request identity, so exact attribution remains
UNKNOWN. The proposed scripting investigation and separate scripting startup
are removed from the next AEHL packet. Original evidence is retained; no AE,
window/project action or message to the other task. The independent null-world
and async receipt-lifetime gates remain open.

## Controlled no-region run: null world refused — 2026-10-07

Baseline `acbf9104170f6683a62efcae4ea920dc9b8a3033`; plan commit `2e045c0`.
User «делай» authorized the twelve-step packet and one own normal-startup test.
Rules v8.0.0 / `132b7cd`: public-SDK Debugging, Development/Validation, native
main-thread/lifetime, API sources, task closure and ownership-aware cleanup.
No native/controller code changed in this packet. Candidate code `79e2955`,
nonce `711dd22e925b4211a5f279b816d4a25f`, manifest SHA256
`730cd473c515eecf7c5246cf90ca5a0feaa098e62031f3a7c21db24c02af2c5d`.
Both signatures, all 74 SDK hashes, exact AE binary and non-Markdown source
reverified; unused control/live/install destinations verified before launch.
Prior exact-code offline 509 Python / 62 Node / 22-stage ZIP and baseline
exact-head CI 2/3/44 verified. No applicable code change justified rerunning them.

Own PID 94305, birth `1791364746.239041`, exact executable/build/ready matched.
Ordinary startup effect key 796 applied to the owned fixture; one frame request
sent. Callback READY/error0/uncanceled/matchingID/nonnull receipt/onStartThreadYES.
Region query absent. SDK boundaries 2/3 show GetReceiptWorld returned; diagnostic
records error0 and `stage=world-handle`, so its output world was null and refused.
World type/size/base/pixel-copy stages were not reached. No frame.argb/metadata
accepted, no marker-after/pixel-oracle confirmation. SDK14/15 CheckinFrame and
SDK16/17 options Dispose returned; outer cleanup/destruction/publication finished.
Native result PARTIAL_UNKNOWN, stage listed-applied-frame-not-run, cleanup PASS,
cleanup_safe YES, render NOT_RUN_OR_UNKNOWN. This run advanced beyond the old
region boundary; it does not establish a general crash fix or receipt lifetime.

| Task | Acceptance and observed result | Status |
| --- | --- | --- |
| NF01 | Exact source/rules/branch restored; no unrelated changes | PASS |
| NF02 | Empty AE/aerender before install/launch; exact owned identity afterward | PASS |
| NF03 | Unused signed candidate/source/SDK and mandatory offline receipts verified | PASS |
| NF04 | Two unique owned bundles installed; hashes/signatures match | PASS |
| NF05 | One startup; exact ready/PID/birth/executable/build | PASS |
| NF06 | Owned fixture and startup effect applied; key 796 | PASS; startup only |
| NF07 | One async request and successful matching callback with receipt | PASS; not pixel proof |
| NF08 | Nonnull world/type/size/stride/base/copy | FAIL: world null after error0 |
| NF09 | Real pixels equal independent oracle; marker counter increases | NOT RUN: no valid world |
| NF10 | Fresh native proof before own termination; SDK release PASS; host later absent; exact pair retired outside discovery | DONE with original wait timeout preserved |
| NF11 | Immutable failure/diagnostics and ownership-aware checkpoint/Evidence reconciliation | DONE locally; archive bound separately |
| NF12 | Research-only publication; exact-head CI and other branches tracked separately | Source/CI tracked separately |

Original supervisor result remains FAIL_OR_UNKNOWN, SHA256
`8381b07b78724694c06aa973d19812932f41d2db032dffef441aa1cbf9b6c342`.
Its generic refusal text says “no frame requested/accepted”; actual publication
was SENT ONCE and callback READY. Interpret that text as no accepted frame,
not as evidence that no request was made. Do not alter the original receipt.
Supervisor accepted fresh native owned-project/resource proof before termination,
but waiting for its own process exceeded 10s. Later independent inventory found
no AE/aerender; no repeated termination, window/project read or second launch.
The supervisor's post-run other-plugin comparison did not execute after the wait
exception; no whole-run metadata PASS inferred. Separate retirement verified
both bundle hashes and unchanged other-entry metadata before/after that move.
Exact pair retained in original run live/retired-after-observed-host-exit.
Late observed host exit does not relabel the frame failure as PASS.

C1 PARTIAL; real render/pixels UNKNOWN; capture refused; late ordinary registration
NOT RUN. This nonce/control is used and cannot be replayed. No private call/attach,
preferences/cache/security changes, main merge/release, timeout extension or
replacement of the async route. Historical receipts/checkpoints retained.
Next diagnostic question: why does the target explicit async successful receipt
produce no world on the caller's later idle path? Review exact SDK suite/lifetime
and call context before choosing a separately authorized experiment. Neither
callback ownership nor an alternative route is established by this run. Do not
relax the null-world guard or transfer AsyncManager/PF_Event_DRAW rules onto the
explicit LayerFrame_Async path. New live validation requires a fresh candidate
identity, preflight and current authority. Evidence retained in private workspace.

## Optional receipt-region query removed — 2026-10-07

Baseline: `0d74d020fb71727bea44b8d63198b15afd2cabfa`; code:
`79e2955f3ea07467a71e47b1b5fccc62d6bcbc3b` on the research branch.
Rules v8.0.0 / `132b7cd`, public-SDK Debugging and Development/Validation apply.
Existing obligations and historical receipts remain unchanged.

One authorized own diagnostic run used code `0512f84`, nonce
`b5d43fa0a03e4019b9429df0795e5f7c`, PID 86040. Exact ready PID/birth/build
and callback READY/error0/uncanceled/matching ID/nonnull receipt were observed.
The caller-thread guard returned; Copy entered; SDK boundary 0 before
`AEGP_GetRenderedRegion` exists, boundary 1 after and boundary 2 before
`AEGP_GetReceiptWorld` do not. No final native result/world/pixels were accepted.
The original 120s timeout remains FAIL_OR_UNKNOWN, SHA256
`1a30c9487961e323c2af551dacb4db34c381cc6d63d55727f867bee89647d00a`.
A missing after-record bounds the last confirmed operation, not the faulting
instruction or receipt lifetime. No matching own-plugin crash stack was found
in three recent reports under the scoped macOS/Adobe log directories.

User-supplied screenshot later confirms AE reported a crash while invoking
`AEHLCalibrationb5d43fa0a03e`, matching the original run, not new code `79e2955`.
Screenshot SHA256 `fb06aac14c172c664f8e6cd04974f1cf7074fcc5e63bde78009f78e044c9a847`.
It identifies the invoked plugin, not the failing instruction or root cause.
The original timeout receipt is unchanged; changed-candidate native validation
remains NOT RUN. No dialog action or process shutdown was authorized by the image.

| Task | Acceptance and observed result | Status |
| --- | --- | --- |
| RG01 | Preserve the original live failure and localize the last confirmed boundary without assuming root cause | DONE |
| RG02 | Remove only the optional region query and required slot; keep async route, receipt/world/pixel/marker/cleanup checks | DONE |
| RG03 | Actual-SDK ASan/UBSan: 18 frame cases, zero region calls with both absent and present slots, original null-world rejection; signed pair, 13 backend and 3 inert cases; full 509 Python / 62 Node / 22 stages | PASS, offline only |
| RG04 | No second launch/replay/timeout extension or agent shutdown; user closed AE, fresh empty inventory verified, exact old pair retained outside discovery | DONE |
| RG05 | Source/candidate/Evidence reconciled; research publication only, exact-head CI retained in GitHub checks and private receipt | Local reconciliation DONE; CI tracked separately |

Trace IDs 0/1 are reserved and absent; ID 2 remains the first receipt-world call.
The fixed diagnostic schema reports `region_queried=NO`. No callback gains SDK
or filesystem work; original acquire/release and cleanup ownership are retained.
The static scanner retained one unchanged CLI heuristic
`e2999cfe8b5b3a6bd27f0a62`, manually reviewed as a false positive (not an auth
route). Raw exit1 and scanner limitations are retained; C++ review was separate.
Release readiness remains not assessed.

Fresh offline candidate: nonce `711dd22e925b4211a5f279b816d4a25f`, code `79e2955`,
manifest SHA256 `730cd473c515eecf7c5246cf90ca5a0feaa098e62031f3a7c21db24c02af2c5d`.
Both signatures and all 74 SDK hashes verified; control empty, live directory
absent. Candidate installation/AE loading/changed-code frame validation NOT RUN.
Full-check ZIP SHA256
`cf2f8887e52a7d773758ee3b4ed5bf5309a6afbdb6f81b6e4280e35b35ab5744`;
CRC and every member hash verified. Initial output-directory invocation was
BLOCKED before checks (inside checkout); corrected to a private sibling evidence
directory, where the complete run passed. No incomplete ZIP is claimed.

User reported closure, but fresh inventory still found own PID 86040 (state UEs)
and no other AE/aerender. User then explicitly authorized only that window's
inspection. Exact official app-path inspection timed out; window/project content
was not read. No agent shutdown performed. User subsequently confirmed full closure;
AE/aerender inventories were empty before and after exact old-pair retirement.
Both old bundle hashes verified; other plugin-entry metadata unchanged. Old pair
retained under the original run live/retired-after-user-confirmed-closure; original
timeout SHA unchanged. New candidate remains uninstalled. A new live run requires
fresh artifact/preflight checks and current authority.
No private attach/calls, preferences/cache/security changes, main merge or release.

C1 PARTIAL; native frame UNKNOWN; late ordinary registration NOT RUN. Removing
the diagnostic call is a controlled experiment, not a validated crash repair.
Next check: one separately authorized own run of the new candidate, observing
receipt-world/type/size/base/pixels and native cleanup, with the same acceptance.
Own receipts are retained under ignored workspace build evidence and a private
sibling checks directory; older temporary receipts unavailable after restart are
not represented as recovered. Unknown material and historical evidence retained.

## Crash boundary preparation verified; cause remains unknown —2026-10-04

Code0512f84b43b3e6b1e96cbfc163b0ee0d77a4b771; fresh offline candidate
runb5d43fa0a03e4019b9429df0795e5f7c; manifest SHA25644efda14f582555f3250ae88771d3f96e02fa1be42c08791fac11bbb86cb9c8b.
CR01 matching native crash stack NOT FOUND in scoped macOS/Adobe directories.
User screenshot names own AEHLCalibrationbbb7009a147d; no faulting instruction
established. Original runbbb7009a147d47f0a3b16e358336b28b evidence preserved.
CR02 code/header review DONE; no proved crash repair. CR03 bounded diagnostic
coverage DONE. Inner frame-sdk pairs0/1 region,2/3 receipt world,4/5 type,6/7 size,
8/9 rowbytes,10/11 base address,12/13 pixel copy,14/15 checkin,16/17 options dispose.
Outer frame-boundary pairs0/1 first Allowed,2/3 Copy,4/5 marker counter,6/7 owned
snapshot,8/9 second Allowed,10/11 Release,12/13 CleanupSafe,14/15 destruction,
16/17 final publication. Optional noexcept trace only on calling path, never
Ready callback. Same SDK call count/order and original guard short-circuit;
no receipt lifetime assumption, acceptance change or timeout/route replacement.
A before-only mark would bound last observed operation, not prove its root cause.
CR04 PASS: actualSDK18 async ASan/UBSan tests assert caller-thread trace and
real SDK call boundaries/order/refusals,13 backend/3 inert; exact74SDK hashes,
fresh signed bundles. Full509Python/62Node/all22stages PASS; ZIP SHA256
3d9c06eb71ea895a73a25f60720ec09dd4e84f37d83b0c1937d414c0a4561ad7; CRC/all member hashes verified.
Scanner preserves same manually reviewed CLI heuristic e2999cfe8b5b3a6bd27f0a62;
release readiness not assessed. No candidate installed or new AE launch.
Prior own PID73811 now absent, AE/aerender inventories empty before/after exact
old pair retirement. Agent did not view/quit project. Own two bundles retained
at build-ae-hot-loader/startup-calibration-bbb7009a147d47f0a3b16e358336b28b/live/retired-after-crash-and-observed-closure;
hashes match before/after; other plugin entries unchanged; original supervisor
result9c85fa618f445586daa8a83a07432610e2cf539babba470a295b1655cbc30ad7 unchanged.
CR05 cause/fix/live validation remains BLOCKED on fault localization. This
candidate improves diagnosis, not a verified repair. C1 PARTIAL/frame UNKNOWN/
late-add NOT RUN. CR06 status/source/evidence reconciled; research push and exact
SHA CI tracked separately. No private attach, cache/preferences/security changes.


## Crash investigation and boundary preparation —2026-10-04

Baseline f78b94b39136785b04c361034188640ddc246c44, clean research branch,
Rules8.0.0/132b7cd unchanged; existing public SDK Debugging/Development/Validation.
User screenshot reports crash while invoking AEHLCalibrationbbb7009a147d,
matching own runbbb7009a147d47f0a3b16e358336b28b/code563fe30. Screenshot does
not identify faulting instruction/stack or prove receipt lifetime. Original
supervisor timeout, callback READY and missing final/world/pixels remain valid.
CR01 locate report matching exact session; searched macOS DiagnosticReports,
Adobe AE25.6/CrashReporter and scoped Adobe crash/temp locations: no matching
stack found. Other app logs/projects not evidence; no arbitrary crash dump read.
CR02 inspect exact SDK25.6_61 and code; no established crash root cause. Public
web RenderSuite4 guide lacks target async contract; local RenderSuite5/version8
header remains authority. No SDK calls moved into callback or private attach.
CR03 fix diagnostic coverage only: optional noexcept fixed numeric tracing before/
after each existing Copy/Release SDK operation, pixel copy, and Done-path outer
boundaries. No new Adobe API, callback IO, acceptance/lifetime/order/timeout change.
CR04 existing18 async realSDK fake-host ASan/UBSan tests verify trace stays on
caller thread, not callback, and real host-call before/after order/refusal behavior.
Full offline checks and fresh signed inert candidate; no install/new AE launch.
CR05 cause/fix/live validation BLOCKED until exact crash boundary/stack and safe
own-session cleanup established. User's prior PID73811 view/closure request
still pending; preserve session and plugins if running. No report generated by
attachment, forced termination, unknown-project reading or replay.
CR06 reconcile evidence/status/research publication/exactSHA CI; C1 PARTIAL,
frame UNKNOWN/late-add NOT RUN. Diagnostic improvement is not crash repair.


## Startup stages observed; callback confirmed, frame unresolved —2026-10-04

Code563fe302c2bc0996db4fb5cdf39e9dfcfd7ca8f6/runbbb7009a147d47f0a3b16e358336b28b,
own PID73811/birth1791113628742893. Rules8.0.0/132b7cd unchanged.
ST01–04 DONE: eight fixed startup stages, realSDK exclusive/schema/refusal
checks,13 backend/18 async/3 inert ASan/UBSan PASS, signed two-bundle admission.
Full509Python/62Node/all22 stages PASS; ZIP SHA2562b40474ea20df2e5cdb1055dd5b198b9b5b106013a24d69f7dd58c02f88457f4,
CRC/all member hashes verified. Raw scanner retained same reviewed local CLI
heuristic e2999cfe8b5b3a6bd27f0a62; release readiness not assessed.
ST05 startup PASS: ready about11.808seconds after attempt, all stages present,
entry through ready-after2ms monotonic. Previous222s delay not reproduced;
this does not establish root cause or prove the new diagnostic fixed startup.
ST06 one request SENT, own fixture/effect/identity/async submission observed.
First poll confirms READY/uncanceled/error0/same request ID/receipt present,
callback_on_start_thread=YES. Native final result/world/pixel oracle absent.
Original operation120s timeout FAIL_OR_UNKNOWN retained immutable, SHA256
9c85fa618f445586daa8a83a07432610e2cf539babba470a295b1655cbc30ad7.
ST07 observation PARTIAL: render-poll-allowed is written only for Pending branch;
its absence with READY does not identify Allowed as blocker. Done path includes
Allowed, Copy, MarkerCounter, OwnedSnapshot, Release and final publication;
no further persisted boundary separates them. Receipt lifetime/root cause UNKNOWN.
No pixel capture accepted; C1 PARTIAL; late-add/private calls NOT RUN.
Own host preserved, no fresh native cleanup proof; exact PID73811 window/own
project closure request pending. Other plugin entries unchanged. No replay,
timeout increase, shared-cache/preferences/security or foreign project changes.
ST08 source/status/Evidence reconciled; cleanup and exact research publication/CI
tracked separately. Next useful diagnostic is bounded Done-path stage separation,
without moving SDK calls into callback or replacing the agreed async route.


## Startup-stage diagnostic pass — accepted2026-10-04

Baseline d1c47069b3c17f0986e330b99dc3418a7eea1524, clean research branch;
Rules8.0.0/132b7cd, public SDK Development/Validation, Debugging Protocol,
API-SOURCE/TASK-CLOSE/CLEANUP and native main-thread/lifetime/diagnostics.
User authorized proposed8-step packet with «делай». Hypothesis: delayed ready
can be localized between authorized entry, suite acquisition, idle registration,
suite release and ready publication; no root cause claimed from prior222s.
ST01 fixed bounded stage facts with PID/birth/build and wall/monotonic millis;
only after same original activation/executable/module/main-thread/replay guards.
ST02 stage diagnostics best-effort; failures cannot bypass acceptance or change
SDK calls, cleanup, request route, callback lifetime,180s startup/120s operation.
ST03 actualSDK adapter/refusal/inert and full offline regression; exact source.
ST04 fresh signed own two-bundle candidate and manifest/hash/admission.
ST05 fresh no-AE inventory then one own normal startup, no foreign session read.
ST06 only timely exact ready allows existing apply/frame acceptance; otherwise
request NOT SENT. No nonce replay or timeout extension. Real frame requires
marker execution plus valid world and independent pixel oracle, not CI.
ST07 classify observed startup/poll/callback stage with unknowns; exact own
cleanup only with valid native proof or authorized confirmed own blank session.
ST08 preserve original results, reconcile source/acceptance/Evidence, research
push/exact SHA CI; no main merge/release/private calls/cache/preferences changes.
All new checks NOT RUN until evidence recorded. C1 PARTIAL; late-add NOT RUN.


## Authorized window check and closure —2026-10-04

User authorized viewing exact PID67497. Fresh executable/birth identity matched
our sole owned session. Narrow UI observation showed Untitled Project without
modification marker, empty Project panel/no composition and no visible error dialog.
The native ready journal matched codecb0ab99/runab77d3b7d3aa4198a16647387b017eb0
but appeared222.332seconds after attempt, beyond the unchanged180second deadline.
Cause UNKNOWN; late readiness is not a successful startup within the budget.
Original supervisor FAIL_OR_UNKNOWN/startup timeout remains immutable, SHA256
 af02539f5df1b12b5105c2d56b46f9fbea133fe33f283376543d86c1e056e41c.
Operation NOT SENT; no fixture/apply/frame request, no nonce replay or new launch.
After verifying own empty unmodified project, normal Quit completed. AE/aerender
inventory empty before/after exact two-bundle retirement; file hashes match,
other plugin entries unchanged. Own directory retained outside discovery at
build-ae-hot-loader/startup-calibration-ab77d3b7d3aa4198a16647387b017eb0/live/retired-after-authorized-window-check.
No raw screenshot/host log archived; fixed own facts only. No cache/preferences,
security, private calls or foreign project/plugin changes. AC06 cleanup DONE;
source/evidence reconciliation and research-only publication tracked separately.
AC01–04 prepared/offline PASS; AC05 completion/poll/receipt live NOT RUN. C1 PARTIAL,
late-add NOT RUN. Next: establish a bounded startup cause/control before a fresh
identified lifecycle run; no arbitrary timeout extension or unchanged retry.


## Completion diagnostic prepared; new startup gate not reached

Codecb0ab99d4bc5454aaab77764a6a1e9d7f7435e6d; own runab77d3b7d3aa4198a16647387b017eb0.
509Python/62Node/all22 stages and18 SDK async ASan/UBSan,13 backend/3 inert PASS.
Checks ZIP SHA2566c8ec63d577d0e228cf39ae7e6d6ca9042e0231dacd9ae3c0ffa33f4ac2d3cec,
CRC/member hashes PASS. Original prior2a6bc53 exact CI now PASS2workflows/3jobs/44steps.
New signed two-bundle admission/hash/no-AE prerequisites PASS. Controller started
PID67497, but ready journal never appeared within180seconds. Operation NOT SENT:
no apply/frame request or fixture mutation by this controller. Project/window
state unknown; no assumption about startup UI or auto-restored contents.
Supervisor result FAIL_OR_UNKNOWN/startup timeout retained unchanged; process
preserved because no fresh native owned-project/resource-release proof exists.
Specific PID67497 window-view authorization/manual closure requested; earlier
PID-specific approvals do not cover this session. No foreign data read or stop.
AC01–04 diagnostic implementation/offline checks DONE. AC05 callback/poll/receipt
live diagnostic NOT RUN, blocked by startup readiness; AC06 cleanup pending,
evidence/status/research publication proceeds independently. C1 PARTIAL;
late-add NOT RUN. This startup failure is not evidence about callback lifetime.
No startup retry with same nonce, timeout extension, cache/preferences/security
change, or speculative synchronous switch. Investigate owned startup gate first
with authorized narrow UI evidence; only then resume identified lifecycle test.


## Async completion observation — accepted continuation

Baseline2a6bc53e73836f6cfa387439604cfb5d18386107, clean research branch.
Rules8.0.0/132b7cd; existing public SDK C1 Development/Validation and Debugging,
API sources/main-thread/lifetime/diagnostics/TASK-CLOSE/CLEANUP. Own prior pair
retired, original timeout evidence retained. Actual frame/late-add still unproved.
AC01: distinguish callback absence from missing idle poll/blocked project guard.
AC02: plain callback fact whether completion ran on Start thread; no SDK/IO
on worker, read only after Done acquire; context/options/receipt pin unchanged.
AC03: first poll journal before original Allowed check, and original Allowed
outcome after return. Journals written once on main thread, diagnostic failure
never substitutes for acceptance. No extra guard calls, idle wakeup, route swap,
timeout extension, project change or new Adobe API. Header IdleHook2734–2737,
RenderSuite5 async callback5339–5380 remain exact SDK25.6_61 authority.
AC04: existing18 async ASan/UBSan cases verify inline/worker/delayed thread facts
and pending omission. Full source-bound checks, signed fresh artifact admission.
AC05: fresh no-AE then one own startup/apply/frame diagnostic. Success requires
same exact identity/new marker execution/nonnull world/independent ARGB8 oracle.
If first poll missing: no claim that callback was absent; polling not observed.
If poll Pending and Allowed returns: callback/host completion still unresolved.
If callback Ready on main thread: this establishes thread identity only, not
receipt validity beyond callback. No SDK access moved into callback on this basis.
AC06: exact owned cleanup, evidence/status and research push/final SHA CI.
All new tests/live checks NOT RUN until recorded. No main/release/private calls.


## Confirmed closure and exact retirement —2026-10-04

User confirmed closure of own PID64849. Fresh AE/aerender inventory empty before
and after retirement. Exact run6cb7c8f7fc31442f8844b88fa96d06bd two-bundle directory
retained in build-ae-hot-loader/startup-calibration-6cb7c8f7fc31442f8844b88fa96d06bd/live/retired-after-user-closure;
manifest file hashes match before/after; other plugin entries unchanged.
No project/window reading, process termination, deletion, cache/preferences or
security changes. Original supervisor timeout result unchanged (SHA256
6e41e93d6c279e6eb328bb1365d62ba304cace84cd89dab7410523059858c89a).
Closure is not callback/resource-release/frame proof. C1 remains PARTIAL.
EW11 closure/retirement DONE. EW12 previous b0ecd7e exact CI PASS2workflows/
3jobs/44steps; closure record publication/CI tracked separately. Code untouched;
509Python/62Node/22stages evidence remains bound to3d3108d, not rerun for prose.
Private prior archive ce63f67072fbdd7e6e780e0d8e37655db4080ec29beef3619e79082c157a9018
retained unchanged; new closure receipt is separate. Rules8.0.0/132b7cd,
AI-STATE/TASK-CLOSE/CLEANUP for continuation and owned reversible retirement.
Next technical block: supported async completion/receipt-lifetime investigation;
fix/frame still NOT RUN without causal evidence; no old-nonce replay/late-add.


## Empty-world diagnostic packet — verified options, missing completion

Code3d3108da3f42a2e85266d364d4fbca443e8d5509; own run6cb7c8f7fc31442f8844b88fa96d06bd,
PID64849/birth1791108039777097. Fresh signed isolated startup/public SDK only.
509Python/62Node/all22 stages PASS,18 SDK async ASan/UBSan cases including
success-null-world and getter/region failure;13 backend/3 inert PASS.
Checks ZIP SHA25694cdfc5b9726396c47c09e922446dafb0bdfe9b6d7c390810c7f0d11bbe168ae;
CRC/member hashes PASS. Raw audit preserved; unchanged CLI auth heuristic reviewed.
Exact target SDK getter signatures/suites verified; no private or invented API.
Actual fixture/apply/BuildID/reverse key again passed. Readback API errors all0:
time1/24,step1/24,worldtype8(enum1),downsample1/1,matteSTRAIGHT(enum0).
Thus wrong requested time/type/downsample/matte is not supported by this run.
Async request submitted, no callback/native result before controller deadline;
rendered region/world/counter/pixels remain UNKNOWN, not zero measurements.
Timeout is new observed outcome, not proof of its cause or a fixed null world.
No speculative fix selected. No changed synchronous path or relaxed acceptance.
Supervisor preserved own host: no fresh cleanup-safe/resource release proof.
Asked user to close only this disposable test project without saving; until
fresh no-AE verification, exact own pair remains installed and must be retained.
No UI/project inspection, foreign session termination or plugin deletion.
EW01–06 DONE preparation/diagnostic;EW07 partial cause UNKNOWN;EW08–10 fix/final
frame NOT RUN (causal evidence missing);EW11 pending own closure/retirement;
EW12 source/status/evidence/research publication/CI in progress. C1 PARTIAL,
ordinary late-add NOT RUN. Prior failures/evidence unchanged.
Next after closure: account for pending async callback/receipt lifetime and
completion scheduling using exact supported contract/controlled diagnostics;
do not replay this nonce or treat non-completion as proof of invalid options.


## Accepted12-step empty-world diagnostic packet

User authorized12-step causal pass. Baseline d8ffb3e8d389b4da0c6735b18b86f3b47d1543cd,
clean research branch; rules8.0.0/132b7cd. Existing C1 Development/Validation,
public SDK/main-thread/resource/color/IPC diagnostics and TASK-CLOSE/CLEANUP.
EW01–03: restore state, exact SDK signatures, own layer/request facts.
EW04–06: reproduce success-null-world in fake SDK regression; bounded public
option readback and receipt rendered-region diagnostics; signed fresh build,
full source-bound checks, no-AE admission, separate own startup diagnostic.
EW07–10: causal decision; minimal fix and fresh validation only if evidence
supports it. No speculative route switch, world fabrication or weakened pixels.
EW11–12: safe own cleanup, retained evidence/status, research push/exact CI.
Acceptance: own64x48 fixture/exact installed key/BuildID; new marker execution,
nonnull SDK world and independent bit-exact ARGB8 oracle; actual target AE.
New read-only SDK25.6_61 APIs: LayerRenderOptionsSuite2/version2 GetTime,
GetTimeStep/GetWorldType/GetDownsampleFactor/GetMatteMode; RenderSuite5/version8
GetRenderedRegion(receipt,A_LRect*). Only main-thread, valid owned option/receipt.
Getter outcomes are diagnostics, never substituted for existing acceptance.
ROI/effects getter absent from this suite: no API invented. Own layer nominal
bounds/fixture and documented NewFromLayer(all effects) remain separate facts.
A2024 author report describes async receipt memory issues, without target build
or causal proof for our null world; no synchronous switch justified by it:
https://community.adobe.com/questions-529/help-with-aegp-renderandcheckoutlayerframe-async-55775
No private calls/attach/late-add/main merge/release/foreign project operations.
Tests/live status NOT RUN until new exact source evidence. Prior evidence retained.


## Latest completed packet — precise empty-world boundary

Source6e0f9a82fea16682edbaf4b2238370b3e4d73466; own run47acf998a1614934a26d5d622217b32b,
PID62306/birth1791107003431261. Exact signed two-bundle/public SDK startup only.
Fresh509 Python/no skips,62Node/22stages PASS; checks ZIP SHA256
ed1f6030406def92d358d8ead6aa7a8f774bcb3d31ff694aaca7f7b55c4d8b6e,
CRC/member hashes PASS.13 SDK backend/16 async diagnostic/3 inert cases PASS.
Actual nonOCIO/color/fixture/apply/identity/reverse key796 passed again.
Callback READY, uncanceled, error0, matching request ID, nonnull receipt.
AEGP_GetReceiptWorld returned error0 but null world: diagnostic stage world-handle,
observer phase copy. Type/width/height/rowbytes remain unobserved (zero defaults),
not measured dimensions of an empty world. No pixel bytes accepted; no render
counter increase established. Cause below this boundary remains UNKNOWN.
Native PARTIAL_UNKNOWN/listed-applied-frame-not-run; resource cleanup PASS/safeYES.
Supervisor OWNED HOST STOPPED, no-AE independently verified. Exact own pair retained
outside discovery, hashes match; other plugin entries unchanged. No user closure
needed for this run. Earlier native/supervisor failures remain immutable.

Progress: corrected color gate and actual own Apply are proven; the frame failure
now has a precise API/output boundary. RUN12 remains OPEN, C1 PARTIAL, ordinary
late-add NOT RUN. No percentage, runtime safety or release acceptance inferred.
Next causal packet: inspect the actual layer options/time/effects selection and
rendered-region contract using exact SDK and bounded own diagnostics; add the
observed success-with-null-world refusal to regression; isolate the minimal
supported correction only after evidence. Do not replace async with synchronous
render, fabricate a world, weaken counter/pixel acceptance, or replay old nonce.
Source/status/evidence reconciled; research-only push and exact final-SHA CI
must be recorded separately. No main merge/release/private calls/late-add.


## Frame boundary follow-up within the accepted packet

Corrected5756bb4:674c5faf816044c782fb21a01032a607 on own PID59873 passed public
nonOCIO/color checks, created the exact64x48 fixture, applied exact key796 and
confirmed complete own BuildID/seed through generic effect call and reverse key.
Fresh source509 Python/62Node/22stages and13 SDK backend/16 async/3 inert PASS;
checks ZIP SHA256 d61da8e8dd4153f16b2b04108a6fab24980a169ab97d7b1165563074175c6c64.
Native result PARTIAL_UNKNOWN/listed-applied-frame-not-run, cleanup PASS/safeYES.
Render-started/render-suite journals exist; no accepted frame. The exact failing
callback/world/counter/snapshot check is UNKNOWN; no render fix justified yet.
Owned shutdown timed out10seconds; user confirmed closure. Fresh no-AE and exact
two-bundle retirement with before/after hashes/other entries unchanged PASS.
Original native/supervisor partial and cleanup-timeout results remain immutable.

Add bounded main-thread diagnostics only to the existing async capture: fixed
validation stage, public API numeric error and own callback outcome; own world
size/type/stride only. Callback still only writes plain data and release-publishes
completion; no SDK/filesystem/project work added to worker. Callback fields read
only after acquire/completion. Receipt/options retention/release, rejected world,
exact counter increase/owned snapshot and pixel acceptance unchanged. No raw
exception, pointer, profile name, foreign project or host output journal.
SDK25.6_61 AE_GeneralPlug.h5339–5391: callback ID/cancel/error/receipt contract and
CheckinFrame world ownership;5247–5257 NewFromLayer includes all effects.
Existing public suite versions/options/time/route remain; no synchronous switch.
16 existing SDK async cases must also assert diagnostic stage/callback/size facts
and omission of callback fields while pending, with sanitizers. Build/check fresh
identified bytes before a separate targeted frame diagnostic; no replay.
RUN10–11 Apply/identity DONE; RUN12 real frame OPEN; RUN13 own closures/retirements
DONE. Final source/status/Evidence/research-only publication still required.


## Resumed14-step color packet — observed None token, guarded normalization

User accepted14-step continuation. Baseline fb011ca3d162b6f37e2b625326906e2d88e47f03;
rules8.0.0/132b7cd, C1 Development/Validation. API-SOURCE, Debugging, NATIVE
color/main-thread/resource ownership, TOOLS diagnostic/IPC, TASK-CLOSE/CLEANUP.
Prior PID55115 independently absent; exact old pair retained with before/after
hashes and unchanged other plugin entries. Original failure journals unchanged.
Executed prepared be38af2:96f709a54f8a4ad09c6e2dc547c73330 once; new owned PID57799.
Exact key796 again. Fixed facts: final working-space-mismatch/value=none-token.
The getter is exactly None after setting empty string. No fixture/Apply/frame.
UI Color tab could not be operated; no color-engine observation inferred from UI.
Own empty8bpc project visually confirmed, normal Quit requested; save dialog
awaits Don't Save after computer-use lost access. User asked to close exact test.

Correction scope: recognize only empty or exact None under the already exact
AE25.6x101 host gate; retain false linear flags, depth8 and all project guards.
Add public SDK AEGP_ColorSettingsSuite6 / kAEGPColorSettingsSuiteVersion6=7
(frozen AE25.1), AEGP_IsOCIOColorManagementUsed(plugin_id,A_Boolean*).
Acquire/release through existing RAII on main thread; refuse before depth/color
mutation on SDK error or OCIO=true; recheck for owned snapshot/cleanup. No profile
names/paths, private AEGPD functions, engine switch or preference mutation.
[Adobe color-management documentation](https://helpx.adobe.com/in/after-effects/desktop/adjust-colors/color-management/color-management.html)
states Working Color Space=None disables project color management. SDK25.6_61
AE_GeneralPlug.h lines3097–3100/3152–3154 is the exact new API authority.
The read-only SDK engine guard plus strict token/flags will be checked in the next
fresh candidate; ordinary startup/frame acceptance remains separate from hot-add.

| Tasks | Acceptance/current state |
|---|---|
| RUN01–03 | Baseline/source/closure/own pair retirement/fresh signed admission DONE |
| RUN04–05 | Own launch and fixed getter fact DONE; None observed, original result retained |
| RUN06–09 | Minimal representation fix plus public nonOCIO guard, refusal regression, exact fresh build/full checks IN PROGRESS |
| RUN10–12 | Corrected own launch/fixture/Apply/reverse/actual frame CONDITIONAL NOT RUN |
| RUN13 | Empty session Quit requested; Don't Save pending user; own install retained |
| RUN14 | All source/Evidence/status/publication/exact CI require final reconciliation |

All A/B/C1/C2/D, writer/reader/lifetime/reentry/partial-failure/reload/release
obligations retained; no private call/late-add/third-party changes/main merge/release.
Private evidence: aehl-color-facts-9xahsxfo. No repeated consumed request.


## Color packet handoff — preparation complete, second host run pending

Final diagnostic code source be38af2aad3fb32cab1b9d5f1aa3027712e0805c.
Fresh nonce96f709a54f8a4ad09c6e2dc547c73330; manifest SHA256
20b15caa089705d3268cef5b83a4e2c4ddd193e2b980b2f5f497bbe26d58719b.
Signed arm64 marker/observer, exact exports, SDK74 unchanged, prospective
supervisor admission PASS; own control empty, not installed or consumed.
Full exact-source509 Python/no failures/errors/skips,62 Node and all22 stages
PASS. AEHL-checks-p7bt1y19.zip SHA256
21edd90ea60e6543dfd194bdad3cd3d763d068e8705c69114b57e2572f0667f7;
CRC PASS. Actual script36 model cases and actual SDK fake backend11/async16/
inert3 PASS; none establishes an AE frame. Raw static audit retained: one
unchanged argparse CLI heuristic fingerprint e2999cfe8b5b3a6bd27f0a62 manually
reviewed; unsupported C++ manually reviewed; runtime/release not certified.
395 baseline files and256 non-Markdown files outside scoped edits unchanged;
no deletions, foreign plugin modifications, private calls or release actions.

| Tasks | Current outcome |
|---|---|
| COLOR01–05 | DONE: source/rules/contracts, staged fixed diagnosis, negative tests and exact signed build/full checks |
| COLOR06 | DONE: one own normal startup/key796; final working-space postcondition failed; original partial result retained |
| COLOR07 | OPEN: actual getter/category unknown; no causal fix justified |
| COLOR08–09 | PARTIAL: next bounded diagnostic built/tested; causal-fix build conditional |
| COLOR10–12 | NOT RUN: fixture/Apply/reverse/real frame depend on color acceptance |
| COLOR13 | PENDING: PID55115 closure requested after unreliable modal notification UI; exact retained installation unchanged |
| COLOR14 | Source/docs/selected private evidence reconciled; research push and exact final-SHA CI require separate receipt |

Next action after user closure: independently verify no AE/aerender; retain the
exact old two-bundle installation with hash/other-entry checks; verify exact new
manifest/source/own-project authority; run the prepared nonce once. Inspect only
fixed color facts and existing own journals. No unchanged retry or relaxed
profile acceptance. Original failed result is immutable; a later cleanup receipt
must remain separate. C1 stays PARTIAL; hot-add, render and release unproven.


## Color diagnostic observation and next bounded probe

Executed source38672db3c0228e796c7d75c30394926420646adb, nonce
0db57ae5c24c4c1fbd8bc8e2b540d35c, manifest SHA256
142fe5fe1beed4def8742a0b66999659656cf81df5cdb223d7bbe1605d465a94.
Own normal startup returned key796. Native result PARTIAL_UNKNOWN/create-fixture;
color diagnostic final/working-space-mismatch. All three setters returned and
post-setter blank/unsaved/depth8/queue guards passed. The actual workingSpace
value and cause remain UNKNOWN; this does not justify accepting another profile.
Apply/reverse/frame NOT RUN. Full exact-source regression509 Python/no failures/
errors/skips,62 Node/22 stages PASS;11 SDK backend/16 async/3 inert PASS.
AEHL-checks-wuf2vmq0.zip SHA256
9184409f3fa3b10e3685582e23a03a1d45b7d0503ce70abb4a28f553db73bb73.
The first offline prototype d537f30 was never installed: prepare refused an
outdated7-case admission prefix;38672db corrected it to the actual11-case gate.
Both candidates and all original results retained.

Test PID55115 is preserved pending safe closure. A settings-dialog inspection
produced the AE modal-script notification and did not establish the color engine
or workingSpace value. UI input was unreliable; user asked to close this exact
empty diagnostic project without saving. No forced stop, foreign session access,
or automatic cleanup success is claimed. Original supervisor failure remains.

Next diagnostic only classifies the failed getter into fixed categories: null,
undefined, empty, exact None token, other-string, other. No arbitrary profile name,
raw error, host paths or settings are retained. Empty-string acceptance and all
mutation guards remain unchanged; facts are not a fix or frame acceptance.
36 actual-script model cases and native normalization rejection tests cover this
bounded observation; model checks are not host behavior. Fresh source-bound
build/checks required; a second owned startup requires confirmed closure and
fresh no-AE preflight. COLOR07 causal fix, COLOR10–12 Apply/frame and COLOR13
cleanup remain open. COLOR14 final publication/CI is not yet complete.
Private evidence retained under aehl-color-cause-1le8564d; no merge/release or
late-add claim. Earlier A/B/C1/C2/D/reentry/lifetime/recovery gates unchanged.


Updated: 2026-10-04. Branch: `research/ordinary-plugin-discovery`.

Source of current verified state: [DEVELOPMENT_STATUS](DEVELOPMENT_STATUS.md).
Accepted standard: **8.0.0**, `v8.0.0` peeled to
`132b7cd32873ba7328e3128ffbb33e1929b74d45`, adopted on 2026-10-03.
Canonical [AI_ENTRYPOINT](https://github.com/ios3kov/AE-Development-Rules/blob/132b7cd32873ba7328e3128ffbb33e1929b74d45/AI_ENTRYPOINT.md)
and its selected AE Development Rules modules, plus `AGENTS.md`, apply.
Historical plans/evidence remain preserved and must not
be treated as current approval.
Migration scope/evidence: [rules adoption](RULES_ADOPTION_8_0_0_2026-10-03.md).
Current bounded [compatibility inventory](C1_COMPATIBILITY_2026-10-02.md) records exact AE/candidate scope.

## Active14-step packet — isolate color preparation before fixture/render

Baseline ee4b51bb2795733563a09af08f9783dfc8f80d1c; clean research branch.
Rules8.0.0/132b7cd, AI_ENTRYPOINT first; C1 Development/Validation. Debugging,
API-SOURCE, NATIVE main-thread/render ownership, TOOLS bounded diagnostic/IPC,
TASK-CLOSE and CLEANUP apply. Existing contract unchanged; no Stage0 restart.
User accepted14-step packet with “Делай”. Prior exact startup key PASS remains
historical, Apply/frame NOT RUN. Prior sessions closed and bundles retained.

| Tasks | Acceptance/check | Planned dependency |
|---|---|---|
| COLOR01–02 | Restore exact rules/source/evidence; selected SDK UtilitySuite6 and scripting property contracts | Required before code |
| COLOR03–05 | Fixed diagnostic subcauses per color stage; no raw errors/foreign project data; negative/no-later-mutation tests; fresh signed identified pair and full checks | No relaxed color/ownership/Apply guards |
| COLOR06 | One fresh owned startup, exact key, own color diagnostic | Only no foreign AE/aerender; consume once |
| COLOR07–09 | Minimal fix only after observed cause; regression/source audit and second fresh signed pair | Conditional on causal evidence |
| COLOR10–12 | Color/fixture → key/Apply/BuildID/reverse → actual64x48 ARGB8/new render/full pixel oracle | Each existing safety guard must pass |
| COLOR13 | Exact own session/resource cleanup, retain pair outside discovery; foreign data untouched | Fresh proof/authority; no forced unknown stop |
| COLOR14 | Reconcile all tasks/source/docs/private evidence, publish research only and exact CI | No merge/release/hot-add claim |

API inventory: local SDK25.6_61 AE_GeneralPlug.h UtilitySuite6/ExecuteScript uses
UTF-8 when platform_encodingB=FALSE; optional result/error handles retain existing
bounded locked/copied/freed ownership. [Scripting Project documentation](https://ae-scripting.docsforadobe.dev/general/project/)
reports workingSpace string/None as empty and two linear properties Boolean read/
write. This is maintained community documentation, not a live AE25.6 contract;
the isolated authorized test distinguishes exact host behavior. No new host APIs.
No cache/preferences/quarantine/third-party changes, worker AEGP, private writer,
unverified unload/reentry, or unchanged consumed retry. All A/B/C1/C2/D, append/
reload/recovery/compatibility/release obligations and previous evidence retained.

## Current result — own startup key confirmed; color fixture gate open

Baseline d5967fe; correction code831c6cea7e2fef08252a709dd74bbdcbad09ac9a.
Two different owned startup attempts completed within the accepted packet:

| Gate | Exact result |
|---|---|
| Prior44-byte own match | Three full787-entry snapshots returned its31-byte prefix/key796; strict guard refused before mutation |
| Fresh31-byte compact match | PASS: three complete snapshots0/1001/3080ms; exact1/key796; matches builder/callback/PiPL/config |
| Candidate |831c6ce:a8d8013686e84eef8e247ce48c579a5b; signed own marker+observer; SDK74 unchanged |
| Manifest SHA256 |6fe4f9200e0879a92eb819d7866d2a917d1089926ebbefa5762d91d2a1fe34c8 |
| Fresh offline regression |508 Python/no failures/errors/skips;51 panel+11 snapshot Node;22 stages PASS, AEHL-checks-byuuy9mf.zip |
| Native guards |17 name-observation+36 core ASan/UBSan;16 async/7 backend/3 inert; own registration adapter/independent pixels PASS |
| Actual blank-project preparation | begin and SDK depth8 confirmed; color-started exists, color-adjusted absent |
| Native result |PARTIAL_UNKNOWN/create-fixture/key796; exact color subcause not yet journaled |
| Apply/reverse/actual AE frame |NOT RUN; no successful color preparation/fixture, no frame acceptance |
| Private entry/late-add/ownership |NOT RUN/UNKNOWN; ordinary startup key is not these proofs |
| Cleanup |Previous PID46466 empty inspection/normal Quit/exact retirement PASS; current PID50612 closed by user; independent no-AE/aerender/exact retirement PASS |

The correction passes the old enumeration gate without weakening byte equality.
Full nonce/source BuildID remains; compact match carries96 identity bits. A
prefix/display observation still never authorizes Apply. The31-byte constraint
is observed in this target AE25.6x101/macOS arm64, not asserted for every SDK/host.

Current session changed only the authorized empty diagnostic project's depth/
color preparation; no comp/solid/Apply/frame success. Automatic review denied
normal Quit because the title is dirty and empty-panel evidence was insufficient.
User chose “Закрою AE самостоятельно”, then confirmed “закрыл”. Independent
no-AE/aerender PASS; exact own pair retained outside discovery with unchanged
before/after maps and other plugin entries. No indirect stop. Original supervisor
failure remains unchanged; separate compact-closure-retirement.json records closure.

Private evidence root: aehl-name-projection-live-zz_eap2e; cause/closure of first
attempt, new source checks/raw audit/manual review, signed manifest, regression
archive and compact-live-reconciliation.json. Raw audit267 text/136 unsupported/
no omissions: unchanged local argparse CLI heuristic fingerprint
 e2999cfe8b5b3a6bd27f0a62 retained with manual disposition.403 tracked paths remain;
392 baseline paths and253 non-Markdown paths outside intentional changes intact.
Final docs-only reconciliation does not alter tested/built non-Markdown bytes.
Exact final research remote/CI and private archive receipts follow publication.

Next: after safe own-session closure, isolate the color-script failure with bounded
own diagnostic subcauses/property checks; do not guess a color-route fix or replay
a consumed run. Then fresh guarded fixture/Apply/reverse/real AE frame. Only after
that startup baseline can the writer/reader/ownership/partial-failure gates advance.
All previous A/B/C1/C2/D, append/reload/recovery and release obligations retained.

## Current correction — observed own match-name projection

One owned startup attempt of e0451d1/9e09478c2faf completed. Three full main-thread
Effect Suite snapshots (787 entries;1/1034/3079ms) found our display-identifiable
marker at opaque key796, but returned31 bytes of the44-byte registration match.
Registration callback completed once/result0; exact own resident-image binding
and registration arguments matched config. Strict exact-match guard refused
before begin/fixture/Apply/frame. This establishes an own startup projection
mismatch, not late-add, descriptor ownership, or a general SDK length contract.
The location of truncation inside the host remains UNKNOWN.

Owned PID46466 was inspected as empty Untitled Project, normally Quit, and
independently absent together with aerender. Exact two own bundles retained
outside discovery; other plugin entries and original failed result unchanged.
Private receipts: aehl-name-projection-live-zz_eap2e, name-projection-cause.json
and closure-retirement.json. Earlier prepared archives remain immutable.

Next authorized correction: fresh marker match `AEHL.M.` plus24 hex nonce digits
(31 ASCII bytes/96-bit identity), while retaining the full nonce/BuildID and exact
byte equality/unique-key guard. Apply never accepts display/prefix/truncated names.
Builder and supervisor must share encoding; diagnostic retention covers both own
prefixes. Required before one new owned run: name-bound/refusal regressions,
full identified checks, source/manual audit, fresh signed pair/SDK74/sanitizers,
independent pixels and prepare. Conditional real key/Apply/reverse/AE-frame and
cleanup follow only their existing guards. No consumed candidate replay.
All private publication/render lifetime/reentry/partial-failure gates, A/B/C1/C2/D,
append/reload/recovery and release obligations remain open. Research only.

## Current packet — Own name/key projection and timing

Baseline79f07b2; user accepted12-step packet. C1 Development/Validation under
rules8.0.0, normal-startup/public-SDK diagnostics only. Own ABI v2 exposes the
same immutable name/match arrays passed to the host registration callback.
Three complete read-only snapshots at monotonic0/1/3second offsets run through
main-thread idle; no sleep/worker AEGP/registration retry. Only own identifiable
name/match/key observations are journaled; display-only/prefix observations never
authorize Apply. Original exact unique key/build/reverse/frame guards retained.
Fresh codee0451d1/nonce9e09478c2faf: SDK74 stable, signed exact exports, ABI/state/
callback metadata/refusals/independent pixels/async16/backend7/inert3 PASS.
506 Python/no failures/errors/skips,62 Node/all22 offline stages PASS;15 new
projection and36 prior core sanitizer cases PASS; raw/manual audit reviewed.
Live stages BLOCKED: unrelated AE PID40212 exists; user asked to save/close and
confirm. That session is untouched. No install/AE launch/request/project read or
mutation; candidate control empty and unconsumed, exact supervisor prepare PASS.
[NAME-01–12 mapping](C1_OWNED_STARTUP_FRAME_2026-10-04.md). Next: after explicit
closure and fresh no-AE preflight, consume this identified candidate once.
ProductC1 PARTIAL; key/apply/frame and private/late-add/lifetime/reentry/partial-
failure/release gates remain open. No merge/release or unchanged consumed retry.

## Previous packet — Marker startup/load observation

Baseline `166c727027ab482a3d7991a99f877d9d67276107`, rules8.0.0.
After user-confirmed closure/no-AE preflight, corrected793efe4b67ae was consumed
once. Own startup/observer/live suite PASS; marker still absent before mutation.
Adding the standard callback was not sufficient. Actual PiPL348 bytes match the
independent SDK/Rez template exactly. No installed marker key, Apply or frame.

User authorized exact PID30555 window inspection and normal closure if empty.
UI confirmed empty Untitled Project/32bpc, normal Quit and independent no-AE/
aerender PASS. Both old own installations retained outside discovery with exact
before/after maps; other plugin entries unchanged. Original failure unchanged.

New diagnostic reads only sampled own-marker registration start/completion/error
and setup counters through a bounded versioned export, after exact own resident
image/SHA binding. No new load, manual registration or SDK selector. Binding
failure remains UNKNOWN. Optional observation cannot alter refusal/cleanup.
Fresh13945c4/c8bda7ee9b77: SDK74, exact signed exports, state/refusal/oracle,
16 async/7 backend/3 inert,505 Python/no skips,62 Node/all22 stages PASS;
raw/manual audit reviewed. One owned startup PID33086 bound the exact own resident
image, registration started/completed1, host callback result0, GLOBAL/PARAM_SETUP
counts0. Effect Suite still finds no exact marker match; key/Apply/frame NOT RUN.
Callback success is not installed-key publication proof. Exact user-authorized
PID33086 inspection confirmed empty Untitled Project/32bpc; normal Quit and
independent no-AE/aerender PASS. Exact own bundles retained outside discovery;
before/after maps PASS, other plugins and original failure unchanged.
Next: trace own match-name/key projection and publication timing before another
trial. [LOAD-01–07 mapping](C1_OWNED_STARTUP_FRAME_2026-10-04.md).
ProductC1 PARTIAL; private late-add/reader/reentry/lifetime/recovery/release gates
remain open. No merge/release or unchanged candidate retry.

## Previous packet — Resumed startup registration diagnostic

2026-10-04; baseline `bb05448f0e54edfaca7aeb39e088699f81a1e353`.
User explicitly resumed the separate owned AE test after the preparation-only hold.
The prepared e6cbac34a5bc candidate was consumed once: owned startup/live suite
PASS; native REFUSED at `enumeration-marker-absent`, before any project mutation.
No installed marker key, Apply or frame; late registration/private calls NOT RUN.
Owned PID23266 was preserved because native cleanup-safe proof was unavailable;
subsequent read-only process inventory found it absent and another AE PID27219
running. No window inspection or closure performed. PID27219 remains untouched;
no new startup or retirement while AE runs. Installed own bundles retained.

Primary SDK25.6_61 review found a missing standard host-invoked
`PluginDataEntryFunction2` export. Minimal marker/build/adapter correction uses
the exact SDK callback type, forwards opaque data unchanged, supplies the same
name/match/category/entry/API/reserved metadata as PiPL, and propagates errors.
Three registration checks plus existing synthetic pixel/identity/refusal tests
PASS with ASan/UBSan. Bundle eFKT/FXTC and PiPL13/29 already match SDK/sample.
This is a verified conformance correction; causality for host absence UNKNOWN.
Fresh code4218dbe: signed diagnostic793efe4b67ae, SDK74, three registration checks,
16 async/7 backend/3 inert/independent pixels and supervisor prepare PASS. Full
505 Python/no failures/errors/skips,62 Node/all22 stages PASS; raw audit reviewed.
Original-symptom live verification remains NOT RUN. New startup depends on user-confirmed AE closure/no-existing-AE
preflight. C1 PARTIAL; private implementation and release remain BLOCKED.
[Task/acceptance/evidence mapping](C1_OWNED_STARTUP_FRAME_2026-10-04.md).

## Previous packet — Enumeration diagnostic preparation only

2026-10-04; clean baselineb0140e6d528097e060f9fa7feba3b9fe950700a8.
[12-step packet/scope/acceptance/evidence](C1_OWNED_STARTUP_FRAME_2026-10-04.md).
User limited the accepted packet to preparation without AE launch. New exact
signed diagnostic paire6cbac34a5bc:74 SDK pins,16 async/7 SDK backend/3 inert
checks, independent marker oracle and supervisor prepare PASS.400 baseline
source hashes unchanged; retained exactb0140e6 CI/7134746 offline checks are
source-bound, not current live proof. Existing AE18624 left untouched.
No installation/AE launch/project read or change/request/Apply/frame. Enumeration
subcause remains UNKNOWN; productC1 PARTIAL, private/release gates BLOCKED.
Steps1–3 DONE;4–10 NOT RUN/conditional;11 no own resources allocated;
12 documentation/source/audit/evidence/research publication reconciliation.
Runtime remains pending at the user's request; do not launch until resumed.

## Previous packet — Owned normal-startup/frame calibration task mapping

2026-10-04; baseline27bfb5e987d6eba644a5136f464aa960c9493c51.
[Current LIVE-01–08 scope, results and evidence](C1_OWNED_STARTUP_FRAME_2026-10-04.md).
Executed21c315e: exact owned AE startup/observer/live Effect Suite PASS, blank/
unsaved/dirty/queue/host/color-type guards PASS; enumeration REFUSED before
mutation. Installed marker key, Apply and real frame NOT RUN; exact enumeration
subcause UNKNOWN. Full505 Python/no skips,62 Node/all22 stages and16 async/
7 SDK-backend/3 inert checks PASS for that source. These are offline tests.
User authorized inspection of exact PID15349 and closure if empty; UI confirmed
empty32-bpc project, normal Quit and independent AE/aerender absence PASS.
Exact own installations retained outside discovery; no active test session.
Finer enumeration refusal stages preserve all rejection gates; prepared offline,
not a live result. Fresh identified offline checks/publication are reconciled in
private receipts. Final offline repair7134746:505 Python/no skips,62 Node/all22 stages,
36 core/16 async/7 SDK-backend/3 inert cases and exact signed/74 SDK/independent
pixels PASS. Prepared inert build was not installed or run in AE. Final docs-only
commit retains tested code; exact remote/CI and private closeout receipts are
recorded separately at the checkpoint evidence root.
Next: identify enumeration subcause, then establish normal
startup key/apply/marker/frame control. C1 PARTIAL; private late-add and release
BLOCKED. All historical evidence/retained obligations remain.

## Previous packet — startup calibration implementation and remaining lifetime

2026-10-04; clean baseline `6dd5efb6997108957815f2a5321d0e3b17663a12`.
User accepted the proposed16-task package. C1 Development; rules8.0.0,
API-SOURCE/TASK-CLOSE/CLEANUP, NATIVE render/ownership and TOOLS diagnostics,
Engineering testing/build identity apply. Existing product, all A/B/C1/C2/D,
append/reload/recovery/release and executable refusal obligations remain.
Added scope: isolated public-SDK marker/observer and owned offline harness,
independent pixel oracle and identified offline builds. No AE install/launch/
attach/private call, late registration, native fault injection, merge or release.
Private evidence root recorded in the resulting checkpoint. Research unknowns
block only dependent private-host work; public-SDK preparation continues.

| ID | Observable acceptance / check | State |
|---|---|---|
| CAL-01 | Trace render override/cache ownership; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-02 | Trace sequence-data copy/destruction ordering; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-03 | Trace callback/deleter/module lifetime; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-04 | Trace remaining selected UI/render catalog readers; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-05 | Trace selected reentry boundaries; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-06 | Trace enclosing compensation after partial publication; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-07 | Define completed-registration boundary with explicit unknowns; exact bounded evidence or unresolved edge recorded | PARTIAL; bounded evidence checked, full contract remains open |
| CAL-08 | Implement ordinary deterministic marker effect; exact bounded evidence or unresolved edge recorded | IMPLEMENTED; focused offline checks PASS, host validation NOT RUN |
| CAL-09 | Implement independent pixel oracle and comparisons; exact bounded evidence or unresolved edge recorded | IMPLEMENTED; focused offline checks PASS, host validation NOT RUN |
| CAL-10 | Implement acquired public Effect Suite observer; exact bounded evidence or unresolved edge recorded | IMPLEMENTED; focused offline checks PASS, host validation NOT RUN |
| CAL-11 | Implement opaque-key enumeration/apply/reverse-key harness; exact bounded evidence or unresolved edge recorded | IMPLEMENTED; focused offline checks PASS, host validation NOT RUN |
| CAL-12 | Implement one-shot/deadline/owned-project refusal protections; exact bounded evidence or unresolved edge recorded | IMPLEMENTED; focused offline checks PASS, host validation NOT RUN |
| CAL-13 | Build exact identified artifacts offline; exact bounded evidence or unresolved edge recorded | DONE offline at ea6d92a; signed bytes/Build ID/SDK/resource/oracle/inert/refusal checks PASS |
| CAL-14 | Run focused/affected/full available regression and review refusals; exact bounded evidence or unresolved edge recorded | DONE offline;498 Python/no skips,62 Node/22 stages PASS; raw audit reviewed; AE NOT RUN |
| CAL-15 | Reconcile checkpoint/source/SDK/evidence and cleanup ownership; exact bounded evidence or unresolved edge recorded | Source/SDK/evidence preservation PASS; final documentation-only reconciliation receipt; no deletion |
| CAL-16 | Commit/push research branch and inspect exact CI; exact bounded evidence or unresolved edge recorded | Postcommit acceptance: exact remote SHA + both workflows success; independent publication-final.json receipt, no merge/release |

## Previous packet — publication contract and concrete dependencies

2026-10-04, clean baseline `0ee3317555f4e2f37837724699b9f8f0c70ccd1c`. User: execute the proposed ten-stage packet.
Rules8.0.0; C1 Development, Standard file-only research; dependent private live
work Critical/BLOCKED. API-SOURCE/TASK-CLOSE/CLEANUP, NATIVE lifetime/threads
and TOOLS diagnostics apply. Acceptance is bounded original-file dataflow and
explicit remaining gaps, not runtime safety or hot-add. Existing product,
executable refusal, A/B/C1/C2/D/reload/recovery/release obligations remain.
Evidence workspace: `/private/tmp/aehl-publication-contract-yd3r3doa`. No installation/live/private call authorized by this packet.

| ID | Observable acceptance / check | State / evidence |
|---|---|---|
| PUB-01 | Concrete ordinary factory/canonical clone selection | DONE statically; actual virtual route checked |
| PUB-02 | Selected UI/immutable/thread-local sequence-data methods | DONE statically; exact tables and SDK flags |
| PUB-03 | Descriptor/nested ownership through clone/destruction | PARTIAL; raw factory/sequence links and local owners distinguished; transitive lifetime open |
| PUB-04 | Retained routine/code/callback lifetime | PARTIAL; queried provider/raw entry/module keep flag distinguished; complete lifetime open |
| PUB-05 | Selected name/index/UI catalog readers/protection | PARTIAL; selected mutex/owner paths checked; full readers and nested callbacks open |
| PUB-06 | Registration match-name target/reentry boundary | DONE for selected ordinary two-instruction getter; other callbacks open |
| PUB-07 | Preparation/publication/commit | PARTIAL; post-mutation preferences can fail; notify byte is not demonstrated commit |
| PUB-08 | Partial-error compensation | PARTIAL; local unwind checked; whole-operation compensation UNKNOWN |
| PUB-09 | Known-good startup calibration procedure | DONE as preparation; marker/suite instrumentation missing; live BLOCKED/NOT RUN |
| PUB-10 | Independent checks/docs/evidence/commit/push/exact CI | DONE for bounded closure; exact receipts retained beside original archive |

[Exact publication/factory checkpoint](C1_PUBLICATION_CONTRACT_2026-10-04.md).
51 complete bodies/51 windows/4525 instructions,1133 direct branch checks,
nine scalar fields,two getter bodies,20 encoded rebases/one import bind PASS.
17 overlapping historical bodies excluded:34 nonoverlapping bodies/2093
instructions in the stated corpus. Eight original and seven SDK pins/previous
SEQ archives preserved. Five bounded tasks DONE /five PARTIAL; product PARTIAL,
adapter/trials BLOCKED, registration/apply/render NOT RUN. No executable/profile/
refusal/product change. Source/docs/raw-audit/exact publication receipts retained
at the evidence workspace; full local executable regression NOT RUN for Markdown
only. Next: override/cache/sequence lifetime and enclosing partial-failure
compensation; reviewed marker/suite instrumentation for conditional startup
calibration. No unchanged scan, private trial, merge/release or evidence deletion.

## Previous packet — sequence and render dependencies

2026-10-04, clean baseline `983a28b16d005b6854e696626877cd8c6052096d`.
Rules8.0.0 / AI_ENTRYPOINT first; API-SOURCE, TASK-CLOSE, CLEANUP,
NATIVE ownership/threads and TOOLS bounded diagnostics. User authorizes the
maximum connected offline continuation. Existing executable refusal policy,
product and all A/B/C1/C2/D/reload/recovery/release obligations are retained.

| ID | Observable acceptance / check | State / evidence |
|---|---|---|
| SEQ-01 | Reconcile CTX/reader/dispatch evidence, exact files/SDK/source and remote baseline | DONE; unchanged original/SDK/archives; baseline remote and both workflows success |
| SEQ-02 | Trace command16 selection into actual apply task, including table binding | DONE statically;3 encoded rebases and full DoCommand/DoTask bodies; live NOT RUN |
| SEQ-03 | Trace ordinary sequence creation and canonical-effect resolution | PARTIAL; NewGuts/constructor/canonical lookup boundary inspected; full TDB factory/virtual selection unresolved |
| SEQ-04 | Establish selected sequence construction/clone/destruction owner transfers | PARTIAL; index/sequence-data/parameter handles versus local FCSpec owner distinguished; transitive ownership open |
| SEQ-05 | Follow selected frame/node/dispatch consumers to retained objects or later catalog lookup | DONE for selected static SmartRender path; sequence index→same FLT registry→retained FCSpec→dispatch |
| SEQ-06 | Compare affected writer state with selected consumer dependencies, synchronization and reentry | PARTIAL; shared registry mutex/retain-before-unlock established for selected lookup; complete coverage/reentry/atomicity open |
| SEQ-07 | Trace bounded errors/partial cleanup; distinguish local unwind from full registry recovery | PARTIAL; local cleanup paths reviewed; full compensation UNKNOWN; native fault injection NOT RUN |
| SEQ-08 | Independently check original bytes, review/docs/source/audit, retain evidence and commit/push | DONE for bounded closure;33 bodies/6558 instructions,26 new/6085;1673 branches,7 fields,3 rebases PASS |

[Exact sequence/render checkpoint](C1_SEQUENCE_RENDER_DEPENDENCIES_2026-10-04.md).
Packet/product PARTIAL:4 bounded tasks DONE /4 PARTIAL. No executable/refusal/
profile/product change or AE launch/attach/process read/install/private call.
Original A/B/C1/C2/D/append/reload/recovery/release obligations retained.
Private live work remains Critical/BLOCKED; registration/apply/render NOT RUN.
Source/docs/audit/exact publication receipts retained beside the original archive
at `/private/tmp/aehl-sequence-render-3vrnri_6`; full local executable regression
NOT RUN for Markdown-only changes. No deletion of evidence/originals.
Next: concrete factory/derived sequence ownership and code/callback lifetime,
writer callback/reentry and remaining reader/partial-failure boundaries.

## Previous packet — complete host operation

2026-10-04, clean baseline `12ef175fb72b6f9047127b8466bb6c5eb52747af`.
The user requested the maximum connected offline packet after the supplied model
reports were reconciled. Rules8.0.0 / AI_ENTRYPOINT, API-SOURCE, TASK-CLOSE,
NATIVE ownership/thread and TOOLS bounded diagnostics apply. Standard file-only
research; dependent private host execution remains Critical/BLOCKED.

| ID | Observable acceptance / check | State / evidence |
|---|---|---|
| CTX-01 | Reconcile existing metadata/context/owner/publication evidence and exact source pins; do not recount historical findings as new | DONE; four archives/48 historical windows, seven SDK pins |
| CTX-02 | Trace ordinary FCSpec construction and transfer into the known writer; complete selected original bodies and ownership/error exits | DONE statically; retained routine owner at FCSpec+c0/c8; live identity NOT RUN |
| CTX-03 | Follow the enclosing setup/caller through mandatory post-publication work; separate per-module operation from startup batch | PARTIAL; resource/provider setup lanes and post-add readiness differ; complete phase/virtual contract UNKNOWN |
| CTX-04 | Distinguish reader visibility V from completed registration C and partial failure; mark unresolved transitive/indirect behavior UNKNOWN | PARTIAL; error after add possible, complete compensation/atomicity unproved |
| CTX-05 | Correlate changed state with selected apply/render dependencies and retained lifetimes; do not infer complete reader coverage | PARTIAL; queued numeric-index apply and conditional later catalog lookup identified; full frame/sequence ownership UNKNOWN |
| CTX-06 | Independently check original bytes/capture/archive/source preservation, review actual changes, update status/handoff and commit | DONE for bounded closure;22 bodies/2267 instructions,629 raw branches,7 scalar/2 owner fields; exact source/docs/audit/publication receipts retained |

No AE launch/attach/process read, install, scan, callback replay, private call,
fault injection or teardown. The original product and A/B/C1/C2/D/reload/recovery/
release obligations and executable refusal policy remain unchanged. This packet
can finish its bounded research checks while a legal late-entry and actual
registration/apply/render remain unproved. Preserve originals and private evidence.

[CTX checkpoint and next dependency](C1_COMPLETE_HOST_OPERATION_2026-10-04.md).
Packet PARTIAL:3 DONE /3 PARTIAL; bounded offline collection/checks completed.
Next: command16→apply-task selection, sequence/FCSpec owner transfer and actual
frame dispatch/callback read set, plus complete per-module phase/error boundaries.
Do not repeat callback-context discovery or the established static reader bridge.
Evidence retained in `/private/tmp/aehl-complete-operation-7gyvoc6k`; full local
executable regression NOT RUN for Markdown-only changes. Native gates remain open.
357 tracked-Markdown local links/189 tables/diff PASS;241 non-Markdown and372
other baseline files preserved. Raw scanner1/review_required reviewed without
suppression; eight checks completed/Git-index N/A on the owned exact-hash snapshot.

## Previous reader bridge — offline continuation

Clean baseline `f22671b88e91945423e8ae87935d4caec780e1b3`, rules8.0.0 /
AI_ENTRYPOINT; C1 Development research. The user's continuation resumes the
previously deferred READ tasks. Standard file-only collection; private host work
remains Critical/BLOCKED. [Exact evidence](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md).
No AE process access, install, preferences/project change, callback replay or
private call. Product and existing ResourcePassGate refusal policy retained.

| ID | Acceptance / check | State |
|---|---|---|
| READ-01 | Reconcile supplied reports against exact SDK and original evidence | DONE for bounded facts; seven SDK pins match |
| READ-02 | Map original suite table to complete reader bodies | DONE;23 rebases/SDK slots,12 bodies/1787 instructions,417 raw branch checks |
| READ-03 | Trace key consumers to writer storage and identify ownership boundary | Static bridge DONE; common FLT singleton/vector and local FCSpec owner; live suite/effect identity PARTIAL/NOT RUN |
| READ-04 | Separate catalog mutation, descriptor lifetime, reentry and partial failure | PARTIAL; actual full render/UI/callback read set, late context and recovery UNKNOWN |
| READ-05 | Verify/document/publish bounded evidence and preserve source/SDK/history | DONE for documentation;217 links/39 tables/diff,241 non-Markdown/372 other baseline files unchanged, raw scanner1 reviewed; exact checks/publication receipt retained; native gates remain open |
| NEXT-CTX | Trace complete per-module host context creation, prepare/commit and error outcomes | Next offline block; distinguish registration, first apply and first render |
| NEXT-LIVE | Calibrate one known-good startup effect through actual acquired suite/key/apply | BLOCKED until instrumentation/safety/current authority; no late writer trial |

The suite/key→FLT writer correspondence is now established statically for the
selected files, replacing the earlier symbol-only lead. It does not establish
safe late host invocation or render-independent publication. Preserve all
A/B/C1/C2/D/release and append/reload/recovery obligations. Full local executable
regression NOT RUN for these Markdown edits; no old CI/scanner/runtime result
is promoted to current verification. Capture/check/publication receipts retained
under `/private/tmp/aehl-effect-suite-readers-gxz1e__3`; no deletion needed.

## Checkpoint correction — previous text-only scope

The user's instruction limited that pass to checkpoint corrections
without new search. Baseline clean `0d29d70070cd1131b56255052962c962d66a3a6d`.
Rules8.0.0 /AI_ENTRYPOINT, API-SOURCE, AI-STATE, TASK-CLOSE and CLEANUP apply.
Reuse already inspected crash-log and exact SDK sources; no further file-body
research, native experiment or executable policy change.

| ID | Acceptance / check | State |
|---|---|---|
| DOCFIX-01 | Correct crash-log provenance, Effect Manager inference and H5/H6/H8; distinguish public-key mapping, affected readers and partial failure | DONE; scoped text review |
| DOCFIX-02 | Preserve H1/H2/H3/H9, product/A/B/C1/C2/D/release and current native refusal policy; scope safe conditional H4/H5/H8 plans | DONE; unchanged executable bytes |
| DOCFIX-03 | Verify links/diff/unchanged executable and SDK bytes; commit/push, record exact CI state and retain evidence | DONE for documentation; exact publication/check states in private closeout |

[Revised checkpoint](C1_WEB_RESEARCH_RECONCILIATION_2026-10-03.md) preserves the
original report through its immutable commit link. Mutation safety must match
the actual read set; global render drain is one possible mechanism. Successful
session-resident append does not inherently require unregister; partial-failure
atomicity/recovery still requires proof. This distinction does not silently
remove retained reload/recovery product obligations or weaken ResourcePassGate.
Adapter remains unbound, native implementation/trials BLOCKED and registration /
apply / render NOT RUN. Existing research CI37154912122 and macOS CI37154912113
passed on0d29d70; those results are historical for this documentation revision.
167 local links/table shapes/diff checks PASS,241 non-Markdown files unchanged,
all373 files outside the four edited documents preserved. Local full executable
regression NOT RUN for this text-only scope; no old scanner/CI is promoted to a
new source PASS. Exact commit/remote/automatically triggered CI state and retained
receipts: `/private/tmp/aehl-reader-route-d6u09f1y`. No cleanup removal needed.

## Reader-side registration route — historical preliminary pass

The user's next independent report sharpens the question from a presumed global
render stop to the actual mutable read set. Start from clean
`0d29d70070cd1131b56255052962c962d66a3a6d`, accepted rules8.0.0 /AI_ENTRYPOINT;
API-SOURCE, AI-STATE, TASK-CLOSE and CLEANUP. C1 file-only research; native safety
remains Critical. Preserve product, existing refusal policy and all open gates.
No AE process access, suite acquisition, launch/attach, install or private call.

| ID | Task / acceptance | Check / dependency | State |
|---|---|---|---|
| READ-01 | Reconcile new sources and exact public key/suite contract | Crash-log versions/architecture and SDK25.6_61 Effect Suite5 declarations read before scope correction | DONE for bounded source facts |
| READ-02 | Locate target reader implementations in original files | Existing aelib/FLT/MEE file pins; six selected MEE symbol/body-boundary candidates, no disassembly or actual suite proof | PARTIAL; further research deferred |
| READ-03 | Link public key consumers to registry writer if substantiated | No complete reader-body review or live suite mapping performed | NOT RUN; deferred |
| READ-04 | Separate mutation safety, failure atomicity and successful-record lifetime | Conceptual correction incorporated in DOCFIX; no alternative native contract established | Documentation only |
| READ-05 | Reconcile documentation and retain evidence | Owned preliminary inventories retained; current closeout is DOCFIX-03 | Retained; body research deferred |

Global render drain is one possible protection, not an established necessity for
every hypothetical insertion route. All consumers of actually changed state must
remain safe, including lifetime and reentry. Rollback of partial failure differs
from unregister of a successfully published record. These research distinctions
do not yet establish an alternative executable safety contract.
The user's later text-only instruction superseded further READ collection in that
pass. Saved symbols were locations for a possible future investigation, not proof
that the acquired live Effect Suite points to them. No additional source search
or original-body capture followed in that pass. The 2026-10-04 continuation above
resumes this research while retaining the live-operation boundary.

## External research reconciliation — previous bounded pass

The user's online-research request and supplied independent reports continue C1
research from clean `ecc6c28eeea72bcca81e1aae7d1ad70abd95bcec`. Rules8.0.0,
AI_ENTRYPOINT first; API-SOURCE-001, AI-STATE-001, TASK-CLOSE-001 and CLEANUP-001.
Research/documentation scope; native ABI/thread/admission/recovery remains Critical.
Preserve AE2025/macOS arm64/SDK25.6_61, ordinary third-party registration→apply→render
without restart, and A/B/C1/C2/D/release. External proposals are evidence to review,
not authorization for installing, launching/attaching AE or invoking private code.

| ID | Acceptance | Check / dependency | State |
|---|---|---|---|
| NET-01 | Pin external primary sources and exact local baseline/SDK | Seven exact SDK files, immutable guide/author commits, attachment hashes | DONE |
| NET-02 | Reconcile registration, selector, flags, locking and rollback claims |14 claim verdicts against exact SDK and original repository evidence | DONE |
| NET-03 | Identify useful new evidence without substituting another host | Plugin-owned callback/thread coverage added; Windows/substitute-host scope retained | DONE |
| NET-04 | Order falsifiable next checks around actual safety prerequisites | Context/owner/admission/inverse proof before dependent live calibration/late trials | DONE |
| NET-05 | Close documentation packet with current checks and retained evidence |164 local links/diff PASS,241 non-Markdown/seven SDK files unchanged; raw scanner1 manually reviewed; exact publication/CI state in private closeout receipt | DONE for documentation research |

No product implementation or native experiment is included in this packet.
[Source audit and next dependency order](C1_WEB_RESEARCH_RECONCILIATION_2026-10-03.md)
retain native UNKNOWN/BLOCKED/NOT RUN and product PARTIAL explicitly. No supported
public late route was found; absence of a documented API is not proof of universal
impossibility. No product implementation, safety contract or release gate is closed
by source/documentation checks.
Local full executable regression is NOT RUN for these four Markdown-only changes;
automatically triggered CI is tracked for the exact published SHA in the closeout
receipt, never inherited from b01ae48. Retain the owned scanner snapshot, raw
finding/review and source checks; no deletion or historical evidence rewrite needed.

## Suspend-context scope and conditional host adapter — previous twelve-block pass

User accepted the next9 main /3 conditional steps with “делай”. Start from clean
45a7aa4d6ab92e87e0db81ee419166b1db094e92 on research/ordinary-plugin-discovery;
tested historical code9921ab0. Rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45,
AI_ENTRYPOINT first. C1 Development research; native owner/thread/admission/ABI
Critical, bounded original-file collector Standard. API-SOURCE, RENDER-001,
TASK-CLOSE/CLEANUP and production-engineering apply. Retain ordinary-third-party
no-restart product and A/B/C1/C2/D/release. No arbitrary private invocation,
destructive lifecycle, thread suspension, unchanged scan or user-state mutation.

| ID | Task / observable acceptance | Check and dependency |
|---|---|---|
| SUS-01 | Determine actual suspend-context mechanism and scope | Fixed-pin original definition/import inventory, selected complete bodies before capture; distinguish cooperative context from host transaction |
| SUS-02 | Establish continuous new-work exclusion | Trace scope enter/leave/control/admission; demonstrate caller-held exclusion throughout registration or retain UNKNOWN |
| SUS-03 | Establish actual running work/MFR and callback drain | Selected suspend/wait/resume paths reconciled with EXE worker/housekeeper/notify; complete coverage required |
| SUS-04 | Cover all registry consumers | Original registry/render archive/pin reconciliation; uncovered readers stay explicit |
| SUS-05 | Safe actual existing factory acquisition | Initial receiver/retention/private ABI/thread/full owners; do not substitute guessed invocation |
| SUS-06 | Whole-effect failure recovery | Registry/canonical/preferences inverse across publication/error; prior evidence retained |
| SUS-07 | Implement substantiated research/refusals | Fixed bounded original-evidence collection, no mock as native host proof; actual native design depends on01–06 |
| SUS-08 | Verify exact implementation | Focused/full tests, original independent review, raw scanner/manual review and exact-source CI |
| SUS-09 | Close packet | Docs/task reconciliation, commit/push, source-byte and owned-only cleanup/retention evidence |
| SUS-10 | Actual AE adapter | Conditional on supported01–06 contracts and mandatory checks; otherwise BLOCKED/unbound |
| SUS-11 | Registration→apply→render without restart | Conditional on10 and current safe exact-candidate environment; otherwise BLOCKED/NOT RUN |
| SUS-12 | Repeat/error recovery trial | Conditional on11 and complete demonstrated recovery; unknown outcome stops once |

Initial research follows U_SuspendContext imports exposed by the EXE lifecycle
review, alongside related U_RenderContext use in item stage scopers; identify
original defining image and complete
symbol boundaries before capture. Reuse unchanged EXE/factory/registry evidence
with original identities; no repeated whole-body capture. Each capture<=4096,
existing output caps unchanged. Unknown native contracts block dependent work;
independent authorized research continues. Final task states and exact evidence:
[current checkpoint](C1_SUSPEND_CONTEXTS_2026-10-03.md).

Exact tested/pushed code b01ae48ea8ee56a1994940933f8e327dd6902e94:27 complete
original U bodies/3788 instructions, current-context TLS transfer/callback-local
Gate/per-context weak activation ownership. Original import/body/pointer review
corrects initial scoper linkage: BEE uses U_RenderContext::GetCurrent/GetState,
not a direct suspend-context acquisition.4 helper/79 collector focused,494 full
Python/no skips,62 Node/all22 steps PASS;376 source-byte proof. Independent47
scalar/5 pointer/2 owner-slot/4 import-ordinal and12 historical archive/pin checks
PASS; SDK/Apple layouts unchanged. Raw scanner1/review_required,253 text/123
unsupported/no omissions,all9 checks; sole local CLI false positive reviewed
without suppression. Private receipts suspend-closeout-b01ae48-xmz2dk8k;
only proven fresh scanner checkout removed. Both exact-source CI37153356616 /
37153356615 completed/success; synthetic builds/reload/rollback/archive checks
are not AE proof or release approval. Five Markdown closure records with241
non-Markdown files unchanged; final source/remote/retention proof preserved.
Packet **PARTIAL:4 DONE /5 PARTIAL /3 BLOCKED**,01/07/08/09 DONE,
02–06 PARTIAL,10–12 BLOCKED / NOT RUN. Actual adapter/trials BLOCKED,
native backend unbound, registration/apply/render NOT RUN. Original product/all
gates retained. Next requires a supported continuous all-consumer/MFR admission/
drain boundary, safe retained factory acquisition/private ABI/thread and complete
registry/canonical/preferences recovery; per-context transfer alone insufficient.

## Concrete executor, completion and conditional host adapter — previous twelve-block pass

2026-10-03 continuation from clean5f2230fcf31bc0b6fe933e12130b02ae2c5b2ef8,
research/ordinary-plugin-discovery. User accepted the proposed9 main /3 conditional
blocks with “делай”. Rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45,
AI_ENTRYPOINT first; C1 Development research. Native ABI/thread/admission/lifetime
Critical; bounded file-only collector Standard. API-SOURCE, RENDER-001,
exact-source checks, TASK-CLOSE/CLEANUP and production-engineering apply.
Original ordinary-effect/no-restart product and A/B/C1/C2/D/release retained.

| ID | Task / observable acceptance | Check and dependency |
|---|---|---|
| EXE-01 | Identify actual BEE executor and its ownership | Original fixed-pin nlist/body/data review of concrete creation/use/destruction; distinguish indirect slot from established concrete type |
| EXE-02 | Establish exclusion of new jobs | Trace actual scheduler/admission paths and continuous caller-held scope; request cancellation alone insufficient |
| EXE-03 | Establish running-job completion including MFR | Complete selected worker/finish/wait paths and owner/thread coverage, no queue-empty shortcut |
| EXE-04 | Establish notification/completion callback lifetime | Original notify/PostCompletionRoutine and executor ownership; return or local callback destruction does not prove execution/drain |
| EXE-05 | Reconcile all effect-registry consumers | Reuse original registry/render evidence with archive/pin checks; explicitly retain uncovered consumers |
| EXE-06 | Establish safe existing factory access | Reuse existing-only acquisition/initial receiver/private ABI/thread findings; unresolved contract remains UNKNOWN |
| EXE-07 | Establish full failure recovery | Reuse publication-before-error and inverse coverage; registry/canonical/preferences recovery required |
| EXE-08 | Implement substantiated changes/refusals | Only supported bounded research changes; actual native implementation depends on01–07, no owned mock as host proof |
| EXE-09 | Verify and close exact packet | Focused/full checks, original independent review, raw scanner/manual review, both exact-source CI, docs/commit/push/owned cleanup |
| EXE-10 | Actual AE adapter and mandatory checks | Conditional on01–07 contracts; otherwise BLOCKED and native backend unbound |
| EXE-11 | Controlled registration → apply → render | Conditional on10 plus current safe disposable AE environment/exact candidate; otherwise BLOCKED / NOT RUN |
| EXE-12 | Actual repeat/error recovery trial | Conditional on11 and demonstrated recovery; unknown outcome stops once, no speculative retry |

Initial missing concrete targets: BEE Birth/Death (executor creation/ownership),
Scheduler_ScheduleWork79438c, WorkThread_ExecuteRoutine7acde4,
ItemNotify7e431c, WorkList_RemoveWork7b9cc8 and PostCompletionRoutine7abcc4.
Select exact original symbol names and next-defined-text ends before capture;
split bodies over4096 bytes into fixed contiguous windows without relaxing caps.
Follow only concrete missing targets exposed by those bodies; reuse QUE's14
unchanged bodies and existing factory/registry archives. File inspection only:
no AE install/launch/attach/session read/unchanged scan, private host call, foreign
retain/release/teardown, thread suspension or user-state mutation. Main/merge/
release remain outside this research packet. Unknown native contracts block
dependent implementation/trials; independent authorized research continues.

EXE initial selection recorded before capture: Birth7901b4–790918,
Death790f2c–791170, ScheduleWork79438c–7953f0 (fixed contiguous windows
79438c–79538c and79538c–7953f0), ExecuteRoutine7acde4–7ad27c,
RemoveWork7b9cc8–7ba0cc, ItemNotify7e431c–7e48cc and
PostCompletionRoutine7abcc4–7ac64c. Seven next-defined-text bodies /eight
windows /3192 instructions. Exact names/pin selected from original nlist;
no live execution or admission/completion claim. Body over4096 bytes split
without changing the existing limit.

Concrete target selected before transitive capture: pinned dvacore factory
139cc–14564 installs ThreadedWorkQueue vptr39dee0. Original table selected
39ded0 /15 words (zero header plus14 plain chain rebases, not initial22-word
span that crosses separate RTTI/binds). Actual slots: +10 CallAsynchronously
14da0, +20 Terminate15004, +48 Flush15450, +50 Pause15b64,
+58 Resume15c70, +60 BlockWhilePaused15d7c. New complete bodies selected:
WorkerMain147d8–14c30, D1 14c30–14d8c, CallAsynchronously14da0–14ff4,
Terminate15004–15240, Flush15450–15b64, Pause15b64–15c70,
Resume15c70–15d7c, BlockWhilePaused15d7c–15ea4, Push17bb0–17dd4,
Flush callback18644–1864c. Concrete type/slot/owner findings are file evidence,
not callable private ABI/thread or universal admission/drain proof. Death
terminates queues and destroys global owners/map; never used as a live gate.

Selected completion/Gate bodies: BEE scoper78f8b0–78fb6c /78fc28–78fe90,
completion worker7ac64c–7ac8a4; dvacore Gate Open243bbc–243c24 /
Close243c24–243c38. Total23 complete bodies /24 windows /5901 instructions /
14 rebases. [EXE implementation checkpoint](C1_CONCRETE_EXECUTOR_2026-10-03.md).
Exact clean tested/pushed code9921ab0df7ee20d601854821431cf1aedc45d66b.
10 parser/5 executor/78 collector focused,489 Python/no skips,62 Node/all22 steps
PASS;373 tracked files match Git/working/scanner/runner. Independent original
5901-instruction/32-field/14-rebase review and11 historical archive/pin checks
PASS, exact SDK/Apple layouts unchanged. Raw scanner1/review_required retained:
250 text/123 unsupported/no omissions/all9 checks completed; local argparse
false positive manually reviewed without suppression. Research CI37152252624
and macOS CI37152252660 completed/success at exact9921ab0; CI synthetic controls
and archive checks are not AE runtime proof or release approval.

Final reconciliation in [EXE checkpoint](C1_CONCRETE_EXECUTOR_2026-10-03.md):
**PARTIAL:3 DONE /6 PARTIAL /3 BLOCKED**. EXE-01 bounded original identification,
08 research implementation and09 verified closure DONE;02–07 PARTIAL;
10–12 BLOCKED / NOT RUN. All original captures/corrections/history retained;
only proven fresh scanner checkout removed. Five Markdown closure records,
239 non-Markdown files unchanged from tested source, final private receipts in
build-ae-hot-loader/executor-closeout-9921ab0-of5lojlu. Backend unbound, actual
registration/apply/render NOT RUN; original product and all gates retained.
Next requires continuous all-consumer/MFR admission/drain, safe retained factory
acquisition/private ABI/thread and full registry/canonical/preferences recovery.

## Work-queue admission/completion and conditional host adapter — eleven-block pass

2026-10-03 continuation from clean a9500852c00a95f9e4d5760b34b30558d160bbf0,
research/ordinary-plugin-discovery. Accepted rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45;
AI_ENTRYPOINT first. Stage C1 Development research; native ABI/thread/admission/
lifetime Critical, bounded file-only collector Standard. API-SOURCE, RENDER-001,
exact source, meaningful verification, TASK-CLOSE/CLEANUP and reused
production-engineering workflow apply. Original ordinary-third-party/no-restart
product and A/B/C1/C2/D/release retained. No new product/target/API approval inferred.

| ID | Task / observable acceptance | Check and dependency |
|---|---|---|
| QUE-01 | Locate original BEE cancellation implementation | File-only framework/dependency/symbol inventory, exact original pin/architecture/UUID; select missing complete bodies before capture |
| QUE-02 | Establish admission control for new work | Follow queue producer/submit/control boundary; distinguish request cancellation from enforceable caller-held exclusion |
| QUE-03 | Establish actual completion/drain coverage including MFR | Follow complete selected cancel/wait/join/finish paths and callback/ref ownership; do not infer drain from a return or count snapshot |
| QUE-04 | Determine coverage of registry/effect consumers | Reconcile queue entry controls with prior original registry readers/dispatch/render/archive evidence; no unproved universal coverage |
| QUE-05 | Establish safe retained existing factory access | Reuse unchanged factory acquisition/owner/thread evidence; concrete initial receiver/private declaration/thread contract still required |
| QUE-06 | Establish full failure recovery | Reuse original publication-before-error/cleanup evidence; identify full registry/canonical/preferences inverse or retain UNKNOWN |
| QUE-07 | Implement substantiated changes/refusal controls | Only an evidenced research component unless actual native contracts established; no further owned/mock stand as host proof |
| QUE-08 | Verify exact candidate and reconcile packet | Focused/full runner, raw scanner/manual original review, both exact-source CI, source/evidence/docs/commit/push/owned-only cleanup |
| QUE-09 | Actual AE adapter | Conditional on01–06 supported/reviewed actual acquisition/thread/owners/admission/drain/recovery, otherwise BLOCKED and backend unbound |
| QUE-10 | Controlled registration → apply → render | Conditional on09 plus current safe disposable AE environment and exact candidate/fixture; otherwise BLOCKED / NOT RUN, no speculative private invoke |
| QUE-11 | Actual repeat/failure recovery trial | Conditional on10 outcome and demonstrated recovery; preserve original user state; unknown outcome stops once, no automatic retry |

Initial new scope: locate only BEE candidate files and aelib dependency imports;
bounded named work-queue cancel/admit/submit/wait/join/stop/finish symbol inventory
in that candidate and already-pinned aelib/dvacore/FLT. Record new file pin and
exact selected complete-body ends before disassembly. Reuse ADM SDK header and
factory/registry evidence with original source identities/byte/pin checks.
No AE install/launch/attach/session read/unchanged scan, user-thread suspension,
foreign retain/release/teardown or host gate bypass; no main mutation/merge/release.
Unknown contracts block dependent native design/operation; independent bounded
research continues. Packet count is a scoped plan, not a numeric rules maximum.

Original BEE.dylib31,373,056 bytes, arm64 UUID161300f373f83ebca751959df40a073b,
SHA256817b9de9c6d57b5d6988b634842090e1528fe817a5685c8d1ff358553c6660ca.
aelib original dependency names BEE.dylib. Ordinary nm output exceeds2MiB and
8MiB caps; preliminary refusals retained, no global collector cap relaxed.
Use selected original arm64 nlist records instead (271,537 entries,7,871,712
string bytes). Initial complete missing bodies (next-defined-text symbol ends):
BEE_WorkQueue_Cancel78e840–78ea80, Pause78ec34–78f100,
Resume78f2b4–78f7b4 and bee::WorkQueue_Item::SetCancel7e2250–7e2374.
Four windows /844 instructions. Inspect complete wrappers first; select only
concrete missing transitive producer/wait/complete targets afterwards if needed.

Selected transitive scope before capture: Table_Cancel_Item7b8d34–7b9b38,
Table_Add7975b4–797778, RemoveItem7b4e48–7b5028,
GetCancelHandlerCopy7e16e4–7e17b0, SetStage7e18b4–7e19e0,
Canceled7e1fcc–7e1fe0, SchedulerPause7e1fe0–7e2048,
SchedulerPaused7e2048–7e2100, SchedulerStarted7e2100–7e21d4,
Execute7ac8f4–7acde4. Ten next-defined-text bodies /1702 instructions.
These fill the concrete cancellation/transition/producer gaps exposed by the
first four bodies; no claim of a complete host call graph.

QUE final checkpoint: [BEE queue scope and full reconciliation](C1_WORKQUEUE_CONTROLS_2026-10-03.md).
Exact clean tested/pushed code a24d8a2f5d0b06234d839005f36cc44749f0478f.
QUE-01/07/08 DONE (research); QUE-02–06 PARTIAL; QUE-09–11 BLOCKED / NOT RUN.
Packet PARTIAL:3 DONE /5 PARTIAL /3 BLOCKED.14 complete bodies /2546 instructions;
8 parser/77 collector focused,481 full Python/no skips,62 Node/all22 steps PASS.
Independent original14-window/25-field and10 historical archive/pin checks PASS;
raw scanner1/review_required manually reviewed without suppression. Research
CI37149834498 /macOS CI37149834507 completed/success at exact candidate.370
source-byte proof; evidence retained/owned scan clone removed. No caller-held
all-reader/MFR gate, actual retained factory/thread ABI or full registry/preferences
inverse established; original product/all A/B/C1/C2/D/release obligations retained.
Native backend stays unbound; actual registration/apply/render NOT RUN. Do not
substitute further one-item cancellation or an unchanged scan for these gates.

## Host admission, render drain and concrete remaining owners — ten-task pass

2026-10-03 continuation from clean **2685ca657dba7c2613b1902e9937697f3c78cc36**.
Stage C1 Development research, rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45;
AI_ENTRYPOINT first. Native admission/lifetime/thread/ABI Critical; bounded
file-only research/collector Standard. API-SOURCE, RENDER-001, meaningful checks,
exact source, TASK-CLOSE and CLEANUP apply; production-engineering workflow reused.
Original arbitrary ordinary-effect/no-restart scope and A/B/C1/C2/D/release retained.

| ID | Task / observable acceptance | Check / dependency |
|---|---|---|
| ADM-01 | Identify a concrete provider preventing new registry/dispatch entry | Exact SDK25.6_61 render queue/idle/async contracts and bounded FLT/aelib/dvacore admission-related symbol inventory; private candidate bodies selected before capture |
| ADM-02 | Establish completion/drain coverage including MFR | Distinguish queue/request/foreground/host-wide controls; reviewed complete selected bodies and official contracts, no zero-count/idle shortcut |
| ADM-03 | Establish safe existing factory acquisition and retention | Reuse existing-only/full-owner code; actual initial reachability/thread/private ABI still required, no foreign call based on matching symbols |
| ADM-04 | Resolve concrete remaining object and callback dependencies | Follow PluginImpl+e8 through typed GetMatchName/SetMatchName and exact original fields before labelling it a provider; selected missing bodies only |
| ADM-05 | Establish full failure recovery | Reconcile original publication-before-error/inverse scope; admission control alone cannot supply registry/preferences/canonical rollback |
| ADM-06 | Implement evidenced adapter | Actual host adapter conditional on01–05; otherwise implement only newly substantiated research scope, keep backend unbound |
| ADM-07 | Verify refusal/error/reentry/lifetime behavior | Meaningful controls for newly changed collector/boundary, no synthetic host PASS or weakened gates |
| ADM-08 | Verify exact candidate | Full runner/raw scanner/manual original review and both exact-source CI; exact artifacts/evidence retained |
| ADM-09 | Controlled registration/apply/render experiment | Only after01–05 contracts/safe identified adapter/current disposable AE environment established; otherwise BLOCKED, no install/launch/attach/read/scan/private invoke |
| ADM-10 | Reconcile all tasks, evidence/docs/status and cleanup | Preserve historical/mistaken preliminary interpretations with correction; explicit partials/blockers/owned-only cleanup |

Initial scope: exact public SDK queue state, idle hooks and async request APIs;
file-only admission/cancel/suspend/lock/drain/guard symbol inventory in already
pinned FLT/aelib/dvacore, plus PluginImpl match-name methods and the referenced
dvacore ImmutableString lifetime methods. Reuse original receiver/render/registry/
object-owner/admission archives rather than recollect unchanged bodies. Record
concrete missing window bounds before disassembly. No app/SDK/project/plugin/
preferences mutation, user-process suspension/termination, foreign retain/release/
teardown, unchanged scan, main mutation, merge or release. Unknown contracts block
dependent native design/operation; independent bounded research continues.

Selected complete missing bodies (next-defined-text symbol ends, original arm64
nlist): PluginSupport GetMatchName4d25c–4d264, SetMatchName4d264–4d330 and
ImmutableString D1 2714–275c; dvacore ImmutableString D1 de00–de48 and
ScopedThreadSuspend D1 2d1fc4–2d1ff4; aelib capsule CancelRender2dd68–2dfb0.
Six windows /247 instructions (initial arithmetic252 corrected before acceptance). Candidate names are discovery, not host contracts;
the suspend destructor is inspected only for its scope, never invoked. No new
body from the unchanged factory/registry/render archives is captured.

Implementation checkpoint: [selected admission contracts and field correction](C1_ADMISSION_CONTRACTS_2026-10-03.md).
PluginImpl+e8 identified as match-name ImmutableString using typed SetMatchName,
GetMatchName and two complete string destructors; earlier provider interpretation
is corrected with history preserved. Scoped GUID cancellation and one-thread
resume do not establish host-wide admission/drain. Added fixed six-body/247-anchor
collector and exact SDK25.6_61 header excerpts/pin. Three new refusal tests first
failed against missing implementation; duplicate anchor-name regression caught
and corrected;76 focused methods PASS. Actual safe acquisition/thread/full
callback graph/admission/drain/whole-effect rollback still UNKNOWN. Full clean
candidate runner/raw scanner/original review/both CI pending; adapter/trial
BLOCKED, registration/apply/render NOT RUN.

Exact local checkpoint ae5ca5cd30bf3e2aa1538dc3659e4ebe939a8f25:76 focused /
471 full Python/no skips,62 Node/all22 stages PASS;367 tracked-source-byte proof.
Six new bodies/247 instructions and SDK excerpts retained; independent original
eight-window/677-instruction/20-field review and nine historical archive/pin
checks PASS. Raw scanner1 retained,244 text123 unsupported/no omissions;
local CLI false positive manually reviewed, no suppression. Both exact-source
CI37147989601/37147989620 pending. Owned scanner clone removed after byte proof;
original files and retained evidence preserved. Final task reconciliation pending
CI; actual adapter/trial remains BLOCKED.

ADM-08 scope correction before implementation: Research CI37147989601 native
job111275777106 FAIL, panel job PASS. Downloaded artifact11283247492 confirms
aggregate Python timeout120.058s, no Python summary and subsequent stages NOT RUN;
local complete suite114.341s. Preserve this FAIL and its exact ae5ca5c identity.
Change only aggregate suite budget to bounded480s, keep individual stage120s,
per-test native limits/output limits/failfast/owned-process cleanup intact; expose
stage budgets in the report. Acceptance: real worker evidence/control confirms
selected aggregate versus individual budget, existing actual timeout/failure
controls still fail safely, then clean new-source runner/scanner/manual/both CI.
No repeated AE operation or suppression of the original failure. Original file
archive may be reused with unchanged collector bytes and historical source.

Final ADM reconciliation: [checkpoint](C1_ADMISSION_CONTRACTS_2026-10-03.md).
Exact repaired/tested/pushed b693169b3b25bfc660ba0bb27f0859965144833c:76 collector /
25 runner focused /472 Python/no skips62 Node/22 stages PASS;367-source proof.
Both CI37148392586/37148392471 completed/success at exact b693169. Original
ae5ca5c timeout FAIL and artifact retained; aggregate480s/individual120s budgets
and actual watchdog guards verified. Collector unchanged with historical ae5ca5c
archive; final original eight-window/677-instruction/20-field and nine prior
archive/pin review PASS. Raw scanner1 preserved, manual local CLI false positive
review, no suppression. Private final retention/source/remote closure recorded;
235 non-Markdown files unchanged through docs-only handoff. Only two fresh owned
scanner clones removed, original app/SDK/user state/evidence preserved.
ADM-07/08/10 DONE within recorded scope;01/02/03/04/05/06 PARTIAL;09 BLOCKED.
Whole ten-task packet PARTIAL:3 DONE6 PARTIAL1 BLOCKED. +e8 type resolved as
match-name string; actual inner callbacks/full graph/thread/acquisition/all-reader
admission/MFR drain and whole-effect recovery still required. Actual AE adapter/
trial BLOCKED, registration/apply/render NOT RUN. Original product/A/B/C1/C2/D/
release/remaining compatibility and regression obligations preserved.

## Actual factory object owners and host prerequisites — twelve-task pass

2026-10-03 continuation from clean **4a89b3ffeea929015156f65b32a8bcdc0ef3c637**.
Stage C1 Development research; accepted rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45,
AI_ENTRYPOINT first. Native ownership/ABI/reentrancy Critical; fixed file collector
Standard. API-SOURCE, source identity, meaningful refusal checks, TASK-CLOSE and
CLEANUP apply. SDK25.6_61 inventory reused; no new public Adobe API requested.
Original ordinary-effect/no-restart scope and A/B/C1/C2/D/release stay retained.

| ID | Task / observable acceptance | Check / dependency |
|---|---|---|
| OBJ-01 | Establish baseline, rules and bounded original-file scope | Current clean branch/pins; previous immutable receiver/admission/identity archives verified before reuse |
| OBJ-02 | Identify factory-held module and plug-in references | Constructor/vector insertion/GetModules/final destruction original dataflow; distinguish roster from effect registration |
| OBJ-03 | Trace module-held plug-in/PiPL owners | Complete selected module constructor/destructor/getter bodies and Init owner fields; returned ownership versus copied address |
| OBJ-04 | Trace plug-in implementation and image ownership | Selected PluginImpl lifetime/module getter and ASL unload-policy delegates; identify unresolved indirect callbacks |
| OBJ-05 | Reconcile acquisition/call/release/thread and initial reachability | Existing-only class reference, original teardown paths and actual thread evidence; unsupported private contract remains UNKNOWN |
| OBJ-06 | Review partial failure, reentry and transitive destruction | Complete selected unwind/owner-release paths; no inferred universal callback graph |
| OBJ-07 | Reconcile host-wide admission and render drain | Reuse original registry-consumer/render evidence; selected mutex/counter cannot certify every reader |
| OBJ-08 | Reconcile whole-effect rollback | Reuse original publication/lazy-global/cleanup evidence; identify actual inverse or retain NO-GO |
| OBJ-09 | Implement substantiated research component | Fixed owner-scope file collector with exact pins/bounds/source and refusal checks; actual callable AE adapter conditional on OBJ-03–08 |
| OBJ-10 | Verify exact candidate and original evidence | Focused controls/full runner/raw scanner/manual original/native review and both exact-source CI; private retention hashes |
| OBJ-11 | Decide concrete controlled AE diagnostic | Prepare/run only if actual receiver/thread/owners/admission/drain/rollback and safe current environment established; otherwise BLOCKED with precise dependencies |
| OBJ-12 | Reconcile all tasks, status and owned cleanup | Plan/checkpoint/status/handoff/compatibility/evidence; explicitly retain blocked adapter/trial and original obligations |

Initially reuse complete factory receiver/admission/identity and host transaction
bodies. New file-only symbol selection is restricted to AELibraryPluginVideoFilterModule,
AELibraryVideoFilterModule, PluginImpl and ASL Module lifetime/getter/unload-policy
methods. Record exact missing complete-body windows here before disassembly.
Selected missing complete bodies (next-defined-symbol ends, original arm64 nlist):
MEE module constructor3df8–3e9c, complete destructor3efc–3fe8, deleting
destructor4010–4024, retained cache handback576c–5974, module last-owner
9560–959c, base constructorbacc–bb68 and base destructorbb68–bbb4;
PluginSupport complete PluginImpl destructor4bd14–4bd58. Eight new windows,
325 instructions (the preliminary planning count351 was incorrect). Reuse PluginImpl base constructor/destructor/Init/module getter
from provider-factory, complete constructor from provider-isolation, and ASL
destruction/unload flag/table from entry-lifetime; do not recapture these bodies.
To resolve the selected last-owner virtual target, also select only five serialized
MEE vtable slots: module D1/D0 at ee760–ee770 (two words), module control
D1/D0/zero-shared at ef900–ef918 (three words). Decode original chained rebases
with exact pointer-format/fixup/target checks, never interpret them as live pointers.
Preliminary new disassembly is exploration at the dirty plan/collector state,
not exact-source verification; final collection requires a clean identified commit.

No process launch/attach/session read/install, foreign retain/release/destructor/
unload or host gate bypass during this file research. Dependent adapter and live
experiment require demonstrated contracts; an owned stand or static decoder does
not satisfy them. Do independent work when these remain unknown; no unchanged scan,
main mutation, merge or release.

Final reconciliation: [actual factory object owners](C1_FACTORY_OBJECT_OWNERS_2026-10-03.md).
Exact clean code2b0dbdd04590dcae6cada595ba368b5726f2d288:73 collector /
468 Python/no skips,62 Node/all22 stages PASS,366 source-byte proof PASS.
New8-body/325-instruction/five-rebase archive SHA
08590c21a7256e5e3a763956a75d6bf5767335bee145b94ea0a01fb29c3d681c.
Separate original9-archive/38-window/4215-instruction/29-field/8-atomic/raw-chain/
literal review PASS. Raw scanner1 retained,243 text/123 unsupported/no omissions;
local CLI false positive manually reviewed, no suppression.
CI37146890744/37146890712 completed/success at exact source.
OBJ-01/02/07/08/10/12 DONE within stated research scope;03/04/05/06/09 PARTIAL;
11 BLOCKED. Actual supported acquire/release/thread/initial reachability, concrete
provider+e8/full callback graph, continuous all-reader/MFR admission/drain and
whole-effect recovery are unresolved. Collector complete, AE adapter and executable
trial BLOCKED; registration/apply/render NOT RUN. Entire12-task packet PARTIAL,
original product/gates retained. Private evidence/retention/preliminary failures
preserved; only fresh byte-matched owned scanner clone removed.

## Factory cleanup and dependent code residency — eight-block pass

2026-10-03 continuation, clean e4275d199442d3e57924f473c9d2c658bade1ab1.
Stage C1 Development research, accepted rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45;
AI_ENTRYPOINT first. Native lifetime/reentrancy/ABI Critical; API-SOURCE, actual
owned execution, source identity, task-close and ownership-aware cleanup apply.
Existing SDK25.6_61 inventory reused; no new Adobe API or runtime operation.
Original arbitrary ordinary-effect/no-restart product and A/B/C1/C2/D/release retained.

| ID | Task / observable acceptance | Check / dependency |
|---|---|---|
| DEP-01 | Trace final reference release to complete factory cleanup | Reuse immutable receiver InterfaceRef/zero-shared/D1/D2 complete bodies; independent original raw branches/nlist/VTT/dataflow/ZIP/pin review, no new body capture |
| DEP-02 | Define explicit dependency lifetime boundary | Distinguish object retention, factory image residency and callback/dependent image residency; no claim that main thread or mutex establishes host-wide safety |
| DEP-03 | Implement owned dependent image bundle | Only already resident exact-pinned owned version/teardown exports and reviewed code spans; bounded unique profile list, no absent loads or Adobe profiles |
| DEP-04 | Preserve result-before-code teardown order | Factory reference destroyed while all enumerated dependencies held; then dependency handles close in reverse order; stable reference moves and correct move assignment/partial failure cleanup |
| DEP-05 | Demonstrate real transitive callback lifetime | Fresh factory dylib plus two dynamically supplied owned providers; drop harness handles and original owner, actually invoke both callbacks during final object destructor, then observe unload; ASan/UBSan |
| DEP-06 | Exercise concrete refusals and meaningful TDD | Deliberately wrong release order fails before stale callback dispatch; bad version/export/profile/thread, absent dependency, partial acquisition, exception/malformed result and changed source checks |
| DEP-07 | Verify exact candidate | Focused controls, full offline runner, raw scanner/manual native review, both exact-source CI; bind retained source/runner/native artifact hashes |
| DEP-08 | Reconcile pass and cleanup | Update plan/status/handoff/compatibility/checkpoint, preserve preliminary failures and original evidence, retain private native artifacts; clean only fresh owned scanner copy |

No new Adobe capture is initially necessary: the previous complete receiver bodies
include the selected last-owner cleanup chain. This proves selected static paths,
not a complete host callback graph or supported private lifecycle contract. The
new bundle protects only explicitly enumerated owned modules; it cannot discover
or certify all AE/provider dependencies. No AE launch/attach/install/session read,
private acquisition/release/destructor/unload, unchanged scan, host gate bypass,
merge/main mutation or release. Actual AE factory/host transaction remains BLOCKED;
registration/apply/render NOT RUN. Proceed with independent bounded owned research.

## Final DEP-01–08 reconciliation

The bounded owned callback-code lifetime packet is complete at clean tested source **a75a5aa15044b4a4606e5fe39a4185f018fbfab4**. Fresh unified runner /private/tmp/AEHL-checks-1aqo0h86.zip, SHA **b59cea43e8fe5b6fb32400379535d2f56e6d43226c7ad8ed07b91477dc4b4f2c**: 464 Python tests/no skips, 62 Node, all 22 stages PASS. All 365 tracked Git/working/copied bytes matched before and after; source-proof SHA **84c579aa63ba01905a065f080f831485412c4e1df68df6313c102bc5f911c947**. ZIP integrity and all manifest payloads checked.

Fresh-clone scanner reviewed 242 supported text files and 123 unsupported file types, omissions[]. All selected checks completed. Raw exit1/review_required/release_readiness=not_assessed retained. One heuristic at tools/artifact_manifest.py:71 matches the local argparse choice verify; the manifest CLI has no HTTP/auth route. Manual false-positive review, no suppression. Scanner SHA **57f0180eff1155e3357e3ccf7437fb8a0a3c5f72c53c1a3e8709e5fdc8b86711**; manual review SHA **b375f581abbc9ff5cc5268c2e0df46cba81907b10de1888da400968f4efbe925**. Native files received separate strict compilation, actual execution and ASan/UBSan.

Research CI [37144996949](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37144996949) and macOS CI [37144996954](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37144996954) both completed successfully at exact source; panel-contract, native-syntax and macOS build jobs passed.

Independent original review SHA **4fe54e64d6ee112c0099e967b23df0314d90f9278989559df6592f065635ab15** binds five complete reused MEE cleanup bodies: 127 instructions, 15 direct, 13 conditional, 4 indirect sites, 5 returns. Pinned MEE bytes and UUID unchanged. Selected paths release the factory and two retained vectors/weak owners. Actual indirect provider targets/full host callback graph remain unknown.

Retained regular and ASan/UBSan three-module stands SHA **f7d12f87492fbde9eda51c2c9ff14188090854fc7739d3fdd00b86c045c8eeda** bind exact binaries, commands, output, and unchanged-after hashes. Actual dynamically supplied callbacks ran during factory destruction after harness handles and original owner dropped. Event order 2,30,40,1,3,41,31 records reference release, both callbacks, object destruction, factory unload, then provider unload in reverse. Reentrant Diagnostic refuses, nested Reset is idempotent, reentrant transfer terminates before state transfer. Five focused methods run eight fresh consumer processes; nine was an incorrect preliminary count.

Wrong-order and reentry TDD failures and fixes remain preserved. The first unload observer that omitted factory unload remains labelled FAIL. Private evidence under build-ae-hot-loader/dep-closeout-final-a75a5aa-hhb7z2ok; RETENTION.json SHA **c7f7f95cdb807f47980872587137f779f8fdfe04f9b2e8eda92fc61f84e1e95b** binds source, runner, scanner, manual/original review, CI and native files. Only the packet-owned clean scanner clone was removed after byte-proof checks; historical/shared/app/SDK/project/plugin state untouched.

| Requirement | Result | Remaining dependency |
|---|---|---|
| DEP-01 | Five complete cleanup bodies independently reviewed against original bytes and control/vector transitions | Complete host callback graph unknown |
| DEP-02 | Object, factory image, and listed provider code lifetimes distinguished | Provider object ownership/hidden dependencies unknown |
| DEP-03 | Owned lease retains 1–8 unique, already-resident pinned provider images with exact exports and code fingerprints | No Adobe profile or auto-discovery |
| DEP-04 | Factory result destroyed before providers; handles close in reverse order; move assignment releases old bundle first | No host-wide admission/render barrier |
| DEP-05 | Two actual owned callbacks run after harness handles and original owner drop; regular/sanitized sequence pass | Does not establish Adobe behavior |
| DEP-06 | Wrong-order, profile, source, version, thread, partial, exception and reentry controls checked | Actual host semantics unknown |
| DEP-07 | 464 Python/no skips, 62 Node, 22 stages; scanner/manual/original/native checks and both exact-source CI complete | AE registration/apply/render NOT RUN |
| DEP-08 | Plan/status/handoff/compatibility/checkpoint/retention/corrections/cleanup reconciled | A/B/C1/C2/D/release remain open |

Product remains partial; the AE adapter is not ready. Actual AE acquisition/release, provider-object lifetime, full dependency graph, registration, apply and render remain unknown or not run. Next establish the actual receiver's callback/provider-object ownership and thread contract, then prove host-wide late-entry exclusion, render/MFR drain and whole-effect rollback. This packet does not establish ordinary effect discovery or creation without restarting AE.


## Native class-reference call boundary — eight-block pass

2026-10-03 next authorized packet, starting clean72fefe9f2cdac41422fe8c1210791a4fc881a494.
Stage C1 Development research; rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45,
AI_ENTRYPOINT first. Native ABI/unwind/lifetime Critical; API-SOURCE/thread/
ownership/repro/refusal/task-close/cleanup apply. SDK25.6_61 inventory reused.
Original arbitrary ordinary-effect/no-restart product and A/B/C1/C2/D/release retained.
No new Adobe call; private callable ABI/actual host receiver/admission/drain/rollback
remain UNKNOWN. Owned ABI experiment is authorized research, not production support.

| ID | Task / observable acceptance | Required check / dependency |
|---|---|---|
| CALL-01 | Resolve full reference destructor base and folded-symbol ambiguity | Reuse receiver complete3e9c–3efc and instance71b4–73e4/create-instance3e150–3e234 bodies, classref43944–43c0c; independent original bytes/nlist/import/output dataflow/archive/pins |
| CALL-02 | Record acquisition/release call carrier and exception limits | Bool w0, indirect result x8,24-byte layout, destructor x0=whole-reference base; official Arm/Apple ABI and actual owned compiled nontrivial return; no inferred Adobe C++ declaration |
| CALL-03 | Implement narrow native machine bridge | macOS arm64 only, acquisition hardwired false, full-result destructor argument, unwind CFI; no runtime creation flag or Adobe dispatch integration |
| CALL-04 | Bind owned call targets and stable result lifetime | Continuous resident ImageLease + exact reviewed code fingerprints; opaque raw heap result slot stays at same address across lease moves; call-owned destructor before image release, no guessed shared_ptr/count reconstruction |
| CALL-05 | Prove actual nontrivial return/destruction/unwind | Fresh owned dylib typed reference with real internal shared ownership: acquire existing/absent/expired, flagfalse, move/slot-address identity, last original owner dropped, malformed result cleanup, throw before construction, code residency and sanitizer controls |
| CALL-06 | Refuse altered source/profile/thread or missing target | Meaningful TDD, wrong code span/UUID/hash/version/role, worker thread, stable no-callback refusal and balanced completed-result destruction; AE release span added only to separate identity profile |
| CALL-07 | Verify exact code candidate | Focused native/ASan/UBSan plus full runner/raw scanner/manual native review, both exact-source CI; retain source/artifact identities and actual logs |
| CALL-08 | Reconcile packet and cleanup | Plan/status/handoff/compatibility/checkpoint, all source/ZIP/original/native artifact/CI receipts, preliminary failures preserved, owned-only cleanup and every remaining host gate |

No new Adobe body capture initially needed: retained complete four bodies suffice
for initial selected call/cleanup scope. Before any missing direct dependency is
captured, record bounded selection. Owned native call binder requires repo-owned
version export and reviewed acquisition/destruction code spans; MEE identity-only
profile cannot be used to invoke the bridge. No AE launch/attach/install/session
read/private invoke/foreign retain/release/destructor/unload, unchanged scan, main
mutation, merge/release or ResourcePassGate bypass. This packet prepares a native
calling prototype; live diagnostic is BLOCKED until actual Adobe invocation,
thread/lifetime and safe operation conditions are substantiated separately.

Preliminary retained-nm prefix search showed one factory InterfaceRef D1 name at
3e9c while LLDB rendered IPiPL. Independent original raw nlist resolves that limited
view:12 defined text symbols share3e9c, including both factory and IPiPL D1 entries.
CALL-01 binds this exact shared body/address/output dataflow. Shared-entry aliases
are corroborated; the precise compiler/linker folding mechanism and supported
private C++ ABI are not inferred. Preserve the preliminary one-name view as scope
history, not the final original-symbol count.

Final CALL reconciliation: [native class-reference call boundary](C1_CLASSREF_CALL_BOUNDARY_2026-10-03.md).
CALL-01/02 original whole-result cleanup/shared-nlist address and static call
boundary reviewed;03/04 hardwired-false arm64 carrier/CFI and stable raw output
with exact owned code/image lifetime implemented;05/06 real nontrivial cross-module
return/destruction/exception/move/absence/expiry/refusal/sanitizer PASS. Clean code
ddfe06c1733b8e77c3912b0a45495adcb0ab9551:459 Python/no skips,62 Node/22 stages PASS;
360-source/ZIP/original/native artifact review PASS. Scanner raw1 preserved,
240 supported text/120 unsupported types/omissions[]; local CLI verify false
positive reviewed; native types separately compiled/executed/manually reviewed.
CI37143658830/37143658832 completed/success at exact source. CALL-07/08 evidence,
retention/owned cleanup and docs reconciled. Bounded research packet complete;
actual AE adapter BLOCKED, registration/apply/render NOT RUN; product PARTIAL,
all original A/B/C1/C2/D/release gates retained. Next actual retained AE acquisition/
release/thread/initial reachability, then late admission/drain/whole-effect rollback.
This owned contract does not establish supported Adobe ABI or grant foreign calls.

## Existing factory and code lifetime — eight-block pass

2026-10-03 continuation, baseline clean147761b0755da43f1008baf6a34a064a8513ce31.
Stage C1 Development research; rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45,
AI_ENTRYPOINT first; native ownership Critical. API-SOURCE/thread/ownership,
meaningful refusal regression, exact source/Evidence, task-close and cleanup apply.
SDK25.6_61 inventory reused; no new Adobe API call. Original product and all
A/B/C1/C2/D/release obligations remain retained. Actual AE adapter remains BLOCKED
until private ABI/lifetime/late-host admission/drain/whole-effect rollback suffice.

| ID | Task / observable acceptance | Check / dependency |
|---|---|---|
| LEASE-01 | Review existing-only branch and initialization side effects | Reuse retained complete43944–43c0c original-file body after archive/pin/raw-byte verification; false skips factory allocation, but guards/locks/atexit can still mutate |
| LEASE-02 | Record return/retention boundary and gaps | x8 output24 bytes, weak lock then retained result, cleanup before mutex unlock; no Adobe C++ ownership reconstruction or supported-ABI claim |
| LEASE-03 | Implement continuous resident code ownership | Main-thread RAII RTLD_NOLOAD lease of an already resident exact-pinned image, exact exports/UUID, no absent load; release reference before module handle |
| LEASE-04 | Implement non-creating owned acquisition contract | Repo-owned explicitly declared C ABI returning opaque owner/object/generation24-byte result; no private Adobe symbol/profile accepted or call made |
| LEASE-05 | Prove real cross-module lifetime | Fresh owned dylib creates fixture explicitly; absent/expired acquire creates nothing; last original strong owner dropped, moved lease still usable, final destruction exactly once while code resident |
| LEASE-06 | Refuse bad source/ABI/reference/thread | TDD/fresh wrong-version and malformed-result native modules, changed bytes, wrong UUID/export, wrong thread before callback; balanced cleanup without guessed layout |
| LEASE-07 | Run complete exact candidate checks | Full runner, ASan/UBSan owned stand, raw scanner + manual finding review, both exact-SHA CI; owned ABI != AE registration/render |
| LEASE-08 | Reconcile and retain pass | Independent old-capture/raw review, source/ZIP/CI receipts, status/plan/handoff/compatibility updates and ownership-aware cleanup; list every remaining host gate |

No new Adobe body collection initially needed: prior complete classref body and
retained receiver/transitive evidence cover selected false branch. If a direct
missing dependency requires additional file capture, record bounded selection first.
Owned native module/ABI is an isolated research/control implementation, not the AE
factory ABI or an approved production bridge. The lease proves code residency,
not host unload permission, main-thread exclusivity, host admission or render drain.
Only fresh fixture modules/objects may be loaded/created/released in owned test
processes. No AE launch/attach/install/session read/private invoke/foreign refcount,
foreign teardown/unload, unchanged scan, main mutation, merge or release.

Final reconciliation: [existing-factory/code lifetime](C1_EXISTING_FACTORY_LEASE_2026-10-03.md).
LEASE-01/02 original false branch/result reviewed independently;03/04 owned
resident image/reference lease implemented;05/06 real cross-module ownership,
absence/expiry/move/thread/tamper/error cleanup and ASan/UBSan PASS. At clean
a9a7f7211f9d2ee2e12cae05600a4dbcb6045e2b:455 Python/no skips,62 Node/22 stages PASS;
353-source/ZIP/native-artifact/raw original body review PASS. Scanner raw exit1
retained (local CLI 'verify' false positive),238 supported text/115 unsupported
types/omissions[], native types separately reviewed/tested. Both exact-source CI
37141951178/37141951225 completed/success;07/08 bounded evidence/retention/cleanup/
docs reconciled. Eight-block research scope complete, actual AE adapter BLOCKED,
registration/apply/render NOT RUN; no original product gate removed or weakened.
Next: actual retained AE receiver/call/release/thread contract, then late-host
admission/drain/whole-effect rollback; no foreign operation authorized by owned tests.

## Transitive class factory ownership — eight-block pass

2026-10-03 user “давай снова целый пак шагов в одном прогоне” continues the
same arbitrary ordinary-effect/no-restart product. Baseline clean research
f7ba6caa9cb713a3728532cb33e56c4bfad7521d; previous tested code4ca1e66 remains
historical. Rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT
first. Stage C1 Development research; offline collector Standard, any receiver/
call component Critical. API-SOURCE/thread/ownership/repro/refusal/task-close/
cleanup apply. Existing SDK25.6_61 inventory reused; no new host call planned.

| ID | Acceptance / observable result | Check / dependency |
|---|---|---|
| TRANS-01 | Trace ClassFactory registration and lookup | Same-pin dvacore exact symbol inventory, complete selected RegisterClass/CreateClassInstanceRef bodies and direct delegates as needed |
| TRANS-02 | Trace creation/query output and callback boundary | Actual argument/result/exception dataflow; distinguish indirect callback from supported callable ABI |
| TRANS-03 | Trace shared-from-this acquisition | Complete UnknownBase GetSharedFromThis/SetSharedFromThis bodies and direct lifetime delegates; foreign ownership never constructed from diagnostic integers |
| TRANS-04 | Trace release and expired-owner refusal | Complete selected release/weak-lock paths where direct dependencies require; object lifetime versus control storage |
| TRANS-05 | Resolve distinct class GUID storage question | Selected MEE initializer/xrefs or exact file fixups only for0x10f080/0x10fa38; runtime equality not inferred from names/zero-fill |
| TRANS-06 | Review synchronization/error/late-call limits | Explicit locks/critical sections/normal-unwind paths in selected bodies, no claim of whole-host admission/drain/rollback |
| TRANS-07 | Implement substantiated research/control change | Fixed bounded collector mode and meaningful malformed/tamper refusals; concrete host component only if contracts suffice, otherwise explicit BLOCKED |
| TRANS-08 | Verify and reconcile entire pass | Clean original capture, separate original-byte/ZIP/source/semantic review; full runner/raw scanner/exact-source CI; docs/handoff/compatibility/private retention/ownership-aware cleanup |

Before body capture: obtain selected dvacore/MEE symbol inventories. Initial body
selection is restricted to dvacore ClassFactory RegisterClass/CreateClassInstanceRef,
UnknownBase GetSharedFromThis/SetSharedFromThis and the directly used shared/weak
acquisition/release delegates. End at next distinct original text symbol, split
complete larger functions into contiguous <=4096-byte windows. Adaptive bodies/data
must be directly relevant to creation/query/retention or the two GUID cells; document
selection before capture. dvacore existing profile pin cb6faaf5b745903b80b44105b658ab68186d5065ae47c8a57c9b23e26aa8ecb0
and previous MEE pin must be verified before/after. No original binaries/full
unbounded disassembly committed. No AE launch/attach/install/active-session read/
private invoke/foreign retain/release/destructor/unload, unchanged scan, main update,
merge/release or existing gate bypass. Actual retained AE receiver and supported
late ABI remain UNKNOWN; live trial BLOCKED until these and continuous host
admission/drain/whole-effect rollback are substantiated. Original product/A/B/C1/C2/D/
release obligations retained; eight blocks do not imply their completion.

Selected initial complete dvacore bodies before capture: trans-create0xaba2c–0xabb18, trans-instance0xabb18–0xabb70, trans-register0xabbfc–0xabd84, trans-mutex0xabd84–0xabe58, trans-token0xabe8c–0xac024, trans-shared0xb14d8–0xb14ec, trans-shared-const0xb14ec–0xb1500, trans-weak0xb1500–0xb15ec, trans-shared-as0xb15f0–0xb1708, trans-unknown-dtor0xb1410–0xb144c. No SetSharedFromThis symbol in the selected inventory; its absence is not proof that no indirect setter exists.

Adaptive selection before capture: direct map insertion/comparator, unique/shared unlock and once initialization delegates, bad-weak throw and two libc++ linkage stubs are needed for creation/lifetime/error/lock boundaries. The selected MEE ADRP/add root0x10fa08 at0x45230 identifies complete global initializer0x45214–0x45a08; capture that body to resolve the offset0x30 GUID store, without general session access. Added trans-map-insert0xb1078–0xb1188, trans-guid-less0xb1188–0xb13f4, trans-bad-weak0x805b0–0x805e4, trans-unique-unlock0xabe58–0xabe8c, trans-shared-unlock0xac024–0xac058, trans-map-init0xb0f94–0xb1078, trans-mutex-init0xb0edc–0xb0f64, trans-weak-lock-stub0x2fef34–0x2fef40, trans-weak-release-stub0x2fef28–0x2fef34, trans-mee-guid-init0x45214–0x45a08.

Boundary review: preliminary map-init range also contained two distinct next-symbol bodies. Final collection splits it into initializer0xb0f94–0xb1008, destructor0xb1008–0xb1030, recursive destroy0xb1030–0xb1078; retain discovery transcript separately. GUID initialization now has a concrete counterpart at MEE0x45870: x19=0x10fa08 plus0x30 gives0x10fa38, passed the same36-byte GUID literal to the char/length constructor. Include previously reviewed named initializer0xb5e8–0xb610 solely for the new cross-initializer comparison and constructor stub0xa0448–0xa0454. Static same initialization input is distinct from observed runtime equality.

Clean collection at36b3c93 refused oversized3,543,605-byte dvacore nm output. Add a4 MiB budget only for this exact pinned nm command; all other tools remain2 MiB and budgets beyond each ceiling refuse. Additional TDD refusal control required. Preserve incomplete collection/scanner receipts. Final scanner uses an independently byte-matched clean local Git clone of corrected source, preserving generated evidence outside its scope.

Final bounded reconciliation: [transitive findings/receipts](C1_FACTORY_TRANSITIVE_2026-10-03.md).
Corrected clean code2f5fcb962dd4509e5f485b7d2cf6db017c6ae887: TRANS-01/02 class
registration/unique map/lookup/callback and distinct error protocols traced;03/04
shared/weak retain/expiry/throw/destructor boundaries traced, actual supported AE
ownership UNKNOWN;05 same-input GUID initialization counterpart resolved statically,
runtime NOT OBSERVED;06 selected class locks end before callback, no host-wide
transaction;07 collector/refusals implemented,69 focused PASS, actual host adapter
BLOCKED;08 clean24-window/1369-row/780-anchor collection and separate raw-byte/
GUID/import/nlist/ZIP/346-source-file review PASS,450 Python/no skips,62 Node/
22 stages PASS, raw scanner review/retention/docs/cleanup and both exact-source CI completed/success.
First size refusals and earlier source runner preserved; only final source evidence
can close final code checks. Actual factory receiver/late ABI/reachability/thread/
continuous admission/drain/full rollback unresolved; AE/registration/apply/render
NOT RUN. This closes independent research work only, not actual receiver/call or
full eight-block product acceptance. Original product/A/B/C1/C2/D/release retained.

## Factory receiver acquisition — seven-block pass

2026-10-03 user “делай” accepts the preceding seven-step proposal. Baseline clean
research d27449a885713398877bc1a014063b090fb405b1, original product and A/B/C1/C2/D/
release retained. Rules8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT
first. Stage C1 Development research; receiver/lifetime component Critical,
offline collector Standard. Apply API-SOURCE/thread/ownership/refusal/repro/task-close/
cleanup; existing SDK25.6_61 inventory reused, no new Adobe API call. Existing
factory-code identity is implementation evidence only, not host receiver proof.

| ID | Acceptance / requested outcome | Check / dependency |
|---|---|---|
| RECV-01 | Trace who creates/registers the factory | Complete MEE Instance/global initializer and actual direct same-pin delegates; registry insertion remains factory-only |
| RECV-02 | Establish the returned interface path | Complete QueryMap/conversion/CreateInstanceRef; actual query identifiers/base adjustment, not guessed object equivalence |
| RECV-03 | Establish retention/destruction boundaries | Selected shared/weak owners, complete direct release/zero-owner delegates as needed; supported callable host owner contract must be proved separately |
| RECV-04 | Establish acquisition/call/thread/error contract | Exact export/private boundary and entry/return/error dataflow; missing callable ABI blocks dependent AE invocation |
| RECV-05 | Implement only substantiated adapter component | Choose after original-file review; explicit refusal for unsupported host ownership/call contracts; do not fabricate AE std::shared_ptr ownership or gate capabilities |
| RECV-06 | Verify receiver/lifetime behavior in owned native stand | Real owned object/interface with lifetime/pointer-change/invalid-pointer controls; distinguish owned C++ contract from actual Adobe ownership |
| RECV-07 | Verify/reconcile exact pass | Fixed collector/refusals; clean capture + separate original byte/data/archive/source review; full runner/scanner/exact-source CI; docs/handoff/compatibility/private retention/cleanup |

Initial windows from verified same-pin symbol inventory: MEE Instance0x71b4–0x73e4,
QueryMap0x92b0–0x938c, conversion0x938c–0x9414,
global initializer0xb5e8–0xb610, CreateInstanceRef0x3e150–0x3e234.
Adaptive direct delegates/xrefs/data are bounded to receiver creation/query/registration/
retention in the same MEE/PluginSupport pins, complete bodies <=4096-byte windows.
Existing exact factory/classref/insertion evidence may be reused after pin verification;
unchanged bodies need not be repeated without a concrete dataflow dependency.
Original-file/private symbol patterns are discovery only. No AE launch/attach/install/
private call/retain/release/read of an active host session, speculative teardown,
unchanged scan, merge/release or existing gate bypass. Owned controls may create/
retain/release/load only fresh test objects/modules. Conditional host launch remains
BLOCKED until actual retained receiver/callable late ABI/continuous admission/drain/
whole-effect rollback contracts are independently established.

Adaptive receiver scope: direct branch inventory of the pinned MEE text selects
exported MEE_RegisterVideoFilterFactory0x3dfb8–0x3e150 (RegisterClass +
CreateClassRefInternal + RegisterPluginModuleFactory). Selected interface/shared/
weak destructor aliases and control-block zero-owner delegates below are required
to distinguish pointer identity from object/storage lifetime. Add raw primary table
header word0xef608 solely as signed base adjustment, never a callable pointer.
Only these complete same-pin bodies/header metadata are added; transitive dvacore
ClassFactory/GetSharedFromThis ABI remains UNKNOWN until separately substantiated.

Implementation decision after original review: implement a concrete copied-reference
identity decoder for the reviewed24-byte primary/UnknownBase/control tuple. Actual
primary vtable[-0x38] header at0xef608 is0; shared-from-this adjustment at0xef628
is0x38. These distinct fields must not be conflated. The previous hypothesis of
nonzero UnknownBase shift is refuted by original bytes. Reuse prior allocation
helper evidence for object=control+0x18. Decoder returns diagnostic integers only,
not liveness or a callable/retained host receiver. TDD includes malformed/overflow/
absent tuples and a real owned native C++ object with separately acquired strong
ownership, transfer/release/replacement and copied stale tuple controls. The owned
stand's standard C++ control block is not an Adobe object/control ABI. Actual AE
ownership acquisition/call implementation remains conditional; no fabricated private
std::shared_ptr construction or foreign count mutation. Complete new receiver file
bodies can substantiate dataflow, but transitive ClassFactory/GetSharedFromThis
contract/thread safety remain UNKNOWN.

Final selected lifetime delegate: __on_zero_shared jumps through the object's
first vtable slot; previous pinned primary table identifies complete D1 at0x7540–
0x7584. Add that body to explain its hidden construction-table argument before D2.
Also capture the three-instruction MEE registration import stub0x9fe48–0x9fe54;
selected original indirect-symbol inventory maps it to PluginSupport registration.
These are file-only correspondences, not an invocation or ABI certification.

Final reconciliation: [receiver findings and exact receipts](C1_FACTORY_RECEIVER_2026-10-03.md).
Clean code4ca1e665ec418b2bc7cde008b48ac67b1832865a: RECV-01/02 bounded original creation/
registration/query findings recorded;03 selected retained-owner/destructor fields
reviewed, actual supported AE retention UNKNOWN;04 callable ABI/thread/transitive
ClassFactory/GetSharedFromThis UNKNOWN;05 copied-reference diagnostic component
implemented, actual retained host adapter BLOCKED;06 two real owned native controls
including ASan/UBSan PASS, actual AE lifetime NOT RUN;07 clean collection/separate
byte/query/header/import/ZIP/345-source-file review,446 Python/no skips,62 Node/
22 stages, raw scanner review, exact-source CI37138868803/37138868787 and
status/handoff/compatibility/private retention/ownership-aware cleanup complete.
This closes independent research/component work only; no claim that all seven
AE-dependent acceptance items are complete. Original product/A/B/C1/C2/D/release
retained. Conditional native registration still BLOCKED; actual receiver/late ABI/
continuous host admission/drain/full rollback missing. No AE operation/merge/release.

## Factory identity binding — implementation and source review

2026-10-03 user “делай” continues the real host-adapter dependency from the blocked
launch preflight. Starting clean fcc99577601ead31c6f8a365dd5eb677252b920a;
accepted rules v8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT first.
Stage C1 Development; native identity component Critical, offline collector Standard.
Apply source/thread/ownership/repro/refusal/task-close/cleanup. Reuse verified SDK
25.6_61 API inventory: no new SDK/Adobe call introduced. Selected pinned AE25.6x101
arm64 files only. No inferred private ABI, function invocation, retain/release or
registry mutation. Original product and A/B/C1/C2/D/release retained.

| ID | Acceptance | Check / dependency |
|---|---|---|
| FACTORY-01 | Establish actual factory registry insertion/ownership | Complete PluginSupport RegisterPluginModuleFactory; distinguish KnownPlugins metadata holder from the actual factory registry |
| FACTORY-02 | Establish factory construction and class-reference lifetime | Complete MEE ctor/CreateClassRefInternal and holder Get/initializer; bounded adaptive direct delegates/same-pin metadata where required |
| FACTORY-03 | Implement concrete native code-identity component | Parse reviewed fixed code spans from pinned arm64 image, bind only already resident identity, verify UUID/hash/header/text, return integer diagnostic addresses; no callable function/receiver approval |
| FACTORY-04 | Verify owned native behavior and refusals | Real owned arm64 dylib binding with matching addresses; absent/hash/UUID/code/bounds/thread refusals; no Adobe load/invocation |
| FACTORY-05 | Pin source evidence with collector/refusals | Complete windows <=4096 bytes, original byte/branch review, malformed/tampered/output/source guards |
| FACTORY-06 | Verify exact research source | Clean collection, separate raw-byte/archive/source review, full runner/scanner and exact-source CI |
| FACTORY-07 | Reconcile status/handoff/compatibility/retention/cleanup | Explicit completed component versus unbound actual receiver/host transaction; preserve history |
| FACTORY-08 | Connect receiver and native registration trial | Conditional on actual retained receiver, supported ABI and continuous host admission/drain/rollback; otherwise BLOCKED/NOT RUN |

Initial file windows: PluginSupport RegisterPluginModuleFactory 0x52d28–0x52fec,
GetKnownPluginsHolder 0x5f404–0x5f46c, actual initializer 0x65dec–0x65df0,
static-group Get 0x65df0–0x65ed4; MEE factory ctor 0x73e4–0x7410 and complete
CreateClassRefInternal at actual next text symbol. Adaptive direct delegates remain
in the same pinned files and this identity/ownership scope. Native component must
require exact reviewed byte spans and make address identity distinct from receiver,
ABI, lifetime and registration authority. Owned controls may load only their fresh
fixture. Existing host helpers/profiles/gates remain unconnected; add a separate
immutable identity-only MEE profile. The meaningful owned refusal test exposed
a shared parser omission: require read/execute protection ceiling as well as initial
protection for reviewed text. This scoped correction preserves the pinned files
and must receive full regression. No AE operation and no
merge/release. Generic launch request remains received; technical gaps must be
resolved before an identified live packet is executable.

Final reconciliation: [factory findings and exact receipts](C1_FACTORY_IDENTITY_2026-10-03.md).
Clean code e70d13c693977449e27cf50dcb3e5a388e08a87e: FACTORY-01/02 bounded original-file
findings documented;03 native code identity component and separate immutable profile
implemented;04 real owned arm64 address/refusal controls + original-file profile PASS;
05 fixed collector/refusals PASS;06 clean capture, independent byte/fixup/ZIP/
341-source-file review, 440 Python/no skips,62 Node/22 stages, scanner review and
both exact-source CI 37137765177/37137765153 complete;07 status/handoff/
compatibility/durable retention and ownership-aware cleanup reconciled. FACTORY-08
BLOCKED on actual retained receiver/supported late ABI/continuous host admission/
drain/full effect rollback; AE and registration/apply/render NOT RUN. Native code
identity is implemented; real ResourcePassGate backend NOT READY. Original product
and A/B/C1/C2/D/release retained. No merge/release or host change.

## Loader dispatch, ownership and failure — combined ten-block pass

2026-10-03. User “давай снова целый пак шагов в одном прогоне” authorizes this
continuation of the original arbitrary ordinary-effect/no-restart product. Starting
clean research HEAD 39b169d16ffbdfb9f1e42894b962e582fda38533; previous checked code
59f1e7ae1a8e279adfb7a9891ff5de6494d203cc and its CI remain historical for new bytes.
Rules v8.0.0 /132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT first.
Stage C1 Development research; collector Standard, native invocation Critical/gated.
Apply AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/CLEANUP, native
ownership/thread and bounded tools diagnostics. No product/feature/reference change.
Actual AE 25.6x101 arm64 /SDK 25.6_61 scope; broader compatibility UNKNOWN.

| ID | Acceptance | Check / dependency |
|---|---|---|
| DISPATCH-01 | Identify real LoadPluginList orchestration | Complete pinned original-file body, direct call correspondence and actual selected symbol boundaries |
| DISPATCH-02 | Identify one-time setup and factory selection | Complete call_once body and selected same-pin downstream delegates where needed; direct versus virtual/indirect targets distinguished |
| DISPATCH-03 | Establish provider/module ownership transfer | Retained references and collection publication order, normal/unwind release versus earlier factory evidence |
| DISPATCH-04 | Establish thread/admission/drain boundaries | Selected synchronization/callback/async boundaries; global all-reader/render lease must be proved, not inferred |
| DISPATCH-05 | Distinguish result/completion/error semantics | Loader output/list/status gates, selected exception paths and prior setup/publication facts |
| DISPATCH-06 | Establish whole-effect rollback boundary | Explicit inverse actions versus local releases/unknown transitive state; no speculative teardown |
| DISPATCH-07 | Implement bounded collector/refusal controls | Exact complete fixed windows, reviewed structural anchors, malformed/tampered output refusals, source/hash/owned-output guards |
| DISPATCH-08 | Verify research candidate | Clean-source collection, separate original-byte/archive/source review, full regression, raw scanner disposition and exact-source CI |
| DISPATCH-09 | Reconcile documents/retention/cleanup | Requirement/task/check/Evidence mapping, original A/B/C1/C2/D/release retained, owned receipts durably preserved |
| DISPATCH-10 | Executable native packet and live result | Conditional on proved supported ABI/owner/thread/admission/drain/rollback and concrete new live scope; otherwise BLOCKED/NOT RUN |

New discriminator: follow PluginSupport LoadPluginList, its one-time initialization
and selected direct delegates toward actual factory/module dispatch, replacing the
previous unresolved outer-loader edge. Body collection is file-only, complete
symbol bounds split into <=4096-byte windows; adaptive downstream selection stays
within pinned existing files and this dispatch/ownership/error scope. No repeated
PICA inventory/ordinary scan or guessed provider/callback. Repo/owned tests/file
research/commit/push/CI authorized. No current AE inspection/attach/install/launch,
scan/private call/retain/unregister/unload/forced quit. Prior scopes consumed.
Preserve native helpers/profiles/gates, actual SDK/app/session/projects/third-party
plugins/history. No merge/release. Complete independent 01–09 research even if 10
blocked; do not label ten host steps or the original product complete.

Final research reconciliation: [dispatch findings/receipts](C1_LOADER_DISPATCH_2026-10-03.md).
At clean code 2a2dabb68d442355e97e0d1053d84bccef60c825, 57 focused /433 full
Python/no skips, 62 Node/22 stages PASS; clean collection/separate original-byte/
archive/336-source-file verification PASS. Raw scanner exit 1 retained with one
reviewed local-CLI false positive. Research CI 37136115466 and macOS CI
37136115496 completed/success at exact 2a2dabb. DISPATCH-01–06 bounded findings
and native limits recorded, 07 tooling/refusals PASS, 08 verification complete,
09 docs/retention/cleanup reconciled. DISPATCH-10 native packet/execution BLOCKED,
registration/apply/render NOT RUN. Backend NOT READY; original obligations retained.
No product/runtime/release completion claimed.

## Module admission and initialization — bounded continuation

2026-10-03. User “делай” continues the accepted original product under v8.0.0
132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT first. Starting clean
research HEAD b03f249c74b5ce15ab17ed9af2a1db6aa26291c3. Stage C1 Development;
file-only collector Standard, dependent native invocation Critical. Apply
AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/CLEANUP and native/thread/
bounded tools overlays. No new feature/reference or product contract change.
AE 25.6x101 arm64 / actual SDK 25.6_61 scope retained; broader support UNKNOWN.

| ID | Acceptance | Check / dependency |
|---|---|---|
| ADMIT-01 | Identify upstream admission and initialization route | Pinned complete ML LoadPlugins and selected MEE factory/module bodies; distinguish direct from unresolved virtual targets |
| ADMIT-02 | Establish provider/module ownership and failure order | Normal/unwind release, setup versus collection insertion; no speculative private objects |
| ADMIT-03 | Establish thread/admission/drain boundaries | Selected locks and async/delegate boundaries; no per-object lock or file-flush delay as all-reader exclusion |
| ADMIT-04 | Establish completion and rollback limits | Return/result/collection gates, partial mutation and unreviewed transitive callees |
| ADMIT-05 | Implement bounded collector and refusal controls | Exact complete fixed windows, clean source/hash pins, malformed/tampered refusal cases |
| ADMIT-06 | Verify research implementation | Clean collection, independent original-byte/archive/source review, full applicable runner/scanner/exact-source CI |
| ADMIT-07 | Reconcile documentation and cleanup | Requirement/task/check/Evidence mapping, retain original A/B/C1/C2/D/release obligations and private owned receipts |
| ADMIT-08 | Executable host experiment and live result | Conditional on confirmed supported ABI/owner/thread/drain/rollback plus concrete new live-operation scope; otherwise BLOCKED/NOT RUN |

New discriminator: ML::LoadPlugins upstream of the previous startup delegate,
and MEE video-filter factory/module admission upstream of SetupFilter. No repeated
PICA inventory or unchanged scan. Repository edits, owned tests, file-only tools,
research commit/push/CI authorized. No current AE inspection/attach/launch/install,
private invocation, scan, retain/unregister/unload or forced quit; prior live
scopes consumed. Native helpers/profiles/ResourcePassGate, SDK, user sessions,
projects/third-party plugins/history preserved. No merge/release. Complete 01–07
research even if 08 blocked; file evidence is not product runtime acceptance.

ADMIT closeout: [admission findings, exact receipts and eight-block reconciliation](C1_MODULE_ADMISSION_2026-10-03.md).
At clean code 59f1e7a, 01 outer loader and factory→Init→SetupFilter file route
identified; full LoadPluginList/one-time/virtual contract UNKNOWN. 02 ownership and
vector-before-init/after-setup ordering reviewed; actual lifetime/rollback BLOCKED.
03/04 selected list/read/default ready-future/cache/status/failure boundaries
reviewed; required thread/continuous all-reader/render drain/completion/full
rollback BLOCKED. 05 bounded collector/refusal implementation complete, 54 focused
PASS. 06 clean research collection/independent original-byte/archive/335-source-file
review, 430 Python/no skips, 62 Node/22 stages PASS; one raw scanner finding reviewed
as local-CLI false positive, raw exit 1 retained; exact research CI 37135099702
and macOS CI 37135099694 both completed/success at exact 59f1e7a.
07 final docs/cleanup reconciled,
owned receipts durably retained. 08 executable native packet BLOCKED; AE
registration/apply/render NOT RUN. No current host operation, product completion,
merge or release; original A/B/C1/C2/D gates retained. Next: complete LoadPluginList
admission/dispatch/ownership/error transaction; preserve SDK/native helpers/session/
projects/third-party/history and do not treat default ready-future as render drain.

## Routine-to-effect handoff — accepted conditional twelve-step pass

2026-10-03. User “делай” accepts the twelve-block proposal in this chat. Starting
clean research HEAD 815f2f9639da9b299ae6c26bdae986067d4f94fd. Rules v8.0.0,
132b7cd32873ba7328e3128ffbb33e1929b74d45; AI_ENTRYPOINT read first. Stage C1
Development research. Apply AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/
CLEANUP, native ownership/thread and bounded tools diagnostics rules. Collector
Standard; dependent native invocation Critical. No new feature/reference audit or
product change. Actual AE 25.6x101 arm64 / SDK 25.6_61 scope; other support UNKNOWN.

| ID | Acceptance / observable result | Check / dependency |
|---|---|---|
| HAND-01 | Identify actual file callers consuming retained routine/PiPL/provider | Fixed original-file symbols and complete caller bodies, direct branch correspondence; not live identity |
| HAND-02 | Follow provider/routine-to-FLT publication handoff | Distinguish provider/path branches and conditional publisher sequence; compare previous complete setup/publication evidence |
| HAND-03 | Establish invocation contract boundaries | Private register/return/interface/callback use versus actual SDK; mark missing ABI/receiver UNKNOWN |
| HAND-04 | Establish object lifetime | Caller retained references, transfer, normal/exceptional cleanup and descriptor lifetime |
| HAND-05 | Establish thread/reentry constraints | Selected locks/call ordering versus callbacks/virtual delegates; no idle-as-lease inference |
| HAND-06 | Identify continuous render/read exclusion | Caller admission/drain coverage versus previously reviewed registry/readers/MFR; unknown global contract BLOCKED |
| HAND-07 | Distinguish success/completion/errors | Actual outputs, early/exceptional failure, publication before later initialization |
| HAND-08 | Establish full rollback boundary | Local unwind/disposal versus inverse canonical/provider/registry/parameter/global state; no speculative teardown |
| HAND-09 | Implement bounded research tooling and verify | Refusal tests, clean collection, independent byte/archive/source review, full regression/scanner/exact-source CI and docs |
| HAND-10 | Prepare minimal executable native experiment | Conditional on confirmed 01–08 safety, supported contract and precise candidate; no guessed private objects |
| HAND-11 | One specifically authorized AE experiment | Conditional on 10 safe packet and concrete new operation scope; historical live scope consumed |
| HAND-12 | Registration/apply/render and interpretation | Conditional on 11 actual result and approved fixture/operation scope; separate registry, application, rendering and rollback claims |

First new discriminator: callers choosing retained provider versus path-only
registration within FLT setup and their outer publication/initialization lifetime.
Reuse earlier complete bodies only as named historical evidence; extend original
file scope where actual callers/delegates remain unresolved. Do not repeat PICA or
ordinary scan, fabricate provider/context, or call unregister as recovery. Preserve
native helpers/profiles/ResourcePassGate, SDK, existing sessions/consumed helpers,
third-party plugins/projects and historical/private evidence. No AE process
inspection/launch/install/private call/scan/retain/unregister/unload/forced quit in
research preparation. Repo work/owned tests/file tools/research commit/push/CI
remain authorized. No merge/release. Complete independent 01–09 work even if
10–12 remain BLOCKED/NOT RUN. Record actual task versus test status separately.

HAND closeout: [handoff findings, exact receipts and 12-block final mapping](C1_ROUTINE_HANDOFF_2026-10-03.md).
At clean code e0b8590, 01/02 internal startup/module/cache/callback/provider-to-FLT
handoff identified; 03/04 structural invocation/retention/transfer/teardown reviewed,
actual supported ABI/receiver/lifetime still UNKNOWN. 05–08 selected lock/reentry,
cache/status normalization, publication-before-lazy-failure and non-atomic disposal
reviewed; required thread/all-reader admission/drain/completion/full rollback
BLOCKED. 09 research implementation/checks/review/CI/docs complete: 427 Python/no
skips, 62 Node/22 stages, 17 windows/4707 instructions/275 anchors, independent
original-byte/archive/source review PASS, one raw scanner false positive reviewed,
both exact-source CI completed/success. 10 native experiment BLOCKED, 11/12 AE
registration/apply/render and live-result interpretation NOT RUN. All twelve
blocks accounted for; no eight/twelve-host-step or product readiness claim.
Next: upstream module admission/initialization and enforceable late-host
transaction/drain contract. Native helpers/profiles/gates, SDK/project/session/
third-party/history preserved; owned receipts retained, no purge or loaded cleanup.

## PiPL publication owner — next conditional eight-step pass

2026-10-03. User “делай” accepts the proposed follow-up. Starting clean research
HEAD e0488682ad4e720328465e24cee26c64b982a500, branch research/ordinary-plugin-discovery.
Rules v8.0.0 / 132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT first.
Stage C1 Development; original arbitrary ordinary-effect/no-restart product retained.
Apply AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/CLEANUP, tools bounded
diagnostics and native ownership/thread overlays. File-only collector Standard;
dependent private invocation Critical. No feature-set or reference audit trigger.
Actual file/SDK scope remains AE 25.6x101 arm64 / SDK 25.6_61, broader support unknown.

| ID | Acceptance | Check / dependency |
|---|---|---|
| OWNER-01 | Trace metadata/PiPL through routine descriptor to publication | Exact pinned complete PLUG registration overloads / descriptor construction and PluginSupport PiPL loading; relate to existing FLT publisher evidence |
| OWNER-02 | Identify publication owner/receiver and invocation contract | File state/caller/interface distinctions; actual runtime identities unknown unless observed |
| OWNER-03 | Establish ownership/lifetime/thread boundaries | Interface/shared references, list publication, scoped mutex and unwind; SDK declarations versus private C++ interfaces |
| OWNER-04 | Establish continuous reader/render exclusion | Compare new locks/list boundaries with prior registry readers/render/MFR; snapshots/per-object locks do not meet host-wide lease |
| OWNER-05 | Establish completion/failure/rollback | Registration overload and unregister ordering, local failure/owner teardown versus real inverse publication; no speculative recovery |
| OWNER-06 | Minimal executable host experiment and refusal checks | Conditional on 01–05 safe mechanism; independently verify collector refusals as research tooling |
| OWNER-07 | Build/regression/static review/exact-source CI and documents | Clean-source collection, independent bytes/archive/source checks; research checks distinct from host readiness |
| OWNER-08 | Actual scoped AE experiment / result interpretation | Conditional on 06 safety and concrete permission for that new operation; prior scopes consumed |

New discriminator: follow retained PiPL/provider into PLUG routine-registration
variants and resource-loading lifetime. This extends the callback lifetime result;
no repeated PICA/ordinary scan and no saved PluginData context. Repo/owned/file-only
work, research commit/push/CI remain authorized. No AE process read, attach, launch,
install, scan, invocation, retain/unregister/unload or forced quit in preparation.
Native helpers/profiles/ResourcePassGate, SDK, existing consumed sessions/helpers,
projects/third-party plugins and historical evidence preserved. No merge/release.
If the bridge remains unproven, report partial research/NOT RUN dependent work;
do not label all eight host steps PASS or fabricate an opaque provider/lease.

OWNER closeout: [publication-owner findings, exact receipts and final task mapping](C1_PUBLICATION_OWNER_2026-10-03.md).
At clean code f515025, OWNER-01 bounded route research complete; 02/03 structural
ownership/lifetime review complete but actual provider/receiver/ABI/thread BLOCKED.
04/05 lock/failure review complete but continuous all-reader/MFR exclusion and
whole-effect completion/rollback BLOCKED. 06 collector refusals PASS, executable
host experiment BLOCKED. 07 research implementation/checks/review/docs complete:
424 Python/no skips, 62 Node/22 stages, independent raw-byte/archive/source review,
both exact-source research/macOS CI completed/success; one raw scanner finding
reviewed as local-CLI false positive. 08 live experiment/interpretation NOT RUN.
No eight-host-step or product completion claim, native helper/profile unchanged.
Next: supported routine/provider-to-FLT transaction/admission/drain contract;
no repeated inventory, guessed private call or unregister-as-rollback.

## Host metadata-to-registry bridge — conditional eight-step pass

2026-10-03. User replied “делай” to the proposed eight steps. Starting clean
research source e56ef1ea15269478c7f1f4d72f4180f7ae083d12. Rules v8.0.0 pinned
132b7cd32873ba7328e3128ffbb33e1929b74d45, AI_ENTRYPOINT first. Stage C1 Development
research, original arbitrary ordinary-effect/no-restart contract retained.
AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/CLEANUP, native ownership/
thread and tools diagnostics overlays apply. No feature-set/product change or
Reference Audit trigger. Collector implementation Standard; speculative private
host invocation Critical and gated. Available actual target is AE 25.6x101 arm64,
SDK 25.6_61; no broader compatibility claim. No parallel agents requested.

| ID | Observable acceptance | Planned check/dependency |
|---|---|---|
| BRIDGE-01 | Reconcile PICA observations with Dynamic/PiPL, resource and shell hypotheses | Exact named sources/receipts; retain registry/apply/render/lifecycle distinctions |
| BRIDGE-02 | Identify a remaining evidence-based route into the ordinary registry | Complete bounded file review of PluginData callbacks, conversion and GetPiPLs caller; hash-pinned PluginSupport only |
| BRIDGE-03 | Establish actual scope/ownership/completion and missing invocation contracts | Actual SDK types/macros + copied metadata/stack/destructor boundaries; unknown receiver/lifetime/exclusion remains explicit |
| BRIDGE-04 | Minimal executable host experiment | Conditional: only after a confirmed safe bridge; no saved callback replay or opaque-context fabrication |
| BRIDGE-05 | Failures/build/regression for the identified experiment | Conditional on BRIDGE-04; independently verify the file-only collector change/refusal and actual SDK contract as research tooling |
| BRIDGE-06 | CI/documentation/final acceptance reconciliation | Exact-source available checks/review/CI for changed research tools, retain earlier raw results |
| BRIDGE-07 | One new AE diagnostic | Conditional on BRIDGE-04 safety and actual new live permission, none assumed from consumed inventory scope |
| BRIDGE-08 | Interpret that actual result and select next route | Conditional on BRIDGE-07; file-only interpretation is not an AE test |

New investigation: historical GetPFPluginData/fallback observations did not bind
complete callback2 body, metadata conversion and temporary-object teardown into
one fail-closed collection. Establish whether the host-supplied callback publishes
or only builds metadata; correlate this with the two AE.app PICA records without
calling either API. No identical PICA scan replay. No current AE process read,
attach/launch/script/install/scan/private call/retention/unload/termination.
Preserve native helpers/profiles/gates, installed consumed session/helper, SDK,
third-party plug-ins and historical private evidence. Permission for repository
edits, owned fixtures, file-only tools, research commit/push/CI comes from the
accepted pass and prior development context. No main merge or release.

BRIDGE closeout: [metadata review and exact receipts](C1_PLUGIN_METADATA_BRIDGE_2026-10-03.md).
At clean code source 9e35d1e, 01 reconciliation and 02/03 bounded file/SDK research
complete, but usable bridge/full invocation contracts BLOCKED. Temporary context
is destroyed before reviewed GetPiPLs return; callback replay NO-GO. 04 BLOCKED;
05 research-tool checks PASS (421 Python/no skips, 62 Node/22 stages, actual SDK
owned control, independent file/archive review), host-experiment checks NOT RUN.
06 local/review/docs and both exact-source CI completed/success. 07/08 NOT RUN.
Original product/A/B/C1/C2/D/release retained; no new live operation or scope change.

## INV-07/08 live closeout — all eight scoped steps complete

Exact human authority “запускай”, normal user Quit “закрыл”, closed-host guards,
unique install/hash/sign checks and one controlled launch passed. Code/helper
source 525000b, build inventory-a96d55e17240, AE 25.6x101 arm64 PID 28761 / start
1791033664.137575. Request COMPLETE; full public PICA list has 2 resolved records,
both AE.app / Sweet Pea 2 Adapter v1. Known ordinary-effect files NOT_LISTED while
both registered match names are present. Same blank revision-1 project, 786 effect
identities and 1410 images byte-identical; no added image, registration/apply/render.
[Acceptance, raw receipt hashes and bounded interpretation](PICA_INVENTORY_REVIEW_2026-10-03.md).
INV-01–06 preparation complete, INV-07 live PASS, INV-08 interpretation complete.
One-shot authority consumed. Direct public PICA ordinary-effect bridge unproven;
NO-GO for an AddPlugin experiment on that premise. Next host-specific bridge
research retains ownership/admission/drain/completion/failure/rollback gates.
Original product, A/B/C1/C2/D and release acceptance unchanged. No main merge,
release, private call, effect mutation, forced quit or loaded helper removal.
Earlier preparation tables below retain their pre-run snapshot; this closeout
supersedes their pending INV-07/08 state without relabelling earlier evidence.

## Public PICA plug-in inventory — eight-step acceptance before implementation

2026-10-03; user approved the proposed next eight steps with “выполняй”. Starting
clean research HEAD `1f0acd30b130e7b75955d1ececd07273ef0a1f1c`; rules v8.0.0 / 132b7cd.
Stage C1 Development preparation of a Validation inventory diagnostic. Original
ordinary-effect product contract and A/B/C1/C2/D/release obligations retained.
AI-STATE/API-SOURCE/SAFE/REPRO/TEST-CONTROL/TASK-CLOSE/CLEANUP plus native/thread/
ownership and tools diagnostics/IPC overlays apply. Pixel/render/MFR acceptance
is outside this inventory scope but retained. No subagent work requested.
The accepted proposal authorizes six preparation steps; AE step is conditional
on exact packet safety and its actual live authority. Previous PICA one-shot scope
is consumed. Do not inspect/call current AE, install, launch, terminate/reset or
extend the old request while preparing. Filesystem/SDK/owned tests/clean build/
research commit/push/CI and concrete packet preparation are authorized.

| ID | Observable acceptance | Check / dependency |
|---|---|---|
| INV-01 | Resolve exact public iterator/file/adapter API signatures and ownership | Actual SDK rev4/rev6 and primary OS headers. Do not transfer conversion-specific CFURL ownership comments to GetPluginXplatFileSpec; choose a confirmed value-based alternative if needed |
| INV-02 | Define bounded exact-file/effect correlation with explicit uncertainty | Pinned known ordinary-effect binary + source-declared matchName present in the current baseline; module presence/name coincidence alone is not registry or publication proof |
| INV-03 | Separate inert one-shot inventory helper and independent observer | Exact source/build/run/host/module/PID/start/token/self SHA, durable stages, consume-before-call, no shared mutable-state reset |
| INV-04 | Validate success/refusal/failure/deadline/partial/iterator and file correlation | Owned native + private-file tests; SDK/host mocks labelled; no global list free or borrowed object release |
| INV-05 | Exact clean-source SDK arm64 build/sign/exports/hash/inert prerequisite checks | New unique candidate/prospective path only; actual host NOT RUN |
| INV-06 | Available full regression/review/exact-source CI, identified packet and docs | Preserve raw findings; source/artifact/evidence traceability; no runtime claim from CI |
| INV-07 | One bounded public plug-in inventory diagnostic in AE | Conditional on confirmed contracts, exact packet and actual permission; owned blank clean idle project/before-after registry/images, no effect mutation |
| INV-08 | Correlate real inventory and select next discriminating registration research | Conditional on INV-07; no ordinary-effect publication conclusion from a list entry |

Excluded: AddPlugin/AddXPlatPlugin/AddAdapter/AcquirePlugin/FindPluginProperty,
messages, global list free, plugin startup/shutdown, private providers, registry
mutation, scan, unload, preferences/security changes. Cleanup preserves old
installed inert helper/session, SDK, other plugins and historical evidence.
Results will be recorded in [inventory review](PICA_INVENTORY_REVIEW_2026-10-03.md).

INV-01–06 complete at code/test source **525000b6915423b7d387f10e846f972472570754**;
build **inventory-a96d55e17240**, actual SDK arm64 build/sign/inert PASS;
418 Python/no skips, 62 Node and 22 local stages PASS. Research CI 37124717978 and
macOS CI 37124718156 completed/success at that exact source. Independent private
ZIP/source/hash review and final acceptance mapping recorded in the inventory review.
INV-07/08 NOT RUN pending exact new live scope and closed-host installation guard.
No installation, AE inspection/launch, registration/apply/render, merge or release
in this preparation pass. All A/B/C1/C2/D/release obligations retained.

## PICA-07/08 runtime closeout — original product obligations retained

All eight scoped pass tasks completed at identified code/helper source f21064a:
PICA-01–06 preparation receipts unchanged; PICA-07 actual AE diagnostic **PASS**;
PICA-08 interpretation complete. Human reply “продолжай” authorized the specific
packet; closed-host guards/install/hash/sign/readiness passed. One AE launch and
request, no retry. Four requested suites available (error 0), complete global list
contains only standard Sweet Pea 2 Adapter v1. Same blank revision-1 project,
786 effect identities and 1409 loaded images before/after. Actual AE registration,
apply/render remain NOT RUN; no separately identified ordinary-effect bridge.
[Detailed live acceptance/receipts/combination decision](PICA_AVAILABILITY_REVIEW_2026-10-03.md).
Current one-shot permission consumed; next public plug-in inventory correlation
needs exact file-spec/lifetime review and a separately prepared applicable packet.
No existing acceptance deferred or weakened; backend NOT READY, A/B/C1/C2/D/release
open. Cleanup retains identified loaded inert helper/session/evidence until safe
closed-host ownership checks; no forced quit/removal, third-party or SDK changes.
Tables and scope below preserve the pre-run checkpoint; this section supersedes
their pending PICA-07/08 state without rewriting historical evidence.

## PICA availability diagnostic — eight-step acceptance before implementation

2026-10-03; user approved the proposed six preparation steps and two conditional
AE/result steps. Starting clean research source
`9dbc361affe186cb04d30e49bd1f373799909078`; rules remain v8.0.0 / 132b7cd.
Stage C1 research, Development preparation of a scoped Validation diagnostic.
Product contract retained; no new effect loader or shell-only scope adopted.
AI-STATE / API-SOURCE / SAFE / REPRO / TEST-CONTROL / TASK-CLOSE / CLEANUP apply;
native host-thread/ownership and tools lifecycle/IPC/diagnostics overlays apply.
Pixel/MFR render acceptance is outside this availability-only probe, retained for
C2/D. Repository edits, exact SDK review, owned fixtures, build/sign/identity,
research-branch commit/push/CI and concrete live-packet preparation are authorized.
The accepted proposal makes AE execution conditional on safety and current
operation permission. No installation, launch, host read, scripting or call is
performed during preparation; prior one-shot scopes are not reusable.

| ID | Block / observable acceptance | Check / phase and dependency |
|---|---|---|
| PICA-01 | Identify host-supplied SPBasicSuite provider and exact available-contract candidates | Exact SDK headers/sample, provider/callback type assertions; no private provider calls |
| PICA-02 | Define bounded adapter-name/version enumeration without registration | Exact SPAdaptersSuite3 iterator/getters; no AddPlugin/AddXPlatPlugin/AcquirePlugin/AddAdapter/send-message/startup/teardown |
| PICA-03 | Implement separately inert, one-shot diagnostic with durable identity/before/call/result/after evidence | Exact run/source/build/module/process/token request, private no-follow control, consume-before-call, no replay |
| PICA-04 | Verify refusal/failure/deadline/partial result and iterator ownership | Owned C++ backend tests, real-file request/evidence tests; synthetic providers are labelled |
| PICA-05 | Build exact SDK arm64 candidate, local ad-hoc sign/export/identity/inert checks | Clean source + header inputs + final binary/bundle hashes; prospective path only, no installation |
| PICA-06 | Regression / bounded review / exact-source CI, packet and docs reconciliation | Available offline runner + research/macOS CI; neither is AE proof |
| PICA-07 | One separately scoped AE availability diagnostic | Conditional: identified packet prerequisites and actual authorization; exact host/project/image/runtime binding, potential suite load explicit |
| PICA-08 | Interpret real result and combination go/no-go | Conditional on PICA-07; suite/adapter names do not establish ordinary-effect publication |

PICA-01–06 complete at code/test source **f21064a5ea0e9dc41828987d365d18f8687515e2**:
exact SDK build/sign/export/identity/inert PASS, 399 Python/no skips / 62 Node /
22 local stages PASS, both exact-source CI success. Build pica-1840ac76ef3b;
independently checked receipts and row-by-row acceptance reconciliation in
[PICA diagnostic review](PICA_AVAILABILITY_REVIEW_2026-10-03.md).
PICA-07/08 remain NOT RUN until actual fresh potential-load diagnostic authority
and current closed-host/baseline prerequisites. No installation/launch/host read.
Ordinary registration/backend acceptance remains unresolved; no release readiness.
Documentation-only closeout is distinct from the code/test source above.
All A/B/C1 registration/C2 apply-render/D/release acceptance stays open. Cleanup
preserves installed helpers, user sessions, SDK and unknown/historical evidence.

## Combined hypothesis check — acceptance fixed before investigation

2026-10-03; user requested checking all three proposed hypotheses together.
Starting clean research HEAD `16986dcc759c7d6d4870218e378b100d6afd28b6`;
rules remain v8.0.0 / `132b7cd32873ba7328e3128ffbb33e1929b74d45`.
Stage C1 research / Development; this is feasibility investigation, not a
product-scope change or permission to adopt the narrower shell alternative.
Apply AI-STATE, API-SOURCE, SAFE, TEST-CONTROL, TASK-CLOSE and CLEANUP.
Existing one-shot host scopes remain consumed; no executable safe native packet
has been established. Complete SDK/file/source/owned-process checks first;
unknown native contracts block dependent host invocation. Preserve all C1/C2/D
and release acceptance; no unchanged scan, host lifecycle replay or teardown.

| ID | Hypothesis / observable acceptance | Available check and final boundary |
|---|---|---|
| HYP-01 | PICA can register a new ordinary effect in running AE | Verify exact SDK suite revisions, inputs and adapter protocol; inspect target files for provider evidence; distinguish declarations/file evidence from actual suite availability and FLT publication |
| HYP-02 | A single-effect registration chain can bypass broad rescan safely | Reconcile known publication/ownership/isolation/failure evidence; identify missing contracts and explicit falsifiers; no unsafe private invocation |
| HYP-03 | A stable preinstalled shell can swap compatible implementations | Execute actual current shell with owned test libraries outside AE, including repeat, invalid candidate, busy call and rollback; preserve distinction from new host effect registration |
| HYP-04 | Results select a next discriminating experiment without losing product obligations | Source/artifact/hash/log receipts, bounded review, current checkpoint and README consistency; commit research branch; runtime unknowns remain open |
| HYP-05 | User subsequently asked whether mechanisms can be combined | Evaluate all pairings and the three-way route; require actual ownership/publication bridge, no duplicate registration or invented adapter; retain original goal |

Results will be recorded in [combined review](HYPOTHESES_REVIEW_2026-10-03.md).
Cleanup: retain historical/installed/third-party inputs; new private evidence and
owned test workspace stay outside Git; no deletion of unknown materials.

## Current combined hypothesis pass — offline checks complete, runtime open

User requested all three hypotheses together and then their combinations.
Code/test source **65edce84340fd919e738be65100a8ea73d1c2c31**; rules remain
v8.0.0 at 132b7cd32873ba7328e3128ffbb33e1929b74d45. Acceptance mapping is
in [production plan](PRODUCTION_PLAN.md); findings and exact evidence in
[combined review](HYPOTHESES_REVIEW_2026-10-03.md).
PICA revision-4 AddPlugin and revision-6 AddXPlatPlugin contracts compile against
the actual SDK. The latter requires its own structure/file type; AE suite/provider
and ordinary-effect adapter/publication availability UNKNOWN. Five relevant
literals absent in nine exact pinned files: bounded lexical result only.
Single-effect native invocation remains BLOCKED on ownership, admission/drain
and completion/failure contracts. Historical dynamic-fixture registration delta
and scoped apply evidence are preserved separately from incomplete lifecycle,
render NOT RUN and PiPL/RSMB failures; no broad impossibility claim is justified.
New owned-process test executes actual shell logic with isolated log/home/temp
routing. **383 Python/no skips, 62 Node, 22 stages PASS**, including fifteen
labelled shell checks counted as one aggregate Python test. Archive/source/log
verification PASS; 25 ZIP members / 309 tracked files. Static audit completed,
raw exit 1 with sole known local argparse false positive retained.
Research CI [37121857027](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37121857027)
completed/success at exact 65edce8. macOS CI
[37121857015](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37121857015)
also completed/success at that exact source; CI is not live AE proof.

Combinations reviewed: PICA + ordinary-effect adapter/publication is a conditional
same-goal research candidate. A shell cannot remove initial-registration
prerequisites; adopting a preinstalled shell-only product requires a scope
decision. Next: identify exact AE suite provider and ordinary-effect adapter,
then prepare an identified potential-load availability probe before any
registration operation. No guessed opaque-handle conversion or executable combined
adapter. Current AE registration/apply/render NOT RUN, backend NOT READY;
A/B integration, D compatibility/hardening and release obligations remain open.
README baseline/diagnostic authority reconciled. Cleanup preserves historical,
installed and unknown inputs; only disposable owned test workspaces removed.
No AE operation, merge, release or installable handoff. Documentation-only
closeout is distinct from the tested code SHA above.

## Current five-block pass — acceptance fixed before implementation

2026-10-03; starting clean HEAD e42588fc5d19e2e8a423fefa55ca8b64cc1a560a.
User requested rules v8.0.0 at 132b7cd32873ba7328e3128ffbb33e1929b74d45
and authorized this combined pass. Stage C1 / Development. Existing product
contract is retained; no new feature set or product-direction change requested.
FEATURE-SET-001 is conditional/N/A for this scope; TASK-CLOSE-001 applies.
Repository edits, owned fixtures, pinned file-only inspection and research-branch
commit/push are in scope. Consumed live diagnostic permission is not renewed;
no installation, AE launch/attach/process read, private invocation or teardown.

| ID / requirement | Block and observable acceptance | Check / phase and dependencies | Status / evidence |
|---|---|---|---|
| PASS-01 / STANDARD-VERSION, AI-STATE, TASK-CLOSE | Adopt exact v8.0.0; restore goal, authority, applicability and all remaining obligations in canonical records | Verify VERSION/tag/source; standard self-test/router and current documentation links; Development | PASS; v8 adoption and current checkpoint; v6.2 history preserved |
| PASS-02 / API-SOURCES, ownership | Bounded registry destruction/replacement/settings-reader and project read/write scope review, identifying owners/locks and limits | Exact pinned FLT file only; complete fixed windows and original-byte verification | PASS (bounded); 14 windows, raw bytes and owner/lock findings at a293c90 |
| PASS-03 / CODE-SAFETY, DEBUGGING | Trace preference/update/replacement errors and publication order; distinguish local cleanup from proven rollback | Same file identity; inspect calls/unwind; unknown transitive contracts stay explicit | PASS (bounded); post-publication prefs/error and local-unwind paths; transitive rollback UNKNOWN |
| PASS-04 / SAFE, RENDER | Decide whether reviewed paths establish continuous exclusion of registry consumers/dispatch/MFR | Evidence-backed go/no-go, covering reentry and escaped owners; do not treat counters/locks as a barrier without proof | PASS decision: NO-GO for reviewed mechanisms; native adapter BLOCKED, product goal retained |
| PASS-05 / TEST-CONTROL, REPRO, TASK-CLOSE | Implement only an evidenced related change; independently verify evidence, available regression, both CI and reconcile whole current scope | Clean source identity; archive integrity, refusal tests, bounded review, exact-source CI; update checkpoint and cleanup assessment | PASS offline; exact a293c90 regression/archives/both CI; runtime/release still open |

Retained whole-product obligations (no deferral or scope removal):

| Obligation | Acceptance / dependent phase | Current status and blocking condition |
|---|---|---|
| A/B generic Agent, ordinary discovery and Control Shell research | Preserve existing routes and identities; validate integrated user workflow during D | Historical research preserved; integrated final acceptance OPEN |
| C0 owned no-scan lifecycle | Identified safe no-scan diagnostic | Historical PASS; do not repeat or transfer to changed candidate |
| C1 late registration | Exact intended new registry identity in the same process, project unchanged and no unrelated changes | NOT RUN; receiver/provider ownership, continuous exclusion, failure/completion semantics and native adapter unresolved; historical unchanged scan FAIL retained |
| C2 apply | Owned fixture creates an instance of newly registered exact effect | NOT RUN; requires C1 registration PASS |
| C2 render | Identified real output from that instance, same source/artifact/runtime | NOT RUN; requires apply PASS; offline models cannot substitute |
| D integration / safety / compatibility | Panel/helper roundtrip, repeat/error/timeout/project safety, install/update/rollback and actual supported matrix | OPEN; requires C; runtime/platform scenarios not certified by CI |
| Release | Identified final package, all applicable acceptance including Level 2 regression and instructions | BLOCKED; C1/C2/D prerequisites open; prior publication request does not waive gates |

Each block's actual result and source/Evidence will be recorded in the current
checkpoint. Cleanup assessment will preserve unique research evidence, installed
helpers and unknown/active work; this pass authorizes no deletion of those items.

## Product scope

AE Hot Loader is a **tool/panel**, not an ordinary effect plug-in. Native AEGP
modules are internal helpers when code must execute inside After Effects.

Primary Stage C goal:

> make an ordinary effect that is absent from the running AE registry become
> registered in that same identified process, then prove apply and render
> separately without restarting AE.

Loaded binaries, registry publication, application and rendering are separate
claims.

## Current five-block pass — offline PASS, live adapter NO-GO

Rules v8.0.0 adopted at the supplied 132b7cd commit. All five scoped offline
blocks are complete at code/test source **a293c90e615dd4a67c2d559422ac990756d79908**:
14 fixed FLT windows / 2413 instructions / 150 anchors; original bytes independently
corroborate 342 direct/44 indirect branches, eight state stores, five TSS-global
address paths and two imported boost get/set_tss_data identities. All twelve
clean-source file-mode archives independently verified.

Local regression **382 Python/no skips, 62 Node, 22 stages PASS**. Research CI
[37120969285](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37120969285) and
macOS CI [37120969284](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37120969284)
completed/success at exact a293c90. Bounded static review completed; raw exit 1
retains the sole reviewed local argparse false positive. [Exact evidence,
findings and decision](C1_REGISTRY_CONSUMERS_BATCH_2026-10-03.md).

We confirmed that project serialization scopes maintain thread-local data and
cannot be used as global exclusion; preference errors have a path after registry
publication, with no proven registration rollback. Individual registry locks,
settings snapshots and idle/loading counters do not establish the required
continuous all-reader/dispatch/MFR exclusion. **NO-GO for a live adapter using
these reviewed mechanisms**; this is not a proof that the product is impossible.

Backend NOT READY; registration/apply/render NOT RUN; historical unchanged scan
FAIL preserved. A/B integrated acceptance, D compatibility/hardening and release
remain open; no acceptance was removed or weakened. Next: identify a specific
prospective admission/drain provider and proof procedure before extending private
ABI research; actual ownership/completion/error contracts are still required.
No executable live packet or renewed host authority. Cleanup assessed; preserve
unique evidence, old/new rule checkouts and installed helpers; no deletion/move.
Documentation-only closeout must not be presented as the code SHA tested above.

## Latest C1 registry transaction batch — offline PASS

Code/test source **880b55fe7c0fb32b3c978349cf618b45e2f40952**. Six-step batch
reviews startup/resource caller sequencing, selected registry readers/writer,
render scopes and completion/partial-mutation paths, then adds a mandatory
continuously held publication lease to the unbound policy and durable journal.
Seventeen fixed windows / 3063 instructions / 484 anchors; independent original
bytes corroborate 578 direct/71 indirect branches, nine field accesses and three
global-counter address paths. Catalog omission reproduced and fixed.

Full local regression **379 Python/no skips, 62 Node, 22 stages PASS**; all eleven
file-mode archives independently PASS. Policy: 129 synthetic gate cases; journal:
38 real-file/process cases with synthetic host. Research CI [37120018578](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37120018578) and macOS CI [37120018592](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37120018592) both completed/success at exact 880b55f.
Bounded static review complete; raw scanner exit 1 and sole known local argparse
false positive retained. See [findings, protective change and exact evidence](C1_REGISTRY_TRANSACTION_BATCH_2026-10-03.md).

We now know that selected registry operations lock individually, returned owners
outlive those locks, zero render count does not prevent new work, and a completed
loading flag/normal notifier return need not prove every module succeeded.
These are bounded file findings and tested refusal behavior, not hot registration.
Backend NOT READY. No native adapter, AE operation or renewed live scope.
Next: remaining registry consumers/lifetime and transitive preference/canonical
failure paths; establish an enforceable all-reader/dispatch/MFR exclusion route
or record go/no-go before preparing an isolated adapter. Registration/apply/render
NOT RUN; historical scan FAIL preserved; A/B/D/release gates remain open.

## Latest C1 provider/isolation/completion batch — offline PASS

Code/test source **56be72b888652da450dc58c0d83c64187218af95**. One cycle closes
the bounded file ownership chain, reviews per-effect dispatch counters/guards and
post-setup, and binds three mandatory reviewed contracts into the unbound
resource transaction and durable journal. Old broad native approval alone no
longer permits the model operation. Sixteen complete bodies / 884 instructions /
293 anchors; six original table slots resolve owner/destructor and inherited
Load/GetEntryPoint correspondence. Actual AE receiver identity remains unknown.

Full local regression **376 Python/no skips, 62 Node, 22 stages PASS**; all ten
collector archives independently PASS, including new 105 direct / 24 indirect
raw branches, four rebases and two raw import resolutions. Research CI
37118807823 and macOS CI 37118807775 both completed/success at exact 56be72b.
Bounded static review complete; sole known local argparse scanner false positive
retained. See [combined findings, contract requirements and evidence](C1_PROVIDER_ISOLATION_BATCH_2026-10-03.md).

File evidence now distinguishes object ownership and local guards from host-wide
publication safety. Backend NOT READY; no executable live packet justified:
actual provider ownership, exclusive reader/dispatch/MFR window and complete
native publication/failure semantics remain unproven. No new AE operation;
historical diagnostic scope remains consumed and unchanged scan FAIL preserved.
Next offline block: resource-pass caller, effect-registry reader/writer
synchronization and completion/partial-mutation paths; then reassess an isolated
adapter. Registration/apply/render, A/B/D and release gates remain open.

## Latest C1 combined entry/lifetime batch — offline PASS

Code/test source **50e93973309fbff0b65e37b7c6cbb26e4b9422ad**. One cycle covers
library retention, descriptor/saved-entry/FCSpec dispatch correspondence, a failure
and recovery matrix, and a concrete registration → apply → render trial design.
Twenty-three complete bodies/thunks / 1351 instructions / 225 anchors; all nine
archives independently PASS, including 264 raw direct/22 indirect branches and
29 original fixup-chain rebases. Lookup can load code; private unload is not a
proven rollback. File table correspondence does not identify a live receiver.

Full local regression **372 Python/no skips, 62 Node, 22 stages PASS**.
Research CI 37117715670 and macOS CI 37117715623 both completed/success at
exact 50e9397. Bounded source/static review complete; sole known local argparse
scanner false positive retained. See [combined evidence and trial design](C1_ENTRY_LIFETIME_BATCH_2026-10-03.md).
ASLFoundation's new pin is offline only; native profile/helpers/ResourcePassGate
unchanged. No AE operation or executable live packet. Future trial is BLOCKED on
actual provider/receiver ownership, quiescence/publication isolation and a new
identified adapter/operation scope. Next file work: provider/interface construction
and virtual-table correspondence, then the remaining host-quiescence contract.
Backend NOT READY; registration/apply/render/release remain open.

## Latest C1 provider and canonical factory retention — offline PASS

Code/test source **49a85318fcfb884315b9d36d3cb4b74a094a0399**. Fourteen complete
PluginSupport/TDB bodies / 1365 instructions / 146 anchors; all eight archives
independently PASS, with 257 raw direct and 26 raw indirect branches checked.
Library shared references and canonical/factory tables have separate lifetimes;
Free is a no-op, canonical retrieval can mutate a table, and recursive unregister
is not a proven transactional rollback.

Full local regression **368 Python/no skips, 62 Node, 22 stages PASS**.
Research CI 37116821256 and macOS CI 37116821279 completed/success at exact
49a8531. Bounded source/static review complete; sole known local argparse scanner
false positive retained. See [provider/factory evidence](C1_PROVIDER_FACTORY_REVIEW_2026-10-03.md).
TDB's new pin is confined to a file-only manifest; native profile/helpers /
ResourcePassGate unchanged. No live AE operation or executable live packet.
Next: file-only ASLFoundation Module load/procedure/final lifetime and exact FLT
FCSpec GetRoutineDescH/SetRoutineDescH/GetEffectProc provider/virtual reference path.
Backend NOT READY; registration/apply/render/release remain open. This supersedes
the prepared checkpoint; historical late-registration FAIL remains unchanged.

## Latest C1 effect dispatch and parameter failure — offline PASS

Code/test source **8aec890b95e0eea0216582f43bee0109c31700f3**. Eight complete
FLT bodies / 1939 instructions / 86 anchors; all seven archives independently
PASS, with 377 raw direct branches and three raw indirect-call sites checked.
Canonical registration is called before PARAMS_SETUP; local diagnostic/handle
cleanup does not establish canonical rollback or provider lifetime.

Full local regression **364 Python/no skips, 62 Node, 22 stages PASS**.
Research CI 37060170220 and macOS CI 37060170144 completed/success at exact
8aec890. Bounded source/static review complete; sole known local argparse scanner
false positive retained. See [dispatch evidence](C1_EFFECT_DISPATCH_REVIEW_2026-10-02.md).
Native helpers/profiles/ResourcePassGate unchanged; no live AE operation.
Next: file-only PluginSupport PluginImpl preparation/retention and TDB canonical
factory retention/error paths, with new exact file pins before any body review.
Backend NOT READY; registration/apply/render/release remain open. This supersedes
the prepared checkpoint, without changing historical late-registration FAIL.

## Latest C1 readiness and descriptor ownership — offline PASS

Code/test source **986adb36e2b127c44608ec0a5e30ff165cb6f47d**. Nine complete
file windows / 1136 instructions / 79 anchors; all six mode archives and 146 raw
direct B/BL checks independently PASS. Preparation/global setup change retained
state; a zero preparation return alone does not prove a usable plugin entrypoint,
and safe rollback is unproven. Native helpers/profiles/ResourcePassGate unchanged.

Full clean local regression **361 Python/no skips, 62 Node, 22 stages PASS**.
Static review complete; the sole known local argparse scanner false positive is
retained. Research CI 37057799645 and full macOS CI 37057799722 both
completed/success at exact 986adb3. See [readiness evidence](C1_EFFECT_READINESS_REVIEW_2026-10-02.md).
Next: file-only inner host dispatch, parameter/canonical-stream failure paths
and PluginImpl provider lifetime. Preliminary downstream windows are preserved.
No new live packet/AE operation. Backend NOT READY; registration/apply/render/
release gates remain open. This supersedes the earlier prepared checkpoint.

## Preserved baseline

- Scoped embedded late registration: **FAIL**
  (`45de0c9` / `scoped-0b8c8f122e80`; 785 effect identities unchanged).
- RSMB startup-registered apply/render: **PASS**, startup baseline only.
- RSMB late registration: **FAIL**.
- Supported public SDK late-registration procedure: **NOT ESTABLISHED**.
- Original user checkout remains preserved; latest owned test AE runtime
  identity/project/registry were verified by the C1 read-only diagnostic.
  This is not live registration/apply/render evidence.

Do not repeat the unchanged historical scan merely to reproduce this baseline.

## Stage C0 — no-scan FILE ownership gate — PASS

Live PASS evidence: [NO_SCAN_DIRECTORY_LIVE_PASS_2026-10-01.md](NO_SCAN_DIRECTORY_LIVE_PASS_2026-10-01.md).

Source `182d058254203236414602acdd9901b8749d89cc`, build
`noscan-8f9cb9fea71c`, report SHA-256
`f767e891359a3e73dc41eefe4124fe63dc0cf4dde123c2d7efa7444cd35bc62a`.

The exact directory lifecycle completed with 2/2 host-string releases, 1/1
spec create/release, three retained provider references, unchanged project,
unchanged 785-effect registry and unchanged runtime image set. No plug-in scan
was requested.

### Implemented in source/offline tests

A separate research-only inert AEGP and external one-shot supervisor are
connected. They are not the ordinary effect being loaded.

The live operation is deliberately limited to:

1. fresh exact AE/process/project/module baseline;
2. one new owned ASCII directory;
3. create one host directory specification;
4. exact path roundtrip;
5. release it once;
6. postflight proof of unchanged PID/start/project/registry/image list;
7. one report ZIP.

The path contains **no `PLUG_Search`, ordinary-effect registration or broad
plug-in scan**.

The supervisor publishes at most one request and never automatically retries an
uncertain native outcome.

### Gate before live execution

Before publishing the request:

- exact clean source commit and Build ID;
- exact SDK build of the no-scan AEGP on the authorized Mac;
- signed artifact plus final hashes/manifest;
- inert-entry verification;
- exact installed/loaded module identity;
- AE 25.6x101 arm64, fresh blank/clean/idle project;
- exact reviewed FILE/U/dvacore provider identities;
- one fresh owned/private probe directory;
- separate explicit authorization for:
  - the private FILE call;
  - retaining three already-loaded provider references until process exit.

A failure or timeout preserves evidence and stops. No retry, AE kill, provider
unload or cleanup of uncertain native state.

### Acceptance

PASS means only:

- exactly one specification was created;
- the returned path equals the approved path;
- owned host strings/specification have the reviewed release counts;
- exactly three approved provider references were retained;
- cleanup completed;
- all pre-existing host/project/registry/runtime-image evidence remains exact;
- only newly loaded immutable `/System/Library/` images are tolerated by the
  remediated policy; the successful run added none.

It does **not** mean ordinary-effect late registration works.

## Stage C1 — resource-registration experiment

Independent external-supervisor deadline remediation on 2026-10-02:
[C1_SUPERVISOR_DEADLINE_REVIEW](C1_SUPERVISOR_DEADLINE_REVIEW_2026-10-02.md).
Reproduced premature request publication and late PASS acceptance are fixed
in both diagnostic and no-scan supervisors. Final source f4f84aa local regression
PASS (302 Python/no skips, 62 Node, 22 stages), bounded code scan completed with
sole known false-positive. Exact-source research CI 37024297435 and full macOS
CI 37024297373 PASS. This offline remediation is complete. Native candidate
unchanged. The later authorized diagnostic installed/launched/captured once and
passed; complete-state gates remain open. See
[C1 live diagnostic](C1_DIAGNOSTIC_LIVE_PASS_2026-10-02.md).

Current offline checkpoint: [C1_OBSERVER_CANDIDATE_REVIEW_2026-10-01.md](C1_OBSERVER_CANDIDATE_REVIEW_2026-10-01.md).
The isolated sampler captures ordered callback pairs and retained record count
within caller-supplied regions, comparing two bounded captures without calls or
retries. It does not create a complete observation or connect the C1 backend.
Matching reads are not atomicity, allocation or provider identity proof.

Static root provenance is verified in exact pinned PLUG/MEE zero-fill sections;
PLUG requires slot → handle → sack, not direct slot → sack. Resident root binding
is now verified on owned data and is only a point-in-time identity/address check.
Current-process mapped-range reads now pass owned-page/boundary/mutation checks
and exact clean-source CI. One-shot diagnostic observer composition now passes synthetic and actual owned
provider/heap-chain checks and exact CI. The separate inert diagnostic AEGP/supervisor candidate is now built/signed/hashed
and verified at clean 7c983c5, exact CI PASS. Live installation/launch/sensitive
read approval was initially rejected before execution by automatic review.
The user has now explicitly approved the concrete observe-d548b007e316 scope.
Preflight initially preserved the existing AE session. After the user closed
it, the one authorized diagnostic completed PASS and consumed its authority.
Actual baseline has two callbacks and seven retained general-plugin records; heap ownership and host lifetime/quiescence remain unresolved. Repeat preparation can still invoke saved entrypoints;
the ResourcePassGate must continue requiring complete reviewed cleanup state
and zero retained general-plugin records. These are necessary restrictions,
not proof that a real baseline is eligible. Actual state/other callback effects
remain UNKNOWN; dependent native integration is blocked. Do not replay setup,
setdown/unprep, relax the restriction or replace callbacks. No native C1
backend/live request is ready. Prior records are preserved.

## Latest C1 ordinary-effect publication review — offline PASS

Code/test source **db4799e2d964a68be761d71924bc5c693d13dea3**. File-only
publication collection PASS: 13 complete windows / 5002 instructions / 83 static
anchors; 48 direct raw BL checks and all five mode archives independently PASS.
The Missing Effect route creates a placeholder, not a loaded plugin. Real resource
setup reaches descriptor retention/post-setup/conditional publication/readiness;
safe isolation from existing GeneralPlugin state remains unproven.

Collector exception-comment false positive fixed; full clean local regression
**358 Python/no skips, 62 Node, 22 stages PASS**. Research CI 37055729740 and
full macOS CI 37055729761 both completed/success at exact source db4799e. Source/static review complete; sole known local
argparse scanner false positive retained (raw exit 1, not security certification).
Native profiles/helpers and ResourcePassGate unchanged; no new AE operation.
See [publication evidence and remaining contract](C1_EFFECT_PUBLICATION_REVIEW_2026-10-02.md).
Next file-only review: FCSpec::ReadyFilter / DoLazyGlobalSetup and PiPL/path
routine descriptor construction. Native backend NOT READY; registration/apply/
render/release gates remain open. Earlier prepared status is superseded.

## Latest C1 retained-name diagnostic — live PASS

The user explicitly approved the exact `identity-d5480a2a4090` install/one-launch/
read-only scope. Fresh AE-absence preflight, unique installation, loaded identity,
blank project and one request PASS; that authority is now consumed. Seven raw
names identify driver, Photoshop import/export and keyframe-assistant state.
Bounded current-file callback correspondence and seven static signature checks
PASS; full loaded-provider identity/lifetime/repeat safety remains unproven.

Registry **786** and project revision **1** stayed unchanged in this session.
Images **1407 → 1408 → 1408**: one permitted system framework addition, no
removed/replaced existing image. **8 copies / 2578 bytes**. Private report SHA
`c0cb5db1e2682e2b7d31e98c916c76f4a447889a4d3689e759790d37c11ce1a8`;
independent archive/hash/semantic checks PASS. No registration/private call/retry/
teardown/project edit/AE termination. At operation closeout PID 28774 and the
consumed helper were preserved; do not infer current process state from this log.

See [exact live result and evidence limits](C1_RETAINED_NAMES_LIVE_PASS_2026-10-02.md).
ResourcePassGate unchanged; current baseline remains ineligible. Next authorized
work is file-only ordinary-effect publication/isolation research without replaying
existing general-plugin initialization. C1 registration/C2 apply-render and release
remain blocked. Earlier NOT RUN/permission statements below are checkpoint history.

## Historical C1 retained-name native adapter and supervisor — preparation PASS

Code/test source **0204ab83212d68b19d85b78d0c7239511f301b7b** connects the
separate helper to actual loaded self/MEE measurement, bounded capture, five-file
journal and external one-shot request/independent verification. Safe public SDK
project snapshot precedes initial binding; scope/images are rebound around capture.
The controller derives expected root from fixed MEE layout plus loaded-image
header/base/slide, and checks a separate 15-second operation budget started before
its claim/publication. On failure/unknown outcome, evidence/process/helper stay
preserved; no automatic retry, private call, ordinary-effect registration or provider retention.

Full clean local regression PASS: **353 Python/no skips, 62 Node, 22 stages**.
Focused candidate/supervisor: 16 Python tests; native binding/capture fixture has
41 nested cases. Independent ZIP/member/inventory/source verification PASS.
Local report SHA-256
`dab580b0db0a15bbce5f2a1c6c264f9cdbc06bdbec41a19d83fbd9da9153c645`.
Bounded source/static review completed: 332 supported files/no omissions, all
selected checks complete; raw exit 1 retains only the rechecked known local
argparse false positive, no whole-security certification. Static report SHA-256
`ab6ae2988e749c62a0add0251648d4c53c126e9d3d4a41b07564db2369ef1ad4`.

Exact new candidate **identity-d5480a2a4090**: real SDK 25.6 build, local signing/
strict verification, two exports, compiled identity and three inert entry cases
PASS (SDK suites=0/root reads=0). Actual loaded self binding in an owned child
PASS; wrong signed-file hash refused. Four bundle payloads, 74 SDK inputs and
fixed provider files independently verified. Final binary SHA-256
`5e87b628434775d702da2c04475d8121d7ad0ecdddb0b28d23582fcb7510c530`;
private manifest SHA-256
`b0ed7a0f1e51d3949a279b94f02faa6b508cb1f127fa5af448eea24836b85968`.

Exact-source [research CI 37052270787](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37052270787)
and [full macOS CI 37052270804](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37052270804)
both completed/success at 0204ab83212d68b19d85b78d0c7239511f301b7b.
At the preparation checkpoint this candidate was not installed/launched/requested.
The subsequently authorized [live diagnostic](C1_RETAINED_NAMES_LIVE_PASS_2026-10-02.md)
now identifies the seven names; its one-shot scope is consumed. The verifier
retains host_execution_verified=false and does not prove allocation lifetime.

See [native candidate review](C1_RETAINED_NATIVE_CANDIDATE_REVIEW_2026-10-02.md),
[supervisor review](C1_RETAINED_SUPERVISOR_REVIEW_2026-10-02.md), and
[exact diagnostic scope and execution](C1_RETAINED_LIVE_SCOPE_2026-10-02.md).
Next: file-only ordinary-effect publication/isolation research. Registration/
apply/render and release remain blocked; no further live action is authorized
by this consumed diagnostic scope.

## C1 retained host journal — exact-source PASS

All three host observations and both copied-byte captures are now saved in a
private one-shot journal and independently checked. Expected run/candidate/host/
provider/root/paths are bound; changed project/registry/images, malformed or
partial files and an independent expired/backwards deadline refuse. Focused
retained family: 27 Python PASS, including 13 new verifier tests and 19 nested
C++ disk-producer cases. No AE operation or native helper/profile/gate change.
Code/test source dfa78e04d8a1e3f7cae64262a9f13a147aa4a5a3. Full clean local
regression PASS: 337 Python/no skips, 62 Node, 22 stages; independent report/hash/
source verification PASS. Bounded static review retains only known local-argparse
false-positive. Exact-source [research CI 37049587798](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37049587798)
and [full macOS CI 37049587807](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37049587807)
both completed/success at dfa78e04d8a1e3f7cae64262a9f13a147aa4a5a3. Measured native binding and
external request supervision remain unconnected; actual seven names NOT RUN.
See [host journal/verification review](C1_RETAINED_HOST_JOURNAL_REVIEW_2026-10-02.md).

## C1 retained identity transaction — exact-source PASS

The transaction core now refuses wrong-run/process/provider/root/project data,
consumes invalid and concurrent attempts without retry, and enforces a monotonic
15-second deadline around the diagnostic boundaries. Focused retained family:
14 Python tests PASS, including 101 nested transaction cases. Actual capture core
is exercised on owned bytes; no Adobe call, install, launch or sensitive host read.
Native/disk adapter and independent host supervisor are still unconnected; this
is not a live-ready candidate. Code/test source 836c29d3ef18b93a563e1b271198faf1a4eb473f:
full clean local regression PASS (324 Python/no skips, 62 Node, 22 stages), report
hash/inventory/source recheck PASS. Bounded static review retains only the known
local-argparse false-positive. Exact-source [research CI 37047951971](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37047951971)
and [full macOS CI 37047951931](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37047951931)
both completed/success at 836c29d3ef18b93a563e1b271198faf1a4eb473f.
See [transaction acceptance and review](C1_RETAINED_TRANSACTION_REVIEW_2026-10-02.md).

## C1 retained identity journal — exact-source PASS

Code/test source **59becab0056fae08b450cbb4471466b427427744**.
A bounded journal now saves completed raw copy frames from both captures. A
separate Python verifier reconstructs names/read order and refuses incomplete,
inconsistent or wrong-run evidence. Focused journal suite PASS: 11 Python tests,
17 nested C++ journal cases. Native helper/profile, copied-byte/read budgets and
ResourcePassGate unchanged; actual AE names still NOT RUN. Full clean local regression PASS:
323 Python/no skips, 62 Node, 22 stages; archive/hash/source verification PASS.
Bounded static review retains only the known local-argparse false-positive.
Exact-source [research CI 37046241769](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37046241769)
and [full macOS CI 37046241807](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37046241807)
both PASS. Next separate host transaction/
supervisor and inert candidate, with actual binding/pre/postflight and authority.
See [journal/verifier review](C1_RETAINED_JOURNAL_REVIEW_2026-10-02.md).

## C1 retained identity capture — exact-source PASS

Code/test source **eb559edac5d9bf5d3861d5673d9df47e9de1f5e8**.
Separate one-shot capture core is implemented under rules 6.2.0. Strict C++17
focused regression PASS: 46 nested synthetic cases plus actual macOS arm64 owned
heap/main-thread-refusal smoke. Two bounded matching captures, atomic consumed
claim, no retarget/retry; maximum 22 copies / 6,976 bytes. No Adobe calls or
callback invocations. Full clean local regression PASS: 312 Python/no skips, 62 Node, 22 stages;
independent report/hash/source verification PASS. Bounded static review retains
only the known local-argparse false-positive. Exact-source research CI
37043790769 and full macOS CI 37043790324 both PASS.
No native helper/profile or ResourcePassGate change; actual seven live names
remain unknown. Next snapshot journal/independent verifier/supervisor and a
separately identified inert candidate before its operation authority request.
See [capture review](C1_RETAINED_CAPTURE_REVIEW_2026-10-02.md).

## C1 retained-record decoder — exact-source PASS

Code/test source **15c528f6d7dabad83e7203970fc8a09bb2b7e710**. Portable owned-buffer
decoder preserves ordered raw fields/names and rejects bounded inventory or
alias/overlap inconsistencies. Strict C++17 focused suite PASS: 38 nested cases,
zero host/record calls. Full clean local regression PASS: 311 Python/no skips,
62 Node, 22 stages; independent archive/hash/source verification PASS. Bounded
static review completed with the sole known local-argparse false-positive.
Exact-source research CI 37042066391 and full macOS CI 37042066540 both PASS.
Actual seven live names remain unknown; no host read, native helper/profile or
ResourcePassGate change. Next prepare the separately identified one-shot
record/name capture adapter, journal/supervisor and verification before its
operation authority request. See [decoder contract](C1_RETAINED_IDENTITY_DECODER_2026-10-02.md).

## C1 MEE ownership evidence — exact-source PASS

File-only collector source 095a219 reproduces five MEE ownership/lifecycle
windows: 960 instructions, 61 structural anchors PASS. Default search compatibility
PASS (472 instructions). Full clean local regression PASS: 310 Python/no skips,
62 Node, 22 stages. Independent private report/hash verification PASS; research CI
37038542355 and full macOS 37038542153 both exact-source PASS. Bounded static audit
retains the sole known local-argparse false-positive, raw exit 1.

Retention, state overwrite/repeated saved entrypoint call, finish callbacks and
separate teardown release are distinguished. Supplemental 315-instruction AEgx
file review identifies a separate modern AEGP queue; do not equate seven retained
GeneralPlugin records with seven particular AEGPs or borrow public AEGP repeat
semantics. Actual seven-record identities and lifetime/repeat safety remain
unproven. No new live operation, native profile/helper or gate change. Next owned-
buffer record identity/layout decoder and a separately scoped diagnostic contract;
PIN comparator/synchronization remains open.
See [MEE ownership review](C1_MEE_OWNERSHIP_REVIEW_2026-10-02.md).

## C1 PIN file collector — exact local PASS

Reproducible exact-file collector/source c01fb89 completed PASS: 58 instructions,
11 structural anchors. Full clean local regression PASS: 307 Python/no skips,
62 Node, 22 stages. Report inventories/hashes independently verified; bounded
static scan retains sole known local-argparse false-positive. Research CI
37036763724 and full macOS 37036763790 both exact-source PASS. No native profile/helper change
or further live operation. Seven-record blocker unchanged. Next retained-state/
lifetime and PIN comparator/synchronization review. See
[bounded PIN review](C1_PIN_CLEANUP_REVIEW_2026-10-02.md).

Only after C0 PASS:

1. review PLUG end-of-pass callbacks and retained state;
2. freeze the exact single-root resource-pass contract;
3. prepare one fresh embedded ordinary-effect fixture;
4. use a new Run ID, Build ID and one-shot evidence directory;
5. execute at most one bounded registration attempt.

Forbidden shortcuts remain:

- global plug-in root enumeration;
- Birth/InitIterator/RequiredPreSearch replay;
- callback replacement;
- cache-predicate bypass;
- cache purge/forced notification as a registration mechanism;
- another `ML::LoadPlugins` pass alongside the resource pass;
- unloading provider code;
- reuse of consumed fixture/claim evidence.

### Registration acceptance

Registration PASS requires an exact new intended match name in the complete
effect registry of the **same AE process**, with unchanged project state and
without unrelated registry/module changes.

Loaded-image evidence alone is insufficient.

## Stage C2 — apply and render

After exact registration PASS:

- apply the newly registered installed-effect key to an owned fixture;
- prove effect instance creation separately;
- render an identified output separately;
- preserve source/artifact/runtime identities and output evidence.

Registration success must not be promoted to apply/render success.

## Stage D — integration and hardening

After C succeeds:

- real ScriptUI/tool → Agent/helper roundtrip;
- repeat/no-op/error/timeout ownership;
- multiple panel instances/reopen;
- project safety;
- cache invalidation/fresh evaluation UX where applicable;
- clean install/update/rollback behavior;
- compatibility matrix for the actually supported AE/macOS/architecture scope;
- full static/security review;
- Regression Level 2.

Offline code-profile scan at clean `5a74fd8` on 2026-10-02 is complete for its
bounded text scope: 265 supported files, no omissions, sole reviewed local CLI
false-positive (raw exit 1 retained). It does not close the full static/security
review or dependency/runtime checks above. Exact report identity is recorded in
DEVELOPMENT_STATUS; historical closeout evidence remains unchanged.

## CI and artifact requirements

Every behavior/artifact change must keep:

- unified offline checks green;
- macOS product regression green where applicable;
- `experiments/**` changes covered by macOS CI;
- pinned workflow actions/toolchains and locked dependencies;
- clean Git/source identity;
- Build ID + final SHA-256/manifest for testable artifacts.

The public CI environment does not contain the proprietary AE SDK/provider
runtime. Therefore CI cannot substitute for the dedicated SDK build and real AE
C0 gate on the authorized Mac.

## Release gate

The user explicitly requested release publication on 2026-10-02. Publication
permission is recorded; the mandatory readiness conditions below remain open.
No release/tag is created while those conditions are unverified. The separately
requested concrete diagnostic completed PASS under explicit authority; that
one-shot scope is consumed. Seven retained general-plugin records prevent the
current resource-pass gate. Publication authority does not waive any release requirement.

No merge to `main` or final release until all applicable
mandatory checks pass for the exact candidate:

- clean identified source;
- reproducible build/package;
- final artifact hashes;
- actual loaded runtime identity;
- late registration in the same process;
- separate apply and render PASS;
- repeat/error/timeout/project-safety scenarios;
- Level 2 regression;
- no unresolved critical findings;
- documentation/evidence matching the exact candidate.

Historical Control Shell success remains useful research but is not evidence of
arbitrary ordinary-effect late registration.

## Validation handoff and platform distribution — current v8.0.0

A diagnostic Validation Build has its own stated question and pre-handoff
prerequisites (candidate identity/integrity, bounded inert/refusal behavior,
reviewed safe scope, instructions/limitations and required live authority).
The intended user-validation answer can be pending after these prerequisites
pass; this does not waive a missing internal safety prerequisite. Full product
registration/apply/render acceptance remains mandatory for final Release.
This phase clarification is not approval to install/launch/read in the user's AE.

For the macOS distributable, MAC-001 requires identified final bytes, structure/
architecture/dependencies, the selected delivery channel, documented installation,
actual loaded Build ID and applicable smoke/update/uninstall/data-preservation
checks. Unsigned or locally ad-hoc-signed artifacts may qualify after those
checks. Paid accounts, distribution certificates and remote signing/notarization
services are not prerequisites. Local signing stays in the current reviewed
build profile; its result does not prove host loading. Do not promise warning-free
installation or alter general system security/quarantine automatically.

WIN-001 is outside the current Mac-only native research scope. A future Windows
scope must separately establish package/architecture/dependency/install/AE-load
evidence; successful macOS CI creates no Windows compatibility claim.
