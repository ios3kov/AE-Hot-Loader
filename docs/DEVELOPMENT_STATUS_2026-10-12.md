# AE Hot Loader — current development status

Latest installed-client review — 2026-10-12: [Exact swap-client failure/output accounting](C1_SWAP_CLIENT_ACCOUNTING_2026-10-12.md). Complete arm64/arm64e client plus five local helpers inspected, UUID/raw-byte/hash pins retained. Transport-error returns hide the local reply buffer; checker errors attempt destruction without public per-right cleanup receipts. Caller count is not a capacity input; successful copies can contain 32 entries, and installed bodies have no reachable MIG_ARRAY_TOO_LARGE. STOP_NATIVE_SWAP_REPLY_ACCOUNTING_UNESTABLISHED; no native provider changes, no leak/denial claim. 142 current and 133 historical pins unchanged; Python preparation syntax/scoped scanner PASS only. Runtime binding NOT_OBSERVED, generated-source correspondence NOT_ESTABLISHED. Native Mach/AE NOT_RUN, no authority consumed, A02 PROPOSED_NOT_ADOPTED, A01 unchanged, AE_allowed=false, C1/DP07 PARTIAL, C2/DP08 NOT_RUN. SC01–SC06 reconciled in checkpoint/index. Next distinct offline caller-owned retained RPC-envelope contract; no native trial or kernel expansion. Earlier milestones remain historical.

Latest endpoint implementation — 2026-10-12: [Move-only setup and retained registration journal](C1_ENDPOINT_SETUP_SESSION_2026-10-12.md). ES01–ES08 reconciled with source/tests/Evidence: unique private handoff, separate saved-handler contributions, borrow until actual join, all-ledger disposal guards, retained unknown session/dependencies and explicit safe close. 31 new and 51 migrated cases in plain/ASan+UBSan/TSan, 52 unchanged C++ regressions: 298 executions PASS; 19 offline ledger methods PASS. 133 historical hashes verified; 129 current pins unchanged, four source migrations preserve historical bytes. Native setup/registration remains unimplemented/inert; receiver native admission remains false. Native Mach/task/AE NOT_RUN, no authority consumed, A02 PROPOSED_NOT_ADOPTED; A01 unchanged as a conditional assumption. C1/DP07 PARTIAL, C2/DP08 NOT_RUN, AE_allowed=false. Next bounded concrete provider/output and R2/R3 contract review; no native activation or repeated kernel/acquisition trial. Earlier milestones below remain historical.

Latest R1 failure preparation — 2026-10-12: [One-call receive and concrete terminal-failure transition](docs/C1_ONE_CALL_RECEIVE_FAILURE_2026-10-12.md). Separate OneCallReceiveSession forces max_attempts=1, retires capture on failure before one original-task termination reservation, never uses imported message names for termination, and never accepts a structural candidate as a sample. 23 scenarios in plain/ASan+UBSan/TSan PASS (69 executions); 80 unchanged C++ regressions and 19 offline ledger methods PASS; 121 protected hashes unchanged. R1 behavior PASS injected only; native R1 NOT_ADMITTED, R2 origin/subject and R3 endpoint scope UNKNOWN. Native provider remains literal false; Mach/AE NOT_RUN, no live authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete endpoint capability history and attribution procedure with explicit prospective failure scope; no repeated generic/kernel/acquisition tests. Earlier milestones below remain historical.

Latest single-envelope preparation — 2026-10-12: [Receive outcome, rights ledger and private outer session](C1_SINGLE_ENVELOPE_OWNER_2026-10-12.md). Separate receiver retains one fixed buffer/worker and each imported contribution; late/partial imports survive refusal, unknown layout or cleanup freezes all remaining rights. TerminalEnvelopeSession hides task/envelope disposal until collector quiescence, conditional cessation and explicit sender/endpoint scope. 28 scenarios in plain/ASan+UBSan/TSan PASS (84 executions), 52 unchanged C++ regressions and 19 offline ledger methods PASS; 113 protected pins and historical snapshot unchanged. Scanner covers Python only; C++ separately reviewed/tested. Real provider literal false, native receive/cleanup/task/child/AE NOT_RUN, no authority consumed. STOP_AT_NATIVE_RECEIVE_OWNERSHIP_AND_FAILURE_DISPOSITION; A01 remains an injected/adopted assumption. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete receive/error/sender/endpoint scope and original-child native integration; no broad kernel or repeated generic tests. Earlier milestones below remain historical.

Latest conditional preparation — 2026-10-12: [Retained terminal adapter and A01 adoption](C1_CONDITIONAL_TERMINAL_ADAPTER_2026-10-12.md). User adopted A01 (same original AE image/task through exact terminal child wait) as an explicit assumption for one conditional experiment preparation. It is not a proven host invariant or AE launch admission. Separate retained raw-call adapter passes one known contribution to TerminalSessionOwner without early release; actual joins and conditional cessation remain outer-owner duties.18 scenarios in plain/ASan+UBSan/TSan PASS (54 executions),34 unchanged owner regressions PASS,105 protected pins and historical snapshot unchanged; scanner supported scope excludes C++. Private native provider permanently unadmitted; native Mach/real-child/IPC/AE NOT_RUN, no live authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete receiver/envelope ownership and durable original-child driver; routing/patch/cache/other-thread gates remain mandatory. Entries below describe earlier milestones: DESIGN_ONLY_NOT_ADOPTED is superseded only for A01 adoption, not for live admission; do not repeat gate/kernel/acquisition trials or enable old providers.

Latest finite gate decision —2026-10-12: [Execution cessation and gate scope](C1_CESSATION_GATE_DECISION_2026-10-12.md). Current callback RELEASE gate has no established process-wide same-task/no-exec contract: STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE; no further gate-only tests. Latest TerminalSessionOwner now derives target_execution_ceased from exact terminal child wait plus explicit full-interval evidence, with an owned contribution and no disposal; interval loss invalidates the inference.34 injected cases per plain/ASan+UBSan/TSan build PASS (102 executions),17 original cases/19 offline methods PASS,99 pins and historical source snapshots unchanged; nine-blocker preflight unchanged. This supersedes the latest component's misnamed task-death gate only; older ledgers/receipts are historical. Conditional one-episode Mach terminal-reader proposal is DESIGN_ONLY_NOT_ADOPTED, not live admission. Native process/IPC/AE NOT_RUN, no authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next resolve explicit A01 adoption and concrete remaining native gates; do not infer continuity from callback/PID equality or repeat an acquisition/gate trial.

Latest retained-owner implementation —2026-10-12: [TerminalSessionOwner](C1_TERMINAL_SESSION_OWNER_2026-10-12.md). Separate contribution transfer and actual acquisition join with zero release; pending object-bound termination does not block exact-child wait.30 injected cases in plain/ASan+UBSan/TSan PASS;17 original cases and19 offline ledger methods PASS;91 protected pins and nine-blocker preflight unchanged. Inert adapter only, no Mach/real-child/AE operation or collector integration. safe_to_destroy is an outer-supervisor obligation; UNKNOWN mock records are not proof of durable native retention. First remaining facts: applicable retained task-child interval, specific death evidence and concrete durable adapter/driver. Do not enable old provider, repeat an AE acquisition trial or connect collector based on these tests. C1/DP07 PARTIAL, C2/DP08 NOT_RUN; no authority consumed.

Latest terminal-only preparation —2026-10-12: [Separate terminal disposition](C1_TERMINAL_DISPOSITION_2026-10-12.md). Offline causal ledger separates termination result, exact original-child terminal wait, same-task death, worker joins and per-contribution disposal.19 unittest methods and arm64 SDK API syntax PASS;87 preserved pins and original nine-blocker preflight unchanged. Late imports accounted; reply output aliases one contribution; type-specific receive removal avoids destroy-all/coalesced-name double cleanup. Older acquisition owner releases too early; older wait gate requires prior release; do not connect them or enable NativeTaskControl. This new terminal candidate is BLOCKED_BEFORE_MUTATION; normal continuation remains STOP. Native transaction/AE NOT_RUN, no new authorization consumed. Next concrete retained-binding/termination/receive ownership adapter review, then independent patch exposure/cache gates; no generic trial or old approval reuse. C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

Latest direct-collector review —2026-10-12: [Mach routing/message protocol](C1_MACH_COLLECTOR_PROTOCOL_2026-10-12.md). External exact-thread candidate selected; local SDK/MIG default+audit generation, dispatcher imports and34 synthetic cases across plain/ASan+UBSan PASS after own packed-code alignment repair. Full52-byte audit trailer and owned-buffer bounds required; generated dispatch builds but does not send reply, callback does not receive reply port. 85 protected pins unchanged; original preflight still nine blockers. STOP_BEFORE_ROUTE_MUTATION: no concrete routing exclusivity/restoration interval, unexpected-message closure, remote patch/cache or other-thread disposition. No actual receiver/acquisition/route/patch/register read/AE run or new authority consumption. C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Next needs a concrete routing/closure contract, not another generic fixture or RSP retry.

Latest acquisition-only block —2026-10-12: [Original-child candidate and actual late-return trial](C1_ORIGINAL_CHILD_ACQUISITION_2026-10-12.md). Separate identity/worker/veneer preserve older image-bound gates.51 injected checks+63 regressions in three builds PASS;79 prior pins unchanged. Exact combined supervisor signed/strictly verified/self-entitlement true. One blank/exclusive original-child AE trial: supervisor94685, AE94693; same-caller CDHash and direct parent/birth checked. task_for_pid returned success/name4099 after fixed120s deadline; pid_for_task correctly skipped, one deallocate returned0; actual join, normal UI quit, exact child raw status0 and supervisor exit0/independent absence PASS. Authorization UI details UNKNOWN; no continuous image/task claim. Trial authorization consumed; older offline unconsumed fields are not another permission. No debugger, task control, target-memory read, observer/D-C or bridge. Observer's nine preflight blockers unchanged; C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next separate observer capability review; do not repeat acquisition-only trials without a new concrete need and authorization. Earlier NOT_RUN/acquisition-review-next summaries below are historical for this completed narrow block.


## Actual control-child adapter checked — 2026-10-12

[NS01–NS06](C1_NATIVE_SESSION_CHILD_2026-10-12.md): independent wait identity and
acquisition eligibility, incremental readiness and cooperative direct-spawn adapter
implemented.18 native cases plus54 integration regressions PASS on plain,
ASan+UBSan and TSan;15 actual children reaped,18 child stderr files and all driver
diagnostics empty. Early exit and same-PID controlled exec refusal preserve cleanup
wait; post-reap operations refused. Final review replaced a timed running-window
test with explicit Q authorization after wait0.72 protected anchors unchanged;
SessionOwner/mock changes explicit. Control-only acceptance does not instantiate
acquisition or certify general image continuity. Actual task/Mach cleanup/dialog,
AE/debugger and D/C capture NOT_RUN; nine preflight blockers unchanged.
C1/DP07 PARTIAL, C2/DP08 NOT_RUN; profile/runtime/episode unchanged. Next exact
caller/acquisition variant review using accepted standard-authorization scope.

## Persistent session-owner integration prepared — 2026-10-11

[SI01–SI08](C1_SESSION_OWNER_INTEGRATION_2026-10-11.md): retained acquisition/I/O/child
scope, irreversible refusal, fixed16-cell journal queue, owned EOF/error controls,
checked joins and private exact-child wait gate implemented.18 cases each in plain,
ASan+UBSan and TSan PASS; real threads/pipes/files, injected acquisition and child
records. Blocked writer/acquisition/cleanup remain retained; terminal reap rejects
later commands. Final source review and corrected candidate verified.62 protected
pins unchanged, Python-only scanner clean; nine original blockers remain. Actual
SessionChild lifecycle backend is not implemented/admitted. Task acquisition,
Mach cleanup, authorization, new native-child fixture and AE/debugger NOT_RUN.
C1/DP07 PARTIAL, C2/DP08 NOT_RUN; profile/runtime/episode unchanged. Next actual
exclusive child adapter in the inert supervisor, then independent acquisition review.

## Pending retention accepted; separate adapter/clock/journal prepared — 2026-10-11

[RP01–RP06](C1_REAL_PENDING_PREPARATION_2026-10-11.md): one diagnostic episode may
retain pending ownership without a fixed limit. Separate contribution-checked
cleanup, continuous deadline and diagnostic JSONL journal implemented.45 behavior
cases with injected API and3024 independent arithmetic comparisons PASS across
plain/ASan+UBSan/TSan; actual clock and fresh signed helper self-entitlement checked.
Separate final review corrected no-right coverage and journal identity validation.
47 protected anchors unchanged; Python-only scanner clean; nine original preflight
blockers remain. Real provider stays acquisition-inert. Native acquisition/cleanup,
dialog, new child fixture, AE/debugger and direct D/C NOT_RUN. No eligibility,
cancellation or final-reap claim. C1/DP07 PARTIAL, C2/DP08 NOT_RUN; profile/runtime/
episode unchanged. This supersedes only the earlier unadopted-retention status.

## Owned native child lifecycle checked — 2026-10-11

[NC01–NC07](C1_NATIVE_CHILD_LIFECYCLE_2026-10-11.md): eight scenarios each on plain, ASan/UBSan and TSan;21 real control children reaped after worker join,24 supervisors exit0. Acquisition/disposal/clock injected; no real task/dialog/AE operation. Final diagnostics retained and empty;39 protected anchors unchanged, nine preflight blockers remain. Real pending-operation policy and rights cleanup open; C1/DP07 PARTIAL, C2/DP08 NOT_RUN; profile/runtime/episode unchanged.

