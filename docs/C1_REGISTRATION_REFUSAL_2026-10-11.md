# C1 — self-thread registration refusal: finite decision — 2026-10-11

Baseline `dd82fcd27e7fb1f7df711815b635f467ccf50b2d`, clean
`research/ordinary-plugin-discovery`. Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained. Context-discipline,
production-engineering workflow and native ownership/failure review applied.
Authorized scope: five file-only questions about refusal, routing writes,
non-returning outcomes, closure and admission. No observer implementation or trial.

**CONDITIONAL_PRE_UPDATE_REFUSAL_PATH** is established locally. A normal
nonzero authorization result becomes implementation result8 before the caller's
routing-update loop. This is not a complete safe-refusal contract.

**STOP_BEFORE_REGISTRATION_FAILURE_DISPOSITION_ADMISSION.** Actual endpoint/
provider inputs, guard disposition, completion bounds and rights/routing closure
remain unestablished. Do not start another similar fixture or extend this pass
into all policy or process mutators. The mechanism is not proved denied.

## Five-step acceptance and evidence

| Step | File-only result | Remaining boundary |
| --- | --- | --- |
| RF01 Refusal to result | PASS conditional normal authorization-error8 and server error-field route | Actual API reply/transport and cleanup completion NOT RUN |
| RF02 Order of routing writes | PASS local pre-update error edges; skipped-action success0/count0 route | Transitive helper write footprints and actual installation UNKNOWN |
| RF03 Guard / waiting / non-return | PASS pending-state side effects and state-dependent helper/retry edges attributed | Actual predicates, fatal-delivery semantics and time bound UNKNOWN |
| RF04 Closure for each outcome | Outcome ledger below; requirements identified | Concrete rights/routing closure NOT_ESTABLISHED |
| RF05 Admission decision and separate review | Finite STOP, preserved evidence, raw-word/edge review | AE_allowed=false; runtime_allowed=false |

[Retained packet](research/registration_refusal.json) includes fourteen
function-start-bounded ranges: 9732 bytes/2433 words, nine new ranges/5076 bytes
and five reused ranges/4656 bytes. Thirty-six selected annotations, two exact
helper-definition records, a separate exact panic-target record and one eight-byte
constant are retained. These are file
coverage, not executed branches or complete transitive semantic coverage.

Kernel file `/System/Library/Kernels/kernel.release.t6000` freshly matched
SHA256 `df5ee19fa7eb6713593549f61b337ab0852b5b9c3c224f63c95feaec11b9f301`
and arm64e UUID `12a0d395-dbb9-3050-b357-f0f9f3185660`. Running-kernel UUID
correspondence remains USER_REPORTED from the historical packet; no fresh runtime
query was made. Preboot callback-provider applicability remains conditional.
All addresses below abbreviate preferred file VM prefix `0xfffffe000`.

## 1. Normal refusal precedes the caller's routing update

The selected implementation `7340fb4–73414c0` first calls validation at
`7341078`. Its normal nonzero result branches at `734107c` directly to the
return epilogue `73410a0`, preserving the result under the ordinary local-storage
premise. Only validation0 reaches authorization at `734108c`.

Authorization nonzero takes `7341094: w0=8`, then the same epilogue. Only its
zero result enters label creation/locking at `73410d8`. An inactive-thread
branch returns5 at `7341144`, before the action-update loop.

The prior owned callback/helper slice establishes: fresh-context validated
lookup returning nonzero normally gives helper3 → callback3. The selected
installed dispatcher aggregates normal hook errors without turning a nonzero
aggregate into zero; it may choose another nonzero priority. This connection is
conditional on the selected callback being applicable, reached and returning,
and on loop/helper progress. Actual provider set and live binding are uncaptured.
It establishes no guarantee that lookup succeeds or returns within a deadline.

Thus the selected **normal authorization refusal** cannot enter this caller's
update loop. Do not strengthen this to “all old routing and application state
remain unchanged”: unresolved validators/providers can have side effects.

The local SDK maps implementation8 to KERN_NO_ACCESS,4 to
KERN_INVALID_ARGUMENT,5 to KERN_FAILURE,17 to KERN_INVALID_RIGHT and53 to
KERN_DENIED. Callback errno3 and implementation8 are separate result domains.

### Server reply, with cleanup premises

MIG3615 stub `73d9ddc–73da1a0` calls the implementation at `73da06c`.
On the ordinary reference-release path, nonzero result reaches
`73da094: store w0 at reply+0x28`, followed by the ordinary return epilogue.
A last-reference branch holds the result in x23 across helper `7394990`, restores
x0 and reaches the same store, **if that helper completes normally and preserves
the stipulated ABI/local storage**. A reference-underflow branch instead reaches
`7c4e0cc → panic`; valid ownership is a premise, not an automatic guarantee.

Word `b8bfc11f` at `73da0b4`, historically undecoded, is now decoded as
`LDAPR wzr,[x8]` with LLVM +rcpc enabled. This closes that local instruction
ambiguity without rewriting the older packet. It does not close the whole
cleanup or user-side Mach transport/client reply path. No actual API result is claimed.

## 2. Success0 alone does not prove installation

The update loop computes action=`actions + index*32`, calls the per-action
helper at `7341210`, and tests its result at `7341218`. Nonzero skips the
selected action: the local temporary old-port slot is zeroed at `73411c0`,
then the loop advances. This branch need not increase the processed count.

