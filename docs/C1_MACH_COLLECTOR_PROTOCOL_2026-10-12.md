# C1 — direct Mach collector protocol review

Baseline `4188c8fe8932ce557906e92399081abb40741e1d`, research/ordinary-plugin-discovery.
Rules11.1.0/source04b606845e0f73ab28b9807bb45682eae4d6ce34 retained. User requested
reading the supplied recommendation and executing its bounded preparation block.
Production-engineering workflow/native/behavior review and context-discipline applied.
Scope: acquisition-inert protocol and generated-MIG review; no host operation.

**PASS_LOCAL_DISPATCH_REVIEW; STOP_BEFORE_ROUTE_MUTATION.** A concrete manual
message-owner architecture is specified and local dispatcher behavior is tested.
An applicable routing-restoration transaction is still missing. No live collector,
receiver, forwarding adapter, patcher or AE launcher is implemented by this block.
Earlier acquisition-only authorization was consumed; this block starts no episode.

## Selected design and limits

Select **external exact-thread routing**, not task-level fallback or AEGP self-thread
registration. The selected supervisor would keep a newly acquired/corroborated
task contribution and enumerate its threads only after a reviewed frozen READY
anchor identifies the callback's kernel thread. Compare THREAD_IDENTIFIER_INFO
with the anchor, retain the uniquely selected thread contribution, and keep the
producer gate closed through route/patch setup. No comparison of process-local
port integers across processes; no reinterpretation of pthread_self as a kernel ID.
The local SDK documents thread_id as a system-wide unique64-bit ID; a successful
query with checked count, a live frozen invocation and applicable task association
are prospective prerequisites. None was run here. Historical own-code frame offsets
are references only: a rebuilt plugin requires fresh ancestry and anchor verification.

Prospective route: EXC_MASK_BREAKPOINT, EXCEPTION_DEFAULT | MACH_EXCEPTION_CODES,
flavor THREAD_STATE_NONE. This sends task/thread descriptors and64-bit codes,
with explicit later GPR/NEON state reads; no state-changing reply payload. State,
state-identity and protected-identity messages are outside this selected profile.
Routing permission, actual descriptor capabilities and sender authentication remain
UNKNOWN for an AE episode. An earlier successful task_for_pid does not close them.

## What was newly checked

Local SDK MacOSX27.0 and installed MIG bootstrap_cmds-138 generated plain and
audit-token server/client artifacts. Generation and compile inputs, SDK/header/tool
digests, raw outputs, object imports and test logs are retained. SDK version is not
running-kernel correspondence; no such correspondence is claimed.

The audit server's actual DEFAULT stub and dispatcher were reviewed:

- Request ID2405 maps to a two-descriptor request with at most two64-bit codes.
- Dispatcher builds an output header using the request's reply port and ID+100;
  its callback result becomes the output RetCode. Neither dispatch nor callback
  receives an additional kernel right by constructing that output.
- The exact server object imports only NDR_record and the three catch callbacks.
  It performs no IPC send/receive, port destruction, state read or routing effect.
  Returning MIG_NO_REPLY is local output, not a reply and not a kernel-wait guarantee.
- The normal catch signature does not contain the reply port. A future wrapper
  must own the original received envelope outside callback scope, serialize its
  use, and never pass it to a convenience loop with unreviewed send/destroy behavior.
- The generated audit check accepts a trailer declaring32 bytes although the
  SDK audit trailer extends52 bytes, with the token at offset20. The synthetic
  control confirms callback entry for that declaration. A review-only precheck
  requires the full trailer inside independently established received storage.
  This is a generated-parser observation, not a kernel exploit or actual short
  kernel-message finding. No general statement about all MIG versions follows.
- Packed wire codes are only four-byte aligned in this request. Own callback
  reads use byte-addressed memcpy into aligned64-bit storage. Initial UBSan failures
  in the test callback were retained and repaired without disabling instrumentation.

