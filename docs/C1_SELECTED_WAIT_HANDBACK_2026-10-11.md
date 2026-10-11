# C1 — selected wait hand-back and local cleanup bypass — 2026-10-11

## Decision and scope

**CONDITIONAL_SELECTED_WAIT_HANDBACK_AND_LOCAL_CLEANUP_BYPASS.** Three
independently extracted installed-file bodies supply a positive, selected-path
handoff: the wait body reaches saved-parent lookup, then calls the previously
attributed parent/list replacement helper. That helper's caller returns through
its local epilogue without traversing its alternative destructive cleanup blocks.

**CONTINUOUS_RETENTION_UNPROVED; STOP_BEFORE_CONTINUOUS_CHILD_RETENTION.**
The recipient is the process returned by `_proc_find(saved_pid)`. Neither that
numeric PID nor this local path proves the recipient is the original supervisor
generation, that the child remains undisposed until its later wait, or that only
the supervisor may perform final reaping. Unexpanded callees are not whole-lifetime
guarantees. No detach/tracer-death/competing-reaper expansion follows this packet.

Baseline `3af11c61a427a46a3c668a8474dc16718a7cd9f4`, clean
`research/ordinary-plugin-discovery`; adopted Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Context-discipline and
production-engineering workflow/native ownership review applied to this critical
prospective observer, Development/file-only delivery. Consultation claims were
checked against retained bytes rather than accepted as runtime evidence.

Operational **STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY** remains. Controller,
ECHILD refusal, profile v2 and runtime gates are unchanged. C1 PARTIAL, C2 NOT_RUN,
DP07 PARTIAL, DP08 NOT_RUN. AE_allowed=false/runtime_allowed=false; the previously
authorized disposable episode is unconsumed. No AE/debugger/fixture launch,
attachment, signal, live process read, native build/install, CI, push, merge or
release occurred.

## Acceptance and artifacts

| ID | Required result | Disposition |
| --- | --- | --- |
| WH01 | Verify exact file, three raw ranges and function-start endpoints | PASS file-only |
| WH02 | Attribute wrapper/wait/helper edges, arguments and copyout ordering | PASS selected conditional path |
| WH03 | Attribute saved-PID lookup/reparent and local cleanup bypass | PASS local CFG with explicit callee/predicate premises |
| WH04 | Prove continuous identity/retention and exclusive eventual final reap | UNKNOWN; finite stop |
| WH05 | Separate final review and preservation of executable refusal | PASS bounded review |

[Machine packet](research/selected_wait_handback.json) retains three complete code
ranges/4184 bytes/1046 words, 109 instruction annotations, four exact nlist/string
records and the pinned consultation. It reuses the dispatch row, parent-update
helper and accessor evidence from the
[previous packet](research/installed_attach_route.json), pinned by its committed
digest. [Separate review](research/selected_wait_handback_review.json) records
fresh file checks, independently decoded edges, selected local CFG and protected
artifact/preflight checks. Scratch derivation remains in
`build-ae-hot-loader/wait-handback-3af11c6/`.

Kernel file `/System/Library/Kernels/kernel.release.t6000`, arm64e, UUID
`12A0D395-DBB9-3050-B357-F0F9F3185660`, SHA256
`df5ee19fa7eb6713593549f61b337ab0852b5b9c3c224f63c95feaec11b9f301`.
All addresses are preferred **standalone file VAs**, not running/kernel-collection
addresses. Running-build correspondence is not freshly verified here.

| Complete interval, end exclusive | Bytes | File offset |
| --- | ---: | --- |
| `0xfffffe00078c33e0–0xfffffe00078c3420` | 64 | `0x8bf3e0` |
| `0xfffffe00078c2b6c–0xfffffe00078c3290` | 1828 | `0x8beb6c` |
| `0xfffffe00078c1ebc–0xfffffe00078c27b0` | 2292 | `0x8bdebc` |

Each raw hash matches the supplied extract independently. LLVM output words were
compared with file bytes; nearest-symbol labels were removed from annotations.
The unknown LLVM decode at `...2734` lies in an excluded cleanup block; it is not
used by the selected suffix CFG. No complete whole-body semantic decoding is claimed.

## Selected wait edge and ordering

Abbreviated addresses below have prefix `0xfffffe00078c`.

The row7 wrapper selects `B 3408→2b6c` only when its saved thread-state test
`AND 0x38; CMP 8` does not select the alternate path at `340c`. The wrapper is
not unconditional. Reuse of row7/SYS_wait4 dispatch is an installed-file conditional
ABI attribution, not an observed syscall invocation.

The wait body preserves waiter in x22, argument storage in x21 and selects child
x20 from the waiter's list. The selected path requires the child filters, clear
bit5 at child+0x474, clear bit4 at child+0x46c, and byte child+0x64 equal to **5**.
State5's terminal meaning is not newly certified by this packet.

The private helper called at `2e74` must return zero. The selected PID is stored
to syscall return storage at `2fcc` (a special global-child branch stores zero).
If supplied, the status pointer receives four bytes via exact `_copyout` at
`2fe8`, sourced from the halfword child+0x488. Its error branch does not reach
the hand-back call. Any requested resource-usage copyout must also succeed.

At `3184/31b0`, `(saved child flags >>10) &2` supplies helper flags **0 or2**, sourced from bit11 (`0x800`).
`31b4/31b8` pass waiter and selected child; direct `BL 31bc→1ebc` executes the
hand-back helper. Its normal return is followed by error result zero at `31c0`
and the wait epilogue. Other wait routes exist: status zero alone does not identify
this branch.

