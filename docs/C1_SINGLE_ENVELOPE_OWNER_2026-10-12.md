# C1 — bounded single-envelope receiver preparation

Baseline f3f64db, research/ordinary-plugin-discovery; Rules 11.1.0 pinned source
04b606845e0f73ab28b9807bb45682eae4d6ce34. User authorized the bounded implementation
with “делай”. Production-engineering native/architecture/behavior supplements and
context-discipline applied. Adopted A01 remains an assumption for one conditional
preparation, not evidence or a new live episode.

## Scope and acceptance fixed before implementation

Separate receive outcome/ledger, one receiver worker/fixed aligned buffer, private
outer task+collector ownership. Old task adapter/owner and MIG evidence stay pinned.
No native receive, endpoint creation, route mutation, send/reply, target read,
termination, task acquisition, original-child wait or AE launch. Native provider
literal false; no flag/environment activation. No new generic process fixture.

| ID | Required inspected behavior |
|---|---|
| SE01 | Exact selected SDK receive-only options with LARGE, TIMEOUT, INTERRUPT, audit trailer; raw error/shortage bits preserved; explicit separate receive outcomes |
| SE02 | Successful and BODY_ERROR resources accounted before semantic selection; contribution count rather than unique names; local endpoint never imported again |
| SE03 | Bounded port-only decoder, full audit trailer before selection, aligned memcpy for codes; unsupported/unknown layout retained without unsafe dispatch or destruction |
| SE04 | One fixed owner buffer, one worker, no send path, first message/error/queued refusal ends selection; only known no-message retry within fixed original budget |
| SE05 | Retirement/expiry/rollback/late receive refuses capture but preserves late imports; actual join before any disposal; no timeout/cancel/endpoint destruction as wakeup |
| SE06 | External owner hides task disposal until collector join/accounting/resources close; wait independent of pending receiver/termination; ECHILD/interval loss cannot open cleanup |
| SE07 | One-shot type-correct per-contribution cleanup; ambiguity freezes further cleanup including task; endpoint disposition/provenance remain explicit unsupplied native gates |
| SE08 | Actual-thread injected controls, sanitizer builds, relevant unchanged regressions, exact SDK binding checks, old pins/preflight preservation, separate final review |

## Source contract and unresolved native gate

Apple mach_msg contract distinguishes partial BODY_ERROR imports, destroyed
HEADER_ERROR resources, queued TOO_LARGE with LARGE, and no-message outcomes.
It warns that TIMEOUT without INTERRUPT can automatically retry with the same
original timeout. Proposed options include INTERRUPT; this does not promise bounded
call return or join. The selected local SDK ABI and published contracts are inputs,
not matched installed-kernel/libsystem execution evidence.

Native receive ownership/failure disposition remains
STOP_AT_NATIVE_RECEIVE_OWNERSHIP_AND_FAILURE_DISPOSITION. A receive error can destroy
an exception request inside kernel before our code decides anything. No approval of
that consequence or sender/queue/routing/patch/cache/state-read gate is inferred.
A native sender-authentication or endpoint-closure provider is not implemented.

External cleanup scope assertions in injected tests are not a native permission.
Unknown layouts (including OOL/guarded descriptors) retain the complete owner;
inline capacity is not a bound on native OOL imports. No general OOL decoder added.

## Implementation and evidence

**SE01–SE08 PASS for the declared injected preparation boundary.** New files:
`ReceiveOutcome.hpp`, `SingleEnvelopeOwner.hpp/.cpp`, injected tests and a separate
build driver. `TerminalEnvelopeSession` exclusively contains the unchanged
TerminalSessionOwner and collector; neither inner owner has an external accessor.
Envelope cleanup is private/friend-only and task disposal first checks actual
collector closure. No raw target names or buffer view exported by the session.

- `ReceiveOutcome`: preserves raw/base/shortage bits, distinguishes no-message,
  queued, partial, destroyed and unknown states. Impossible extra bits on success
  are Unknown. No-message/destruction never interprets stale buffer port numbers.
- Port-only decoder accounts imported reply/thread/task and supported voucher send
  contributions independently. Voucher forbids selected shape. Ordinary local
  endpoint name is not another import. Unsupported/guarded/OOL layout freezes the
  whole owner, preserving already decoded contributions. No full resource decoder.
- Full 52-byte audit bounds and code memcpy follow the selected local ABI. Audit
  structure and `structural_eligible` never authenticate sender or Invoke. No new
  MIG dispatch/output object, send or error reply is constructed, so no output alias
  can create a second reply contribution.
- One alignas(16), 256-byte buffer survives the worker and pending calls. Fixed budget
  (tests: deadline 100 ticks, slice 10 ms, max 3 attempts); only known no-message
  returns can retry. Ticks and millisecond slices are separate quantities; their
  presence does not promise return by the deadline. Shared Clock must be thread-safe.
