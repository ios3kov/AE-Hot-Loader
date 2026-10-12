# C1 — separate terminal disposition preparation

Baseline `830d63d` on `research/ordinary-plugin-discovery`. Rules11.1.0, source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`, remain applicable. User's latest
“выполняй” authorizes the proposed **offline preparation**, not a new AE episode.
Production-engineering workflow, native review, behavior testing, architecture,
quality gates and scanner plus context-discipline applied.

**PASS_OFFLINE_TERMINAL_CONTRACT; BLOCKED_BEFORE_MUTATION.** The distinct
terminal-only ordering is specified and checked. Native termination, receive,
rights disposal, original-child wait and AE launch were **NOT_RUN**. This block
does not implement a Mach collector or make an operational adapter admissible.
C1/DP07 remains PARTIAL; C2/DP08 remains NOT_RUN. No approval consumed.

## Scope and requirements

The supplied consultation identifies a real change in contract: after the first
route/patch mutation, the candidate would never resume for normal service. A
selected sample or capture refusal would instead retire capture and lead to
identity-bound termination and independently evidenced closure. The old
normal-continuation profile remains STOP_BEFORE_ROUTE_MUTATION; no route-restore
exclusivity has appeared. Terminal disposition is a **candidate**, not adopted
live authorization or evidence that arbitrary exception routing is permitted.

| Requirement | Observable acceptance within this preparation | Result |
|---|---|---|
| TD01 Separate profiles | New files only; no old launcher, admission or approval edits | PASS |
| TD02 Target-directed termination | Exact episode/task/child binding assertions, one reserved operation; no PID signal fallback/retry | PASS offline ordering; native binding/admission NOT_RUN |
| TD03 Independent terminal evidence | API result never substitutes for exact terminal original-parent wait or applicable same-task death evidence | PASS offline; actual evidence NOT_RUN |
| TD04 Pending worker lifetime | Reap may precede result/join; borrowed contributions remain held; expiry does not cancel pending calls | PASS offline; native joins/retention NOT_RUN |
| TD05 Envelope accounting | One reply contribution, output alias; late imports accounted; ambiguous ownership prevents closure | PASS offline; actual receiver completeness NOT_RUN |
| TD06 Local disposal | Type-specific receive removal, per-contribution deallocation, task last; failures are not retried | PASS offline + SDK signatures; actual disposition NOT_RUN |
| TD07 Finite stop/preservation | Original preflight byte-for-byte result unchanged,87 prior pins unchanged; later patch/cache gates remain | PASS preservation; observer BLOCKED |

The ledger validates **order of supplied assertions**. A string naming a receipt
is not authentication, provenance or operational permission. It cannot detect a
native resource omitted from the input. Its positive label is
`CONSISTENT_OFFLINE_CLOSURE`; native closure remains NOT_RUN and AE_allowed is
always false. Incomplete input returns RETAIN_PENDING_OR_UNKNOWN. Invalid
ordering raises Refusal. No Mach symbol, launcher or activation flag is exposed.

## Why old owners cannot simply be connected

1. `OriginalChildAcquisition.hpp` disposes the acquired task contribution in its
   acquisition worker before join. Its real narrow episode already released
   name4099. There is no surviving right to reuse for observation/termination.
2. `OriginalChildOperations.hpp::terminate` is intentionally inert. Its disposal
   path correctly reserves once and permits cleanup of an existing owned
   contribution after acquisition expiry; keep it unchanged.
3. `SessionOwner.hpp::wait_allowed` requires the acquisition worker joined,
   result accounted and reference absent/released. Applying that gate to a
   terminal collector would force release **before** the death evidence needed
   for held-envelope disposal. A separate terminal wait policy is required.
4. `TaskControlSupervisor.hpp` calls `ready()` for both termination and disposal;
   admission/deadline/retirement checks belong to that older profile. Capture
   retirement must not erase new terminal responsibilities or prohibit local
   cleanup merely because the capture deadline passed. Conversely, cleanup
   responsibility never supplies missing authority for target destruction.
5. `NativeTaskControl` remains permanently runtime-unadmitted. Do not toggle it,
   mark old `image_continuous` true or reuse an old authorization document.

## Prospective transaction, with separate evidence boundaries

One native supervisor would own the original direct child's wait authority and
the newly acquired task-control contribution in the same process. One serialized
lifecycle owner reserves actions and controls final reap. Capture/receive and
termination workers borrow explicit contributions; no exported task-control
port or competing reaper is introduced.

Before mutation, require applicable caller eligibility, newly corroborated
task/child/image association, the frozen owned invocation, exclusive disposable
session scope, actual exact-thread selection and admitted arming operations.
Neither old PID/birth receipts nor a later pid_for_task sample establish a
continuous no-exec/task association. This preparation supplies none of these
new live facts. Binding generation is an obligation, not a counter inferred
from equality of numeric port names.

```text
new binding + operation authority + retained task/endpoint/receiver
→ first admitted mutation: terminal-only
→ selected attributed sample OR capture refusal/expiry
→ irreversible capture retirement
→ reserve one task_terminate on that retained task (if target still live/bound)
→ independently wait exact original child, using original parent's wait authority
→ retire all future child-directed operations immediately on terminal reap
→ establish applicable death of the same task generation
→ account operation results and actually join termination/receive workers
→ dispose held local references and the private endpoint's receive contribution
→ dispose final retained task reference
→ close only with complete local accounting
```

Termination result0 is an API result, not a wait/reap/death receipt. An error
does not establish death either. Independently evidenced natural child exit
can obviate an unstarted termination; never start termination after confirmed
reap. A previously reserved call can return after reap because it addresses a
retained task object, not a recyclable PID. Its output storage, worker and task
reference must survive until real result/join. No automatic retries, PID kill,
UI quit, Continue or exception reply are part of this terminal-only ledger.

`waitpid(exact_pid, ..., WNOHANG)` requires independent original-parent/exclusive
reaping authority. Zero, EINTR and stopped status are not terminal. ECHILD is
unknown closure, not successful reap. A terminal result must name the exact
child and satisfy WIFEXITED/WIFSIGNALED. Task death/association requires its own
applicable evidence; a dead name alone does not replace child terminal status.
This report does not claim that two endpoint observations prove continuity.

No bounded return is promised for a pending native operation. On ambiguity or
nonreturn, retain the owner, borrowed storage and references; report
CLOSURE_UNKNOWN operationally. Capture deadlines are fixed and retire capture,
not ongoing native obligations. Loss of target binding prohibits destruction;
it does not permit using PID as an alternative address.

## Held envelopes and receive endpoint after confirmed death

Before the death/reap/worker boundary, hold messages and reply rights rather
than dropping them to wake a waiting thread. No KERN_SUCCESS, failure reply or
MIG_NO_REPLY is sent. The generated output reply header aliases the request's
one send-once contribution; it is not a second reference to dispose.

The prospective bounded DEFAULT decoder must account for each imported
task/thread descriptor, reply contribution, saved-route reference and any
other received resource. A rejected parser or failed receive does not prove
that no rights were imported. Unknown receive-error ownership, oversized
messages or unsupported descriptor shapes leave accounting UNKNOWN.

Receiver termination must come from a reviewed receive loop and actual join,
not destroying its endpoint while it still borrows it. A prospective finite
receive timeout permits checking terminal retirement; it proves neither an
empty/in-flight barrier nor an absolute native return bound. Interrupted or
nonreturning operations retain the worker. This loop is not implemented here.

After confirmed same-task death, exact child reap and all borrowing-worker joins:

- Drop each held send/send-once/dead-name contribution once, using
  `mach_port_deallocate`. Never separately destroy the prepared output alias.
- Remove the private endpoint's **receive** contribution with
  `mach_port_mod_refs(self, endpoint, MACH_PORT_RIGHT_RECEIVE, -1)` under a
  demonstrated no-backup/notification-transfer setup. Queue disposal is an
  effect of this operation; an empty queue snapshot is not the evidence.
- Account separately for any own endpoint send references sharing its name;
  after receive destruction they may be dead-name references. The SDK
  documents deallocate's type deduction. Do not deduplicate acquired
  contributions solely by equal numeric names.
- Release the final task contribution after all other local obligations.
  A cleanup failure/ambiguity is reserved once and leaves UNKNOWN, without
  a destructor retry or treating process exit as proof of local accounting.

`mach_port_destroy(name)` destroys **all** rights associated with that name
and allows recycling. It is therefore deliberately outside this per-contribution
plan. This distinction is checked against the exact local SDK's mach_port.defs.
Actual queue/notification/receive-error effects still need native adapter review;
the synthetic ledger does not establish installed-kernel behavior.

## Verification and separate final review

Evidence: `build-ae-hot-loader/terminal-disposition-dvi9gq2m/review-receipt.json`;
raw commands and scanner report retained beside it. Tracked index:
[terminal_disposition_contract.json](research/terminal_disposition_contract.json).

- 19 unittest methods PASS, including hostile order/identity/ownership subcases.
  They cover result0 without death, error without death, independent natural
  exit, wait before pending-result/join, late message imports, cleanup after
  expiry, wrong child/generation, ECHILD, malformed closure, duplicate/retry,
  reply alias, coalesced name contributions and forbidden continuation.
- Local SDK27.0 arm64 C11 syntax assertions for task_terminate,
  mach_port_mod_refs, mach_port_deallocate and waitpid PASS.211 actual SDK
  dependencies/settings/defs pinned. No object/executable produced by this
  signature check and no native function executed.
- 87 preserved source/artifact pins PASS unchanged; original preflight returns
  the identical nine blockers/AE_allowed=false. Scanner exit0, zero findings
  in the four new source files; this is not a native semantics certification.
- Separate final review considered the result-before-reap circularity,
  release after pending termination, receiver join-before-endpoint-disposal,
  late imports, output aliases and coalesced names. The checker was corrected
  to permit accounting late imports from a still-pending receiver, while
  refusing new acquisition after retirement. Review also corrected ECHILD to
  retire future wait/target requests, without blocking already-pending result
  accounting. Final affected suite rerun PASS.

## Finite disposition and next edge

The **design preparation** is complete for TD01–TD07; live transaction is not.
First outstanding artifact: a separate retained task/child binding and native
termination/receive-disposal adapter whose actual operation ownership matches
this sequence. Review that concrete adapter and pending-output/receive-error
semantics before proposing an episode. Another generic fixture, original
acquisition-only repeat or routing get/check/set sequence is not the next step.

Global patch exposure to other threads and remote instruction-cache coherence
**when arming** remain subsequent independent gates. Terminal death would remove
restoration for later execution only after it is established; it cannot turn an
unattributed sample into the selected reader's D/C receipt. No direct D/C,
C→D ownership, generation continuity or startup-writer bridge gained here.

Primary API context: [Apple task_terminate](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/task_terminate.html),
[wait](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait.2.html),
[port reference operations](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/mach_port.defs),
[port destruction](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_port_destroy.html)
and [mach_msg ownership](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_msg.html).
These are contract context, not matched running-kernel proof. Exact signature
and source distinctions above are grounded in the pinned installed SDK inputs.
