# C1 — pending acquisition owner and late-result cleanup

Scope: offline Development, C1/DP07 PARTIAL; C2/DP08 NOT_RUN. Initially clean
baseline `edff6c6`, branch `research/ordinary-plugin-discovery`. Accepted Rules
11.1.0 source `04b606845e0f73ab28b9807bb45682eae4d6ce34`: Process §1/§11,
Engineering §16/§41, Native §23; Critical ownership/concurrency risk. The user's
“делай” authorizes this offline block. Standard system interaction is already
allowed for a future applicable caller; indefinite real pending cleanup is not
adopted by this implementation.

## Defect and implementation

Retained `Supervisor::dispose()` uses the experimental deadline guard: late
successful acquisition can leave Reference::Owned while disposal returns Expired.
The new test reproduces this on the unchanged core with injected names only.

[PendingAcquisition](../experiments/ordinary_discovery/PendingAcquisition.hpp)
is a separate acquisition-only core reusing existing operation/result/binding
types. One lifecycle thread services it; a joinable worker exclusively performs
acquisition, optional PID corroboration and disposal. Operations are uniquely
owned and the clock has retained ownership. No old thread-affine core moves
between threads. Receipt names are diagnostic scalars, not a capability handoff.
No spawn, wait, attach, termination, RELEASE or Continue is implemented.

State inspection, retirement, clock checks and acceptance share a mutex. Blocking
effects run outside it. A fixed absolute continuous-tick deadline or clock rollback
irreversibly refuses acceptance. Known late references get one cleanup-only attempt
without corroboration. Definite error, unexpected nonnull/dead-name output,
ambiguity and thrown adapter results remain distinct; no automatic retry or
generic-code-to-user-cancel inference. NativeMachOperations stays unadmitted.

```text
Fresh → Reserved → CallPending → Corroborating → Accepted
                      │              │              │
                      └── retirement / expiry / failure ─┘
                                       ↓
               known reference → CleanupPending
               no reference / ambiguous accounting
                                       ↓
                                Accounted → Joined
```

Reservation is authorization commitment, not a machine-level API-entry receipt.
Timeout cannot cancel an already committed call. A notification/revision does
not transfer ownership. Cleanup can itself remain pending or fail.

## Requirements and observed acceptance

| ID | Requirement | Executed checks |
|---|---|---|
| PA01 | Dedicated worker ownership, lifecycle thread enforcement | Effect-thread assertions; wrong-thread start/inspect/close/join |
| PA02 | Lifecycle stays responsive during blocking effects | Controlled acquisition/disposal barriers; Busy join; no early reap prerequisite |
| PA03 | Immutable deadline and irreversible refusal | Exact expiry, late return, clock rollback, expiry during corroboration and after acceptance |
| PA04 | Known late reference gets cleanup only once | No late corroboration; name42 disposal; close/scope/admission loss |
| PA05 | Error/reference ambiguity preserved | Raw code5; nonnull/dead-name/ambiguous/throwing acquisition; no replay |
| PA06 | Cleanup failure never claims closure | Disposal error/ambiguity/throw; Unknown reference; no retry or reap clearance |
| PA07 | Accounting, actual join and reap prerequisites separate | Pending join refused; prerequisite only after join and safe reference accounting |
| PA08 | Dependencies retained, original artifacts/refusal preserved | Weak ownership check; native guard has zero effect receipts; preserved pins/preflight |

## Evidence and separate review

[Exact review](research/pending_acquisition_owner_review.json) retains source and
artifact hashes, compiler/SDK, commands, scanner limits, previous pins and final
reconciliation. PASS21 behavioral tests on plain arm64 and separate ASan/UBSan
and TSan builds;26 unchanged-core regressions plus ASan/UBSan;42 Python disposable
regressions. Scanner covers the new Python builder only; both C++ files are
unsupported and separately manually reviewed. No native scanner certificate.

Final review separately examined all eight criteria, thread/dependency ownership,
lock/effect boundaries, one-shot cleanup, bounded receipt indexing and clock units.
It added a defensive capacity check and dependency-retention coverage; final
source was rebuilt and rechecked. Thread-creation/OS infrastructure failure and
supervisor-crash recovery remain unperformed; their local refusal paths were
reviewed, not runtime-certified.

These checks exercise actual new core code using injected operations. They do
not prove native task API eligibility, cancellation, real child PID continuity,
final wait or AE behavior. All original protected files/native/caller artifacts,
four service snapshots and nine preflight blockers remain unchanged. Profile_v2
not adopted, episode unconsumed, AE_allowed=false and runtime_allowed=false.
No AE/debugger/dialog/native task call, installed plug-in/security change or push.
Direct D/C, ownership, generation continuity and startup-writer bridge unchanged.

## Integration boundary and finite next step

The lifecycle must keep servicing inspect()/close() to detect expiry while the
accepted worker waits. No autonomous timer or renewal exists. Clock and admission
queries must be prompt/non-reentrant. The supervisor must keep the object alive
until join_accounted() succeeds. Destruction does not detach/cancel/join; destroying
a joinable worker terminates per std::thread semantics. This is an explicit
programmer precondition and live integration blocker, not an AE failure policy.
The fixture releases its fake barriers; no equivalent real API cancellation is
established. Result accounting is not thread exit; actual join confirms exit and
can still wait for the final tail. No fixed total shutdown guarantee is made.

The reap field is prerequisite-only: false while pending/before join, after scope
loss or unknown reference cleanup. A real launcher must enforce exclusive unreaped
direct-child identity and wait authority. A true field is not a terminal receipt.

Offline PA01–PA08 closed for the exercised candidate. Live integration NOT_ADMITTED.
Next define durable supervisor/direct-child lifecycle and choose the pending-cleanup
failure policy. Standard-dialog permission does not imply indefinite retention.
Mandatory fixed-time complete cleanup means STOP before real acquisition; explicitly
accepted pending cleanup needs durable ownership, no early reap and exit accounting.
Native eligibility and later observer/service/closure gates remain independent.

Focused English consultation, if useful:

> Our acquisition-only worker passes blocking/late-return tests and retains its
> dependencies until explicit join. Expiry irreversibly disables acceptance; late
> success gets disposal only. Real task_for_pid/AE remain unadmitted. If pending
> cleanup with CLOSURE_UNKNOWN is explicitly accepted, what is the smallest concrete
> supervisor lifetime and exclusive direct-child wait contract preventing owner
> destruction/final reap while acquisition is pending? Identify the first missing
> native premise; distinguish local guarantees from cancellation/bounded shutdown.
> Use Apple primary sources.

Apple's archived [pthread_join](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/pthread_join.3.html)
describes waiting for termination;
[pthread_cancel](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/pthread_cancel.3.html)
describes state/type-dependent cancellation requests. Context only, not an installed
task_for_pid cancellation contract. This candidate performs no cancellation.
