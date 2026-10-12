# R2: kernel trailer and DEFAULT subject pairing

Baseline `0959de0`, branch `research/ordinary-plugin-discovery`; rules 11.1.0
at `04b606845e0f73ab28b9807bb45682eae4d6ce34`.
Scope: one file-only origin/subject review following the supplied Astra attachment
`9f9f620d-6a0d-42b6-a355-46f7559ef8e4`. The attachment is research input, not new
runtime authority. Production-engineering research/verification and context-discipline
checkpoint guidance applied. Earlier owner code, receipts and stop decisions preserved.

**Result: bounded review PASS; R2 exception origin NOT_ADMITTED.** There is a precise
SDK token candidate and a published DEFAULT subject-pairing route. Neither establishes
that a prospective received envelope originated from that route in the installed
kernel. No authenticating predicate implemented and no native operation performed.

## Acceptance and evidence

| Criterion | Inspected result |
|---|---|
| R201: named local SDK token declarations and trailer sizes | PASS, arm64 syntax-only compilation |
| R202: published user/kernel trailer initialization distinguished | PASS, pinned source extracts |
| R203: DEFAULT task/thread argument pairing | PASS for published source only |
| R204: forward implication separated from received-message attribution | PASS; reverse inference explicitly refused |
| R205: installed applicability and proposed assumptions named | PASS documentation; applicability UNKNOWN, A02 not adopted |
| R206: prior artifacts preserved and independent final review | PASS, 127 hashes unchanged |

Fresh receipt: `build-ae-hot-loader/r2-origin-review-dw4j0df1/review-receipt.json`.
Six complete Apple source files retained with URLs/digests and four numbered extracts.
Initial sandbox download failed DNS; successful bounded download supersedes only that
fetch attempt. Wrong-path searches were corrected; they are not absence evidence.
Syntax check has no executable or API calls. No new generic fixture/sanitizer campaign.

Installed read-only identity: OS `25G83`, Darwin `25.6.0`,
`xnu-12377.161.14~5/RELEASE_ARM64_T6000`. Published revision below is
`43a90889846e00bfb5cf1d255cdc0a701a1e05a4`; correspondence is **UNKNOWN**.
This review does not newly attribute any installed kernel instructions.

## 1. Token candidate: an SDK declaration, not an origin proof

Selected Xcode SDK `usr/include/mach/message.h:498–524,601–605` declares
`KERNEL_AUDIT_TOKEN_VALUE` and `KERNEL_SECURITY_TOKEN_VALUE`, alongside invalid/unset
audit initialization. Syntax-only compilation verifies use of these named initializers
and sizes: audit token 32, security token 8, audit trailer 52 bytes. Header and compiler
digests are retained. No remembered numeric token pattern is needed.

Audit subject fields remain opaque: semantic field interpretation requires the
appropriate BSM interface. The named initializers supply a **whole-value comparison
candidate**, not a documented exception authentication API. It must not be applied to
zero-initialized or stale buffer bytes and promoted to kernel-origin evidence.

Published [message.h](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/message.h)
provides source context; local SDK declarations are the compilation authority.

## 2. Concrete published trailer paths

In [ipc_kmsg.c](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/ipc/ipc_kmsg.c),
`ipc_kmsg_init_trailer_and_sign` (536–563) chooses named kernel tokens for
`sender == TASK_NULL`; otherwise it takes security/audit tokens from the sending task.
User copy-in invokes it with `current_task()` at 2270; kernel copy-in invokes it with
`TASK_NULL` at 5168. A kernel reply path also invokes it at 4599. Trailer formatting
preserves these fields in the inspected conversion slice.

This establishes distinct published initializer paths. It does **not** close all
possible task-token collisions, mutation or installed copyout paths. More decisively,
the kernel template is used beyond exception delivery: kernel-pattern equality is
not DEFAULT-exception specificity, even if kernel origin were separately established.

In [kern/ipc_mig.c](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/kern/ipc_mig.c),
`mach_msg_rpc_from_kernel` (563–571) reaches `kernel_mach_msg_rpc_common`, which
performs kernel copy-in before sending. Its comment identifies the client-side
KernelUser routine use. The interface
[mach_exc.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/mach_exc.defs)
selects KernelUser under `KERNEL_USER` and declares DEFAULT routine ID 2405 with
thread/task descriptors and bounded 64-bit codes. **The exact installed generated
client and its binding to this RPC implementation have not been attributed.**

