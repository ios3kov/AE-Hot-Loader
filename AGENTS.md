# AE Hot Loader development instructions

Use the [current checkpoint](docs/DEVELOPMENT_STATUS.md) and [active plan](docs/PRODUCTION_PLAN.md) for task order.
For this project, assign architecture and code to Astra 6.3 and independent tests and review to Sol 6.2 when available.
Keep writers on separate files. Freeze one integrated commit before clean builds. Run the affected quick group during edits.
Follow the active plan for full regression, evidence reuse and fallback when a model is unavailable.
Only consult dated research notes for the specific decision or constraint under review.
Preserve all existing safety, evidence and release requirements. Historical next steps do not grant authority.

Start with [AE Development Rules AI_ENTRYPOINT](https://github.com/ios3kov/AE-Development-Rules/blob/04b606845e0f73ab28b9807bb45682eae4d6ce34/AI_ENTRYPOINT.md)
and select the applicable canonical modules before each significant stage.
Adopted on 2026-10-09 at the user's explicit migration request:
AE-Development-Rules **11.1.0**, tag `v11.1.0`, peeled source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`.
Before a significant step, select risk/component/delivery rules and relevant
feature overlays (IPC, diagnostics, testing, distribution). Do not silently
replace this accepted source with the latest main. Older baseline
`b27f45467e0a9152fc82c1072438dfed07f0c36e` remains historical.
Historical FSTR-Line rule identities in dated evidence remain historical.
State the current project
stage before each significant step; do not invent a completion percentage.
Do not treat this short entry point as a replacement for the full rules.

Read `docs/DEVELOPMENT_STATUS.md` and `docs/PRODUCTION_PLAN.md` first. Reports
under `docs/archive/` and the dated baseline status describe historical source,
not current release approval. Preserve historical evidence unchanged.

For each stage: state status and scope; define acceptance and checks; record
baseline; implement the smallest related change; run available regression;
review logs; commit and update status with exact evidence and remaining gates.

Keep work in the agreed research branch. Never force-update a changed branch,
merge to main, publish or install a candidate without the relevant authorization
and gates. Preserve the generic Agent, ordinary discovery, Control Shell and
RSMB research when removing out-of-scope adapter references.

Loaded images, registry presence, effect application and rendering are separate
claims. Node mocks and native syntax checks are not live AE evidence. Do not
label unavailable runtime tests PASS; retain BLOCKED/NOT RUN with the cause.

Do not terminate a user's working AE process, delete preferences/projects or
third-party plug-ins, purge shared state, weaken security settings, or call
unverified private teardown/reinitialization functions. Automate only within
owned/authorized test workspaces.

The user explicitly permits normal quit of owned diagnostic AE sessions without
waiting for manual closure. Verify fresh PID/birth/executable and safe debugger
detach, request ordinary quit, and independently confirm absence before retirement
or another launch. Preserve unknown unsaved work; this is not permission for
force termination, save-discard, unrelated window/project reads or shared changes.

No installable artifact handoff until the mandatory checks pass for the exact
clean, identified candidate. Source commit, Build IDs, final SHA-256, loaded
runtime identity and evidence must be traceable.

For Validation, define pre-handoff safety prerequisites separately from the
intended user-validation question and final release acceptance. A pending
user-validation question does not block an otherwise safe identified test build;
missing mandatory safety checks or actual live-operation authority still block
the affected action. Full Release evaluates all applicable required checks.

Apply the adopted MAC-001 to the macOS distributable: exact artifact integrity,
documented installation, actual host loading and selected-channel evidence.
Unsigned or locally ad-hoc-signed artifacts may qualify after these checks.
Do not require paid accounts, distribution certificates or remote signing/
notarization services. Existing local signing/verification remains part of the
reviewed build profile; its PASS is not install/AE-load PASS. Do not weaken system
security or remove quarantine automatically. Windows distribution is outside
the current Mac-only native research scope; reassess WIN-001 if that scope changes.

For significant multi-block work, TASK-CLOSE-001 requires a requirement/task/
acceptance/check/Evidence mapping and final reconciliation in the existing plan
and checkpoint. FEATURE-SET-001 applies to requested feature-set changes;
preserve retained obligations. CLEANUP-001 requires an ownership-aware cleanup
assessment; unknown materials and historical evidence stay in place.

## Historical research notes through 2026-10-12

Latest installed-client review — 2026-10-12: [Exact swap-client failure/output accounting](docs/C1_SWAP_CLIENT_ACCOUNTING_2026-10-12.md). Complete arm64/arm64e client plus five local helpers inspected, UUID/raw-byte/hash pins retained. Transport-error returns hide the local reply buffer; checker errors attempt destruction without public per-right cleanup receipts. Caller count is not a capacity input; successful copies can contain 32 entries, and installed bodies have no reachable MIG_ARRAY_TOO_LARGE. STOP_NATIVE_SWAP_REPLY_ACCOUNTING_UNESTABLISHED; no native provider changes, no leak/denial claim. 142 current and 133 historical pins unchanged; Python preparation syntax/scoped scanner PASS only. Runtime binding NOT_OBSERVED, generated-source correspondence NOT_ESTABLISHED. Native Mach/AE NOT_RUN, no authority consumed, A02 PROPOSED_NOT_ADOPTED, A01 unchanged, AE_allowed=false, C1/DP07 PARTIAL, C2/DP08 NOT_RUN. SC01–SC06 reconciled in checkpoint/index. Next distinct offline caller-owned retained RPC-envelope contract; no native trial or kernel expansion. Earlier milestones remain historical.

Latest endpoint implementation — 2026-10-12: [Move-only endpoint setup and retained registration journal](docs/C1_ENDPOINT_SETUP_SESSION_2026-10-12.md). Removed copied EndpointContribution constructor flags; one private EndpointGrant handoff, separate registration/saved-handler contributions, worker borrow through actual join, and rooted private-destruction session preserve unresolved history/dependencies on handle loss. 31 new + 51 migrated cases in plain/ASan+UBSan/TSan, 52 unchanged C++ regressions: 298 executions PASS; 19 offline ledger methods PASS. 133 historical hashes verified, 129 current unchanged, four explicit source migrations retain old bytes. Native policies remain false; all native Mach/task/AE NOT_RUN, no authority consumed, A02 PROPOSED_NOT_ADOPTED, A01 unchanged, AE_allowed=false. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next bounded concrete native provider/output and R2/R3 contract review; no native activation, kernel survey or generic acquisition retry. Earlier milestones below remain historical.

Latest endpoint contract — 2026-10-12: [R2 endpoint owner and A02 decision packet](docs/C1_R2_ENDPOINT_CONTRACT_2026-10-12.md). Actual owner accepts pre-existing copyable contribution flags; no native factory/route history exists in this family. Six permitted uses and explicit actor/distribution/terminal boundaries specified; historical inherited-port rendezvous is not applicable. Decoder retains audit only, no security-token receipt or sample acceptance path. A02-EP-1 PROPOSED_NOT_ADOPTED, A01 unchanged; 130 prior hashes preserved. Contract preparation PASS only, STOP_R2_DEFAULT_EXCEPTION_PRODUCER_EXCLUSION_UNKNOWN; native/AE NOT_RUN, no authority consumed, AE_allowed=false. Next inert setup/history/transfer adapter with partial-error accounting; no native trial or kernel survey. Earlier milestones remain historical.

Latest R2 file-only review — 2026-10-12: [Kernel trailer and DEFAULT subject pairing](docs/C1_R2_EXCEPTION_ORIGIN_2026-10-12.md). Named local SDK kernel-token initializers and 52-byte audit trailer syntax verified; pinned published sender split and DEFAULT thread/owning-task pairing inspected. Kernel-pattern is not exception specificity; exact installed generated sender/applicability remain UNKNOWN. 127 protected hashes unchanged. STOP_R2_KERNEL_EXCEPTION_ORIGIN_UNESTABLISHED; no authenticator/native provider change, A02 PROPOSED_NOT_ADOPTED; A01 unchanged. Native Mach/AE NOT_RUN, no authority consumed, AE_allowed=false. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete endpoint capability/registration history; no token fixture, kernel survey or acquisition retry. Earlier milestones remain historical.

Latest R1 failure preparation — 2026-10-12: [One-call receive and concrete terminal-failure transition](docs/C1_ONE_CALL_RECEIVE_FAILURE_2026-10-12.md). Separate OneCallReceiveSession forces max_attempts=1, retires capture on failure before one original-task termination reservation, never uses imported message names for termination, and never accepts a structural candidate as a sample. 23 scenarios in plain/ASan+UBSan/TSan PASS (69 executions); 80 unchanged C++ regressions and 19 offline ledger methods PASS; 121 protected hashes unchanged. R1 behavior PASS injected only; native R1 NOT_ADMITTED, R2 origin/subject and R3 endpoint scope UNKNOWN. Native provider remains literal false; Mach/AE NOT_RUN, no live authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete endpoint capability history and attribution procedure with explicit prospective failure scope; no repeated generic/kernel/acquisition tests. Earlier milestones below remain historical.

Latest single-envelope preparation — 2026-10-12: [Receive outcome, rights ledger and private outer session](docs/C1_SINGLE_ENVELOPE_OWNER_2026-10-12.md). Separate receiver retains one fixed buffer/worker and each imported contribution; late/partial imports survive refusal, unknown layout or cleanup freezes all remaining rights. TerminalEnvelopeSession hides task/envelope disposal until collector quiescence, conditional cessation and explicit sender/endpoint scope. 28 scenarios in plain/ASan+UBSan/TSan PASS (84 executions), 52 unchanged C++ regressions and 19 offline ledger methods PASS; 113 protected pins and historical snapshot unchanged. Scanner covers Python only; C++ separately reviewed/tested. Real provider literal false, native receive/cleanup/task/child/AE NOT_RUN, no authority consumed. STOP_AT_NATIVE_RECEIVE_OWNERSHIP_AND_FAILURE_DISPOSITION; A01 remains an injected/adopted assumption. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete receive/error/sender/endpoint scope and original-child native integration; no broad kernel or repeated generic tests. Earlier milestones below remain historical.

Latest conditional preparation — 2026-10-12: [Retained terminal adapter and A01 adoption](docs/C1_CONDITIONAL_TERMINAL_ADAPTER_2026-10-12.md). User adopted A01 (same original AE image/task through exact terminal child wait) as an explicit assumption for one conditional experiment preparation. It is not a proven host invariant or AE launch admission. Separate retained raw-call adapter passes one known contribution to TerminalSessionOwner without early release; actual joins and conditional cessation remain outer-owner duties.18 scenarios in plain/ASan+UBSan/TSan PASS (54 executions),34 unchanged owner regressions PASS,105 protected pins and historical snapshot unchanged; scanner supported scope excludes C++. Private native provider permanently unadmitted; native Mach/real-child/IPC/AE NOT_RUN, no live authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next concrete receiver/envelope ownership and durable original-child driver; routing/patch/cache/other-thread gates remain mandatory. Entries below describe earlier milestones: DESIGN_ONLY_NOT_ADOPTED is superseded only for A01 adoption, not for live admission; do not repeat gate/kernel/acquisition trials or enable old providers.

Latest finite gate decision —2026-10-12: [Execution cessation and gate scope](docs/C1_CESSATION_GATE_DECISION_2026-10-12.md). Current callback RELEASE gate has no established process-wide same-task/no-exec contract: STOP_AT_PROCESS_WIDE_NO_EXEC_PREMISE; no further gate-only tests. Latest TerminalSessionOwner now derives target_execution_ceased from exact terminal child wait plus explicit full-interval evidence, with an owned contribution and no disposal; interval loss invalidates the inference.34 injected cases per plain/ASan+UBSan/TSan build PASS (102 executions),17 original cases/19 offline methods PASS,99 pins and historical source snapshots unchanged; nine-blocker preflight unchanged. This supersedes the latest component's misnamed task-death gate only; older ledgers/receipts are historical. Conditional one-episode Mach terminal-reader proposal is DESIGN_ONLY_NOT_ADOPTED, not live admission. Native process/IPC/AE NOT_RUN, no authority consumed. C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next resolve explicit A01 adoption and concrete remaining native gates; do not infer continuity from callback/PID equality or repeat an acquisition/gate trial.

Latest retained-owner implementation —2026-10-12: [TerminalSessionOwner](docs/C1_TERMINAL_SESSION_OWNER_2026-10-12.md). Separate contribution transfer and actual acquisition join with zero release; pending object-bound termination does not block exact-child wait.30 injected cases in plain/ASan+UBSan/TSan PASS;17 original cases and19 offline ledger methods PASS;91 protected pins and nine-blocker preflight unchanged. Inert adapter only, no Mach/real-child/AE operation or collector integration. safe_to_destroy is an outer-supervisor obligation; UNKNOWN mock records are not proof of durable native retention. First remaining facts: applicable retained task-child interval, specific death evidence and concrete durable adapter/driver. Do not enable old provider, repeat an AE acquisition trial or connect collector based on these tests. C1/DP07 PARTIAL, C2/DP08 NOT_RUN; no authority consumed.

Latest terminal-only preparation —2026-10-12: [Separate terminal disposition](docs/C1_TERMINAL_DISPOSITION_2026-10-12.md). Offline causal ledger separates termination result, exact original-child terminal wait, same-task death, worker joins and per-contribution disposal.19 unittest methods and arm64 SDK API syntax PASS;87 preserved pins and original nine-blocker preflight unchanged. Late imports accounted; reply output aliases one contribution; type-specific receive removal avoids destroy-all/coalesced-name double cleanup. Older acquisition owner releases too early; older wait gate requires prior release; do not connect them or enable NativeTaskControl. This new terminal candidate is BLOCKED_BEFORE_MUTATION; normal continuation remains STOP. Native transaction/AE NOT_RUN, no new authorization consumed. Next concrete retained-binding/termination/receive ownership adapter review, then independent patch exposure/cache gates; no generic trial or old approval reuse. C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

Latest direct-collector review —2026-10-12: [Mach routing/message protocol](docs/C1_MACH_COLLECTOR_PROTOCOL_2026-10-12.md). External exact-thread candidate selected; local SDK/MIG default+audit generation, dispatcher imports and34 synthetic cases across plain/ASan+UBSan PASS after own packed-code alignment repair. Full52-byte audit trailer and owned-buffer bounds required; generated dispatch builds but does not send reply, callback does not receive reply port. 85 protected pins unchanged; original preflight still nine blockers. STOP_BEFORE_ROUTE_MUTATION: no concrete routing exclusivity/restoration interval, unexpected-message closure, remote patch/cache or other-thread disposition. No actual receiver/acquisition/route/patch/register read/AE run or new authority consumption. C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Next needs a concrete routing/closure contract, not another generic fixture or RSP retry.

Latest acquisition-only block —2026-10-12: [Original-child candidate and actual late-return trial](docs/C1_ORIGINAL_CHILD_ACQUISITION_2026-10-12.md). Separate identity/worker/veneer preserve older image-bound gates.51 injected checks+63 regressions in three builds PASS;79 prior pins unchanged. Exact combined supervisor signed/strictly verified/self-entitlement true. One blank/exclusive original-child AE trial: supervisor94685, AE94693; same-caller CDHash and direct parent/birth checked. task_for_pid returned success/name4099 after fixed120s deadline; pid_for_task correctly skipped, one deallocate returned0; actual join, normal UI quit, exact child raw status0 and supervisor exit0/independent absence PASS. Authorization UI details UNKNOWN; no continuous image/task claim. Trial authorization consumed; older offline unconsumed fields are not another permission. No debugger, task control, target-memory read, observer/D-C or bridge. Observer's nine preflight blockers unchanged; C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Next separate observer capability review; do not repeat acquisition-only trials without a new concrete need and authorization. Earlier NOT_RUN/acquisition-review-next summaries below are historical for this completed narrow block.


Latest native control block: [SessionChild adapter](docs/C1_NATIVE_SESSION_CHILD_2026-10-12.md). Wait authority separated from acquisition eligibility; actual cooperative direct-spawn child integrated into retained owner with incremental handshake and exact nonblocking terminal wait.18 native cases and54 integration regressions PASS in three builds;15 actual children reaped, parent/child diagnostics empty.72 anchors preserved; only SessionOwner/mock intentionally changed. ControlBound never grants image continuity or creates acquisition worker; real provider remains immutable-false. No task/Mach cleanup/dialog/AE/debugger, nine preflight blockers unchanged, episode unconsumed. Next exact caller/acquisition variant review within accepted authorization scope, not more generic fixtures. C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Earlier missing-control-adapter milestones are historical; AE binding remains open.

Latest scoped integration: [Persistent session owner](docs/C1_SESSION_OWNER_INTEGRATION_2026-10-11.md). Separate retained acquisition/I/O/child scope, irreversible retirement, fixed queue, owned control pipes and private final-wait gate implemented.18 cases in three builds PASS, diagnostics empty;62 prior pins unchanged. Persistent driver and real pipes/files exercised with injected task/child records. Actual SessionChild lifecycle adapter is still absent/unadmitted; real provider remains acquisition-inert. No task/dialog/native-child fixture/AE/debugger run; nine preflight blockers unchanged, episode unconsumed. Next actual exclusive child adapter and exact caller/service review; do not repeat generic fixtures or infer AE admission. C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Earlier integration-next statements below are historical.

Latest scoped preparation: [Real pending adapter/clock/journal](docs/C1_REAL_PENDING_PREPARATION_2026-10-11.md). Indefinite pending retention accepted for one diagnostic episode; only the previous unadopted-retention boundary is superseded. Separate ownership-checked adapter, continuous deadline and diagnostic journal prepared;45 injected-API behavior cases and3024 independent numeric comparisons PASS on three builds. Actual clock and new signed helper self-entitlement checked;47 old pins and nine preflight blockers unchanged. Real provider remains permanently acquisition-unadmitted. No task call, real right cleanup, dialog, child fixture, AE/debugger or approval consumption. Next durable supervisor/child/wait integration and exact acquisition admission; do not repeat generic fixtures. C1/DP07 PARTIAL; C2/DP08 NOT_RUN.

Latest owned control block: [Native child lifecycle](docs/C1_NATIVE_CHILD_LIFECYCLE_2026-10-11.md). Eight scenarios in three builds PASS;21 control children reaped after accounting/join,24 supervisors exit0. Real processes, injected acquisition/disposal/clock only. Both diagnostics retained,39 protected pins unchanged and nine original blockers remain. Do not repeat fixtures, infer task eligibility/cancellation or enable AE; next real pending supervisor/child retention and late-right policy. C1/DP07 PARTIAL; native/task/dialog/AE NOT_RUN, episode/profile unchanged.

Latest offline implementation: [Pending acquisition owner](docs/C1_PENDING_ACQUISITION_OWNER_2026-10-11.md). Separate worker/late cleanup, irreversible expiry and accounting/join/reap prerequisite;21 scenarios plus ASan/UBSan/TSan,26 legacy native and42 Python regressions PASS. Original core/caller and operational files unchanged. Durable native supervisor/child lifecycle and pending failure policy still open; no task/dialog/AE run. Do not destroy a pending owner, infer bounded shutdown or enable the adapter from these tests. C1/DP07 PARTIAL, episode/profile unchanged.

See [current owned resource transport and reconciliation](docs/C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md#owned-resource-debugger-transport--2026-10-10).
Latest preparation: [Separate signed caller](docs/C1_SIGNED_CALLER_PREPARATION_2026-10-11.md). User's “делай” accepts standard system interaction for a future applicable acquisition path; no repeated approval for that scope. Fresh local ad-hoc/runtime helper cs.debugger=true strictly verifies and returns Boolean true through public self-task API; absent/false controls, six signing-scope tests and ten CLI refusals PASS. Eligibility remains UNKNOWN; no task/dialog/AE run, existing native adapter/eight protected artifacts unchanged. Next direct-child/pending-dialog/deadline/reference lifecycle, not no-dialog cache proof or another unchanged generic trial. Profile/runtime/episode unchanged; C1/DP07 PARTIAL.
Latest source plan: [Caller/service contract](docs/C1_AUTHORIZATION_SERVICE_PLAN_2026-10-11.md). Installed taskgated documents system.privilege.taskport; no Authorization Services-to-task_for_pid no-dialog handoff established. Apple staff's ad-hoc target policy context is not an exact caller grant; empty target entitlements are not denial. Separate signing/dialog variants design only; ACQUISITION_NOT_ADMITTED, no runtime/profile/approval change. Reopen on concrete applicable caller/service contract, not another generic trial.
Latest decision: [Caller eligibility finite stop](docs/C1_CALLER_ELIGIBILITY_STOP_2026-10-11.md). ACQUISITION_NOT_ADMITTED on unchanged caller/target; fresh selected AE signature query also returned no entitlement payload. Own-caller entitlement/admin authorization is a proposed scope change, not an established target route or permission. Native candidate/eight protected artifacts unchanged; no task/signing/runtime/security action. Do not repeat generic trials or promise authorization fixes target eligibility.
Latest implementation: [Native task-control preparation](docs/C1_NATIVE_TASK_CONTROL_PREPARATION_2026-10-11.md). Separate C++17 core, permanently unadmitted Mach adapter and inert arm64 executable built/pinned;26 native tests plus sanitizers, five CLI refusals and37 prior regressions PASS. Actual acquisition eligibility/service/direct-child/final-reap gates remain open; no task call or AE/debugger run. Eight protected files/preflight/profile unchanged; AE_allowed=false, episode unconsumed, DP07 PARTIAL. Do not treat this artifact as a live launcher or enable it by a profile label.
Latest design block: [Task-control acquisition contract](docs/C1_TASK_CONTROL_CONTRACT_2026-10-11.md). Candidate direct supervisor acquisition before attach; eight task/wait/resource obligations. CLOSURE_UNKNOWN already represented; no new blanket failure approval. Actual caller binary/eligibility/binding absent, ACQUISITION_NOT_ADMITTED; topology STOP and prior retention STOP unchanged; no executable/runtime/authority change.
Latest review: [Selected wait correction and finite closure](docs/C1_SELECTED_WAIT_HANDBACK_2026-10-11.md#review-correction-and-finite-closure--2026-10-11). Actual shift10/sourcebit11 corrected; raw bytes/local bypass unchanged. STOP_NO_NEW_SPANNING_RETENTION_EDGE; candidate task-control-right/terminal-evidence contract NOT_ADMITTED; no executable/runtime/authority change.
Latest bounded block: [Selected wait hand-back](docs/C1_SELECTED_WAIT_HANDBACK_2026-10-11.md). Three new ranges/4184 bytes,109 annotations: conditional saved-PID lookup/reparent and local cleanup bypass. STOP_BEFORE_CONTINUOUS_CHILD_RETENTION; original-parent generation/final-reap exclusivity UNKNOWN. Controller/ECHILD/profile and runtime refusal unchanged; no runtime or authority consumption.
Previous bounded block: [Installed attach relationship update](docs/C1_INSTALLED_ATTACH_ROUTE_2026-10-11.md). Exact symbol/fixup/table route and conditional request14 parent/list update attributed; eight ranges/8308 bytes. STOP_BEFORE_CONTINUOUS_CHILD_RETENTION; saved parent PID is not a lifetime guarantee. Controller/ECHILD/profile and runtime refusal unchanged; no runtime or authority consumption.
Previous bounded block: [Original-parent retention and final-wait frontier](docs/C1_ORIGINAL_PARENT_HANDBACK_2026-10-11.md). Preferred kqueue/fallback waitpid consumers and historical backend-role messages attributed; three new/1256-byte ranges. Installed original-parent retention contract UNKNOWN; stop at first kernel attribution gap. Controller/ECHILD/admission unchanged, no runtime or authority consumption.
Previous bounded block: [Offline disposable supervisor core](docs/C1_DISPOSABLE_CONTROLLER_2026-10-11.md). Immutable per-role ledger and separate RELEASE/Continue/disposition, 32 controller tests plus five preparation regressions. DP07 PARTIAL: real adapters/topology and clock/capture integration absent; STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY, no AE/debugger run or authority consumption.
Previous bounded block: [Practical disposable reader profile v2](docs/C1_DISPOSABLE_PROFILE_V2_2026-10-11.md). Reviewable role-based service/conditional-receipt delta, not adopted; next dedicated launcher preparation is offline only. Existing executable preflight remains refusing; no runtime or authority consumption.
Previous bounded block: [Registration refusal decision](docs/C1_REGISTRATION_REFUSAL_2026-10-11.md). Conditional pre-update error and skipped-action success boundaries; pending-state effects attributed; failure/closure admission remains STOP; no implementation/runtime.
Previous bounded block: [Self-process continuity decision](docs/C1_SELF_PROCESS_CONTINUITY_DECISION_2026-10-11.md). Consultation claims reported, not newly byte-verified; guaranteed-success proof stopped; mechanism denial not established; no runtime or profile change.
Previous bounded block: [Callback ABI and target frontier](docs/C1_CALLBACK_ABI_TARGET_FRONTIER_2026-10-11.md). Mask-to-index/behavior dataflow and two scalar-pass cases attributed; fresh context reaches validated identity lookup; actual AE result/ownership unknown; finite file-only stop, no runtime.
Previous bounded block: [Preboot policy providers](docs/C1_PREBOOT_POLICY_PROVIDERS_2026-10-11.md). Arm64e collection/embedded kernel UUID, concrete registration arguments and conditional file callback targets attributed; registered set/AE input decisions unknown; no implementation or runtime.
Previous bounded block: [Policy-table publication roots](docs/C1_POLICY_TABLE_ROOTS_2026-10-11.md). AMFI/MAC stores attributed; then-checked collections are x86_64 and rejected; no implementation or runtime.
Previous bounded block: [Installed exception-registration route](docs/C1_INSTALLED_EXCEPTION_POLICY_2026-10-11.md). MIG3615 file route attributed; policy callbacks/inputs unresolved; no implementation or runtime.
Previous bounded block: [Sole-owner Mach exception feasibility](docs/C1_MACH_SOLE_OWNER_FEASIBILITY_2026-10-11.md). API-level self-thread route only; rights/delivery/reply/closure gates open; no implementation or runtime.
Previous bounded block: [Stopped publication to register read](docs/C1_RSP_PUBLICATION_READ_2026-10-11.md). Single-client/all-stop profile STOP; notification is not a capture guard; no runtime launch.
Previous bounded block: [Pending exception and NEON cache](docs/C1_PENDING_EXCEPTION_NEON_2026-10-11.md). Selected exception/cache serialization UNKNOWN; finite STOP, no runtime launch.
Previous bounded block: [Builder reserve summary](docs/C1_BUILDER_RESERVE_2026-10-11.md). Local reserve frontier conditionally resolved; stop freshness/service admission remain blocked.
Previous bounded block: [Builder failure/unwind delta](docs/C1_BUILDER_FAILURE_DELTA_2026-10-11.md). Mandatory helper subsequently reviewed in the bounded reserve continuation.
Previous bounded block: [Installed Dyld method scope](docs/C1_DYLD_METHOD_SCOPE_2026-10-11.md). Concrete suspend/resume fallback identified; service admission remains blocked.
Previous bounded block: [Installed provider and raw patch review](docs/C1_RSP_PROVIDER_PATCH_2026-10-11.md). File-only findings; runtime remains unadmitted.
Previous bounded block: [RSP service-profile review](docs/C1_RSP_SERVICE_PROFILE_2026-10-11.md). Proposed allowance only; no runtime admission.
Previous bounded block: [Minimal RSP feasibility decision](docs/C1_MINIMAL_RSP_DECISION_2026-10-11.md).
Previous bounded block: [Disposable preparation and service stop](docs/C1_DISPOSABLE_PREPARATION_2026-10-11.md).
Previous bounded block: [RELEASE candidate and fresh ancestry](docs/C1_RELEASE_CANDIDATE_2026-10-11.md).
Previous bounded block: [Independent RELEASE implementation](docs/C1_INDEPENDENT_RELEASE_2026-10-11.md). One-session failure disposition approved; no AE technical admission.
Previous bounded block: [Disposable-session proposal](docs/C1_DISPOSABLE_SESSION_PROPOSAL_2026-10-11.md) — preparation only; no new runtime authority.
Previous bounded block: [Exact debugserver preservation decision](docs/C1_DEBUGSERVER_PRESERVATION_2026-10-11.md).
Previous bounded block: [Async READY attach decision](docs/C1_ASYNC_READY_ATTACH_2026-10-11.md).
Previous bounded block: [Finite READY attach decision](docs/C1_READY_ATTACH_DECISION_2026-10-11.md).
Previous bounded block: [Installed LLDB diagnostics and alternate attach candidate](docs/C1_LLDB_DIAGNOSTICS_2026-10-11.md).
Previous bounded block: [Corrected event and restoration integration](docs/C1_EVENT_RESTORATION_2026-10-11.md).
Previous bounded block: [Genuine controller integration](docs/C1_TERMINAL_INTEGRATION_2026-10-11.md).
Previous bounded block: [Terminal controller implementation](docs/C1_TERMINAL_CONTROLLER_2026-10-11.md).
Previous bounded block: [AE software observer preparation](docs/C1_AE_SW_PREPARATION_2026-10-11.md).
Previous bounded block: [Owned terminal software observation](docs/C1_OWNED_SW_TERMINAL_2026-10-11.md).
Previous bounded block: [Software backend and candidate profile](docs/C1_SW_BACKEND_PROFILE_2026-10-11.md).
Previous bounded block: [Exact debugger path stop decision](docs/C1_DEBUGGER_PATH_STOP_2026-10-11.md).
Previous bounded block: [Reader observer activation decision](docs/C1_ACTIVATION_DECISION_2026-10-11.md).
Previous bounded block: [Owned Invoke gate](docs/C1_INVOKE_GATE_2026-10-11.md).
Previous bounded block: [Reader-load reference manifest](docs/C1_READER_LOAD_MANIFEST_2026-10-11.md).
Previous bounded block: [Vector-owner bridge feasibility](docs/C1_VECTOR_BRIDGE_FEASIBILITY_2026-10-11.md).
Previous bounded block: [Selected nonempty-slot dataflow](docs/C1_NONEMPTY_SLOT_DATAFLOW_2026-10-11.md).
Previous bounded block: [Selected own marker Match](docs/C1_SELECTED_MARKER_MATCH_2026-10-10.md).
Previous bounded block: [Opt-in Match PRE/POST integration](docs/C1_MATCH_SNAPSHOT_INTEGRATION_2026-10-10.md).
Previous bounded block: [Exact Match manifest review](docs/C1_MATCH_MANIFEST_REVIEW_2026-10-10.md).
Previous bounded block: [Bounded Match snapshot preparation](docs/C1_MATCH_SNAPSHOT_PREPARATION_2026-10-10.md).
Previous bounded block: [Exact Match import slot](docs/C1_MATCH_IMPORT_SLOT_2026-10-10.md).
Previous bounded block: [Selected Match control-flow frontier](docs/C1_MATCH_CONTROL_FLOW_2026-10-10.md).
Previous bounded block: [Bounded provider lease](docs/C1_PROVIDER_LEASE_2026-10-10.md).
Previous bounded block: [Strict Match decoder and actual receipt](docs/C1_RECORDED_MATCH_LIVE_2026-10-10.md).
Previous [Captured typed Match receipt](docs/C1_RECORDED_MATCH_2026-10-10.md).
Previous [Historical suite attribution reuse](docs/C1_SUITE_ATTRIBUTION_REUSE_2026-10-10.md).
Previous [Selected SDK callback scope and stop decision](docs/C1_CALLBACK_SCOPE_DECISION_2026-10-10.md).
Previous [Natural owner overlap frontier](docs/C1_OWNER_OVERLAP_FRONTIER_2026-10-10.md).
Previous [Writer input to indexed reader](docs/C1_WRITER_READER_CAPTURE_2026-10-10.md).
Previous [Enclosing construction capture preparation](docs/C1_ENCLOSING_CAPTURE_SPEC_2026-10-10.md).
Previous [Distinct sites and pinned outer continuation](docs/C1_PINNED_OUTER_CONTROL_2026-10-10.md).
Previous [Owned two-slot retargeting control](docs/C1_RETARGET_CONTROL_2026-10-10.md).
Previous [Finite construction capture windows](docs/C1_NUMERIC_CAPTURE_WINDOWS_2026-10-10.md).
Previous [Writer-input construction candidates](docs/C1_INPUT_OWNER_CONSTRUCTION_2026-10-10.md).
Previous [Vector-owner lifetime frontier](docs/C1_VECTOR_OWNER_LIFETIME_2026-10-10.md).
Previous [Conditional normal completion bridge](docs/C1_NORMAL_COMPLETION_BRIDGE_2026-10-10.md).
Previous [Cached pthread targets and footprint](docs/C1_PTHREAD_FOOTPRINT_2026-10-10.md).
Previous [Installed cache unlock backend](docs/C1_UNLOCK_CACHE_BACKEND_2026-10-10.md).
Previous [Null-preservation footprint ledger](docs/C1_NULL_PRESERVATION_2026-10-10.md).
Previous [Lookup owner and empty release](docs/C1_LOOKUP_OWNER_CLEANUP_2026-10-10.md).
Previous [Conditional allocator failure route](docs/C1_ALLOCATOR_FAILURE_WITNESS_2026-10-10.md).
Previous [First post-insertion exception edge](docs/C1_PUBLICATION_FAILURE_EDGE_2026-10-10.md).
Previous [Mach rendezvous closure](docs/C1_MACH_RENDEZVOUS_2026-10-10.md).
Historical [Advertised registers and self read capability](docs/C1_REGISTER_CAPABILITY_2026-10-10.md).
[Owned eager restoration](docs/C1_EAGER_RESTORATION_2026-10-10.md).
[Standalone single-owner control](docs/C1_STANDALONE_CONTROL_2026-10-10.md) remains its default-mode baseline.
[Installed debugserver operation journal](docs/C1_DEBUGSERVER_HW_LOG_2026-10-10.md) retains earlier crash evidence.
[Owned hardware instruction windows](docs/C1_SCALAR_STEP_2026-10-10.md) remains historical.
[Minimal scalar handoff](docs/C1_SCALAR_HANDOFF_2026-10-10.md) retains its file-only findings.
[Module/provider binding](docs/C1_MODULE_BINDING_2026-10-10.md) retains its exact findings.
[Natural Carbon candidate survey](docs/C1_CARBON_DISCOVERY_2026-10-10.md) remains the preserved fallback.
Previous [FSRef initializer and cross-exec identity](docs/C1_FSREF_INITIALIZER_2026-10-10.md) remains historical; raw IPC source selection is blocked.
Previous v11.0.1 and v11.0.0 adoptions remain historical.
Previous v8.0.0 adoption and Evidence remain historical and unchanged.
Latest bounded continuation: see docs/C1_RESTORE_CONTINUE_2026-10-11.md. One owned
run reached normal return/next callback/zero exit but overall closure REFUSED.
Absence-first closure repair is offline PASS, corrected runtime NOT RUN. Preserve
original failure and historical terminal evidence. No AE continuation/quit contract
is established by cooperative fixture callbacks; do not integrate its gate yet.

Current prospective normal-continuation contract: docs/research/ae_idle_completion_contract.json.
Owned full closure PASS; whole-callback protocol native tests PASS, AE integration
and fresh final no-call epilogue NOT BUILT. AE runtime remains unadmitted.
