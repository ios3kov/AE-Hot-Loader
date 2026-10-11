# C1: AE launcher/service envelope specification — 2026-10-11

Baseline28704e5, research/ordinary-plugin-discovery; prior uncommitted Astra-reconciliation
changes preserved and included. Rules11.1.0 remain04b606845e0f73ab28b9807bb45682eae4d6ce34.
Context-discipline and production-engineering native review applied. Scope: source-bound
specification and evidence comparison only. No AE launch/attach, plugin installation,
new fixture run, private call, process signal, push/merge/release.

## Requirements and inspected results

| ID | Acceptance | Result |
|---|---|---|
| LE01 | Exact host/runtime/candidate identity, configuration distinction | PASS file identities checked; configured candidate still absent |
| LE02 | Explicit startup, RELEASE and post-capture transitions | PASS specification3 distinct controller Continues; backend resumes separate UNRESOLVED |
| LE03 | Collector and backend access distinct, counts/phases recorded | PASS specification264 capture vs480 planned anchor/frame full-path bytes; other access separate |
| LE04 | Reuse actual journals; classify required/prohibited/unresolved operations | PASS bounded source/log inventory; no blanket AE admission |
| LE05 | Attached normal-quit/exit order and refusal | PASS specification; actual mechanism/AE evidence NOT_RUN |
| LE06 | Preserve debugger/session ownership on live-target refusal | PASS specified owner/receipt/channel; actual controllable handoff NOT_IMPLEMENTED |
| LE07 | Future evidence placed at correct phases | PASS specification; required unresolved operations keep AE_allowed=false |
| LE08 | Separate final review, pins and plan reconcile | PASS offline checks described below; runtime admission BLOCKED |

[Machine-readable episode/service specification](research/ae_launcher_service_envelope.json)
is the scoped artifact. It authorizes no execution. The prior inert build is kept as
preparation evidence, not automatically a configured artifact.

## Checked identity and source evidence

AE file:25.6.0.101, bundle com.adobe.AfterEffects.application, executable SHA
464ad678ca19ba78478e2989c42f42bea3fd95e51c9180c1556c53c973457df6,
UUID36ed044c-8d84-3147-ad00-78b62bbc5732. These are file checks, not a running-process
identity. Exact Python/LLDB/debugserver files still match retained runtime.json in
continue-integration-v8drnar8. That earlier actual target was arm64, backend arm64e;
the new AE episode would need its own executed-slice evidence.

Sources inspected: continuing_worker/adapter/lifecycle, terminal_controller/SBAdapter,
startup calibration runner, TerminalReaderGate, guarded observer. Their digests,
retained log/result digests and candidate manifest pin are recorded in the specification.
Generic startup runner explicitly refuses terminal_reader at run.py315; it is not
modified or bypassed. Existing NaturalExitClosure explicitly accepts only fixture
executable aehl-sw-continue. ContinuingAdapter expects fixture stdout and natural
self-exit; none of those are an AE completion/quit adapter.

## Concrete gaps exposed

Retained remote journal has13 Z0 and11 z0 occurrences,9 c and5 vCont;s. These are
packet occurrences, not9 controller API calls or a complete effect footprint. Owned
worker explicitly requests startup Continue, READY-release Continue and post-capture
Continue; backend contributes internal transitions. Packet categories also include
image/dyld/shared-cache/thread/region reads and MultiMemRead/x. QSetDetachOnError:0
was sent, but transport-crash or destructor safety is not proved by that setting.
The log shows selected protection/write cycles, including an initial protection
failure and alternate successful protection, then restoration. A4-byte write is
not a4-byte VM-protection footprint. Cache/service internal effects need their
applicable receipt/implementation evidence, not a generic packet-count inference.

This prevents the claim that one software site and one Continue describe the whole
backend lifecycle. The finite remaining slice is: identify roles/addresses/phases of
required internal breakpoints, service reads and internal resumes for the proposed AE
launch. Do not audit every debugger function. Until that concrete path is admitted,
service-envelope status remains UNRESOLVED and attempt BLOCKED.

## Three controller transitions and one quit action

T0: consumed exec-entry stop→one startup Continue→selected READY SIGSTOP, within
proposed180s/256-event startup bounds. Backend startup stops/steps must be accounted
separately. Any unclassified public stop refuses; no blind resume loop.