Existing local `mach-collector-review-u27dpz7x/mach_excUser.c` is a user-side MIG
artifact using ordinary `mach_msg`; it proves its own layout, not the installed
kernel's generated sender. These artifacts must not be substituted for one another.

## 3. Concrete published DEFAULT pairing

[exception.c](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/kern/exception.c)
assigns `task = get_threadtask(thread)` at 252. DEFAULT (348–383) converts that task
and that thread, then passes both to `mach_exception_raise` on the code64 branch.
Developer-mode/corpse selection supplies control ports; its other branch supplies
read ports. Received names therefore must not automatically be treated as control
rights or compared to the supervisor's retained control name.

This is a **forward, published-source pairing**: the route supplies the selected
thread and its task. It does not establish the inverse claim that an envelope with
ID 2405, two descriptors and matching-looking tokens was emitted by that route.
No actual route, imported capabilities or subject identity were observed here.

## 4. Prospective predicate and explicit missing premises

The following is a specification only; the owner facade still has no sample acceptance
path. Before a candidate could be accepted, its actual successful receive, bounded
audit trailer and exact message layout must be established independently. Failure,
partial imports and unknown resources retain the existing R1/R3 obligations.

Then require these separate layers:

1. **Origin rule:** applicable native receive semantics supply the genuine trailer;
   an ordinary sending task cannot forge/collide with the accepted kernel pattern.
2. **Exception specificity:** the concrete endpoint/capability/registration interval
   excludes a different kernel producer supplying a structurally matching message.
   Kernel-pattern equality and planned send-right distribution alone do not do this.
3. **Subject binding:** applicable DEFAULT delivery pairs the imported thread with
   its owning task. A prior retained-task membership selection plus uniquely matched
   kernel thread ID and retained selected-thread contribution must be established.
   Imported-thread identity and task corroboration require separately admitted queries;
   neither local name equality nor `pid_for_task` alone supplies task-object identity.
4. **Invoke attribution:** active frozen anchor, actual PC/site, selected key and fresh
   ancestry must bind that subject to the exact genuine Match invocation. Thread identity
   alone supplies no Invoke generation or reader-load receipt.

**Strict first missing artifact:** an applicable origin rule for the received trailer,
including installed correspondence or an explicitly accepted alternative premise.
Even supplying it would leave exception specificity and actual subject/Invoke evidence
open. Endpoint queue/in-flight cessation remains R3, not an R2 token consequence.

### A02 proposal — NOT ADOPTED

If strict installed attribution cannot be supplied, the smallest explicit conditional
alternative is to assume, for one exact episode:

- Native receive/trailer semantics follow the reviewed sender split, with no ordinary
  task collision/forgery of the accepted kernel token pattern.
- DEFAULT delivery follows the reviewed subject pairing and relevant generated-client
  route on the installed kernel.
- During the independently identified endpoint interval, a structurally accepted
  kernel-origin message is produced by that selected DEFAULT registration, not another
  kernel producer. Actual endpoint/registration receipts remain required.

These are three disclosed assumptions, **not** facts created by tests or permission to
skip actual receive/layout/thread/Invoke evidence. A02 remains PROPOSED_NOT_ADOPTED.
User's existing A01 concerns same original task/image through terminal wait; it supplies
none of these origin premises. No new assumption or authority silently consumed.

## Separate final review and finite disposition

Reviewed the report against R201–R206 and retained extracts independently of the syntax
check. Corrected the tempting overclaim that KernelUser interface declarations and a
user-generated MIG artifact establish the installed sender. The report now keeps that
binding unverified. Also verified that the kernel initializer has a non-exception use;
the proposed predicate cannot equate kernel-pattern with DEFAULT origin.

**STOP_R2_KERNEL_EXCEPTION_ORIGIN_UNESTABLISHED.** Native provider remains literal false;
no authenticator implementation, receive, ports/registration, task/thread query,
termination, target-memory/register access, AE/debugger or actual child work: **NOT_RUN**.
No live authority consumed. `AE_allowed=false`; C1/DP07 PARTIAL, C2/DP08 NOT_RUN.
Direct D/C NOT_OBSERVED; startup-writer correspondence and generation continuity UNKNOWN.

Next: review the concrete endpoint creation/distribution/registration history against
layer 2, stopping at the first absent receipt; this can identify the exact prospective
episode for an A02 decision. Do not repeat token fixtures, acquisition trials or expand
the unmatched kernel into a general survey. Native acceptance cannot proceed from this
file-only report; remaining R1/R3 and patch/capture/closure gates stay mandatory.