- Cleanup uses separate contribution operations, then endpoint receive decrement
  and endpoint send release, then retained task. Any ambiguous/error cleanup freezes
  **all** remaining groups, conservatively including different names and task.
  Endpoint queue/in-flight/backup and imported-target scope remain explicit external
  assertions. No empty-queue or port-death inference. No implicit destructor action.

Final retained receipt:
`build-ae-hot-loader/single-envelope-2ras_5st/build-receipt.json`.
**28 distinct scenarios in plain/ASan+UBSan/TSan: 84 PASS executions**, all runtime
stderr empty. Cases have additional negative variants; execution count means outer
scenario executions, not claimed instruction/branch coverage. **18 retained-adapter
and 34 owner plain regressions PASS; 19 offline ledger methods PASS.**
**113 protected source/evidence pins and historical source snapshot unchanged.**
Original debugserver preflight still refuses with exactly nine previous blockers;
that profile is preserved, not mistaken for admission of the new Mach mechanism.
Exact mach_msg signature and ABI layout compile against selected SDK; compiler,
four relevant SDK headers/settings, imports and binaries pinned. This is not a
complete transitive SDK/runtime pin or installed implementation proof.
Scoped scanner exits 0/no findings for its **one supported Python file**; four
C++/header files excluded. Native acceptance comes from reviewed source and tests.

## Separate final review and corrections

Reviewed the final actual decoder, owner/provider and success/refusal integration
against SE01–SE08 after the initial passing run. Deliberately checked: field bounds
before access, packed alignment, missing/partial resources, coalesced reference
counts, lifetime through raw call, publication versus join, private disposal access,
late results, ordering of effects and reentrant cleanup.

Corrections made within this block:
1. Reserve the entire cleanup transaction before effects; reentry cannot release
   the same contribution twice. Any failed step retains task and subsequent resources.
2. Invalid endpoint name/PORT_DIED leaves endpoint accounting unresolved even though
   no envelope was imported; no guessed receive-right decrement follows.
3. Start after ECHILD or a reserved termination is forbidden. Raw receive is never
   called by those paths.
4. Make envelope cleanup private to the outer owner; rename eligibility as
   `structural_eligible` to keep it distinct from capture/sender admission.
5. Retirement before worker creation records source-proved absence of a worker;
   the join boundary establishes quiescence with zero receive calls. This is not
   a fabricated join of a thread. Started workers still require actual join.
6. Fix own voucher-test macro invocation to the exact four-argument SDK macro.
   Compile failure retained at `build-ae-hot-loader/single-envelope-_tkhbzae/commands.json`.

Initial 23-case and intermediate 25-case receipts are retained as earlier candidates,
not relabelled as final. The fresh 28-case three-build run and all affected regressions
passed after corrections. No further component defect identified within declared
provider/output/clock/external-scope contracts.

## Remaining operational boundary

Native receive/cleanup, endpoint creation, routing, task acquisition/termination,
actual child wait, target register/memory operations, AE/debugger **NOT_RUN**.
Provider receive and cleanup policies remain literal false with no activation switch.
Raw bindings are linked/compiled, not executed. A01 and cleanup-scope values in tests
are injected; no native authenticator or endpoint disposition provider exists.

Fabricated Unknown records may die in tests after threads join; a real supervisor
must retain unresolved owners/dependencies indefinitely. That durable native driver,
receiver-thread creation failure injection and general OOL ownership closure are
**NOT_IMPLEMENTED / NOT_RUN** as applicable. This pass does not establish a bounded
shutdown, sender provenance, target/thread association, registration permission,
patch/cache safety, direct D/C observation or startup-writer generation continuity.

**Finite stop:** STOP_AT_NATIVE_RECEIVE_OWNERSHIP_AND_FAILURE_DISPOSITION remains.
Reopen native receive only on a concrete applicable receive/error-disposition and
sender/endpoint resource contract. Destruction inside receive cannot be undone by
this ledger; lack of an explicit reply is not a no-disposition guarantee. No new
approval or altered failure contract is inferred. Continue exact endpoint/provenance
and original-child native integration preparation only; no repeated generic fixture
or broad kernel search.

C1/DP07 **PARTIAL**, C2/DP08 **NOT_RUN**, AE_allowed=false. No live authority consumed.

## Primary-source context

[Apple mach_msg contract](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_msg.html)
for partial/destroyed/queued receive distinctions and interrupted-timeout warning;
local MacOSX SDK `mach/message.h`, `mach/ndr.h`, `mach/exception_types.h` for actual
options, field layout and shortage masks. Published contract is not matched kernel
or libsystem provenance. Generated MIG contract remains in the protected earlier
[C1 protocol review](C1_MACH_COLLECTOR_PROTOCOL_2026-10-12.md).
