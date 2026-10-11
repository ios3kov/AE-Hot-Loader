# C1 — supervisor-held task-control candidate contract — 2026-10-11

## Decision and scope

**TASK_CONTROL_IDENTITY_CANDIDATE; ACQUISITION_NOT_ADMITTED.** Direct acquisition
by the actual supervisor before attach is a concrete API candidate for addressing
exceptional termination to a task object. It is not an implemented launcher,
successful acquisition receipt, terminal-status observation or final-reap proof.

Baseline `befe041623ff58b3f139302259a4b7d778315941`, clean research branch;
Rules11.1.0 source `04b606845e0f73ab28b9807bb45682eae4d6ce34`. Context-discipline
and production-engineering architecture/native ownership guidance applied.
This block prepares a Critical prospective mechanism, Development/file-only.
No AE/debugger/fixture launch, task-port operation, live process read, signal,
security/signing change, native build/install, CI, push, merge or release occurred.

The old retention route remains **STOP_NO_NEW_SPANNING_RETENTION_EDGE**.
Operational **STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY** remains. Existing
preflight/controller/profile stay unchanged, AE_allowed=false/runtime_allowed=false.
The approved one disposable episode remains unconsumed. C1 PARTIAL/C2 NOT_RUN;
DP07 PARTIAL/DP08 NOT_RUN; direct D/C and startup-writer correspondence unchanged.

## Consultation reconciliation

The supplied answer separates task-object termination identity from BSD parent/wait
ownership. That distinction is useful. Its conditional suggestion to add
`CLOSURE_UNKNOWN` needs reconciliation with our existing artifacts:

- `disposable_controller.py` already finalizes incomplete terminal/resource
  evidence as CLOSURE_UNKNOWN; it never calls that MODEL_SUCCESS.
- Proposed profile v2 FAILURE_CLOSE already requires absence **or explicit
  CLOSURE_UNKNOWN**. The profile is not adopted or executable admission.
- The approved proposal already permits an accepted local sample to survive
  later closure failure as LOCAL_SAMPLE_ACCEPTED_EPISODE_FAILED; a deadline is
  not proof that termination completes, and no new launch follows unknown closure.

Thus reporting exceptional closure as unknown does not require a fresh generic
failure-disposition approval within the previously authorized episode. This does
not establish a live acquisition/cleanup mechanism, authorize authentication or
security changes, adopt v2, or reduce normal-success closure acceptance.
**Known incomplete closure is a failed episode, not a way to bypass prelaunch gates.**

The current supervisor is an offline Python model with a refusing adapter.
No pinned native supervisor implementing this acquisition exists in the reviewed
scope. The historical `debug_state_readback.cpp` is an external, fixture-only
register observer using PID/birth/path checks, not a direct-child lifecycle owner.
Its recorded task_for_pid results are5. They neither demonstrate this candidate
nor prove all prospective supervisors are denied; do not reuse it as a launcher
or repeat its query as a new admission experiment.

## Sources and applicability