## Pending acquisition and late cleanup prepared — 2026-10-11

[Separate owner](C1_PENDING_ACQUISITION_OWNER_2026-10-11.md):21 blocking/late-result
scenarios PASS on plain, ASan/UBSan and TSan builds;26 legacy native and42 Python
regressions PASS. Deadline refusal is irreversible; known late references get
one cleanup-only attempt. Pending accounting, join and reap prerequisite remain
distinct. Original core/caller/protected pins unchanged; no native call/dialog/AE.
Real persistent-owner/child lifecycle and pending failure disposition remain open;
bounded pending shutdown is not established. C1/DP07 PARTIAL, C2/DP08 NOT_RUN,
AE/profile/episode admission unchanged.

## Separate entitled caller built and self-checked — 2026-10-11

[Signed preparation](C1_SIGNED_CALLER_PREPARATION_2026-10-11.md): new local ad-hoc/
Hardened-Runtime helper with exactly cs.debugger=true; strict signature and runtime
self query PASS, absent/false controls distinct. Six signing-scope tests and ten
CLI refusals PASS; Python-scoped scanner clean, native separately reviewed.
Standard system interaction scope accepted by user's “делай”; no dialog/task call
or AE run performed. Original21 pins and refusal unchanged; actual AE acquisition
eligibility UNKNOWN. Next: direct-child/pending-dialog/reference lifecycle.
C1/DP07 PARTIAL, C2/DP08 NOT_RUN; profile/AE episode unconsumed.

## Caller/service plan — finite source-review result — 2026-10-11

[Eligibility and service plan](C1_AUTHORIZATION_SERVICE_PLAN_2026-10-11.md):
installed taskgated documents system.privilege.taskport; Authorization Services
documents no-dialog refusal but no established handoff to later task_for_pid.
Apple staff's ad-hoc target policy context prevents an entitlement-absence denial
inference; it does not grant this caller access. Separate signing/dialog variants
remain design only. ACQUISITION_NOT_ADMITTED; no native/profile/runtime change,
nine preflight blockers, approval unconsumed; C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

## Caller eligibility — finite acquisition stop — 2026-10-11

[Read-only reconciliation](C1_CALLER_ELIGIBILITY_STOP_2026-10-11.md): current
noninteractive task_for_pid route remains ACQUISITION_NOT_ADMITTED. Fresh selected
AE file SHA matches its pin; codesign returned no entitlement payload. Caller
signing/admin authorization alone is not an established target-eligibility route.
Separate caller-entitlement/service scope proposed, not adopted; no permission
inferred, no signing or task operation. Native candidate/protected artifacts remain
unchanged; preflight nine blockers, flags false, episode unconsumed. C1/DP07 PARTIAL;
C2/DP08 NOT_RUN; no new direct D/C or startup bridge.

## Native task-control preparation built — 2026-10-11

[Implementation and review](C1_NATIVE_TASK_CONTROL_PREPARATION_2026-10-11.md):
separate C++17 core, permanently unadmitted Mach adapter and inert arm64 executable
now built/pinned. PASS26 native tests plus ASan/UBSan, five CLI refusals and37 prior
regressions. Signature flags0x20002, no entitlement payload returned; acquisition
eligibility UNKNOWN, no actual task-right call. Core separates reference disposition
from BSD wait authority and prevents replay after ambiguity/scope/deadline loss.
Real direct-child lifecycle/final-reap integration absent. Eight protected files
unchanged; preflight retains nine blockers. AE_allowed=false/runtime_allowed=false,
profile v2 not adopted, disposable approval unconsumed. C1 PARTIAL/C2 NOT_RUN;
DP07 PARTIAL/DP08 NOT_RUN; direct D/C and startup-writer bridge unchanged.

## Task-control acquisition candidate — 2026-10-11

[Candidate contract](C1_TASK_CONTROL_CONTRACT_2026-10-11.md): eight obligations
separate task-object termination identity from BSD wait/reap and resource closure.
CLOSURE_UNKNOWN already exists in controller/proposed v2; no new blanket failure
approval inferred or requested. Existing readback-helper acquisitions returned5
in historical fixture records, not a result for this prospective supervisor.
ACQUISITION_NOT_ADMITTED: actual supervisor binary/eligibility/service/child binding
not prepared; independent terminal/final-reap route unresolved. No code/runtime
change; eight protected files/prior byte packets unchanged; preflight nine blockers.
AE_allowed=false/runtime_allowed=false, profile v2 not adopted, episode unconsumed.
C1 PARTIAL/C2 NOT_RUN; DP07 PARTIAL/DP08 NOT_RUN; direct D/C/bridge unchanged.

## Wait annotation corrected; retention route stopped — 2026-10-11

