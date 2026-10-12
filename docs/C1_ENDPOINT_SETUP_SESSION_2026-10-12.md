# Endpoint setup session: unique ownership and retained registration history

Baseline `dd028d54c3f986f7630dad62bffcbc885f02f218`, branch
`research/ordinary-plugin-discovery`. Rules remain 11.1.0 /
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Production-engineering workflow,
architecture, native ownership and behavior-testing guidance applied; context-discipline
used to preserve the earlier evidence. Scope: injected C++ implementation and checks.
No native Mach operation, authorization attempt, child launch, debugger or AE run.

**PASS_INJECTED_ENDPOINT_SETUP_REGISTRATION_NATIVE_UNADMITTED.**
C1/DP07 remains PARTIAL; C2/DP08 remains NOT_RUN. `AE_allowed=false`.

## Observable acceptance criteria and actual result

| Required behavior | Implementation and inspected check | Result |
|---|---|---|
| ES01 — One disposal authority for endpoint contributions | EndpointGrant cannot be copied, constructed from public ownership flags or move-assigned. All three receiving constructors are unbound; the private stopped lifecycle handoff moves the one record only after validation. Compile-time traits, successful/failed handoff and repeat refusal checked. | PASS injected |
| ES02 — Retain authority on failed setup/transfer | Allocation/send return code is separate from contribution/no-effect evidence; uncertain results preserve output storage. Invalid receiver budget refuses adoption and leaves setup ownership. Known unpublished cleanup is type-specific and does not fabricate target cessation. | PASS injected |
| ES03 — Separate registration history | One reserved registration worker; distinct route status and fixed SDK-sized saved-handler block retaining masks, names, behavior/flavor and individual contribution/disposal states. Repeated names, endpoint-equal names and null routing tuples remain distinct. | PASS injected |
| ES04 — No disposal while borrowed or unresolved | Borrow remains active until actual worker join. Expiry, done publication or handle loss does not terminate it. Unknown output, route or disposal blocks receive activation, collector cleanup, task disposal and close. | PASS injected |
| ES05 — Unknown journal survives object-handle loss | EndpointSetupSession has private destruction and rooted ownership of grant, hidden session, API, wait dependency, worker and output storage. Entire original fixture scopes can disappear while the retained session and weak dependency witnesses survive. | PASS injected |
| ES06 — Bounded retained registry | 256 roots per session profile. At capacity, new construction is refused before any endpoint operation; old entries are not evicted. Only explicit safe close removes a root. | PASS injected |
| ES07 — Previous receive/task guards preserved | Migrated 23 one-call and 28 envelope cases run under all three configurations; 34 terminal-owner and 18 retained-adapter cases also pass. Original 19 offline ledger methods and nine-blocker preflight unchanged. | PASS inspected current cases |
| ES08 — Native admission disabled | EndpointSetupApi policies are literal false with no native implementation or activation switch; unchanged prepared receiver policies remain false. No new sample acceptance path, token receipt or native selected-thread provider. | PASS source/injected inert checks; native NOT_RUN |

## Implementation boundaries

`EndpointGrant.hpp` holds receive and local-send contributions in one private record.
Its diagnostic view exposes instance, contribution state and holder, not an endpoint
name or disposal operation. Moving the record into SingleEnvelopeOwner is the sole
ownership commit. Empty public grants confer no authority. Allocation of the record,
root and hidden receiving session happens before endpoint effects/ownership transfer;
refusal cannot require an endpoint rollback to recover from construction.

`EndpointSetupSession.hpp` is an outer lifecycle facade, parameterized for the current
one-call profile and the historical envelope regression profile. Its factory returns
a **borrowed pointer**, never a deleting handle. Callers must not use that pointer after
successful `close()`. Lookup/close belong to the original lifecycle thread; this is
not a concurrent borrow-reclamation API. The internal root table and session have no
automatic exit-time cleanup. All unresolved sessions remain rooted until process
exit; there is no eviction, timed reclamation, destructor release, retry or force close.

This is **in-process retention**, not persistence across a supervisor crash, restart
or OS exit. Retention deliberately consumes a bounded root slot and keeps dependencies
alive. There is no native persistent driver integration yet. The implementation does
not claim to preserve kernel resources if that process itself dies.

