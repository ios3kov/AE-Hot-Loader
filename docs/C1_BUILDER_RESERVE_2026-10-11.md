# C1 — bounded builder reserve summary — 2026-10-11

## Scope and decision

Baseline `b7cc1a542eb107ce94993d394686691cafc88e96`, clean
`research/ordinary-plugin-discovery`. User's “делай” reopens exactly the mandatory
reserve helper left by the [previous bounded delta](C1_BUILDER_FAILURE_DELTA_2026-10-11.md).
New body: `0x241717b98..0x241717cd4`, 316 bytes / 79 instruction words.
Context: previously retained constructor, initial builder state and unwind metadata.
No new runtime mechanism, AE/debugger/fixture launch or transitive allocator-body review.

**CONDITIONAL_LOCAL_RESERVE_SUMMARY_CLOSED_RUNTIME_UNADMITTED.** The body has only two
identified ordinary-library calls. The earlier unknown-private-callee boundary is
resolved for this helper. This does not close the whole fallback/service envelope,
all-failure restoration or register-stop freshness. C1 PARTIAL, C2 NOT_RUN; no direct
D/C receipt, retain, C→D, generation or startup-writer correspondence.

[Machine packet](research/builder_reserve_profile.json),
[separate final review](research/builder_reserve_review.json).
Production-engineering workflow/native review and context-discipline applied.
Accepted Rules 11.1.0 remain pinned to `04b606845e0f73ab28b9807bb45682eae4d6ce34`.
Adjacent rules checkout differs; its latest files do not silently replace this baseline.

| ID | Required result | Actual result |
| --- | --- | --- |
| BR01 | Exact helper bytes, boundaries, call targets | PASS: 1 function / 79 words; two complete authenticated stubs/import records |
| BR02 | Buffer fields, growth, copy/free/publication | PASS_LOCAL_STRUCTURE, conditional validity/ownership summary |
| BR03 | Size/overflow and first-call conditions | PASS_STATIC: initial request=1; 190 scalar model cases, not native execution |
| BR04 | Normal, NULL, native unwind and fatal exits | PASS_CLASSIFICATION; all-error cleanup/resume UNKNOWN |
| BR05 | Applicable unwind and constructor handoff | PASS: one frame-mode row without local LSDA/personality; two context bodies rechecked |
| BR06 | Finite scope and service decision | PASS_SCOPE: no new private callee in body; runtime admission BLOCKED |
| BR07 | Independent byte checks and separate final review | PASS_SCOPED; native product tests/CI/runtime NOT_RUN |

## Identity and direct edges

Installed Dyld.framework UUID `17fac087-ed7c-383e-b311-5b1616caec98`, cache parent UUID
`f2e86c53-6052-388b-ba71-5a0c9b569413`. Five original ranges retain path, file offset,
raw bytes and SHA256: body, two stubs and two import slots. UUID/mapping validation,
LLVM word decode, 8 fixed-word checks and 10 conditional-branch targets passed.
File/export attribution does not establish live binding or interval stability.

| Call site | Complete stub | File-attributed library target |
| --- | --- | --- |
| `0x241717c18` | `0x241720864` | `_malloc_type_aligned_alloc`, `0x18030f35c` |
| `0x241717c90` | `0x241720764` | `_free`, `0x1802f26b8` |

Both authenticated import-slot records were validated as members of the cache's v5
chains and attributed to exact exports. No other BL/indirect-call edge is present in
this body. Direct local memory operations/PAC checks are not a transitive claim that
allocation/free have no instrumentation, diagnostic or interposition effects.
Ordinary library summaries apply only under the explicit premises below.

## Buffer shape and normal growth

For helper argument R, fields are: signed backing pointer R+8, count R+16, capacity R+24.
At constructor's call, R=builder+0x68, hence fields builder+0x70/+0x78/+0x80.
The caller passes its current count+1. Count increment overflow is not checked there.

1. `0x241717ba0`: unsigned request≤old capacity returns immediately, without growth.
2. Otherwise choose capacity 16 for request<16, or the next power of two using six
   OR/shift stages and increment. `0x241717bf0` skips growth if this computed capacity
   is no larger than the old capacity.
3. `0x241717bf4..0x241717c08`: compute 64-bit `(capacity << 3)`, choose at least 16,
   add 15 and align down to 16. Call aligned allocation with alignment 16 and the
   computed size; save its returned pointer in x20.
4. `0x241717c24`: load old backing pointer/count. If count is nonzero, authenticate
   the pointer and copy exactly count eight-byte words into the new buffer at
   `0x241717c54..0x241717c60`.
5. Authenticate and conditionally free the old backing buffer at `0x241717c90`.
   This body does not invoke member destructors or ownership increments.