**Ordering correction:** kernel status copyout precedes hand-back. Completed
user-space wait-result consumption follows hand-back and syscall return. This
packet contains no observed terminal `WIFEXITED`/`WIFSIGNALED` receipt.

## Saved-parent resolution and relationship update

Helper `1ebc` preserves child in x20, waiter in x22 and flags in x19. Flags0/2
select the direct entry at `1f20`, rather than its optional bit2 lock path.
Hand-back further requires clear saved child bit5, nonzero saved PID at
child+0x484 and successful `_proc_find` at `1f74` (or its cold equivalent `2684`).
The PID is cleared at `1f50` **before** lookup. A null lookup selects cleanup.

Let P be the returned process, and G the applicable authenticated global pointer
loaded from `0xfffffe0007d50bb8`. The local comparisons select hand-back when
G is null, or flags bit1 is clear, or P differs from G. Flags2 with P==nonnull G
takes the alternative cleanup route. Authentication/storage/ordinary completion
remain premises; the global's semantic identity is not inferred from its address.

One subpath writes child PID/status and notification fields into P before joining
`24a0`. There, verified argument instructions pass `(child,P,1,0)` to direct
`BL 24b0→27b0`. The previous packet's conditional helper analysis establishes
parent/list replacement, including child+0x10 signed parent pointer and child+0x20
parent PID. P is **the process resolved from saved PID**, not proven to be the same
original supervisor instance. No artificially retained process owner is added.

## Local positive bypass and first missing premise

Starting at `24a0`, the selected suffix clears bit0x10 at child+0x46c at
`2574–257c`, calls exact `_proc_rele` with **P** at `25fc`, and reaches `RETAB`
at `2640`. Flags0/2 force `2608→2624`; the optional final relock tail is excluded.
The bounded CFG includes both outcomes of the remaining local lock-state branches
and their cold continuations, treating called routines as normally returning under
explicit applicable ABI/locality premises.

This local route does not traverse status clearing `1fe8`, resource-pointer
clearing `2068/2078`, the alternative list/hash-unlink blocks, lock destruction,
or child-directed cleanup call `2414`. It is a positive **local control-flow
bypass**, not a transitive claim that no callee can dispose of or mutate the child.

The calls at `24bc`, `24d8`, `2570`, `25d0` and relevant lock helpers are not
expanded into lifetime summaries. Exact symbol identity for `_proc_find`,
`_proc_rele`, `_copyout` and `_proc_ucred_unsafe` does not independently prove
every transitive effect. No concurrent/asynchronous mutation may invalidate the
selected field/pointer/predicate reasoning under the conditional statement.

[Apple's published kern_exit.c](https://raw.githubusercontent.com/apple-oss-distributions/xnu/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/bsd/kern/kern_exit.c)
provides contextual `reap_child_locked` terminology and a similar saved-parent
branch. Whole-source correspondence to this installed build remains UNKNOWN;
that source is not substituted for the retained instructions.

The first missing operational premise is **continuous selected-child retention
and original-parent generation continuity**, including unexpanded callee and
intervening lifecycle effects. Stop here. No ECHILD relaxation, final-reap
exclusivity, direct AE D/C receipt or startup-writer/member bridge follows.

## Final reconciliation

The supplied concrete edge justified one finite continuation and yielded a new
selected-path hand-back witness. It did not close WH04. Eight protected
controller/profile files remain byte-identical to baseline. Existing offline
preflight still refuses launch with nine blockers. Native/runtime tests and CI
are NOT_RUN; executable behavior did not change. No repeated attach fixture or
automatic larger kernel analysis is scheduled by this result.

## Review correction and finite closure — 2026-10-11

Independent consultation of commit `90a0a76b38b8eae4215c1779fdf28be8126e5899`
identified an operand-reading defect: the report's `>>16`, packet's bit17 and
review's claim of a correction to bit17 were wrong. The retained raw bytes and
instruction annotation were already correct. Fresh word decoding establishes
`3184: 0x530a7f35 = LSR w21,w25,#10` and
`31b0: 0x121f02a2 = AND w2,w21,#2`; thus the source bit is decimal11,
mask0x800. The earlier review checked byte equality and the downstream flags
range but missed the inconsistent upstream semantic annotation. These affected
current artifacts are corrected explicitly; committed historical evidence is
preserved. All32 single-bit inputs independently confirm the source-bit mapping.

Flags remain0or2, so the selected suffix CFG and local cleanup-bypass conclusion
survive. The corrected packet and fresh review bind this correction to its
consultation and preserve all raw-range hashes. No runtime result is added.

**STOP remains the finite disposition.** No supplied new edge identifies a
child owner or lifecycle exclusion spanning hand-back to final supervisor wait.
Nearby unexpanded calls are not a supported next retention slice merely because
of their location. Do not repeat or automatically widen this route.

The consultation proposes a separate supervisor-owned task-control right acquired
and authenticated before attach. This is **an unadmitted candidate**, not a claim
that acquisition works for AE or that the right establishes BSD retention/reaping.
The next useful design artifact would need: an exact acquisition/authority and
object-identity contract; bounded failure disposition and right cleanup; and a
separately admitted terminal-status/final-reaping evidence path. Backend status or
dead-name notification alone must not be promoted to existing closure acceptance.
No executable profile, user authorization or runtime gate is changed here.