The provider seam must be truthful about effect classification, retain its selected
thread dependency and use prompt, effect-free/non-reentrant policy queries. Tests use
owned fake providers. The episode/birth/task-generation/thread-ID tuple is checked
against the existing injected task interval; it is **not** a native thread-right,
process-membership or endpoint-history authenticator. Neither a nonzero name nor a
successful returned status substitutes for contribution or route evidence.

Registration borrows the adopted endpoint through the worker's real lifetime. Its
owned output block is never sampled while the worker is writing: done publication
uses the session mutex; completion alone still does not release the borrow. Exceptions
and partial/oversized/unknown outputs retain both the block and route uncertainty.
The block uses installed SDK `EXC_TYPES_COUNT`; no native output ABI wrapper is supplied.

Cleanup checks the complete existing terminal/collector scope before disposing any
saved contribution: actual joins, accounted receive ledger, explicit one-call capture
retirement, accepted cessation interval, original-child terminal wait and R3 assertions.
Saved contributions are disposed individually before envelope/endpoint cleanup; each
attempt changes its contribution to Unknown before the effect. Uncertain disposal
freezes the remaining journal and task authority. Known no-change registration can
close after explicit zero-call retirement/join and the same cessation/scope checks.
These are injected contracts; no restoration, exception reply or normal-continuation
routing mechanism has been introduced.

## Verification and separate final review

31 new scenario names cover allocation/send/handoff failures, reentry, pending and
completed-but-unjoined registration, deadline expiry, output partiality, repeated/null
names, registration exceptions, ambiguous cleanup, retained dependencies, wrong-thread
refusal, root capacity and successful root removal. All pass in plain, ASan+UBSan and
TSan configurations. The migrated 51 receiver scenarios pass in each configuration.
Together with 52 unchanged C++ regressions this is **298 scenario executions**; the
19 offline ledger methods are additional. No sanitizer diagnostic was emitted.
The Python scanner covers the build driver only; it is not a C++ or native-host proof.

The separate final review examined ownership transfer, destruction accessibility,
worker publication/join synchronization, cleanup ordering, handler-output counting,
reentrant disposal and final task release against the table above. It corrected a
cleanup-order defect: saved rights could otherwise be disposed before the inner
receiver/one-call refusal guards ran. The corrected path checks those guards first,
and dedicated pending-receiver and nonretired-capture tests now enforce the boundary.
It also added full original-handle-loss and capacity-refusal controls. A final rebuild
of affected suites under all three configurations passed after these changes.

The current source hashes and toolchain/SDK pins are in
`build-ae-hot-loader/endpoint-setup-check-ai8ioutk/build-receipt.json`.
Commands, complete test rows, imports and source snapshot are retained beside it.

133 historical hashes were verified against the pre-edit snapshot; 129 current pins
are unchanged. Four deliberately migrated sources have preserved historical bytes:
SingleEnvelopeOwner.hpp, OneCallReceiveSession.hpp and their two previous fixtures.
Earlier reports, indices, receipts and builders were not rewritten. Earlier builders
that insist on their old current-source hashes now intentionally refuse these migrated
sources; that historical evidence still applies to its saved bytes. Use the new driver
for the current family rather than weakening old hash guards.

Local reproduction uses the retained pre-edit manifest:

```sh
python3 experiments/ordinary_discovery/build_endpoint_setup_session.py \
  --baseline build-ae-hot-loader/endpoint-setup-wsyr8ate/baseline.json
```

The build directory is local evidence, not a claim of uploaded GitHub artifacts.

## What follows

Next work is a bounded review of the **concrete native endpoint/selected-thread
provider contract and its returned-output accounting**, together with R2 DEFAULT
producer/subject attribution and R3 queue/in-flight/backup disposition. This block
provides their ownership/journal seam; it does not admit the provider or an AE run.
A02 remains PROPOSED_NOT_ADOPTED, A01 unchanged as an explicit conditional assumption.
Origin, direct D/C capture, C→D ownership, generation continuity and startup-writer
correspondence remain UNKNOWN. No repeated kernel survey or generic acquisition trial
is warranted by these implementation passes; no additional AI consultation is needed
to finish this authorized block.