6. Sign the new nonzero backing pointer with its field context, or use literal zero
   for NULL. Set count=min(old count,new capacity) at `0x241717cb8`, and store capacity
   at `0x241717cbc`; restore the frame and return.

Under valid exclusive local storage, live matching allocations, valid PAC and
non-overflowing size, successful ordinary allocation/free and count≤capacity invariants,
this preserves the copied pointer words while replacing their backing buffer. It does
not establish the lifetime or ownership of their pointees. The array is a **local
snapshot builder buffer**, not the installed-effect registry vector.

## Arithmetic bounds and first selected invocation

The model checks only the identified rounding/size expressions against independent
integer bit-length arithmetic. It does not execute the target or model actual branch
selection. In particular, request=0 returns at the entry predicate; some large values
wrap the rounded capacity to zero and satisfy the secondary no-growth predicate.

For growing requests 1≤request≤2^60, rounded capacity≥request and the computed size
is exactly eight times capacity without the identified wrap. This is a sufficient
arithmetic premise, not a host invariant. Larger inputs can wrap the byte shift or
capacity computation; the code contains no general overflow refusal. Count≤capacity,
source/destination extents and exclusive access are separate premises.

The rechecked builder init zeros pointer/count/capacity before calling the constructor.
Assuming that state survives to its selected call, request=1, old count=0, old capacity=0:
new capacity=16, size=128, copy iterations=0 and no old buffer free. Under successful
allocation, the constructor appends its already allocated 96-byte member to slot zero,
then returns it. This is a conditional static handoff, not an executed allocation or
owned-member receipt in AE. No later builder population paths were added to this scope.

## NULL, unwind and fatal exits

| Path | Warranted local boundary |
| --- | --- |
| Allocation succeeds, valid state/contracts | Copy/free/field update and ordinary return as described |
| Allocation returns NULL with old count>0 | No NULL test precedes the first destination store at `0x241717c58`; under invalid-null-storage premises this cannot complete normally |
| Allocation returns NULL with old count=0 | Copy is skipped; an old nonzero backing pointer may still be freed; helper can store NULL with nonzero capacity and return without an explicit error report |
| Selected initial NULL case | Helper can return the NULL/capacity16 state. Caller proceeds to its authentication/append sequence; no valid successful append is established. Do not guess whether PAC trap or invalid store is the first failure |
| Ordinary allocation/free throws or nonlocal failure | No local EH cleanup restores prior fields or frees every partial resource; no new guarantee is inferred |
| Invalid PAC/storage, allocator fatal exit, return authentication failure | Ordinary cleanup and fallback resume are not promised |

The actual allocator result/failure path is unobserved. The local SDK declares
malloc_type_aligned_alloc nullable. Apple's [archived malloc documentation](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/malloc.3.html)
supplies the general allocation/free context; it is not version-matched proof of this
typed allocator's implementation. No allocation failure was injected or observed.
There is no status-result check at the caller; the helper is not a checked transactional
realloc interface. The old buffer is freed before new fields are installed.

Compact unwind row `0x04000003` covers the helper, with no personality or LSDA.
Original metadata and LLVM decoding agree. The row is frame-mode; no selected DWARF
FDE/action table needs decoding for this function. Absence of LSDA is not nounwind.
The prior constructor/builder/fallback and outer-callsite findings remain applicable:
no established all-native/fatal task-resume guarantee follows from this delta.

## Review, service boundary and next decision

Explicit premises: applicable ordinary ABI/library contracts without relevant
interposition; valid exclusively accessed local storage; matched allocation/free
ownership; applicable PAC. Do not assume allocation succeeds, all calls cannot throw,
fatal paths perform cleanup, loops have fixed latency or task_resume succeeds.

Separate review distinguishes raw pointer-word relocation from pointee ownership,
first-call arithmetic from all later requests, nullable declaration from actual failure,
helper return from successful constructor append, and file bindings from live ones.
The remaining callback/parser/once/lifecycle, task-control balance, raw patch/protection/
cache, register freshness and full closure gates are not rescored as passed.

**Stop further helper expansion here.** The local reserve frontier is resolved
conditionally; the next decision concerns the service-role profile and preservation of
the reader stop through metadata work, not another allocator/fixture detour. A profile
may explicitly permit fallback task-control and disposable failures only if separately
established stop-context freshness and remaining operation/closure evidence qualify
its actual capture. No such fresh capture contract is established by this packet.

AE/debugger NOT_RUN; `AE_allowed=false; runtime_allowed=false`.
Disposable approval remains unconsumed. Product behavior unchanged; native product tests,
scanner and CI NOT_RUN. No push/merge/release and no new installable artifact.
