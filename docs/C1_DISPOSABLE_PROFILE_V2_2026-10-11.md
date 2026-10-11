# C1 — practical disposable reader-observation profile v2 — 2026-10-11

## Decision and scope

Baseline `5a94611a1c61ba736201d523cfaa33fa30f814e9`, clean
`research/ordinary-plugin-discovery`; Rules 11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` unchanged. User's “делай”
authorizes preparing this concrete revised profile. It does not silently adopt
the technical assumptions or enable a target run. Risk: Critical prospective
observer design; Delivery: Development. Actual edits are research documents only.
Context-discipline and production-engineering workflow/native review applied.

**PROFILE_PREPARED_CHANGE_NOT_ADOPTED.** Choose one existing backend candidate:
pinned Apple LLDB/debugserver, exact-PID asynchronous READY attach, one intentional
software point at `FLT+0x4c00`. No new RSP client, self-thread exception collector,
backend fork or repeated generic fixture. Existing runtime preflight remains refusing.

The immediate goal is a register-data receipt for one selected acquired-suite
Match invocation. It is separate from startup-writer correspondence. The proposed
change accepts ordinary debugger service operations by role and makes stop/cache
continuity explicit assumptions for a **conditional** load receipt. Those assumptions
are not proved by this design. A stronger direct-load certification stays blocked.

[Machine profile](research/disposable_profile_v2.json) is the specification;
[review](research/disposable_profile_v2_review.json) records file-only checks.
Neither is consumed by a live launcher. No installable artifact is delivered.

## Exact changes from previous profiles

| ID | Proposed change | Preserved requirement |
| --- | --- | --- |
| DP01 | Admit target-scoped loader/image/thread/unwind/register service operations by declared role, including incidental reads | Separate intentional collector access; no expression evaluation, private host calls, D/C dereference or unrelated target |
| DP02 | Admit backend loader/runtime software points and internal execution during bootstrap/attach, logged separately | Producer-authoritative RELEASE is still the only authorization for selected Match |
| DP03 | Accept a conditional receipt under stated debugger stop/cache applicability assumptions | Never label unchanged StopID/PRE/POST as continuous serialization or claim the old STOP is disproved |
| DP04 | Retain already approved one-session failure consequences | Fresh blank/exclusive ownership before attach; no second episode, foreign work loss or identity-ambiguous termination |
| DP05 | Use existing raw installation/restoration receipts | SB substituted memory, breakpoint deletion or a returned write count alone remain insufficient |
| DP06 | Replace advance transitive proof of every service read with role inventory, available logs and explicit residual uncertainty | Actual observed violations/refusals stay failures; unsupported raw/register/identity adapters still block implementation/run |

DP01–DP03/DP06 are proposed technical acceptance changes, not new evidence. The
already accepted failure disposition is DP04; it needs no duplicate permission.
Preparation does not approve broad operational effects on a user's working session.

## Concrete backend and access envelope

One standalone SBDebugger, one primary public listener, one owned target and one
debugserver. No sourced user init files, Python stop hooks, expression evaluation,
automatic breakpoint commands, selected-call step-over/finish or controller PC edits.
Disable delayed breakpoint updates before installation and retain target-local readback.
Use the exact configured candidate and twelve-frame ancestry, not the historical
seven-frame reference. Rebuild or pin drift requires a new exact manifest.

| Role | Proposed scope | Observable record / refusal |
| --- | --- | --- |
| Bootstrap/attach | Exact child identity; task/exception/thread acquisition; normal attach/loader/runtime services | PID/birth/executable/nonce, actual backend architecture/hash, initial public stop and complete available packet/service logs; failure before ACK is an episode failure |
| Image/binding service | Normal target image, shared-cache, symbol/import and loader metadata discovery, including named dyld provider families | Target/process attribution; retain available service records; unknown aggregate byte count explicitly allowed, no process-wide payload export |
| Unwind/register service | Backend FP-derived stack reads, normal thread enumeration and full architectural register-state acquisition | Service reads may overlap ordinary host storage; no numerical total read budget is promised; q0 extraction must return exactly 16 raw bytes |
| Internal execution | Backend loader/runtime breakpoints and steps during bootstrap/attach | Record known sites/transitions and residual opaque work; do not equate absence of client Continue with no target execution |
| Selected code mutation | One collector-requested 4-byte software site; backend page/protection/cache actions and removal | Actual lower raw reads plus separate write/cache/protection results; no hardware fallback or speculative repair |
| Collector data | Frozen 72-byte owned anchor and twelve 16-byte saved records; declared code/binding ranges; selected scalar registers/q0 | Checked address arithmetic and exact ancestry; never follow D/C, slot, receiver or arbitrary stack pointers |
| Exit/cleanup | Existing approved disposable failure consequences; normal success quit while attached | Identity-bound action and independent absence; incomplete cleanup remains UNKNOWN; no automatic retry |

There is deliberately no fixed **total backend** memory-read count or proof of
every provider's transitive footprint. This allowance is broader than the prior
service profile and is limited to ordinary services of this single trusted target.
Arbitrary debugger commands, plugins, heap scans, data writes and exploratory calls
are excluded. Logging may be incomplete; its absence cannot establish nonexecution.
No deliberate shared preferences/cache/security/third-party-plugin change is allowed.
Normal host crash recovery/log/preferences effects remain possible as previously stated.

The strict sample window begins at the consumed selected stop. From then until
restoration acknowledgment the controller issues no execution request. A detected
internal resume, replaced thread/provider, unexpected stopped event or altered context
refuses the sample. An *undetected* backend change remains an explicit premise;
single-client sequencing and before/after StopID do not eliminate it.

## Sample grades and assumptions

| Grade | Meaning | Required evidence / boundary |
| --- | --- | --- |
| RAW_PARTIAL | Incomplete backend data retained | No reader attribution or success claim |
| DEBUGGER_REPORTED_SELECTED_Q0 | Raw q0 and selected public stop joined to validated invocation/ancestry | Fresh matching non-restarted event; breakpoint/location/thread/site; frozen producer anchor; exact typed call, frame chain, operands and mapping; does not prove backend freshness |
| CONDITIONAL_ATTRIBUTED_READER_LOAD | The reported pair is interpreted as the executed `4bfc` result | Above evidence plus A01–A04 below, explicitly assumed; ordinary paired completion also required for the accepted invocation result |
| DIRECT_READER_LOAD_CERTIFIED | Stop/cache continuity established rather than assumed | Not available under this proposal; needs new admitted evidence closing A01/A02 |

- **A01:** the selected reader remains stopped without internal exception reply,
  resume, context replacement or register mutation throughout extraction.
- **A02:** the selected thread/object/architecture/port corresponds to the hit;
  its q0 data belongs to that stop, not a stale cache or another bundle.
- **A03:** validated loaded code/bindings remain applicable during the invocation;
  PRE/POST equality is evidence at endpoints, not continuous immutability.
- **A04:** normal, valid active frames and producer-owned anchor; no fabricated PC,
  nonlocal completion or asynchronous alteration that defeats pairing.

Never promote assumed A01/A02 to PASS from StopID equality. The pre-existing
[cache/publication STOP](C1_RSP_PUBLICATION_READ_2026-10-11.md) remains correct
under its stronger criteria. This proposal explicitly changes the permitted claim.
D/C words may be reported even if zero; D=0 is not a nonempty-load result. C!=0
does not establish C→D ownership. Effective address is not a live-vector-bound proof.
No descriptor generation, retention completion, startup writer or late-add claim follows.

## One-shot phases, ownership and terminal outcomes

1. **Offline readiness:** review the exact delta, implement the dedicated
   launcher and identity-bound cleanup, bind candidate/frame/adapter/tool hashes.
   Adoption is required before live use; independent offline coding may proceed
   while the proposal is pending. Changing JSON labels cannot provide these
   requirements or activate old controllers.
2. **Launch once:** no existing AE; fresh direct owned child and private inherited
   read endpoint only. Parent closes its read end after launch acknowledgment;
   sole noninherited writer remains controller-owned. Verify blank unmodified project
   before attaching. Reserve the approved episode immediately before the first launch;
   any actual launch spends it, even if READY or attach later fails.
3. **READY/attach:** producer is already gated independently of debugger behavior.
   Validate frozen activation tuple/digest, inherited channel and exact identity;
   attach through the reviewed asynchronous selector with resume_count=0. This
   selector does not promise zero internal execution or immediate attachment.
4. **Arm:** confirmed public stop; current mappings/expected bytes; actual raw
   installation and cache/protection receipts. No RELEASE on absent/ambiguous receipt.
5. **Authorize:** exactly one bounded RELEASE write followed by writer close/EOF.
   Producer compares against its frozen state. Write success is not consumption.
   Record a separate explicit Continue from a verified stop. Do not reuse
   `SBAdapter.release()` as pipe authorization: its current behavior is Continue.
6. **Capture:** consume one matching non-restarted public stop. Record all stopping
   thread reasons; refuse wrong/duplicate/nested hits. Validate fresh twelve-frame
   ancestry/anchor and 16-byte q0 adapter. Do not substitute symbolized backtrace or
   a nearby SIGTRAP. Record before/after stopped state/StopID and context; grade
   only as above. No selected-stop user instruction stepping.
7. **Restore:** remain stopped; restore original instruction, verify actual raw
   bytes and write/cache/protection outcomes; require same PC/context. One explicit
   Continue is allowed only after these checks. Ambiguity enters failure cleanup.
8. **Complete:** paired typed Match/status/output and guarded cleanup; later natural
   same-hook Idle witness. No second Match, rearm or forced SDK invocation.
9. **Close:** fresh blank/exclusive check, ordinary quit while attached, matching
   exit and independently confirmed absence of target/backend/collector. Any additional
   quit-time stopped event is a refusal, not permission to invent another Continue.

All missing progress/deadline/EOF/invalid RELEASE paths leave Match uncalled if it
has not begun. After failure revoke future authorization, close an unsent writer,
retain receipts, and use only the already approved **implemented identity-bound**
disposition. Direct child ownership without premature reap is a design candidate;
a PID/birth recheck followed by signal is not itself an atomic identity binding.
Until that action mechanism is implemented/reviewed, launch is BLOCKED.

Unknown user work or lost identity forbids controller destructive cleanup. Once
attached, backend kill/detach/resume may not be interceptable; this is why initial
blank/exclusive confirmation precedes attach. Do not promise preservation if foreign
work later appears. Loss of control/absence evidence is CLOSURE_UNKNOWN; no new run.
All owned channel/process/backend resources remain in the ledger until independently
closed or reported unknown. Original child read FD is session-scoped; native duplicate
cleanup is not proof that the original endpoint closed.

Keep existing fixed caps: launch→READY 180s; attach 20s; READY episode 40s;
return→cleanup 10s; cleanup→later Idle 10s; quit 10s; failure cleanup 10s.
Use continuous elapsed time including sleep; nested phase caps cannot extend the
episode cap. Deadline is a refusal trigger, never proof that termination completes.
No machine-sleep renewal or automatic retry. Existing monotonic-time helpers need
review before claiming this sleep-inclusive policy is implemented.

## Finite implementation plan and preparation acceptance

| Requirement | Concrete task / acceptance | Current result |
| --- | --- | --- |
| DP01–DP03/DP06 | Review explicit role/claim delta, including conditional freshness | Proposed, not adopted |
| DP04 | Preserve approved one-episode record and original STOP artifacts | PASS file-only preservation |
| DP05 | Reuse raw adapter prerequisites and exact fresh candidate pins | PASS current file hashes; no live applicability claim |
| DP07 | Dedicated launcher with pipe RELEASE distinct from Continue, direct child identity and bounded failure cleanup | NOT_IMPLEMENTED; reuse preparation helpers only |
| DP08 | Dynamic context/grade validation, restoration, paired completion and closure | NOT_RUN; requires DP07 plus delta adoption |
| DP09 | Independent final review, links/schema/pins/diff and preserved history | PASS for this proposal, see retained review |

The next coding block is DP07 only, without starting AE: adapt existing transport,
event/receipt/frame helpers; implement actual child ownership and failure disposition;
exercise targeted offline refusal/order/identity-loss cases. No new generic debugger
fixture, kernel proof, broad mutator search or backend fork. Stop that block if a
concrete mandatory capability is unavailable; do not replace it with a label.

The profile is a reviewable result, not admission. It removes the need for another
expanding service-read proof **only if its explicit delta is adopted**; it does not
remove concrete launcher, raw-byte, attribution, restoration or closure obligations.
Existing preflight/code/authorization files remain unchanged. C1 PARTIAL, C2 NOT_RUN,
hot registration BLOCKED; AE_allowed=false; runtime_allowed=false; approval unconsumed.
AE/debugger/Mach/fixture/native build/CI NOT_RUN in this preparation.