T1: genuine selected READY→identity/anchor/binding/activation checks→one explicit
Continue toward FLT4c00. TerminalReaderGate publishes its immutable local anchor,
raises SIGSTOP and on return rechecks context/thread/deadline/allowed state before
calling the typed SDK pointer. Its compiled30s gate starts before READY journal and
raise, not at observer attach. Guarded selection cap40s is independently fixed.

T2: accepted attributed q0/ancestry capture→completed raw restoration/protection/cache
proof→unchanged StopID/PC/register context→one explicit post-capture Continue.
Paired Match status0, cleanup and later natural same-hook Idle must arrive with the
selected call/episode, without sticky failure/reentry. Compiled return-cleanup10s and
later-Idle10s phases start once, never renew after debugger stops.

T3: fresh exclusive owned-session/clean blank-project proof after Idle→external normal
Quit while attached→matching exit event and independent target absence→backend
closure with repaired identity/ESRCH race. No additional quit-time Continue authority.
Proposed quit15s/backend-close5s budgets require actual procedure verification.
A save dialog, unexpected stop, foreign PID/project, missing exit or failed absence
means refusal/preservation, not force-close or automatic detach.

## Access accounting

One capture: frozen anchor72 +12 saved-frame records of16 bytes =264 bytes. Proposed
full successful adapter path: initial anchor sample plus two READY rechecks plus
capture reread =4x72;12 frame reads add192, giving480 requested data bytes. No retries
or extra refusal-path frame reads. Frame addresses derive only after validating the
capture anchor and checked SP arithmetic/lifetime premises. Readability is not ancestry.

The two allowed scalar/q0 sets (capture and pre-T2 unchanged-context check), bounded
protocol files, loaded-code/binding prevalidation and producer PRE/POST self-snapshot
access are separate. Exact loaded-code/binding request counts remain UNRESOLVED.
LLDB register caching can trigger service operations outside collector calls; that
traffic belongs to its own envelope. Old8-frame/200-byte profile is rejected.

## Failure handoff specification

Existing continuing_worker preserves the owned debugger with an unbounded sleep when
closure fails. This retains objects but supplies no acknowledged controllable handoff;
do not transplant it into AE or present it as a supervisory mechanism.

Required owner: a supervised collector retaining SBDebugger/SBProcess/listener/backend.
Before launch it must expose a private session-bound command/status channel with
bounded records. On refusal it writes exact collector/target/backend PID,birth,
executable; last state/StopID/PC/thread; trap installed/restored/unknown; valid sample
status separately from episode; failure, pending request, endpoint and supervisor ack.
No automatic destructor of the live debugger. No implicit Continue, Kill, live detach,
PC edits or post-deadline restoration. An already admitted restore may complete only
while stopped within its original budget/context. If identity/access/transport is lost,
mark it unknown and retain the owner. Handoff ack proposed5s: failure to receive ack
is a blocking disposition, never authority to terminate. Actual command channel and
supervisor are NOT_IMPLEMENTED; their failure/destruction behavior must be reviewed.

Accepted sample and whole episode are separate: later cleanup/quit failure preserves
sample evidence but cannot yield episode PASS. Unknown operations in a required path
block before launch. Future loaded frames/Idle/exit are phase receipts, not launch
prerequisites; their mechanisms and failure disposition are prerequisites.

## Separate final review and next finite block

Final review checked scope against LE01–LE08, verified current source/artifact digests,
JSON parsing,480 arithmetic and unchanged generic runner refusal. Reviewed state
ownership, loop/failure paths, signals and units. Found and retained unresolved:
backend internal transition/service scope, configured build, loaded-access mechanism,
AE signals/quit while attached and actual failure-handoff channel. No tests pretending
to exercise AE added; documentation checks do not certify host runtime. Native source
unchanged, so prior build/sanitizer evidence reused only for its pinned candidate.

Next: bounded journal/source attribution of the internal service breakpoints/resumes
required for startup/READY; then concrete supervised failure-handoff design/implementation.
Do not run another generic fixture or weaken the no-Kill/no-detach policy. Required
service/handoff unknowns keep AE_allowed=false. C1 PARTIAL; C2 NOT_RUN; late registration
BLOCKED. D/C ownership,live membership,generation and startup-writer identity UNKNOWN.
