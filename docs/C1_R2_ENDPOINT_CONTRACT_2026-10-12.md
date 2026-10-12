# R2: concrete endpoint contract and A02 decision packet

Baseline `af35d89`, branch `research/ordinary-plugin-discovery`. Adopted rules remain
11.1.0 / `04b606845e0f73ab28b9807bb45682eae4d6ce34`; a different sibling checkout HEAD
does not silently update that baseline. Scope: endpoint-owner source review, proposed
capability-use graph, precise A02 and remaining checks. No native implementation or run.
Production-engineering workflow/architecture/native ownership references and
context-discipline applied. Astra attachment `2e7fe66f-74d8-4572-860b-b1af65b7254b`
is retained research input, not approval of its proposed assumption.

**Contract preparation PASS; native R2 NOT_ADMITTED. A02 PROPOSED_NOT_ADOPTED.**

## Existing implementation: concrete findings

The reviewed family is SingleEnvelopeOwner, OneCallReceiveSession, ReceiveOutcome,
TerminalSessionOwner and RetainedTerminalOperations, including their native veneers
and two owner tests. Its source snapshot is retained. This is a closed review of that
family's endpoint access, not a proof about every binary/component in the process.

| Existing site | Established source behavior | Missing native fact |
|---|---|---|
| `SingleEnvelopeOwner.hpp:18–21,53–59` | Accepts a name and receive/send ownership flags | Allocation identity, creator, contribution transfer and freshness |
| `TerminalEnvelopeSession` and `OneCallReceiveSession` constructors | Pass that record into the inner owner | A native factory/route owner and complete setup history |
| `SingleEnvelopeOwner.hpp:157–178` | Worker borrows the endpoint name for receive; fixed owner buffer | Actual receive admission, genuine result/trailer provenance |
| `SingleEnvelopeOwner.cpp:11–25` | Native receive/cleanup admission is literal false | No enabled native path; no sample accepted |
| `SingleEnvelopeOwner.hpp:98–129` | Cleanup reserves once, then disposes imported contributions and receive/send separately | R3 queue/in-flight/backup disposition and applicability |
| `OneCallReceiveSession::resolve_receive/reject_candidate` | Structural candidate can only be refused; failure targets original retained task | No authenticated sample acceptance path |
| `ReceiveOutcome.hpp:149–156` | Full audit trailer copied, but ledger retains only audit token | Security-token receipt needed if both named values are required |

The plain `EndpointContribution` record is copyable. A deleted owner copy constructor
does not prove the caller relinquished all capability aliases. The abstract ReceiveApi
can also be replaced by injected implementations; absence of distribution inside the
owner cannot certify arbitrary adapters. These are native integration obligations,
not reported test failures of the existing injected contract.

Historical `mach_rendezvous.cpp:86–96` does allocate/insert rights, but also registers
the inbox in inherited registered ports. Its transport message and cleanup profile
are different. It is **not** an endpoint factory/history witness for this exception
candidate and must not be connected unchanged. No scoped exception registration
exists in the reviewed owner family. Existing tests supply synthetic contributions.

## Proposed owner and complete permitted uses

Use the **existing persistent supervisor's lifecycle thread** for setup/history and
terminal decisions; add no competing supervisor or implicit destructor cleanup.
SingleEnvelopeOwner remains the sole receiving component. The following graph is
a prospective contract, not observed setup. Its episode tuple and native builder
are currently absent.

| ID | Permitted endpoint use | Owner/receipt required |
|---|---|---|
| U01 | `mach_port_allocate(self, RECEIVE, &name)` once | Lifecycle thread; successful exact call and one receive contribution |
| U02 | `mach_port_insert_right(self,name,name,MAKE_SEND)` once | Same lifecycle thread/IPC space; result and separately tracked send contribution |
| U03 | Transfer these local contributions into receiver ownership | Same process, accounting transfer only; creator relinquishes disposal responsibility; no new Mach right inferred |
| U04 | One `thread_swap_exception_ports` for selected retained thread | BREAKPOINT / DEFAULT\|MACH_EXCEPTION_CODES / STATE_NONE; exact result, ordering and complete saved tuples |
| U05 | One direct public receive invocation | Existing one-call profile, one worker, immutable deadline/buffer/options; no port-set receive or owner-level retry |
| U06 | Terminal-only closure under the existing facade | Actual joins, exact original-child terminal wait, A01/cessation, R3 and contribution accounting; no receipt fabricated from flags |

The kernel-held destination capability from U04 is distinct from the local send
contribution. Returned saved handler contributions belong to the lifecycle setup
ledger; the current four-entry envelope ledger is not storage for those tuples.
For U03, a future transfer adapter must enforce or establish one disposal authority;
passing the existing copyable record alone cannot do that.
The lifecycle setup ledger may retain a bounded borrow of the immutable name for U04;
that borrow is not another contribution or disposal authority. Lower receive-wrapper
behavior remains a separate native admission condition; one public call is not a
claim about its underlying trap count.

All other intentional endpoint uses are outside this candidate: helper/inherited
registered-port or bootstrap publication; sending it in messages; extract/insert into
another space; extra local right creation; use as reply/notification/callback destination;
task-level or additional thread registration; move/destroy/recreate of receive ownership;
second receiver/port set; forwarding or exception reply. An implementation review must
cover its actual aliases, adapters and error paths against this list. A list of planned
calls is not exhaustive implementation evidence.

Apple's [insert-right contract](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_port_insert_right.html)
distinguishes send-reference insertion and receive-right movement; this informs
contribution accounting, not capability exclusivity.
[thread_act.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/thread_act.defs)
exposes handler lookup and swap returning prior handlers. It does not grant this
collector an exclusive route lease. Actual lookup eligibility of other actors is
UNKNOWN; no claim that any particular actor obtained a capability.