[Apple's debugging-tool entitlement documentation](https://developer.apple.com/documentation/BundleResources/Entitlements/com.apple.security.cs.debugger?language=objc)
identifies task_for_pid and describes target restrictions and possible administrator
authorization. That is API/policy context, not proof that our prospective caller
has usable rights. No caller signing/entitlement or target classification is inferred
from debugserver privileges or historical AE ad-hoc signing.

[Apple task_terminate manual](https://raw.githubusercontent.com/apple-oss-distributions/xnu/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/task_terminate.html)
specifies a task send right as its target. Object-addressed termination is the
candidate identity property, conditional on a correctly acquired, continuously
owned and applicable right; it is not a BSD final-wait result.
[Apple mach_port_deallocate manual](https://raw.githubusercontent.com/apple-oss-distributions/xnu/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_port_deallocate.html)
describes release of a user reference, including a send right that became a dead
name. The name's integer must not outlive its owned reference in the command ledger.
[Apple wait manual](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait.2.html)
distinguishes terminal, stopped and ECHILD outcomes. These sources do not establish
installed-kernel correspondence, AE eligibility or the post-attach reaper topology.

## Reviewable candidate contract

| ID | Required protocol/evidence | Present disposition |
| --- | --- | --- |
| TC01 | Exact supervisor binary/hash/architecture/signing/entitlements and permitted acquisition-service scope | NOT_PREPARED; first concrete artifact gap |
| TC02 | Direct spawn of pinned AE; exclusive unreaped-child interval through acquisition; one serialized lifecycle owner; no competing wait, automatic disposal, unexpected exec or unaccounted reaper | NOT_IMPLEMENTED/NOT_PROVED |
| TC03 | Supervisor calls task_for_pid once before attach; success plus its owned send-right reference, pid_for_task corroboration and unchanged process/image/episode binding | NOT_RUN; no usable-right receipt |
| TC04 | Separate task-capability state and BSD wait-authority state; no post-attach PID fallback, reacquisition, transfer or stale-name use | SPECIFIED_ONLY |
| TC05 | Exceptional task_terminate only with retained applicable capability, still-owned disposable scope and serialized irreversible attempt | SPECIFIED_ONLY; authorization/API success not demonstrated |
| TC06 | Separate termination result, target terminal status, supervisor final wait, backend terminal/final wait, and each resource disposition | SPECIFIED_ONLY; terminal/final-reap route unresolved |
| TC07 | Release exactly each owned reference; ambiguity retires commands and reports UNKNOWN, without replay; no implicit notification resources | SPECIFIED_ONLY |
| TC08 | Preserve normal-success completion/restoration/quit/absence; incomplete failure closure stays failed/unknown with no subsequent launch | PASS existing policy/code reconciliation only |

TC02 is a maintained lifecycle premise, not repeated PID/birth checks. The actual
supervisor must account for SIGCHLD disposition, reaping handlers/libraries and
concurrent waits; automatic disposal or unknown ownership refuses acquisition.
The current model's EXCLUSIVE_UNREAPED_CHILD label is not its operational proof.
pid_for_task corroborates an already-bound right; numeric equality cannot repair
a lost acquisition interval.

Prospective task-capability states, separate from BSD wait authority:

`EMPTY → ACQUIRE_ATTEMPTED → BOUND → TERMINATION_ATTEMPTED → RETIRED`

Normal episode closure may instead retire BOUND directly after disposing of its
owned reference; no exceptional termination request is required. Retiring command
authority does not erase an outstanding/unknown reference from the resource ledger.

Any unsuccessful/ambiguous acquisition or loss of right/image/scope validity
retires execution authority and enters refused/unknown cleanup. A successful
termination request does not retire BSD wait authority as if a terminal wait had
occurred. Attach may invalidate BSD child authority without automatically erasing
the separate task reference; its continued validity still requires evidence.
No state is supplied by controller-authored ACK text alone.

The right is retained in the acquiring supervisor; AE never exports
mach_task_self and debugserver never transfers its right. The design uses no
dead-name notification, target-memory query, suspend/resume or destructive probe
to test authority. Port reset/death, failed MIG result and local name reuse are
failure cases, not permissions to reacquire by the former PID.

Before a disposal call, retire queued uses and reserve the attempt in the same
serialized owner. Record the return or ambiguity separately. Deallocation success
cannot prove task termination; a repeated deallocation of a stale integer might
refer to a different right and is forbidden. Unknown target work prevents
exceptional termination even if the task object is correctly identified.

Keep existing fixed continuous-clock budgets and phase caps; no renewal on
attach/stop/interruption. Deadline expiry refuses progress; it does not guarantee
completion of acquisition, termination or reaping. No automatic retry or second
episode is introduced.

## Acceptance and finite next artifact

This contract is complete only as **design preparation**: the task/wait/resource
axes, refusal transitions, existing failure policy and unresolved premises are
explicit. [Machine contract](research/task_control_contract.json) pins the supplied
answer and reviewed local artifacts. [Separate review](research/task_control_contract_review.json)
checks consistency, protected files and the unchanged executable preflight.
No runtime criteria above receive PASS from a source link or document checker.

The first missing artifact is a **pinned actual supervisor acquisition plan**:
its concrete binary/signing/entitlements, unchanged-security eligibility and service
scope, direct-child ownership protocol and refusal/owned-right cleanup. Offline
implementation review cannot fabricate a successful acquisition receipt.

Do not enable a prospective acquisition run until that artifact and its permitted
closure path are reviewed. Do not request another blanket disposable approval;
resolve only a concrete new authorization interaction if one is actually needed.
If the candidate cannot meet its identity/service prerequisites under unchanged
security, stop it. Do not reopen broad kernel analysis or export-task-port routes.

Native/runtime/CI checks NOT_RUN; no deliverable executable source changed.
Eight protected artifacts and the prior byte packets remain unchanged. Existing
preflight still refuses with nine blockers. This contract changes neither ECHILD
interpretation nor direct-reader/startup-writer evidence.