The caller's incoming tuple stores are later:

```text
73413b4  new port word → action+0
73413bc  flavor/behavior words → action+8/+12
73413c4  privilege word → action+16
```

Both a processed-action route and the skipped-action route reach completion:
`7341498` sets result0; `734149c` writes the processed count. For the selected
single-bit mask, a skipped action can therefore follow this local route to
result0/count0, without executing those tuple stores. The helper result and
actual route have not been observed. This is an unexcluded conditional path,
not a demonstrated failed installation.

Any future success receipt must establish selected-mask coverage in the returned
old-handler groups and the applicable replacement semantics; status0 alone is
insufficient. Count/coverage remains distinct from atomic ownership of routing
through the later capture/restoration interval. An ordinary get/check/set does
not supply compare-and-restore against another registrar.

## 3. A normal error is not the only pre-update effect

Validation's selected policy-denial branch can call `7c36e50` at `73404c4`
with reason6. In that helper, reason6 makes x3=1 on both local selection routes.
The tail edge at `7c36ed0` reaches `7398340` with the current-thread pointer,
encoded code, mask/subcode and that flag.

For a non-kernel task and an applicable pending-state branch, the latter body
stores code at thread+0x3a8, subcode at+0x3b0, copies constant pair(23,12) into
thread+0x3a0, uses x3 to set bit3 at+0x542, and ORs0x1000 at+0x424.
An existing pending-state predicate can instead return without overwriting it.
These writes are a concrete additional effect before routing replacement.

Apple's [public thread exception/guard code](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/kern/thread.c#L2283-L2338)
provides the interpretation context of pending exception data, a fatal flag
and deferred handling on return to user space. Source correspondence is UNKNOWN;
these local bodies have no exact exported function identity. This packet does
not certify the whole installed fatal-delivery path or show AE takes the branch.
An ordinary refusal result cannot by itself certify absence of pending exceptions.

The exact defined `_proc_find` and `_proc_find_ident_validated` bodies were also
retained. State-dependent `_proc_find` call `78cd6f4` enters `78cd9f4`, which
trades references, calls `78cdcf0` and attempts reacquisition. Null and selected
state results can retry the PID lookup (`78cd71c`, `78cd840`). The completion/
waiting contract of `78cdcf0` is unclosed here; no deadline parameter or finite
iteration bound is established by this slice. Do not report an observed deadlock
or a proved infinitely waiting AE path. Caller lock, allocation and label helpers
are additional unclosed completion boundaries.

## 4. Outcome/ownership ledger — no implementation admission

| Outcome | Local state/effect supported | Required disposition still open |
| --- | --- | --- |
| Validation nonzero / authorization8 / inactive5 | Caller tuple-update loop not reached | Check pending effects; kernel/MIG rights cleanup; actual normal API completion; no trap/Match arming |
| Success0 with no selected-mask coverage | Caller can skip action and report count0 | Refuse observer activation; account for any returned rights and consumed/retained endpoint contributions; do not blindly retry |
| Selected tuple stores completed | Local update operations identified | Genuine success/old tuples and rights; routing stability; sole receiver/reply; safe eventual restoration |
| Guard, fault, panic or missing completion | Normal-return disposition cannot be assumed | Exact permitted owned-session failure path and identity-bound cleanup; no ambiguous restore or continuation |
| Restoration/reply/identity failure after activation | Outside this registration slice | Existing closure gates remain open; no safe continuation claim |

Input send-right consumption on a success path does not specify every error-path
right release. The local implementation releases old temporary ports and its
incoming contribution on completion; full MIG error cleanup and user-side ownership
are not proved. No private helper call, extra process reference or artificial
owner retention is proposed.

Existing one-session disposable authorization is preserved. It permits the
already agreed owned-session failure consequences; it does not certify this new
mechanism's technical lifecycle. A pending-exception candidate is not itself a
new permission request. No approval was consumed or retrospectively revoked.

## 5. Decision, review and stopping boundary

The scoped review checked raw ranges against the hash-pinned file, function-start
boundaries, exact symbols/constant, selected direct/conditional edges and store
operands, SDK result values and historical-byte preservation. It rejected four
unwarranted upgrades: caller pre-update refusal→global no mutation;
server reply→actual client return; success0→selected installation;
pending-state writes→proved AE fatality.

**STOP_BEFORE_REGISTRATION_FAILURE_DISPOSITION_ADMISSION.** The current
refusal-aware registration contract is incomplete. Do not implement or run the
control application/AE, expand the remaining kernel lifetime/wait/policy call trees,
or substitute another similar fixture. Reopen only for concrete applicable evidence
closing the selected endpoint/guard and completion/rights/routing disposition,
or an explicit change to the operational contract. No new approval is requested.

The earlier [continuity stop](C1_SELF_PROCESS_CONTINUITY_DECISION_2026-10-11.md)
remains valid. Guaranteed self-process lookup success remains UNKNOWN. This block
adds normal-refusal ordering, a server status route, a skipped-action success
boundary and concrete pending-state effects; it does not admit the observer.

C1 PARTIAL; C2 NOT_RUN; hot registration BLOCKED. AE_allowed=false;
runtime_allowed=false; disposable approval unconsumed. Direct D/C, C→D ownership,
generation continuity and startup-writer correspondence unchanged. Product tests,
CI, host checks, Mach operations, AE/debugger and fixtures NOT RUN. Only files were
read and research artifacts written; no installed file or security setting changed.