Seventeen local controls ran in plain and ASan+UBSan builds:34 case executions PASS,
final diagnostics empty. They cover deferred/success output, request preservation,
trailer extents, unknown ID/type/format, malformed counts, missing reply, dead task,
unexpected exception, NDR and oversized header. These use invented scalar names
and tokens, not actual ports or sender provenance. TSan is N/A for this serial
storage test; actual collector concurrency/rights/kernel wait are NOT_RUN.
Existing observer preflight still returns exit2 with the same nine blockers.
All 85 preserved source/artifact anchors verified unchanged. Scanner exit0
for the two owned source files; native semantics separately reviewed.

## Single-owner receive/dispatch/reply protocol — prospective only

One lifecycle owner retains the acquired task and chosen thread; one serialized
receiver owns an endpoint and each successfully received envelope. No second
receiver, generic mach_msg_server wrapper, concurrent watchdog reply or forwarding
thread is introduced. The watchdog can retire capture eligibility, not discharge
rights or change execution state. Blocked calls retain their storage/dependencies.

Before dispatch, the owner must establish actual receive extent/options and
kernel-provided trailer provenance, reject oversized/malformed/unsupported envelope
shapes and bind task/thread/site/invocation. Audit bytes alone do not authenticate
an invented or user-sent buffer; the local precheck tests structure only. Malformed
messages can already carry rights: parser refusal does not erase cleanup obligations.
Oversized receive, dropped descriptors, vouchers and receive-error ownership require
an actual adapter review before opening the endpoint to a target.

Use one envelope ledger with explicit contributions:

| Resource | Owner and interval | Closure requirement |
|---|---|---|
| acquired task contribution | supervisor, acquisition through all obligations | one reviewed deallocation after closure; no handoff to debugger |
| task_threads array/each thread contribution | enumeration owner; selected contribution transferred once | deallocate each unselected contribution and array via applicable families; keep selected right |
| endpoint receive/send contributions | receiver/registration owner | retain through route closure and queue disposition; no premature endpoint destruction |
| saved handler tuples | successful swap owner; mask/port/behavior/flavor/count retained | preserve each returned contribution, including repeated names; null routing needs explicit semantics |
| message task/thread descriptors | envelope owner while held | borrow for identity/state reads; each contribution disposed once, even if names coalesce |
| received send-once reply contribution | one envelope owner until disposition | prepared output aliases that contribution; not a second owner; no double send/destroy |
| codes and audit data | bounded envelope borrow then aligned immutable copy | no borrowed callback pointer retained after envelope reuse |
| GPR/NEON result buffers | capture owner | successful calls/exact returned counts; copy q0 before any reply/state mutation |
| anchor and frame footprint | separately admitted borrowed storage | exact rebuilt invocation and frozen lifetime; no arbitrary unwind or D/C dereference |

Transfer to a separate reply ledger, if eventually used, must clear the request's
reply field exactly once so request cleanup cannot consume it too. The prepared
output's alias must also be excluded from a second destructor. This ownership
protocol is specified, not implemented for real Mach rights. Never send RetCode
MIG_NO_REPLY as an exception answer. Any ambiguous send leaves accounting UNKNOWN;
no blind retry, automatic success reply or timeout resume.

Prospective state order:

```text
INERT -> corroborated task/thread + frozen READY
-> routing exclusivity and failure disposition established
-> endpoint ready -> saved/swapped route -> patch transaction completed
-> RELEASE -> selected received exception held
-> validated direct GPR/NEON + bounded ancestry -> immutable local sample
-> instruction/protection/cache restoration completed
-> saved-route restoration + pending-message disposition completed
-> single success reply, unchanged PC
-> paired Match return + later Idle witness
-> rights/endpoint closure -> normal owned quit -> exact terminal reap
```

Expiry can reject a sample at any stage but cannot skip restoration or reply
ownership. A complete sample followed by failed closure is at most
LOCAL_SAMPLE_ACCEPTED_EPISODE_FAILED. No state transition above is enabled by the
offline test or a user-editable PASS label.

## First stop: routing ownership and restoration

thread_swap_exception_ports supplies the previous masked tuples while installing
the new handler. It does not expose a compare-with-current predicate or prevent
another registrar changing the route during capture. Retaining thread/task ports
keeps addressing contributions; it does not lease exception routing. A later
get/check/set sequence is not atomic restoration.