[Correction and finite closure](C1_SELECTED_WAIT_HANDBACK_2026-10-11.md#review-correction-and-finite-closure--2026-10-11):
prior shift16/sourcebit17 prose was wrong. Fresh scalar decoding confirms shift10,
sourcebit11/mask0x800; all32 single-bit cases checked. Three raw ranges/109 words
unchanged; conditional flags0or2 and110-instruction local suffix bypass survive.
STOP_NO_NEW_SPANNING_RETENTION_EDGE: no supported new owner/lifecycle edge spans
hand-back to final supervisor wait. Task-control-right/terminal-evidence contract
is a candidate only, NOT_ADMITTED. Eight protected files unchanged; preflight
still refuses with nine blockers; runtime/build/CI NOT_RUN, approval unconsumed.
C1 PARTIAL/C2 NOT_RUN; DP07 PARTIAL/DP08 NOT_RUN; no direct D/C or writer bridge.

## Selected wait hand-back — 2026-10-11

[Bounded installed-byte result](C1_SELECTED_WAIT_HANDBACK_2026-10-11.md): PASS
three complete ranges/4184 bytes/1046 words,109 annotations and four exact symbols.
Selected wrapper/wait/hand-back route, optional status copyout before hand-back,
saved-PID resolution and conditional reparent/local cleanup bypass attributed.
STOP_BEFORE_CONTINUOUS_CHILD_RETENTION: original supervisor generation, continuous
child retention and exclusive eventual final reap UNKNOWN. Operational topology
STOP retained; eight controller/profile artifacts and ECHILD unchanged. Preflight
still refuses with nine blockers; v2 not adopted, approval unconsumed.
AE_allowed=false/runtime_allowed=false; native/runtime/CI NOT_RUN.
DP07 PARTIAL/DP08 NOT_RUN; C1 PARTIAL/C2 NOT_RUN; direct D/C and writer bridge unchanged.

## Installed attach relationship update — 2026-10-11

[Bounded metadata/byte result](C1_INSTALLED_ATTACH_ROUTE_2026-10-11.md): PASS
file attribution of enosys/fixup/table, selected request14 and concrete parent/list
replacement. Eight code ranges/8308 bytes/2077 words, seven exact symbols,55 word
annotations and198 chain nodes. Conditional selector/ABI attribution; current
runtime applicability UNKNOWN. STOP_BEFORE_CONTINUOUS_CHILD_RETENTION: saved old
parent PID and immediate reparent do not establish final-disposal/reuse exclusion
or original-parent final reap. Operational topology STOP retained; controller/ECHILD/
profile/approval unchanged. AE_allowed=false/runtime_allowed=false; approval
unconsumed; no runtime/build/CI. DP07 PARTIAL/C1 PARTIAL/C2 NOT_RUN; directD/C and
writer/member/generation bridge unchanged.

## Original-parent retention and final-wait frontier — 2026-10-11

[Bounded file/log result](C1_ORIGINAL_PARENT_HANDBACK_2026-10-11.md): PASS backend
roles, preferred kqueue/fallback waitpid consumers, three new ranges/1256 bytes/
314 words, twelve opcode checks and five file import identities. Retained owned
fixture reports tracer81615/target81614 and terminal messages; no supervisor final
wait or AE topology established. Fallback setter -1 is not a terminal wait receipt.
STOP_BEFORE_INSTALLED_ORIGINAL_PARENT_RETENTION; operational topology STOP retained.
Installed attach/original-parent retention and hand-back contract UNKNOWN; no later
route expansion. Eight protected files unchanged; controller/ECHILD/profile/approval
unchanged. AE_allowed=false/runtime_allowed=false; approval unconsumed; no AE/
debugger/Mach/fixture run. DP07 PARTIAL/C1 PARTIAL/C2 NOT_RUN; writer/D/C/generation
bridge unchanged.

## Offline disposable supervisor core — 2026-10-11

[Implementation and bounded review](C1_DISPOSABLE_CONTROLLER_2026-10-11.md): PASS
32 new model tests and five targeted preparation regressions; immutable per-role
receipts/resources, serialized one-shot RELEASE/Continue/disposition, ownership-loss
refusal and conservative closure. DP07 PARTIAL; real OS/LLDB/observation adapters,
actual parent/wait topology and sleep-inclusive clock/phase caps NOT_IMPLEMENTED.
STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY. Existing preflight still refuses with nine
blockers; six protected artifacts unchanged. Profile v2 not adopted, approval
unconsumed; AE_allowed=false/runtime_allowed=false; AE/debugger/Mach/fixture/CI
NOT_RUN. C1 PARTIAL/C2 NOT_RUN; D/C/writer/member/generation bridge unchanged.

## Practical disposable reader profile v2 — 2026-10-11

[Concrete proposal](C1_DISPOSABLE_PROFILE_V2_2026-10-11.md): role-based normal
debugger service allowance and explicit stop/cache assumptions for a conditional
reader-load receipt. PROFILE_PREPARED_CHANGE_NOT_ADOPTED; direct certification
remains unavailable. Five existing artifact pins freshly checked; twelve-frame
ancestry/264-byte payload reused. Historical STOP, active preflight and one-episode
authorization unchanged/unconsumed. Next DP07: dedicated offline launcher/identity/
RELEASE/failure-closure preparation; no kernel or repeated fixture expansion.
AE_allowed=false; runtime_allowed=false; AE/debugger/Mach/CI NOT_RUN.
C1 PARTIAL/C2 NOT_RUN; D/C and startup-writer/generation bridge unchanged.

## Registration refusal — finite file-only decision — 2026-10-11

[Bounded five-step result](C1_REGISTRATION_REFUSAL_2026-10-11.md): PASS for
14 retained ranges/2433 words, nine new/5076 bytes, 36 selected annotations and
RCpc decode of the prior unknown word. Conditional normal authorization8 precedes
caller tuple writes; server error-field route needs normal cleanup. Success0 alone
can accompany skipped action/count0. Selected pre-update branch writes pending
thread exception state; AE predicates/fatal disposition and completion/rights/
routing closure UNKNOWN. STOP_BEFORE_REGISTRATION_FAILURE_DISPOSITION_ADMISSION.
No new fixture or runtime; AE_allowed=false; runtime_allowed=false; approval
unconsumed. C1 PARTIAL/C2 NOT_RUN; startup-writer/D/C/generation bridge unchanged.

## Self-process continuity — consultation stop decision — 2026-10-11

[Reconciliation](C1_SELF_PROCESS_CONTINUITY_DECISION_2026-10-11.md):
STOP_AT_UNPROVED_SELF_PROCESS_LOOKUP_CONTINUITY for guaranteed lookup success
from self-process intent. New five-range/encoding/reference claims are reported,
not independently reverified; prior owned ABI evidence preserved. This does not
prove mechanism denial. No spanning discoverability/reacquirability/field-stability
contract or same-run resolution established. AE_allowed=false; runtime_allowed=false;
approval unconsumed. C1 PARTIAL/C2 NOT_RUN; writer/D/C/generation bridge unchanged.

## Callback ABI and target-validation frontier — 2026-10-11

[Bounded consultation reconciliation](C1_CALLBACK_ABI_TARGET_FRONTIER_2026-10-11.md):
PASS six retained ranges/399 words (299 new,100 reused), three defined symbols,
five direct calls and27 selected dataflow words. Selected mask0x40 produces
exception6; behavior1 and0x80000001 pass the callback's scalar predicates.
Fresh non-null context reaches `_proc_find_ident_validated`; actual AE resolution,
identity encoding and output ownership remain UNKNOWN. Helper's null-identity
return0 is outside the selected fresh route. STOP_AT_ACTUAL_TARGET_IDENTITY_LOOKUP,
conditional on provider/path applicability; earlier eligibility gates stay open.
No evaluator expansion, product implementation or AE/debugger/Mach operation;
approval unconsumed. C1 PARTIAL/C2 NOT_RUN; writer/D/C/generation goals unchanged.

## Preboot policy providers — 2026-10-11

[Bounded file continuation](C1_PREBOOT_POLICY_PROVIDERS_2026-10-11.md): PASS
local IMG4 decode, arm64e collection and embedded kernel UUID correspondence,
three direct registration callers, table arguments, nine symbol records,
ten ranges/738 words and three selected chain memberships. Callback file targets
are conditional on the primary-cache base convention; live binding not captured.
Sandbox hook is a trampoline to checks/dispatcher, not unconditional allow.
Registered-set completeness, boot correspondence and AE callback inputs/results
UNKNOWN. STOP_AT_REGISTERED_SET_AND_CALLBACK_INPUT_RESULTS. No AE/debugger/Mach
run, product implementation or installation; approval unconsumed.
C1 PARTIAL/C2 NOT_RUN; D/C/generation/startup-writer goals unchanged.

## Policy-table publication roots — 2026-10-11

[Bounded installed-file continuation](C1_POLICY_TABLE_ROOTS_2026-10-11.md):
PASS three ranges/781 words, 28 selected words, exact registration symbols and
AMFI input-to-root / MAC input-to-member stores. No direct B/BL callers in the
five scanned standalone-kernel instruction sections; indirect/external callers
not excluded. Checked Boot/System collections are x86_64 and rejected for the
selected arm64e kernel. Concrete providers, registered set and AE eligibility
UNKNOWN. STOP_AT_REGISTRATION_ARGUMENTS_AND_PROVIDER_ARCHITECTURE. AE/Mach/debugger
NOT RUN; approval unconsumed. C1 PARTIAL/C2 NOT_RUN; D/C/writer bridge unchanged.

## Installed exception-registration route — 2026-10-11

[Installed-file attribution](C1_INSTALLED_EXCEPTION_POLICY_2026-10-11.md):
PASS selected MIG3615 table/demux/stub/implementation join, seven fixup records,
nine retained ranges/1320 words and17 exact words. Kernel file hash/UUID verified;
running UUID USER_REPORTED, fresh query denied. Missing-symbol frontier resolved;
endpoint-policy/indirect callback and effective process-input eligibility UNKNOWN.
STOP_AT_ENDPOINT_POLICY_CALLBACKS_AND_RUNTIME_INPUTS. No AE/Mach/debugger run,
collector implementation or installation; approval unconsumed. C1 PARTIAL/C2 NOT_RUN.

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

## Builder reserve frontier resolved conditionally — 2026-10-11

[Bounded reserve summary](C1_BUILDER_RESERVE_2026-10-11.md): PASS 1 body / 79 words,
2 file-attributed library imports, 1 unwind scope and 2 reused context bodies.
The mandatory private-callee frontier is resolved for this helper; NULL handling and
all-failure suspend restoration remain unproven. AE/debugger NOT_RUN; service admission
BLOCKED; C1 PARTIAL/C2 NOT_RUN; approval unconsumed. Next decision is stop-context
freshness/service roles, not further automatic allocator expansion.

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
Next: admit new collector lifetime/access and complete pinned backend service-operation
plus identified normal-host-quit envelope, then configure one exact AE episode.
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

Selected CalibrationObserver::Idle carries no demonstrated D/C pin; retained
Backend owns suites/value state. One FindFilterIndex→FindFilterPtr local releases
its owner before scalar return and is not joined to this callback. Stop this
selected handoff search; map survival and full continuity remain UNKNOWN.
[Scope and six-step outcome](C1_CALLBACK_SCOPE_DECISION_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Natural owner overlap frontier — 2026-10-10

AddEffect internal local release guard precedes writer in the bounded normal CFG.
FiltSetup argument/main release boundaries are identified; no local owner is
bound across the later SDK lookup. Name-map owner is a conditional independent
container candidate; spanning ownership NOT_ESTABLISHED.
[OO01–OO12 and limits](C1_OWNER_OVERLAP_FRONTIER_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Writer input → indexed reader — 2026-10-10

Prepared12 numeric windows for completed writer owner, owning append/publication,
normal completion and indexed-reader acquisition. Revalidated FLT/provider files.
C→D binding and publication→lookup continuity remain UNKNOWN; allocator deferred.
[WR01–WR12 and limits](C1_WRITER_READER_CAPTURE_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Enclosing construction capture preparation — 2026-10-10

Selected resource caller8d084→FiltSetup8d250 and pinned RA8d088 are revalidated.
Frame arithmetic and nine direct edges are file-verified; allocator pairing at
8d2c4 is the first unclosed interval. No runnable AE profile is claimed.
[EC01–EC06 and limits](C1_ENCLOSING_CAPTURE_SPEC_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Distinct sites / pinned outer continuation — 2026-10-10

Normal and collector-blind caught-throw runs passed with the same two-slot
schedule and logically pinned RA. Cleanup/catch receipts classify the detected
child discontinuity separately from outer completion. [PO01–PO12 and limits](C1_PINNED_OUTER_CONTROL_2026-10-10.md).
Physical pin continuity and AE admission remain open. C1 PARTIAL; ordinary
late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

## Owned two-slot retargeting control — 2026-10-10

Three fresh fixture launches passed normal, one-level reentry and planned unwind,
including worker progress, call/entry pairing and bounded receipt review.
LLDB internal software/memory operations remain visible; physical hardware state
and Adobe admission remain open. [RT01–RT12 and exact scope](C1_RETARGET_CONTROL_2026-10-10.md).
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN; AE NOT RUN this block.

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

Four own surveys completed after event-gated launch repair: natural pread
found in FSReadFork for both files and reverse order; pathname getattrlist found
inside FSOpenFork. The fgetattrlist candidate belongs to XPC/log initialization.
No file identity or continuous metadata→open→read lineage established. Cleanup
and completion PASS for these four runs; historical LLDB crash preserved, cause
UNKNOWN. 38 focused tests PASS. AE/C2 NOT_RUN, C1 PARTIAL, append BLOCKED.
[Exact sources, ND01–ND06 and next experiment](C1_CARBON_DISCOVERY_2026-10-10.md).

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

Clean e8ae60e ordinary and ASan/UBSan: exec IPC and4actual LLDB controls PASS;
same-content twin differs, nested chain/replay refusal and real unwind verified.
Detach/normal completion/absence PASS; prior owned exception cause UNKNOWN.
Final candidate regression/CI/archive separate. ASL output admission BLOCKED;
no AE operation. C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[Single FI01–FI08 checkpoint](C1_FSREF_IPC_2026-10-10.md).

## Source anchor and concrete ASL producer — 2026-10-10

Owned kernel-source controls distinguish actual dup2 twin and same-inode byte
mutation; local FSRef copied-value/twin control PASS. Selected file-only ASL URL
path uses FSOpenFork/new[]/FSReadFork, then PiPL copy and delete[]. Fork reference
is not admitted as POSIX fd; own-source/stack-output/lifetime/actual vtable gates
remain BLOCKED. Exact candidate regression/native receipts separate. No AE run.
C1 PARTIAL/C2 NOT_RUN. [SA01–SA05 and next contract](C1_SOURCE_ANCHOR_2026-10-10.md).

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

Implemented strict resource-first fixture transcript contract and actual owned
native copy/insertion/retained lookup model.17 focused tests/no skips, three
origin-labelled controls and four negative native controls PASS. Model proof
deliberately cannot admit AE; existing metadata collector unchanged. Exact-source
regression/CI receipts separate. Actual resource sites/borrowed reads/debugger
transport and own continuous writer→key still require proof. No AE operation.
C1 PARTIAL/private append BLOCKED/C2 NOT_RUN.
[RF01–RF09 scope, checks and next dependency](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-first-correlation-preparation--2026-10-10).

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

Corrected source734c0a1 now has actual read-only startup3sample PASS: resource R
key796 stable, callback M absent at3/1026/3072ms; callback1/main/result0 and
GLOBAL_SETUP0/PARAM_SETUP0. Normal owned quit/absence/exact pair retirement PASS.
New6-body/338-instruction file slice narrows host-context and endian-handler
assumptions. Live own record-to-writer still UNKNOWN; C1 PARTIAL, private append
BLOCKED, C2 late-add NOT_RUN. Source/Evidence/CI closure remains separate from
runtime identity. [Single BR01–BR14 checkpoint and next discriminators](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#resource-route-and-context-discrimination--2026-10-10).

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

## Current passive startup observation — 2026-10-09

Rules11.0.1 accepted at f80eaa8. The16-step packet reached one real owned startup
at58a0673 after completed exact-source debugger controls and SDK checks.
Four events confirm our main-thread callback and temporary context→conversion→PiPL.
Own FCSpec/writer/root/public reader remain UNKNOWN. After163stops the collector
refused an ambiguous stop and detached safely. Registry request NOT_SENT;
Apply/render/project mutation NOT_RUN. User closed PID61529; fresh absence and
exact pair retirement PASS; other plugin entries unchanged.

Post-run journal publication and bounded stop-metadata corrections at a4ed9e8:
534Python/62Node/22stages, SDK74pins and fresh owned SIMD control PASS.
Evidence archive verified and retained; corrected pair not installed. No second AE
launch in this packet. C1 PARTIAL; private append
BLOCKED; C2/late-add NOT_RUN. Offline and transport success do not complete these
gates. [Current checkpoint and bounded review](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#passive-owned-startup-trace--2026-10-09).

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
Stage **C of A–D**; core registration, A/B/D and release gates remain open.
Current continuation handoff: [CHAT_HANDOFF_2026-10-01_STAGE_C_CURRENT.md](CHAT_HANDOFF_2026-10-01_STAGE_C_CURRENT.md).
AGENTS.md and PRODUCTION_PLAN apply. Current canonical rules:
AE-Development-Rules **8.0.0**, tag `v8.0.0`, peeled commit
`132b7cd32873ba7328e3128ffbb33e1929b74d45`, adopted on 2026-10-03, starting with
AI_ENTRYPOINT.md. Older rule/permission/environment statements below belong
to their named checkpoints and do not supersede this continuation.
Previous status is preserved at
[immutable e96a1c8](https://github.com/ios3kov/AE-Hot-Loader/blob/e96a1c8f31b5aad70c11400b17c1f11e9bbe4154/docs/DEVELOPMENT_STATUS.md).
Dated evidence is unchanged; previous instructions do not renew permissions.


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

## Previous packet — Owned normal-startup/frame calibration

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

## Previous packet — implemented offline startup calibration

2026-10-04, clean baseline `6dd5efb6997108957815f2a5321d0e3b17663a12`;
[startup calibration/override findings and task mapping](C1_STARTUP_CALIBRATION_2026-10-04.md).
CAL-01–07 bounded research remains PARTIAL: selected nested cache release is
connected, but full transitive lifetime, readers/reentry, legal late context and
partial-failure compensation remain UNKNOWN.10 complete bodies/11 windows/2277
instructions,625 raw branch targets/ten fields/seven SDK pins PASS;8 bodies/352
instructions nonoverlapping in the stated corpus. Prior archives/originals retained.

CAL-08–12 diagnostic implementation is present: ordinary pixel marker,
independent oracle, inert acquired public-suite observer, opaque-key/apply/Build ID/
reverse-key chain and one-shot/project/deadline controls. Clean codeea6d92a;
identified signed diagnostic bundles, independent exact marker pixels,36 native
core/4 SDK-backend/3 inert cases and ASan/UBSan PASS. Final local regression:
498 Python/no skips,62 Node/all22 stages PASS. Source/SDK/original bytes retained;
raw scanner1 is a reviewed unchanged CLI false positive, not an unreviewed PASS.
CAL-13/14 offline DONE;15 documentation/source reconciliation recorded. CAL-16
publication acceptance requires the exact remote SHA and both new CI workflows;
postcommit receipts are retained at the checkpoint's private evidence root.
AE load/key/apply/render/late registration NOT RUN;
private implementation/trials/release BLOCKED. This is actual offline test code,
not evidence that the tool can hot-load an ordinary effect. No install/AE launch/
attach/private invocation/merge/release. Existing production/private-refusal code
and all A/B/C1/C2/D/append/reload/recovery/release obligations remain.

## Previous packet — publication contract and concrete dependencies

2026-10-04, clean baseline `0ee3317555f4e2f37837724699b9f8f0c70ccd1c`;
[publication/factory findings and prepared calibration](C1_PUBLICATION_CONTRACT_2026-10-04.md).
PUB-01/02/06/09/10 DONE for bounded static selection/callback/procedure/closure;
PUB-03/04/05/07/08 PARTIAL.51 complete bodies/51 windows/4525 instructions checked;
17 overlapping historical bodies excluded,34 nonoverlapping bodies/2093
instructions within the stated prior corpus.1133 direct branch checks,nine scalar
fields,two getter bodies,20 encoded rebases/one import bind and seven SDK pins
PASS. Concrete ordinary factory→canonical clone and three sequence-data lanes
are now connected; the selected registration match-name getter cannot reenter.
Reused registry/preferences/notify bodies sharpen post-mutation error and
visibility boundaries without demonstrating whole-operation compensation.

Complete nested lifetime, all-reader/reentry coverage, legal late host entry and
partial-failure compensation remain UNKNOWN. Prepared known-good startup
calibration needs reviewed marker/suite instrumentation and concrete operation
authority; it is not an executed diagnostic. Research/product PARTIAL, adapter/
private implementation/trials BLOCKED; registration/apply/render NOT RUN.
Source/docs/audit/exact publication receipts retained at
`/private/tmp/aehl-publication-contract-yd3r3doa`. No executable/profile/refusal/
product change or AE launch/attach/install/private call. All original
A/B/C1/C2/D/append/reload/recovery/release obligations and evidence retained.
Full local executable regression NOT RUN for Markdown-only edits; no deletion.
Next: override/cache/sequence lifetime and enclosing compensation, then reviewed
startup marker/suite instrumentation. Do not repeat solved static bridges/scans.

## Previous packet — sequence and render dependencies

2026-10-04, clean baseline `983a28b16d005b6854e696626877cd8c6052096d`;
[sequence/render findings and exact next dependency](C1_SEQUENCE_RENDER_DEPENDENCIES_2026-10-04.md).
SEQ-01/02/05/08 DONE for bounded source/table/render-path/closure;
SEQ-03/04/06/07 PARTIAL.33 complete bodies/35 windows/6558 instructions checked,
including26 new bodies/6085 instructions; seven repeated bodies excluded from
novelty.1673 direct branch checks,7 fields,3 original table rebases and exact
SDK selectors/pins PASS. Command16 selects the actual apply task; a SmartRender
path reads the same FLT registry through the sequence index, then retains FCSpec
under the registry mutex before dispatch. This establishes a mixed lookup/owner
path for these files, not complete reader coverage or live frame execution.

Complete factory/derived sequence ownership, code/callback lifetime, publication
reentry/atomicity and full partial-error compensation remain UNKNOWN.
Research/product PARTIAL; adapter unbound, implementation/trials BLOCKED;
registration/apply/render NOT RUN. Current bounded source/docs/audit/commit/remote/
CI receipts retained at `/private/tmp/aehl-sequence-render-3vrnri_6`.
No executable/profile/refusal/product scope change, AE launch/attach/install or
private call. All original A/B/C1/C2/D/append/reload/recovery/release obligations
and evidence remain. Full local executable regression NOT RUN for Markdown-only
changes; no cleanup deletion. Next: concrete factory/sequence-data ownership,
writer callback/reentry and remaining reader/failure boundaries.

## Previous packet — host-operation boundaries

2026-10-04, clean baseline `12ef175fb72b6f9047127b8466bb6c5eb52747af`;
[complete findings and next dependency](C1_COMPLETE_HOST_OPERATION_2026-10-04.md).
CTX-01/02/06 DONE for bounded sources/static transfer/closure; CTX-03/04/05
PARTIAL.22 complete new original bodies/2267 instructions,629 independently
decoded branch targets,7 scalar/2 owner fields and four historical archives/
48 windows/11212 instructions PASS; seven SDK pins and original files unchanged.
Historical findings are not recounted as new.

Progress: FCSpec independently retains its routine descriptor; provider setup
can prepare globals/parameters after add and then fail; resource scan's normal
zero is not per-effect readiness proof. Apply can queue a numeric-index operation
on a project clone and conditionally perform later catalog lookup. Local suite
owner retention therefore does not settle downstream consumer safety. Complete
late context/phase/error contract, sequence/frame ownership and actual live
suite/startup identity remain UNKNOWN. Research/product PARTIAL; native adapter
unbound and implementation/trials BLOCKED; registration/apply/render NOT RUN.

Documentation checks, raw scanner review, baseline source preservation and exact
publication/CI state retained in `/private/tmp/aehl-complete-operation-7gyvoc6k`;
357 local links/189 tables/diff PASS,241 non-Markdown and372 other baseline
files byte-identical. Raw scanner1/review_required,256 text/123 unsupported/no
omissions, eight completed checks/Git-index N/A on owned snapshot; sole unchanged
CLI false positive reviewed without suppression and candidate hashes bound.
original archive139 members/138 hashed payloads with CRC/hash PASS. Full local
executable regression NOT RUN for Markdown-only edits. No executable/refusal/
profile/product change or AE launch/attach/install/private call. All original
A/B/C1/C2/D/reload/recovery/release obligations and historical Evidence retained.
No cleanup deletion. Next offline: command16 selection, sequence descriptor
transfer and host frame/callback dependencies, plus per-module completion/errors.

## Previous packet — static Effect Suite reader bridge

2026-10-04, clean baseline `f22671b88e91945423e8ae87935d4caec780e1b3`;
[reader bridge and next dependency](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md).
The user's continuation resumes bounded original-file research after comparison
of the supplied three-question model reports. Exact SDK25.6_61 layout and all23
rebases link the original Effect Suite5 table to inspected readers. Those readers
convert installed keys to FLT indices and use the same singleton/vector as the
previously reviewed registration writer.12 complete new bodies/1787 instructions,
417 independently decoded branch targets and historical ZIP/member/pin checks
PASS. This establishes static storage correspondence; the acquired live suite,
one real effect's startup/key/apply identity and full render ownership remain
UNKNOWN/NOT RUN. Local FCSpec retention is not all-reader mutation safety.

READ-01/02 DONE for bounded sources/file mapping; READ-03 static bridge DONE,
live identity PARTIAL; READ-04 safety PARTIAL; READ-05 documentation DONE.
217 local links/39 tables/diff PASS,241 non-Markdown and372 other baseline files
unchanged. Raw scanner1/review_required,255 text/123 unsupported/no omissions,
nine completed checks; unchanged local CLI false positive reviewed without
suppression. Research packet remains PARTIAL.
No executable/profile/refusal/product scope change, AE launch/attach/install or
private call. Next offline block: complete per-module host context/commit/failure
operation and actual changed read set; safe startup calibration is conditional.
Documentation checks, raw audit review, source/SDK preservation and exact
publication/CI state are retained in
`/private/tmp/aehl-effect-suite-readers-gxz1e__3`. Full executable regression
NOT RUN locally for this Markdown-only change. Native adapter unbound,
implementation/trials BLOCKED, registration/apply/render NOT RUN. All
A/B/C1/C2/D/release obligations retained; owned evidence retained, no deletion.

## Previous packet — checkpoint text correction

2026-10-03, baseline `0d29d70070cd1131b56255052962c962d66a3a6d`;
that pass was limited to checkpoint corrections without new search.
[Revised source audit and hypotheses](C1_WEB_RESEARCH_RECONCILIATION_2026-10-03.md).
Historical AE17/x86-64 crash logs corroborate three scan symbols and ML loading in
a MediaCore stack; no ML→ordinary-registry or late-call contract follows.
H5 uses permitted main-thread reentry and separate preview/MFR observation.
H6 requires proving safety of the actual changed read set; stable descriptors
could avoid render drain if all affected lifetime/reentry/state conditions hold.
H8 separates partial-failure atomicity/recovery from successful-record unregister.
Effect Manager restart remains a product signal; no internal append prohibition.

No new search follows the scope correction. Preliminary symbol locations captured
earlier are retained privately; no complete body review or live suite mapping.
DOCFIX-01–03 documentation DONE:167 local links/table shapes/diff PASS,241
non-Markdown files and all373 files outside the four edited documents unchanged.
Local full executable regression NOT RUN for this Markdown-only scope; previous
scanner/CI remain historical. Exact publication/CI state and retained checks in
`/private/tmp/aehl-reader-route-d6u09f1y`; no cleanup removal needed.
Executable gate/profile/SDK bytes unchanged; existing native refusal policy and
all A/B/C1/C2/D/release obligations retained. Product PARTIAL, adapter unbound,
native implementation/trials BLOCKED, registration/apply/render NOT RUN.
Previous exact-source CI37154912122 /37154912113 succeeded on0d29d70 and is not
relabelled as verification of this edit.

## Previous packet — online and independent research reconciliation

2026-10-03 documentation research from clean
`ecc6c28eeea72bcca81e1aae7d1ad70abd95bcec`;
[source audit and next checks](C1_WEB_RESEARCH_RECONCILIATION_2026-10-03.md).
Exact SDK25.6_61 and pinned guide/original-author sources reconcile14 material
claims. No supported public late-publication route found; universal impossibility
is unproved. Registration macro/context lifetime, dynamic flags, selected registry
locking and Premiere next-launch cache semantics corrected. Original AEXCompat
evidence adds plugin-owned threads/deferred callbacks to consumer coverage;
its Windows/other-host observations are not native AE2025 arm64 proof.

Next original-file research: startup callback context/receiver owners, outer host
dispatch/admission callers and per-record error/unwind recovery. Safe startup
calibration follows a substantiated instrumentation contract and current live
authority; late publication/error trials follow demonstrated safety prerequisites.
No speculative callback replay, concurrent registry mutation or fault injection.
NET-01–05 documentation research DONE:164 local links/diff PASS,241 non-Markdown
and seven SDK files unchanged; raw scanner1/review_required,254 text/123 unsupported,
no omissions/all nine checks completed, unchanged local CLI false positive reviewed
without suppression. Exact publication/CI state and final byte checks are retained
in `/private/tmp/aehl-web-research-9wj5i8wr`; no previous b01ae48 CI is inherited.
Local full executable regression NOT RUN for Markdown-only changes. Owned research
snapshot/receipts retained; no cleanup removal needed. Product PARTIAL, adapter unbound, native trials BLOCKED,
registration/apply/render NOT RUN. All A/B/C1/C2/D/release obligations retained.

## Previous packet — suspend contexts and continuous admission

2026-10-03 continuation at clean45a7aa4, accepted9 main/3 conditional steps;
[SUS checkpoint](C1_SUSPEND_CONTEXTS_2026-10-03.md). Actual U_SuspendContext
definitions located through BEE/aelib dependency ordinals.27 complete original
bodies/3788 instructions identify current-context TLS transfer, one dispatched
callback Gate and per-context activation owners; the process termination method
sets a flag, not a global worker join. All-reader/MFR exclusion, safe factory
acquisition/private ABI/thread and full registry/preferences recovery unproved.
Fixed bounded collector/refusals added,4 helper/79 collector focused,494 full
Python/no skips,62 Node/all22 steps PASS. Exact tested/pushed code
b01ae48ea8ee56a1994940933f8e327dd6902e94;376 source-byte proof. Independent47
scalar/5 pointer/2 owner-slot/4 import-ordinal and12 historical archive/pin checks
PASS, exact SDK/Apple layouts unchanged. BEE stage scopers use U_RenderContext
GetCurrent/GetState; corrected initial direct suspend-context linkage. Raw
scanner1/review_required,253 text/123 unsupported/no omissions,9 checks completed;
local CLI false positive reviewed without suppression. Only proven fresh owned
scanner checkout removed, original evidence/corrections/history preserved in
suspend-closeout-b01ae48-xmz2dk8k and original folder.
[Research CI37153356616](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37153356616)
and [macOS CI37153356615](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37153356615)
completed/success at exact b01ae48; synthetic checks are not actual AE acceptance
or release approval. Five Markdown closure records with241 non-Markdown files
unchanged and final source/remote/retention evidence. Packet **PARTIAL:
4 DONE /5 PARTIAL /3 BLOCKED**,01/07/08/09 DONE,02–06 PARTIAL,10–12 BLOCKED.
Backend unbound, actual
adapter/trials BLOCKED, registration/apply/render NOT RUN. Original product and
A/B/C1/C2/D/release retained. Progress: selected suspend-context hypothesis narrowed
to current TLS transfer and one callback's completion; no continuous host registry
transaction established. Next needs supported all-consumer/MFR admission/drain,
safe retained factory acquisition/private ABI/thread and full failure recovery.

## Previous packet — concrete executor and completion scope

2026-10-03 EXE-01–12 closed as a partial research packet from clean5f2230f;
[original executor findings and checks](C1_CONCRETE_EXECUTOR_2026-10-03.md).
Actual ThreadedWorkQueue creation/owner/vtable now identified. Pause gates future
workers; Flush has executor-thread/marker/sync/join branches. Death destroys
subsystem state and is excluded as a transaction gate. Completion/notification
retain item owners and can transfer removal to housekeeper queue. These original
file findings do not establish all registry-reader/MFR admission/drain, safe
factory acquisition/thread/private ABI or full registry/preferences inverse.
Actual adapter/trials BLOCKED; registration/apply/render NOT RUN.
23 complete bodies /24 bounded windows /5901 instructions /14 rebases;
fixed collector/helper and exact complete-group refusals added.10 parser /
5 executor /78 collector focused PASS. Exact clean tested/pushed code
**9921ab0df7ee20d601854821431cf1aedc45d66b**:489 full Python/no skips,62 Node,
all22 steps PASS;373 source-byte proof. Independent original5901-instruction/
32-field/14-rebase review,11 historical archive/pin checks and SDK/Apple layouts
PASS. Raw scanner1/review_required preserved:250 text/123 unsupported/no omissions,
9 checks completed; local CLI false positive manually reviewed, no suppression.
[Research CI37152252624](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37152252624)
and [macOS CI37152252660](https://github.com/ios3kov/AE-Hot-Loader/actions/runs/37152252660)
completed/success on exact9921ab0. Synthetic builds/reload/rollback/archive checks
are not actual AE acceptance or release approval.

Packet **PARTIAL:3 DONE /6 PARTIAL /3 BLOCKED**;01/08/09 DONE,02–07 PARTIAL,
10–12 BLOCKED / NOT RUN. Evidence/corrections/history retained in
build-ae-hot-loader/executor-closeout-9921ab0-of5lojlu and original capture folder;
only proven fresh scanner checkout removed. Five Markdown closure records with
239 non-Markdown files unchanged; final source/remote/retention receipt preserved.
Progress: concrete executor and retained completion/removal chain identified;
Pause/Flush/Death are insufficient as a safe registry transaction. Next needs
actual continuous all-consumer/MFR exclusion/drain, safe retained factory access
and full recovery. Original product and A/B/C1/C2/D/release retained.

## Previous checkpoint — BEE queue controls traced, host barrier still open

2026-10-03 QUE-01–11 packet at exact clean tested/pushed code
**a24d8a2f5d0b06234d839005f36cc44749f0478f**;
[checkpoint and all task states](C1_WORKQUEUE_CONTROLS_2026-10-03.md).
14 complete BEE bodies /2546 instructions: per-ID controls, atomic cancel flag,
per-item pause/stage, retained callback/indirect executor/removal and Add/Execute
new-work path are now distinguished. Actual executor/notify/workers/thread and
all-reader/MFR admission/drain are still unknown. Safe initial factory acquisition/
private ABI/thread and full registry/canonical/preferences inverse remain required.
Host adapter/trials BLOCKED, registration/apply/render without restart NOT RUN.

Bounded selected nlist reader with fixed body-byte/full-transcript hashes added
only to offline collector/profile.8 parser /77 collector focused /481 full Python/
no skips,62 Node/all22 steps PASS;370 exact source bytes unchanged. Independent
14-window/2546-instruction/25-field review and10 historical archive/pin rechecks
PASS. Raw scanner1/review_required retained:247 text123 unsupported/no omissions;
one local CLI false positive reviewed without suppression. Research CI37149834498 /
macOS CI37149834507 completed/success on exact a24d8a2. Evidence retained; only
fresh owned scanner clone removed, application/SDK/project/plugin state untouched.
Packet PARTIAL:3 DONE /5 PARTIAL /3 BLOCKED; original product/all gates retained.
Progress: opaque cancellation narrowed to one-item state/callback operations;
continuous host transaction safety remains unproved. Next requires an actual
admission/owner/recovery contract; unchanged scan or another cancel is insufficient.

## Previous checkpoint — scoped controls and corrected match-name dependency

2026-10-03 ADM packet continues at exact clean tested/pushed
**b693169b3b25bfc660ba0bb27f0859965144833c**;
[checkpoint](C1_ADMISSION_CONTRACTS_2026-10-03.md). Typed methods and original
fields identify PluginImpl+e8 as match-name ImmutableString. This corrects the
earlier separate-provider interpretation; actual inner string callbacks and full
host ownership/thread graph remain unobserved.

Exact SDK25.6_61 selected queue/idle/async contracts, GUID-scoped capsule
cancellation and one-thread resume were reviewed. No continuous host-wide
registry/dispatch admission or callback/MFR drain provider was established.
Actual safe initial factory acquisition/private thread contract and complete
registry/preferences rollback are still required. No AE adapter was connected;
registration/apply/render without restart NOT RUN.

Fixed six-body/247-instruction collector and exact SDK excerpts/pin added.
76 collector /25 runner focused /472 full Python/no skips,62 Node/all22 stages PASS;367 tracked
source-byte proof. Independent original eight-window/677-instruction/20-field
review plus nine historical archive/pin rechecks PASS. Raw scanner1 retained:
244 text123 unsupported/no omissions, one local CLI false positive reviewed
without suppression. Evidence retained; fresh owned scanner clone removed.
Research CI37148392586 /macOS CI37148392471 completed/success at exact b693169.
Earlier ae5ca5c Research CI timeout120s FAIL retained. Aggregate worker now480s;
individual command120s/native limits/failfast/output/owned cleanup retained.
Original product and all A/B/C1/C2/D/release obligations retained; packet PARTIAL:
3 DONE /6 PARTIAL /1 BLOCKED. Next bounded file research: opaque BEE cancellation
target/completion scope; admission token/acquisition/thread/recovery still required.

## Previous checkpoint — actual factory module object owners

2026-10-03 twelve-task OBJ packet is **PARTIAL**:6 DONE /5 PARTIAL /1 BLOCKED;
[checkpoint and reconciliation](C1_FACTORY_OBJECT_OWNERS_2026-10-03.md). Bounded file
research/collector complete at exact clean pushed **2b0dbdd04590dcae6cada595ba368b5726f2d288**.
Module strong owners for PluginImpl/PiPL and their destruction order are linked;
PluginImpl's other private+e8 owner and image controls are distinguished.
GetSerializedCache retains/replaces/releases caller owners and invokes a virtual
query, so it is excluded as a read-only diagnostic.

Eight new complete bodies /325 instructions /five rebases; independent original
review of9 old/new archives /38 selected windows /4215 instructions /29 fields /
8 atomics confirms selected file correspondence. Actual owners/initial reachability/
thread/private ABI/full callback graph remain UNKNOWN. Registry admission/render
drain and whole-effect rollback are still BLOCKED; actual adapter/host trial not ready.

468 Python/no skips,62 Node/all22 stages PASS;366 tracked source bytes unchanged.
Research CI37146890744 /macOS CI37146890712 succeeded at exact2b0dbdd.
Raw scanner1/review_required preserved:243 text/123 unsupported/no omissions;
one local CLI false positive reviewed without suppression. Evidence retained;
only fresh owned scanner clone removed. Native helper/profile/bridge/SDK/backend
unchanged. Product PARTIAL; ordinary-effect registration/apply/render without
restart NOT RUN. Next establish an actual admission/drain and retained owner/thread/
recovery boundary; no repeat scan or speculative private teardown.


## Current checkpoint — factory teardown retains provider code

2026-10-03 DEP-01–08 complete at exact clean, pushed code **a75a5aa15044b4a4606e5fe39a4185f018fbfab4**; [checkpoint](C1_FACTORY_DEPENDENCY_LIFETIME_2026-10-03.md). Five complete reused MEE cleanup bodies were checked against pinned original bytes. Added a bounded lease for1–8 unique, already-resident owned provider images. It holds their code through factory-result destruction, then closes them in reverse order.

In actual owned three-module tests, both dynamic provider callbacks ran after harness handles and the original owner dropped. Event order2→30→40→1→3→41→31 records reference release, both callbacks, object destruction, factory unload, and reverse provider unload. Regular and ASan/UBSan builds pass; wrong-order and reentry failures and fixes are retained. This tests listed owned code lifetime, not provider-object ownership or AE’s full callback graph.

Exact runner:464 Python/no skips,62 Node/22 stages,365 tracked source bytes unchanged. Research CI37144996949 and macOS CI37144996954 succeeded. Raw scanner1/review_required retained:242 text/123 unsupported types/no omissions; one local CLI false positive reviewed without suppression. Original review and exact native artifacts retained; only owned clean scanner clone removed.

Eight bounded steps complete; product partial, AE adapter not ready. Actual AE acquisition/release, registration/apply/render and host dependency/provider-object lifetime remain unknown or not run. Next: establish the real callback/provider-object contract, then host-wide admission, render drain and whole-effect rollback. No unchanged scan or foreign teardown.

## Current checkpoint — native class-reference call boundary

2026-10-03 CALL-01–08 packet reconciled under rules8.0.0. Tested clean code
**ddfe06c1733b8e77c3912b0a45495adcb0ab9551**; [checkpoint](C1_CLASSREF_CALL_BOUNDARY_2026-10-03.md).
Original caller/cleanup confirms destructor needs whole24-byte result base; raw
nlist resolves12 same-address names, preserving preliminary limited-view history.
Implemented hardwired-false arm64 carrier with CFI, stable raw result storage and
exact owned call/code/image lifetime. Actual fresh nontrivial C++ reference return,
whole-base destruction, stable move identity, exception unwind/cleanup, no-create
absence/expiry and wrong source/profile/thread/target refusals PASS, ASan/UBSan PASS.
MEE two-span reference profile is identity-only and own binder refuses it.
459 Python/no skips,62 Node/22 stages;360-source/ZIP/original/native-artifact review
PASS. Raw scanner1/review_required retained, CLI false positive reviewed;240 text/
120 unsupported types/omissions[], native separate manual/strict/sanitizer review.
CI37143658830/37143658832 completed/success at exact tested code. Private evidence,
native artifacts and preliminary failures retained; only fresh scanner clone removed.
Eight bounded blocks complete; product PARTIAL, actual AE adapter BLOCKED. AE factory
acquisition/release/registration/apply/render NOT RUN. Next actual retained receiver/
call/release/thread contract, then late-host admission/drain/whole-effect rollback.
Original product/gates retained; no unchanged scan, private call, merge or release.

## Current checkpoint — existing factory and continuous code lifetime

2026-10-03: eight-block LEASE packet reconciled under rules8.0.0. Tested clean
code **a9a7f7211f9d2ee2e12cae05600a4dbcb6045e2b**; [checkpoint](C1_EXISTING_FACTORY_LEASE_2026-10-03.md).
Non-creating MEE branch skips factory allocation/ClassWatcher but can initialize
guards/atexit and retain/release owners; raw complete-body/source verification PASS.
Implemented resident-only exact-pin image lease and explicitly declared owned
factory acquisition lease. Actual fresh native cross-module/ASan/UBSan tests prove
absent/expired no-create, retained lifetime/moves, release before code close and
owned unload; stale source/ABI/ref/thread refusals PASS. No Adobe ABI/runtime claim.
455 Python/no skips,62 Node/22 stages,353-source/ZIP/native-artifact review PASS;
raw scanner1/review_required retained, local CLI false positive manually reviewed;
238 supported text/115 unsupported types/omissions[], native manually checked.
Research CI37141951178/macOS CI37141951225 completed/success at exact tested SHA.
Private receipts and exact native fixtures retained; only fresh scanner copy removed.
Bounded packet complete; full product PARTIAL, actual host receiver/ABI/thread and
admission/drain/rollback BLOCKED, registration/apply/render NOT RUN. Next: actual
supported retained AE acquisition/release, then host transaction. No unchanged scan,
foreign lifetime operation, app/SDK/project/plugin mutation, merge or release.

## Transitive factory — creation and ownership paths traced

[Transitive review](C1_FACTORY_TRANSITIVE_2026-10-03.md):24 complete pinned dvacore/
MEE windows /1369 instructions /780 anchors. Class-map registration and lookup
locks found; shared lookup lock ends before the creation callback. Throwing24-byte
return and status/output-reference variants differ; successful status is not proof
of a valid receiver. Shared-from-this temporarily retains weak storage, obtains
strong ownership through libc++ lock, can return empty/throw, and reads object/
vtable BEFORE that lock. Copied integers cannot establish initial safe reachability.
Both distinct GUID storage cells use same36-byte literal/address/constructor during
initialization; earlier missing-counterpart question resolved statically. Actual
runtime GUID equality NOT OBSERVED. New fixed collector and four TDD/refusal tests
implemented; exact-command4 MiB dvacore symbol budget correction preserves2 MiB
for all other inspections. Actual retained host adapter remains BLOCKED.
At exact clean code2f5fcb962dd4509e5f485b7d2cf6db017c6ae887:69 focused /
450 full Python/no skips,62 Node/22 stages PASS. Clean collection/separate raw branch/
GUID/import/nlist/ZIP/346-source-file review PASS. Initial collector/scanner size
refusals preserved; final scanner scans independently byte-matched clean local Git
clone, raw exit1/local-CLI false positive retained. Research CI37140197009 and macOS
CI37140197001: completed/success. TRANS-01–06 bounded file findings documented;
07 research collector/refusals done, actual supported receiver/call/thread component
BLOCKED;08 local checks/review/both CI/retention/docs/cleanup complete.
Backend NOT READY; registration/apply/render NOT RUN. Product/A/B/C1/C2/D/release
retained. Next: substantiate non-creating existing-factory acquisition, callable ABI/
initial reachability/retained ownership/thread boundary; host-wide admission/drain/
whole-effect rollback still required before a live registration packet.

## Factory receiver — acquisition route traced, actual ownership open

[Receiver review](C1_FACTORY_RECEIVER_2026-10-03.md): exported registration links
class creation callback, typed query, retained-owner transfer and factory-registry
insertion. Instance may create; it is not proved a read-only existing-object lookup.
Original final-vtable UnknownBase shift is0, distinct shared-from-this shift0x38;
exact31/24-byte query names independently reconstructed without the closing bracket
shown after the source literal in LLDB comments. Runtime equality of distinct class
GUID cells/transitive ClassFactory and GetSharedFromThis contracts remain UNKNOWN.
A concrete copied24-byte reference decoder implemented; diagnostic integers only,
no object read/retain/callable pointer or gate capability. Real owned C++ lifetime/
alias transfer/last destruction/weak expiry/replacement/stale-byte controls PASS with
ASan/UBSan. The stand's layout token is not a C++/Adobe shared control block. Copied
plausible pointers survive object destruction; shape cannot prove ownership/liveness.
At exact clean research code 4ca1e665ec418b2bc7cde008b48ac67b1832865a:65 collector +2
native focused,446 full Python/no skips,62 Node/22 stages PASS. Clean14-window/
563-instruction/481-anchor collection and separate original-byte/query/header/import
linkage/ZIP/345-source-file proof PASS. Raw scanner exit1 retained; local-CLI false
positive reviewed. Research CI 37138868803 /macOS CI 37138868787 success at
exact4ca1e66. RECV-01/02 bounded findings recorded;03/04 actual AE ownership/
call/thread contracts unresolved;05 diagnostic component done, retained host adapter
BLOCKED;06 owned native controls PASS/AE NOT RUN;07 checks/docs/retention/cleanup
complete. This is partial implementation of the seven-block packet, not completion
of its actual AE ownership/call dependency. Backend NOT READY; registration/apply/
render NOT RUN, original product/A/B/C1/C2/D/release retained. Next: substantiate
transitive ClassFactory/GetSharedFromThis/acquisition contract and actual retained
receiver before a live packet; host-wide admission/drain/full rollback still required.

## Factory code identity — implemented, actual receiver open

[Factory identity review](C1_FACTORY_IDENTITY_2026-10-03.md): real native code-identity
component implemented and verified against a fresh owned arm64 dylib. Exact code
addresses/hash/UUID/text/thread/bounds refusals PASS. A separate immutable identity-only
MEE profile has three original-file span hashes verified; no callable ABI/receiver/
reference lease or ResourcePassGate capability is provided. Shared parser protection
ceiling defect corrected and full regression passed. Nine complete file windows /
643 instructions /533 anchors distinguish factory tree from KnownPlugins metadata
holder and trace weak/shared construction and virtual-base pointer adjustment.
At exact clean research code e70d13c693977449e27cf50dcb3e5a388e08a87e: 61 collector +3
native focused, 440 full Python/no skips, 62 Node/22 stages PASS. Separate original
byte/11 serialized rebases/three profile spans/ZIP/341-source-file proof PASS.
Scanner raw exit1 retained; sole local-CLI false positive reviewed. Research CI
37137765177 and macOS CI 37137765153 completed/success at exact e70d13c.
FACTORY-01–07 bounded implementation/review/checks/docs/retention/cleanup complete;
08 real retained receiver, supported callable late ABI and continuous host admission/
drain/full effect rollback BLOCKED. Backend NOT READY; AE operation and
registration/apply/render NOT RUN. Original product/A/B/C1/C2/D/release retained.
Next: a supported retained receiver acquisition and real host transaction contract;
integer code identity cannot supply these or authorize a private invocation.

## Requested native launch — preflight BLOCKED

2026-10-03 user “запускай” requests the pending native trial. The launch request
is received; no repeat generic consent question is needed. At exact clean source
52e1efe5591e3dda5b2fccd6c9133ceb4e1e8348, source/implementation review confirms ResourcePassGate
is an abstract unbound policy and ResourcePassJournal is an abstract journal wrapper;
concrete search_one_root implementations are only synthetic tests. No identified
safe host packet exists for DISPATCH-10. Actual factory receiver/supported late ABI,
continuous host-wide reader/render/MFR exclusion, completion and whole-effect
rollback remain unknown or unimplemented. Generic authorization cannot implement
them. Native packet BLOCKED; AE launch and registration/apply/render NOT RUN.

Ran one owned offline resource policy control: one Python test /129 nested
synthetic cases PASS, including missing/unreviewed ownership, isolation/completion
and active/unknown rendering refusals; zero host calls. This is refusal evidence,
not runtime proof. Current preflight receipt
`build-ae-hot-loader/launch-preflight-52e1efe-wjh0pnwl/receipt.json`, SHA-256
614f0377be9780de74e029773de9063513b5f53cdb70cd70222195dd84f415ac; log SHA-256
46fa65c190f4f5ccb0a788ed29145351d88f4ff70b4d4693f8547cd6c228650c. Full product tests/CI from earlier source remain
historical; no new code/build/install or AE operation. Cleanup: owned temporary
executable removed by test lifecycle, fresh receipt retained, historical/shared/
loaded materials untouched. Next: implement and independently substantiate the
real host adapter/transaction contract before preparing a new executable packet.

## Loader dispatch — research checks complete, native contract open

[Loader dispatch review](C1_LOADER_DISPATCH_2026-10-03.md): 23 complete fixed
windows /11754 instructions /792 anchors. LoadPluginList routes candidates to
AddPlugin; factory selection retains interfaces and creation is delegated virtually.
Actual receiver/supported late ABI unproven; HeavyInit success is not render drain,
cache cleanup/local unwind not full effect rollback. Startup exception-policy
mutation documented as original-file evidence only. No current AE operation.
At exact clean research code 2a2dabb68d442355e97e0d1053d84bccef60c825: 57 focused /
433 full Python tests, zero skips/errors/failures, 62 Node /22 stages PASS.
Clean collection and separate original-byte/archive/336-source-file review PASS;
raw scanner exit 1 retained, sole local-CLI false positive independently inspected.
Research CI 37136115466 and macOS CI 37136115496 both completed/success
at exact 2a2dabb. DISPATCH-01–06 bounded findings/limits documented;
07 collector/refusals PASS, 08 checks/review/CI complete, 09 docs/retention/cleanup
reconciled, 10 executable native packet/host trial BLOCKED. Registration/apply/render
NOT RUN; backend NOT READY. Original product and A/B/C1/C2/D/release retained.
Next: actual factory receiver/capability binding and supported continuous
admission/drain/rollback transaction, before any new host packet.


## Module admission — list membership and readiness separated

[Admission review](C1_MODULE_ADMISSION_2026-10-03.md): 12 pinned windows /
3446 instructions /232 anchors. Factory Create inserts before Init; CreateUnknown
checks SetupFilter before returning a module; cache/virtual paths remain conditional.
GetModules has no explicit body lock/readiness check; default AddModuleToList is
no-op and SetdownAsync constructs a ready future, not a proved host drain. Outer
LoadPlugins delegates to LoadPluginList; full transitive late ABI/owner/thread/
admission/drain/rollback UNKNOWN. Backend NOT READY. At exact clean research code
59f1e7ae1a8e279adfb7a9891ff5de6494d203cc: 54 focused /430 full Python, no skips,
62 Node/22 stages PASS; clean collection and independent original-byte/archive/
335-source-file review PASS. Sole raw scanner finding reviewed as a local-CLI false
positive; raw exit 1 retained. Research CI 37135099702 and macOS CI 37135099694
both completed/success at exact 59f1e7a. ADMIT-01–04 bounded file findings documented,
required native contracts BLOCKED; 05 research implementation/refusal checks done;
06 checks/review/both CI complete, 07 docs/cleanup reconciled,
08 executable host experiment BLOCKED,
registration/apply/render NOT RUN. No current AE operation; original product and
A/B/C1/C2/D/release obligations retained. Owned private receipts durably retained;
no shared/loaded cleanup. Next: complete LoadPluginList dispatch/ownership/error
transaction and relevant one-time/virtual delegates.

## Routine-to-effect handoff — internal route found, safe late contract open

[Combined handoff review](C1_ROUTINE_HANDOFF_2026-10-03.md): 17 complete pinned
file windows / 4707 instructions / 275 anchors. Startup registers a setter consumed
by MEE SetupFilter, routed through aelib to FLT provider/path setup and publication.
Cache can skip the callback; nonnegative status normalization is not readiness.
Provider AddEffect can precede failing lazy globals; disposal mutates canonical/
GPU/global/descriptor state without proved whole-effect rollback. A per-module
mutex does not establish continuous all-reader/render exclusion. Actual supported
late ABI/receiver/lifetime/thread/drain/transaction UNKNOWN; backend NOT READY.
At exact clean code e0b85908706290771ba50bd9efe3ff0d59be9772: 51 focused /
427 full Python tests, zero skips, 62 Node / 22 stages PASS; clean collection and
independent original-byte/archive/334-source-file verification PASS. One scanner
finding reviewed as a local-CLI false positive, raw exit 1 retained. Research CI
37133192290 and macOS CI 37133192291 both completed/success at exact e0b8590.
HAND-01–08 bounded file findings documented, required native contracts BLOCKED;
HAND-09 research tooling/checks/review/CI/docs complete, HAND-10 executable experiment BLOCKED, HAND-11/12
NOT RUN. Original product/A/B/C1/C2/D/release retained; no current AE operation.
Next: upstream module admission/initialization and its enforceable late-host contract.

## PiPL publication owner — routine roster and effect registry distinguished

[Publication-owner research](C1_PUBLICATION_OWNER_2026-10-03.md) extends the metadata
lifetime result with 12 complete PLUG/PluginSupport windows, 2403 instructions and
248 anchors. Registration overloads retain routine descriptors/providers in the
PLUG roster under its own mutex; ordinary effects are published separately through
FLT. Provider construction precedes roster locking in two variants. Unregister can
return success for a missing roster entry, or enter unprep/dispose/teardown before
erase; it is not a confirmed whole-effect rollback. Actual runtime provider/owner,
thread/admission/drain/completion/rollback remain unproven. Native backend NOT READY.
At clean research code f5150253c8f1ea013ec7edf3d03d587126a7cd10:
48 focused / 424 full Python tests, zero skips, 62 Node / 22 stages PASS;
clean-source collection and independent original-byte/archive/source review PASS.
Research CI 37132060603 and macOS CI 37132060602 both completed/success at that
exact source. One scanner finding reviewed as a local CLI false positive, raw exit
1 retained. OWNER-07 research checks/review/CI/docs complete. OWNER-01–05 file
findings documented; required native contracts remain BLOCKED. OWNER-06 executable
host experiment BLOCKED,
OWNER-08 NOT RUN. Original product/A/B/C1/C2/D/release retained; no current AE
operation or opaque-context replay, no merge/release. Next: establish the supported
late-entry transaction joining the retained owner to FLT publication.

## Host metadata bridge — lifetime boundary identified, runtime still blocked

[Bounded metadata review](C1_PLUGIN_METADATA_BRIDGE_2026-10-03.md) reconciles PICA
with the historical Dynamic/PiPL and resource/shell findings. In the reviewed
uncached GetPiPLs path, the host callback receives a stack-local metadata vector,
which is destroyed on normal and exceptional exit. Retaining/replaying this
context is NO-GO. Callback success and PiPL conversion do not by themselves prove
ordinary-registry publication; actual transitive targets/receiver/host-wide
admission/drain/completion/rollback remain unproven. Six file-only windows cover
744 instructions / 139 anchors at exact clean code source 9e35d1e. Local checks:
421 Python/no skips, 62 Node/22 stages PASS; actual SDK owned callback control PASS.
Independent file/archive/source-byte review PASS; research CI 37126661037 success,
macOS CI 37126661063 completed/success at exact 9e35d1e. BRIDGE-06 complete.
These are offline checks; no current AE invocation.
BRIDGE-01 research complete; usable mechanism in 02 and full contract in 03 remain
BLOCKED. Host experiment 04 and live 07/08 NOT RUN; no new live scope assumed.
Backend NOT READY; original product and A/B/C1/C2/D/release obligations retained.
Next: follow copied PiPL/path to the publication owner and establish its safe
transaction contract. Preserve previous consumed helpers/session/history.

## Public PICA inventory — all eight pass steps complete, registration open

User authorized the exact packet with “запускай”, then confirmed normal AE Quit
with “закрыл”. Closed-host guards passed; only the unique helper was installed
and one controlled AE 25.6x101 arm64 session launched. Code/helper source
**525000b6915423b7d387f10e846f972472570754**, build **inventory-a96d55e17240**,
PID **28761**, start **1791033664.137575**. One exact request **COMPLETE**,
independently verified. Plug-ins rev4 / Adapters rev3 available, both error 0.
Complete public global PICA list: **2** fully resolved records, both the AE.app
file with standard **Sweet Pea 2 Adapter v1**. Known Control Shell/Rust Probe
files **NOT_LISTED**, although both match names are registered in AE. No direct
file bridge demonstrated; possible host/aggregate/proxy meaning UNKNOWN.
Same blank clean idle project revision 1, **786** effect identities and **1410**
loaded images byte-identical, no additions. [Exact result, interpretation and
receipts](PICA_INVENTORY_REVIEW_2026-10-03.md). INV-01–06 preparation complete,
INV-07 scoped live PASS, INV-08 interpretation complete; one-shot authority consumed.

Preparation 418 Python/no skips, 62 Node/22 stages PASS and research CI 37124717978 /
macOS CI 37124718156 success remain exact 525000b receipts, not rerun for this
runtime doc closeout. Actual helper loading/diagnostic separately verified.
Backend NOT READY; registration/apply/render NOT RUN, A/B/C1/C2/D/release retained.
NO-GO for treating public PICA AddPlugin as a confirmed ordinary-effect registry
bridge. Next: identify a host-specific bridge and its ownership/admission/drain/
completion/failure/rollback contracts; no repeat of this inventory or guessed call.
No broad impossibility claim, shell-only product adoption, merge or release.
Cleanup retains installed consumed helper/session/evidence pending safe closed-host
cleanup; no forced quit, loaded-file removal, third-party/project/SDK changes.
Following sections preserve earlier checkpoints; their pending inventory statements
are superseded by this current closeout.

## PICA live diagnostic — all eight pass steps complete, registration open

User replied “продолжай” to the concrete one-shot request. AE was verified closed
before installing only the identified **pica-1840ac76ef3b** helper and launching
one controlled session. Actual code source **f21064a5ea0e9dc41828987d365d18f8687515e2**,
AE 25.6x101 arm64, PID **14298**, start **1791030995.377505**; final binary SHA-256
`e80e5875033d13e2d43922cc852092ddb2bc056733f5dd91215287852f13066b`.
One exact request **COMPLETE**, independently reverified. All four PICA providers
available: Plug-ins rev4/rev6, Access rev3, Adapters rev3, error 0 each.
Complete global adapter list: only **Sweet Pea 2 Adapter v1**, the SDK's standard
PICA adapter. No separately identified ordinary-effect adapter observed in this
list; no broad absence/impossibility claim. Project/registry/identity unchanged:
blank clean idle revision 1, **786** effects; **1409** images byte-identical.
[PICA result, acceptance and exact receipts](PICA_AVAILABILITY_REVIEW_2026-10-03.md).

PICA-01–06 preparation completed; PICA-07 scoped live observation PASS; PICA-08
interpretation complete. Old and this new one-shot authority consumed; no replay.
Preparation regression remains **399 Python/no skips, 62 Node, 22 stages PASS**;
research CI 37122917227 and macOS CI 37122917217 success at exact f21064a. These
are preparation receipts, not checks rerun for the doc-only runtime closeout.
Actual AE/helper loading is separately verified, not full release certification.

Next: bounded public PICA plug-in inventory correlation with known ordinary-effect
files; review exact revision-6 file-spec/CFURL lifetime first. No native packet or
renewed live scope for that different operation. FindPluginProperty may send a
message/modify properties, so it is excluded from assumed passive name lookup.
Backend NOT READY; registration/apply/render NOT RUN. NO-GO for AddPlugin/private
publication until ordinary-effect bridge/ownership/admission/drain/failure are
established. A/B/C1/C2/D/release obligations and original product contract retained.
No private call, ordinary scan, unload, restart, merge or release. Cleanup preserves
identified installed inert/consumed helper and session pending closed-host cleanup,
other plugins/SDK/historical evidence. No forced termination or removal while loaded.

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

## Historical rules baseline migration — 6.2.0

User explicitly requested v6.2.0. Published annotated tag/source verified;
AI_ENTRYPOINT and applicable changes read. Standard self-test PASS: 136 files,
43 executed cases, two Windows-only skipped; PowerShell NOT RUN locally.
Applicability map and actual routing contexts PASS. Exact-build compatibility,
remote-packet boundaries and pre-release user documentation are adopted.
See [migration](RULES_ADOPTION_6_2_0_2026-10-02.md) and
[bounded C1 compatibility](C1_COMPATIBILITY_2026-10-02.md).
No runtime/helper/profile change or renewal of consumed diagnostic authority.
Migration checkpoint is closed; current native/supervisor preparation and next
operation boundary are recorded above. Actual seven names are now recorded in the live result.

## Historical rules baseline migration — 6.0.0

User-requested migration from accepted b27f454 is recorded in
[RULES_ADOPTION_6_0_0](RULES_ADOPTION_6_0_0_2026-10-02.md). Published tag/commit,
applicability map/router and full available standard self-test PASS (132 files,
43 executed test cases; two Windows-only skipped, PowerShell NOT RUN locally).
Distribution now requires exact artifact integrity, documented installation and
actual host loading; paid accounts/certificates/remote signing services are not
release prerequisites. Relevant phase/IPC/feature-selection guidance is adopted.
Product runtime/candidate bytes unchanged; historical b27f454 reports retain
their original scope. This migration does not close live, registration or release
gates. Final documentation consistency/pinned-source/local-link checks PASS;
documentation/policy migration complete. No runtime behavior changed.

## Historical Stage C1 count diagnostic — authorized read-only PASS

After the user closed the prior AE session and confirmed full exit, the exact
unused observe-d548b007e316 helper was installed, AE launched once, and one
read-only capture completed **PASS**. External supervisor source f4f84aa and
native source 7c983c5 remain independently pinned. Report SHA-256
`54976e137d928861a5cffd8288e4dccc10a3b347f95b766dab89f297554b16f4`;
independent archive/hash/token/native-evidence verification PASS.

Actual state: **two cleanup callbacks, seven retained general-plugin records**;
20 bounded copies / 496 bytes. Blank/unsaved/clean/idle project, PID/start,
registry (785) and resident images remained unchanged. No private Adobe call,
provider retention, registration, retry or AE termination. Diagnostic authority
and request consumed. AE and the consumed helper are preserved.
See [live result and bounded attribution](C1_DIAGNOSTIC_LIVE_PASS_2026-10-02.md).

MEE callback matches PluginCleanupFunc; file-only PIN attribution matches
PINp_CleanupFunc → PINp_SortModules, a host global sorting path. Loaded PIN UUID/
content and full lifetime/quiescence remain unproven. The actual retained count
violates ResourcePassGate's zero-record requirement; do not weaken the gate or
invoke teardown. Next independent work: reproducible bounded PIN file review,
then retained-state/lifetime contract. Registration/apply/render and release
remain blocked. Earlier environment/authority records are historical.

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

## Current Stage C1 — supervisor deadline bug fixed offline

Two reproduced deadline defects are fixed in the external diagnostic and
no-scan supervisors: expired preflight cannot publish a request, and verification that
reaches the deadline cannot return PASS. Both consume/preserve the attempt and
evidence without retry or host termination. Final code/test source
**f4f84aa5a41fd86cc76ee2d702fe61e9b61d16e2**. Focused supervisor family
27 tests PASS; full clean local regression **302 Python/no skips, 62 Node,
22 stages PASS**, inventory/report hashes independently verified. Exact-source
research CI **37024297435 PASS** and full macOS CI **37024297373 PASS**, both
completed/success at that full SHA. Bounded code scan
completed (266 supported files/no omissions), raw exit 1 retained for the sole
known local argparse false-positive. Native candidate bytes
are unchanged; no installation/launch/read performed. See
[deadline review](C1_SUPERVISOR_DEADLINE_REVIEW_2026-10-02.md).
The later diagnostic authorization is recorded above; actual complete-state/
lifetime/repeat evidence still blocks dependent registration; ordinary registration/apply/render NOT RUN.

## Historical preparation — diagnostic authority was initially blocked

Latest user direction on 2026-10-02: publish a release ("релиз делай").
Publication is now explicitly requested; do not ask for that permission again
after the mandatory exact-candidate gates pass. This does not close or waive
the release gate, authorize an unverified build as production-ready, or supply
the separate install/AE-launch/sensitive-read scope rejected by automatic review.
Release execution remains BLOCKED on Stage C1/C2, integration and Level 2
evidence. No tag, release, merge or main change was performed.

Independent continuation check on 2026-10-02: clean documentation head
`5a74fd8d78bc28fab633e8abbc43cd8cdea60578`, unchanged code/test head below.
Offline code-profile static scan completed all selected checks: 265 supported
files, no candidate omissions, four workflow files. Raw exit **1** / verdict
`review_required` is retained: the sole finding is `vibe.no_ratelimit_auth` at
`tools/artifact_manifest.py:71`. Reinspection confirms local `argparse` handling,
no authentication/network route; classification remains false-positive.
No new scanner findings; overall security/release readiness is not assessed by
this scan. Binary inspection, dependency advisories, full security review and
live gates remain separate. Evidence scope digest
`25e6c15ba0bde24dd1081b2d2478be62f405cd7fdceb42f7d8bf3be408252931`;
private JSON report SHA-256
`b16f7d24decb13af96a6f20e2804766f5abeab91e9be6770ab78cb7f5b802aa8`.
No behavior/artifact change; existing candidate identity remains unchanged.
The requested explicit live diagnostic scope is still pending; no install,
launch or capture was performed in this continuation.

Code/test head: **`7c983c5b5adfde0300f2370e5772ed757ab6b613`**.
Separate inert AEGP, durable one-shot diagnostic transaction and independent
supervisor are prepared. Exact clean local PASS: 298 Python/no skips, 62 Node,
22 stages; research CI **36931094055 — PASS**; full macOS CI **36931094195 — PASS**.
SDK build/sign/export/identity and three inert cases PASS for
**observe-d548b007e316**. Candidate inventory/all hashes independently verified.
Evidence: [C1_OBSERVER_CANDIDATE_REVIEW_2026-10-01.md](C1_OBSERVER_CANDIDATE_REVIEW_2026-10-01.md).

The proposed unique-helper installation / one test AE launch / one sensitive
read-only capture was rejected **before execution by automatic approval review**
for lack of explicit user authority for those exact live actions. No install,
launch, request, native root read, provider retain or private Adobe call occurred.
No bypass attempted. Process-list checks found no AE at their check time; current
project/resident state remains NOT OBSERVED.

At that checkpoint the next step required exact diagnostic approval. That
approval is now granted; the current environment refusal above controls continuation. Continue
independent authorized work; generic development scope does not bypass the
reviewer's decision. Complete cleanup, allocation/lifetime/quiescence and
repeat behavior remain unproven; no ResourcePassGate integration. Native C1
registration backend NOT READY; registration/apply/render NOT RUN. C0 recorded
PASS; historical registration FAIL preserved. Original checkout/main/release
boundaries remain intact.

## Second live no-scan result — PASS; Stage C0 closed

The second authorized no-scan request ran from source
**`182d058254203236414602acdd9901b8749d89cc`**, build
`noscan-8f9cb9fea71c`, run
`directory-probe-d097765fede949f5b9958b2897687df2`.

Report ZIP SHA-256:
`f767e891359a3e73dc41eefe4124fe63dc0cf4dde123c2d7efa7444cd35bc62a`.

The uploaded report was independently rehashed and every archived payload was
verified against `report-hashes.json`.

Result: **PASS**.

Exact native lifecycle evidence:

- invoked = 1;
- completed = 1;
- cleanup_ok = 1;
- strings created/released = 2/2;
- specs created/released = 1/1;
- retained provider references = 3.

Before/after host evidence is byte-identical: project revision 1, runtime image
count 1402, and complete registry count **785** all remained unchanged. No lazy
system image appeared in this run. `plugin_scan_requested=false`.

This closes the no-scan FILE ownership/binding gate: **Stage C0 = PASS**.

See [NO_SCAN_DIRECTORY_LIVE_PASS_2026-10-01.md](NO_SCAN_DIRECTORY_LIVE_PASS_2026-10-01.md).

Ordinary-effect late registration is still NOT fixed. The historical registration
FAIL remains unchanged. The next development gate is Stage C1: a single-root
resource-registration experiment, first prepared and reviewed offline. Any live
private PLUG/resource-registration call requires fresh authorization; the second
no-scan approval was consumed by this PASS.

## First live no-scan result — FAIL; evidence gap remediated offline

The first real no-scan request ran from source
**`161b180714a734baf71f8c8cb58440e73f8dcd23`**, build
`noscan-f0aa4a3bd54a`, run
`directory-probe-11f0a9c60dc44fcea98579536234fd34`.

Report ZIP SHA-256:
`727a65d7ba64be8371c40025a4fc2196785216cc77299941d0978a71eb0cff5a`.

Result: **FAIL at postflight**. The single request was published; call-started,
postflight and cleanup evidence were present. PID/process-start, project
revision and the full effect registry stayed unchanged at **785** effects.

The only before/after image delta was one new Apple system framework,
`/System/Library/PrivateFrameworks/SafariPlatformSupport.framework/Versions/A/SafariPlatformSupport`.
No image was removed and no Adobe/user/plug-in image was added.

The old gate required byte-identical image lists, so the system lazy load caused
the FAIL. The old journal also did not persist the complete native lifecycle
counts before postflight, so this report cannot prove the FILE
create/roundtrip/single-release acceptance even though cleanup was reported
successful. No retry was performed.

Offline remediation is complete at code head
**`dadd884b4758a351fbc725969ed49d2f9a912781`**:

- `native.txt` is durably written immediately after the private call;
- PASS requires exact string/spec/release/retention counts;
- existing runtime images must remain exact;
- only newly loaded `/System/Library/` images may be tolerated;
- new Adobe/user/plug-in images still fail;
- the external supervisor independently checks the same contract.

Exact-head research CI **`36857286317`** — PASS.  
Exact-head full macOS CI **`36857286194`** — PASS.

See [NO_SCAN_DIRECTORY_LIVE_FAIL_2026-10-01.md](NO_SCAN_DIRECTORY_LIVE_FAIL_2026-10-01.md).

A second live request is **NOT RUN** and needs fresh authorization because the
first one-shot approval was consumed.

## Live-ready one-shot launcher checkpoint

Current live-launcher code/test head is **`3852192406da5af539b9100114393584642e9197`**.

Added `RUN_LIVE_NO_SCAN_GATE.command`, a fail-closed one-shot launcher for the
authorized Mac. It:

- requires the research branch and a clean checkout;
- fast-forwards only, never resets or overwrites local work;
- refuses to touch an already-running After Effects session;
- requires the reviewed AE 25.6 application path;
- locates an already-extracted SDK or accepts `AEHL_SDK`;
- builds the unique inert no-scan AEGP with the reviewed builder;
- installs only that newly named helper into the user MediaCore root, never
  replacing another plug-in;
- verifies installed bytes/signature before AE launch;
- launches After Effects exactly once with the one-shot activation token;
- waits for exact helper-ready evidence;
- invokes the existing supervisor exactly once with the approved private FILE
  and provider-retention flags;
- contains no `PLUG_Search`, old `ML::LoadPlugins` path or ordinary-effect scan.

Dedicated launcher source-policy tests were added. The unified macOS research
runner also syntax-checks all top-level `.command` files.

Exact-head verification for `3852192`:

- research CI **`36855482114`** — PASS;
- full macOS CI **`36855482175`** — PASS.

This makes the one-shot launcher **ready for the authorized Mac gate**, not a
live AE PASS. No private FILE call, provider-reference retention or new helper
installation was executed by CI.

The user's explicit authorization in this chat covers this one no-scan gate:
the unique helper installation / one AE launch if needed, the private FILE call,
and retaining the three already-loaded FILE/U/dvacore references until process
exit. It does not authorize a plug-in scan, ordinary-effect registration,
additional retries or later Stage C1 operations.

## Current Stage C checkpoint — identity + final ZIP evidence hardened; CI green

Current Stage C code/test head is **`c1e20e4ab4d4a4f6654f67df7dbb224f0790b5be`**.
The external no-scan supervisor now reads the process start tuple through macOS
`proc_pidinfo(PROC_PIDTBSDINFO)`, matching the exact `sec.usec` identity written
by the AEGP. Preparation refuses a loaded-helper start identity that differs from
the supervisor's host identity **before request publication**. The later native
journal must still match that same AEGP start identity. A real macOS self-process
regression covers the libproc representation; Linux records that case as an
explicit platform skip.

The no-scan report packager now also verifies the final ZIP inventory and every
archived payload against `report-hashes.json`, then prints the final report
SHA-256. The request/token is still excluded from the report ZIP.

Exact-head research CI **`36854509313`** completed successfully on Linux and
macOS. Exact-head full macOS CI **`36854509275`** also completed successfully,
including the Python/Node/no-scan regressions, existing product build/sign/package
and smoke gates. These are still offline/build evidence only; no private Adobe
function was executed by CI and no live AE registration result changed.

CI coverage was also corrected at **`6009c18552c5d6be0e64b7af7e0f315fac840c0e`**:
changes under `experiments/**` now trigger the full macOS workflow instead of
only the research workflow.

The five previously recorded static-scanner candidates were revisited. Four real
workflow-policy issues in `dual-pipl.yml` were fixed/classified through
`54eb513dc3526f75f1446e3a80223fa3a06eea7c` and
`da5d3a8e5a69b9cb719997ddba835e1a56f5d896`; all current workflow `uses:`
references are SHA-pinned and every checkout disables credential persistence.
The fifth historical candidate remains the previously reviewed local-argparse
false positive. **Known five candidates are resolved/classified; a new full
static-security audit is still NOT RUN.** See
[STATIC_AUDIT_CLOSEOUT_2026-10-01.md](STATIC_AUDIT_CLOSEOUT_2026-10-01.md).

README and the current production plan now describe AE Hot Loader as a **tool**
with internal AEGP helpers and distinguish the no-scan safety helper from the
ordinary effect being researched.

Live AE remains **NOT RUN / NOT OBSERVED** for this checkpoint. The user's
`/Users/os3kov/Documents/AE-Hot-Loader/` checkout, current AE PID/project and
installed/loaded no-scan helper are still not accessible from this environment.
The real folder-object gate therefore remains pending.

Before that live gate, the exact no-scan AEGP still needs a dedicated SDK build,
sign/hash/inert verification and installed/loaded identity on the authorized Mac.
Because the AEGP must be present in AE, any new installation and AE launch/restart
also require fresh authorization if needed. Separately, publishing the one-shot
request requires explicit approval for the private FILE call and retaining the
three already-loaded FILE/U/dvacore references until process exit. The first live
run remains folder create → path roundtrip → single release only, with **no plug-in
scan or ordinary-effect registration**.

## Previous code checkpoint — ready/journal process identity binding; CI green

Current code head is **`a0d08f46c45c56b2695b82d2ff71d7e5da08a6c1`**. The existing
no-scan folder-object gate now writes the native process start identity into
`ready.txt`, and the external supervisor requires the later native journal to
contain that exact same start identity. PID equality alone can no longer satisfy
the cross-process evidence check. A negative owned-fixture test proves that a
mismatched start identity fails the run and still preserves the one ZIP report.

This is a hardening of the already connected no-scan gate, not a new Adobe call,
plug-in scan or registration path. The change adds no private API, no provider
load, no installation and no restart.

Exact-head research CI **`36842766751`** completed successfully. Exact-head full
macOS CI **`36842766786`** also completed successfully for the same code head.
The macOS product pipeline remained synthetic/build-only; its packaged panel
regression reported 51/51 Node tests. Live AE, private FILE execution, retained
Adobe provider references, dedicated user-Mac SDK candidate build and the real
folder lifecycle remain **NOT RUN / NOT OBSERVED** here.

## Previous code checkpoint — timeout contract hardened; CI green; live host still NOT RUN

Previous code head was **`0e63156cbbbd3b1ec1c37ca6d8701af1cd5ed7e9`**. Four commits after `763c6e7` hardened the one-shot supervisor deadline: the native directory call remains bounded at 15000 ms, the external supervisor must allow at least a 5000 ms margin, and shorter timeouts are rejected before request publication. The final test-only adjustment aligns the PASS fixture with that reviewed floor. No plug-in scan or registration call was added.

Exact-head CI is green: research run **`36835180596`** and full macOS run **`36835180654`** both completed successfully. These remain offline/build evidence only; dedicated SDK build on the user's Mac, local checkout identity, current AE/PID/project/module baseline, private FILE call, provider-reference retention and real folder lifecycle are still **NOT RUN / NOT OBSERVED** here. No installation, restart, live Adobe call, merge, release or `main` change was performed.

## Post-checkpoint result — no-scan bridge connected in source; live host still NOT RUN

The separate inert-by-default no-scan AEGP and external one-shot supervisor are now
connected in source. The implementation was introduced at `422abba40644216ae9076ed4f148172ae9fe72c0`;
macOS CI then exposed test-fixture paths traversing the platform `/tmp`/`/var`
symlinks. Production path guards were not weakened. The fixtures were canonicalized
at `bdbb98940f8daab64332ec517ef0052e5793775d`, and the current code was hardened at
**`763c6e7e2fa73ef58fa38353c9ac41b21f26b02c`** so a clean checkout can create the
build parent and `adapter-stopped.txt` is retained in the single failure ZIP.

The AEGP has no plug-in scan/registration call in this probe path. Without the exact
startup token, exact host/module identity and private owned directories it returns
inert. After a separately published exact one-shot request, the native operation is
limited to one newly owned directory object, exact path roundtrip and one release.
The supervisor publishes at most one request, never retries an uncertain native
outcome, and packages one sanitized report ZIP. These are source/offline properties;
they do not prove execution inside After Effects.

Research CI **`36833660016`** passed on Linux and macOS. Full macOS CI
**`36833660022`** passed for exact code `763c6e7`: Python 243 tests, no-scan gate
11 cases, owned directory 28/28, resource gate 63, resource journal 32 and existing
scoped guards 15; product build/sign/package/smoke/archive checks also completed.
The dedicated no-scan AEGP SDK build and any live AE call were **NOT RUN** by these
workflows. Green CI therefore remains offline evidence only.

The user's Mac checkout and current AE/PID/project/resident-module state are still
**NOT OBSERVED** in this chat; the previously reported local `ce5d80d` state has not
been confirmed or updated here. No installation, AE launch/restart, private Adobe
call, provider-reference retention in AE, project/preferences change, third-party
plug-in change, merge, release or `main` change was performed.

Fresh live authorization is still required for the private FILE call and retaining
three already-loaded provider references until process exit. Previous install/restart
permission remains consumed. The first live gate remains folder lifecycle only;
`PLUG_Search` and ordinary-effect registration are explicitly outside that run.

## Historical continuation checkpoint — 2026-10-01

This records the state saved at checkpoint `90c257c`; the post-checkpoint section
above is the current continuation state.

[CHAT_HANDOFF_2026-10-01.md](CHAT_HANDOFF_2026-10-01.md) is the restart point for
the next chat. It preserves the exact code/CI identity, historical AE outcomes,
consumed permissions, existing private-input inventory and remaining integration.
This save changes documentation only. Code remains `9ea7bcf57fffee2382c6890459dca89201345395`;
research CI `36824300893` and macOS CI `36824300983` were rechecked successful.
No new tests or live AE operations were run. The no-scan AEGP and live supervisor
are still not connected; registration remains unproven. Documentation uses [skip ci].
The user's Mac checkout and current AE state were not inspected or updated.

## Latest result — U/dvacore checked; provider retention tested on macOS

The supplied U/dvacore archive was independently hashed. Both binaries agree
with its matching before/after statements. Their actual producer/destructor and
storage bodies match the directory adapter's representation for this exact build.
The converter is ASCII-only, not UTF-8; non-ASCII probe paths remain blocked.
The destructor recycles host-allocated storage and has a terminate path, so not
every native failure is catchable. No Adobe binary was loaded or executed.

Added `AE256DirectoryProfile.hpp` with exact received FILE/U/dvacore digests,
and `ResidentDirectorySession.hpp` with a controlled already-loaded-reference
wrapper. Exact code commit: **`9ea7bcf57fffee2382c6890459dca89201345395`**.
It validates providers, retains up to three RTLD_NOLOAD references, then rebinds
under those references. Missing images are refused, never loaded as a fallback.
There is no dlsym, startup replay, plugin scan or automatic AE entrypoint.

The wrapper intentionally keeps acquired references until process exit, including
partial failure; it never unloads a provider. **This changes loader reference
counts and must be included in future explicit host-test approval.** Its boolean
is only a supervisor assertion, not verified consent or a durable claim. The
existing disk journal and fresh host/project guards still have to be connected.

The macOS test uses three OWNED libraries. After the wrapper retains them, the
test closes all original references and successfully runs the directory lifecycle
through the remaining references. Image-list, missing-image, bad-digest,
permission-assertion, environment-override and repeat-attempt checks passed.
This proves the tested owned-provider behavior, not execution of FILE/U/dvacore.

[Exact input identities, static findings, lifetime tradeoff, checks and limits](U_DVACORE_CONTRACT_2026-10-01.md).
U/dvacore implementation availability is no longer the current blocker.

## Checks for exact code 763c6e7

| Check | Result and scope |
|---|---|
| Research CI 36833660016 | PASS, Linux + macOS; unified offline result explicitly says full AE pipeline BLOCKED |
| Full product macOS CI 36833660022 | PASS; Python 243, no-scan gate 11, owned directory 28/28, resource gate 63, resource journal 32, scoped guards 15 |
| No-scan source integration | PRESENT: inert entry, one-shot journal/supervisor, one ZIP, no plug-in scan in this probe path |
| Dedicated no-scan AEGP SDK build | NOT RUN in the cited workflows |
| Real AE folder-object lifecycle | NOT RUN; private FILE/provider-retention authorization still required |
| Ordinary-effect late registration/apply-render | NOT RUN; historical registration FAIL unchanged |
| User Mac checkout / current AE state | NOT OBSERVED in this chat |
| Full static-security audit | NOT RUN again; five historical findings remain open |

Commit `422abba` initially failed macOS automation only because new security tests
used temporary paths whose parents are symlinks on macOS. The code now canonicalizes
only those owned test fixtures; the production no-symlink checks remain strict.
Commit `763c6e7` additionally fixes clean-build parent creation and preserves the
AEGP stop marker in failure reports. No live Adobe evidence is inferred from CI.

## Preserved checks for exact code 9ea7bcf

| Check | Result and scope |
|---|---|
| Received-file integrity and 24 structural assertions | PASS, six named windows / 529 instructions; not runtime tests |
| Actual export parsing and compiled profile hashes | PASS; file-only, Adobe calls=0 |
| Local unified Linux | PASS: 238 collected, 229 PASS/nine platform skips; Node 62 |
| Research CI 36824300893 | PASS on Linux and macOS |
| Downloaded macOS unified report | All 21 stages PASS; Python 238/238, Node 62 and existing scoped guards 15 |
| Owned provider retention and directory lifecycle | PASS on macOS arm64, including calling after original references are closed |
| Full product macOS CI 36824300983 | PASS, all build/sign/package/smoke/archive-verification steps completed |
| Downloaded research reports and source identity | Both outer hashes, all inner entries and five changed source hashes verified |
| Real AE no-scan AEGP/supervisor | NOT CONNECTED / NOT RUN |
| Actual resource registration/apply-render | NOT RUN; historical registration FAIL unchanged |
| Full static-security audit | NOT RUN again; five historical findings remain open |

The Python count remains 238: the new retention scenario extends an existing
test. Nested native cases are not counted again. Local parser ASan/UBSan passed
with empty diagnostics, not a full audit or AE memory proof. The unified local
runner still does not build the product; that separate workflow was checked.
No product ZIP was installed or handed over. Green CI does not clear unreviewed
warnings. Docs use [skip ci]; CI belongs to the exact code commit above.

## Next concrete integration gate

The source connection is complete; the next gate is the exact SDK build plus
preparation/inert verification on the authorized Mac, followed by exactly one live
folder-object run only after fresh authorization for the private FILE call and
provider-reference retention. The live run must still begin from a fresh blank,
clean, idle AE 25.6 host and produce one report ZIP without any plug-in scan.

This chat cannot inspect or update `/Users/os3kov/Documents/AE-Hot-Loader/` or the
running AE process, so local checkout synchronization, SDK build identity, loaded
artifact identity and live baseline remain blocked on access to that Mac. No new
library collection or repeat of the unchanged ordinary plug-in scan is justified.

Before a live call, verify SDK build, inert entry, exact artifact/loaded identity,
fresh blank/clean/idle host state, one owned ASCII directory, and separately
specified authorization including provider-reference retention. Require exact
path roundtrip, single successful release and unchanged PID/project/registry/
module list. Do not treat the authorization flag or stored observations as consent
or a fresh baseline. No automatic retries after uncertain native outcomes.

The subsequent PLUG pass still needs end-of-pass callback and retained-state
review. Do not invoke global-folder helpers, Birth/InitIterator/RequiredPreSearch,
replace callbacks, bypass the cache predicate, clear caches, force notifications,
change the old bool, unload code or repeat the unchanged scan. Previous installation
and one-restart permissions are consumed. New risky actions need separate approval.

## Preserved actual host results

| Gate | Preserved result |
|---|---|
| Scoped embedded late registration | FAIL: 45de0c9 / scoped-0b8c8f122e80 / fixture88019a1a01a7; 785 unchanged effects |
| RSMB startup-registered apply/render | PASS: earlier identified one-frame smoke |
| RSMB late registration | FAIL, retained separately |
| Dynamic fixture application | PASS, earlier add/remove; render NOT RUN |
| Flat-resource failure | FAIL, earlier crash evidence retained |
| Current AE/project/resident identity | NOT OBSERVED; offline files and CI are not a live baseline |

The SDK review did not establish a public ordinary-effect late-registration
procedure; PICA ordinary-effect publication remains unverified, not disproved.
No product loader, installed Agent/shell/panel, third-party plugin, user project,
preferences or main changed. No merge, release, installation, restart or live
Adobe call. Proprietary inputs and raw dumps remain private, outside Git.