## Receipt contract and failure ordering

Every receipt carries episode/build identity, supervisor birth/IPC-space scope,
monotonic sequence and operation ID, call arguments, return/completion classification,
owner contribution IDs and before/after disposition. Local endpoint epoch is bookkeeping;
it is not independent port-object identity. Numeric-name equality and route snapshots
do not repair lost continuity.

Required chain:

`owned READY anchor → retained-task thread selection → U01/U02 → U03 → U04 →`
`independent patch/capture gates → permitted RELEASE → U05 → subject/Invoke checks`.

A selected thread's membership/ID receipts precede U04. Preserve every saved tuple,
mask/count/behavior/flavor and imported contribution separately, including ambiguous
outcomes. Check exact native bindings and API admission before effects. Kernel copying
of a destination is not an observed, immutable route interval.

No RELEASE on setup failure, unaccounted capability use, identity loss or deadline.
Unknown setup outcomes remain retained with their owner; do not retry allocation or
swap to manufacture a fresh identity. Use the already scoped original-task terminal
disposition only when independently admitted. Endpoint deletion is not cancellation.
Actual receive failure, late imports and blocked workers retain R1's concrete handling.
Target cessation alone does not prove endpoint queue/in-flight closure; R3 must account
for remaining kernel/local contributions and saved routes. Unknown closure keeps the
durable owner alive. No normal continuation/restoration claim is added.

## Exact A02 — proposed, not approved

**A02-EP-1: endpoint-scoped exception provenance**, for one episode on installed
`xnu-12377.161.14~5`, with the build/endpoint/selected-thread tuple bound before effects:

> The genuine, successfully received and bounds-validated kernel audit/security
> trailer values authenticate kernel-origin delivery under the reviewed semantics.
> Given the recorded continuous endpoint lifetime and permitted capability uses,
> and assuming no unrecorded actor obtains or reuses its destination capability,
> any request satisfying the selected DEFAULT mach_exception_raise schema at this
> endpoint is generated by the selected thread's registered breakpoint-exception
> delivery path. Its thread and task descriptors identify that exception thread and
> its owning task, including when supplied as read capabilities. No other kernel
> producer supplies an indistinguishable accepted request during this episode.

This explicitly assumes installed applicability, outside-actor noninterference and
producer exclusion. It does **not** assert that receipts already exist. All actual
creation/registration/receive, selected-subject, PC/ancestry/Invoke and closure checks
remain mandatory. Acceptance would yield attribution **under A01 and A02**, not an
unconditional kernel-origin or writer-to-reader proof. It is neither permission to
launch AE nor a replacement for R1/R3 or patch/cache/other-thread checks.

Plain-language decision: for one controlled experiment, trust the specified kernel
delivery behavior and assume that no other participant obtains/reuses this endpoint;
still verify the actual message, thread and invocation. The alternative is to keep
native observation stopped until an applicable provenance contract is established.
Both choices preserve all earlier facts. Current status is PROPOSED_NOT_ADOPTED;
user's “делай” authorized preparing this packet, not adopting its new assumption.

## Acceptance, final review and next action

| Criterion | Preparation result | Native counterpart |
|---|---|---|
| EP01 actual owner/dataflow and historical mechanism distinction | PASS source review | Factory/route history NOT_RUN |
| EP02 finite permitted-use graph, aliases and external actor boundary | PASS specification | Continuous/exclusive history UNKNOWN |
| EP03 concrete receipt/order/failure accounting | PASS specification | Receipts NOT_RUN; R1/R3 remain unadmitted |
| EP04 exact A02 with preserved A01 and disclosed applicability | PASS decision packet | A02 NOT_ADOPTED |
| EP05 actual decoder/interface gaps identified | PASS source review | Security-token and sample acceptance adapter absent |
| EP06 preserved artifacts and separate critical review | PASS, 130 prior hashes | Native validation NOT_RUN |

Evidence: `build-ae-hot-loader/r2-endpoint-contract-yl6rw9m1/review-receipt.json`;
machine contract: `docs/research/r2_endpoint_contract.json`.
Separate final review checked real constructors, provider calls, candidate refusal,
cleanup guards and historical publication. Corrected two potential overclaims: ownership
flags are not a setup history, and a copied full trailer is not a retained security-token
receipt. Specification checks verify preparation only. No source behavior changed;
no regression/sanitizer/scanner campaign is warranted for this documentation-only block.
No deletion/cleanup performed; uncertain and historical evidence preserved.
Two save attempts failed with ENOSPC (temporary-file creation, then receipt opening).
The initial receipt remained intact. After available space increased to 677 MiB,
the final index/receipt and preservation checks completed. No files were deleted
to obtain that space; the failures are retained in the receipt.

**First absent artifact: native endpoint factory/route history adapter for this exact
receiver family.** No kernel-wide search is needed to identify that absence. Even a
future adapter's source/receipts would not by themselves close producer exclusion.
This is the first integration gap; the earlier report's strict provenance gap remains
unchanged. Neither frontier is being declared resolved by this specification.
Finite strict disposition remains `STOP_R2_DEFAULT_EXCEPTION_PRODUCER_EXCLUSION_UNKNOWN`.

Next implementation can prepare that setup ledger/adapter **inertly**, preserving
literal-false native admission and old owner behavior, then verify transfer/partial-error
accounting offline. A02 requires a separate user decision before conditional attribution.
Do not allocate or register merely to test the contract. AE/Mach/query/route/capture/
termination NOT_RUN; no live authority consumed; AE_allowed=false, C1/DP07 PARTIAL,
C2/DP08 NOT_RUN. Direct D/C NOT_OBSERVED; startup-writer bridge UNKNOWN.