The chosen normal-continuation ordering would restore the original instruction,
protections and remote instruction-fetch coherence while the exception is held,
then restore the saved thread route, resolve pending messages, and only then reply.
It requires a concrete exclusion/cooperation interval covering swap through restore
and applicable semantics for null/combined saved masks. No such interval is present
in the retained AE evidence. Single-controller serialization constrains only our
controller; it does not constrain host/runtime/crash-handler registrars.

**STOP_BEFORE_ROUTE_MUTATION:** no get/swap/set on AE, endpoint registration, patch,
RELEASE or capture trial. This is absence of an established transaction, not a
finding that Apple forbids the mechanism. No broad registry/kernel expansion or
generic self-thread/hardware/RSP retry follows from it.

Unexpected-message disposition is also not closed. Unsupported messages must never
be answered KERN_SUCCESS. Saved behavior/flavor-specific forwarding and its reply
consumption have no reviewed adapter here; indefinite holding is not successful
closure, and applicable termination would be a separate failure contract. This
must be resolved before installation, not after the first unexpected hit.

## Independent patch and capture prerequisites

One patched instruction affects all threads, even with one thread-specific route.
No quiescence/disposition for other executors, current remote patch/cache procedure,
protection restoration or concurrent instruction writer interval is established.
Do not use local sys_icache_invalidate(remote_numeric_address) as remote evidence.
No patcher was implemented. Required transaction: original raw4-byte/protection
receipt -> permitted protection/COW/write effects -> remote fetch coherence ->
verified raw restoration/protection/coherence. Ambiguity forbids normal reply.

Required selected receipt is still PC=FLT+4c00 with applicability of4bfc, exact
task/thread, held exception provenance, direct ARM_THREAD_STATE64 and
ARM_NEON_STATE64 success/counts and all16 q0 bytes. x8/x9 determine the prior load
address only under the applicable instructions. Low/high64 decode D/C without
dereference. Frozen anchor and fresh ancestry bind the exact genuine Match;
one hit while an active flag is true is insufficient. Outside abort/state mutation,
termination and uninterrupted wait remain separate execution premises.
No C→D ownership, retain completion, generation continuity or startup member claim.

## Requirement/task/check reconciliation

| ID | Requirement / task | Result and evidence |
|---|---|---|
| MP01 | choose exactly one route | PASS_DESIGN: external exact-thread; self route not adopted |
| MP02 | precise thread source and invocation | SPECIFIED; actual selection/anchor/ancestry BLOCKED before live |
| MP03 | generated MIG dispatch/reply lifecycle | PASS_LOCAL: raw generated code/object imports and34 case executions |
| MP04 | descriptor/saved-handler/reply ledger | PASS_DESIGN; real rights accounting NOT_RUN |
| MP05 | unexpected disposition + exclusive restoration | BLOCKED: no routing interval or reviewed forwarding/closure adapter |
| MP06 | independent patch/cache/other-thread transaction | BLOCKED: explicit requirements; no concrete admitted adapter |
| MP07 | success reply gated on restoration; no timeout resume | PASS_INERT_BOUNDARY: no sender/receiver/launcher exists; runtime enforcement NOT_RUN |
| MP08 | invocation + fresh state receipt | SPECIFIED; no direct state read, D/C or AE run |

Final review examined request/reply alias ownership, lack of callback reply input,
error buffers, trailer capacity versus returned extent, packed-code alignment,
route replacement race, queued exceptions, global patch scope and historical versus
new invocation bytes. The first mandatory gap is retained; no operational approval
was fabricated. Latest result supersedes only the old missing-generated-MIG review.
C1/DP07 PARTIAL; C2/DP08 NOT_RUN. No push/merge/release/install or live authorization
consumption. Acquisition-only actual receipt remains valid in its narrower scope.

Machine-readable record: [mach_collector_protocol_review.json](research/mach_collector_protocol_review.json).
Owned preparation: `experiments/ordinary_discovery/prepare_mach_collector_review.py`.
Raw local evidence under `build-ae-hot-loader/mach-collector-review-h95auptt`;
initial generation and two pre-fix sanitizer attempts are retained independently.

Primary context checked: [Apple mach_exc.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/mach_exc.defs),
[thread_act.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/thread_act.defs),
[task.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/task.defs).
Exact local SDK/generated artifacts are the basis for this parser result;
published XNU is context, not installed-kernel correspondence.
