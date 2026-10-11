# C1 — builder failure/unwind delta — 2026-10-11

## Scope, acceptance and finite decision

Baseline `0ec3db06f00e3d300cc7a6eb74845ad04f465080`, clean
`research/ordinary-plugin-discovery`; rules 11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Production-engineering native review,
workflow and context-discipline applied. This implements the bounded continuation in
the supplied Astra consultation, checked against installed files rather than accepted
as independently verified machine evidence. No runtime operation or client change.

New code bodies **only**: `0x24171e57c`, `0x24171e6e8`, `0x24171568c`.
Context reuses the [installed method packet](C1_DYLD_METHOD_SCOPE_2026-10-11.md):
builder init/cleanup, fallback, snapshot core, INIT/REFRESH bridges and their three
outer wrappers. Acceptance covers partial ownership, helper effects, four cleanup
loops, ordinary/error/unwind/trap exits, resume obligation and separate INIT/REFRESH
summaries. Unknown mandatory non-library callees stop expansion.

**STOP_AT_BUILDER_RESERVE_CALLEE; LOCAL_FAILURE_SUMMARY_PARTIAL.**
Constructor's call at `0x24171e5f8 → 0x241717b98` is a concrete mandatory boundary.
Its capacity/partial-failure/throwing summary is UNKNOWN. Its body was not captured or
expanded. Two deallocation helpers have conditional local summaries; the constructor,
whole builder/fallback, observer admission and register freshness remain unclosed.
`AE_allowed=false; runtime_allowed=false; approval_episode_consumed=false`.

| ID | Acceptance | Result |
| --- | --- | --- |
| BF01 | Three exact bodies and relevant direct edges | PASS_FILE_ONLY: 3 functions  / 175 words |
| BF02 | Partial initialization and ownership handoff | PARTIAL: constructor stores/append order established; reserve summary unresolved |
| BF03 | Four cleanup counts, stride, helper effects | PASS_LOCAL_STRUCTURE; initialized/live-element invariant UNKNOWN |
| BF04 | Distinguish direct local effects from transitive task/files/callback effects | PASS_SCOPED_CLASSIFICATION under stated library premises |
| BF05 | Applicable compact unwind, DWARF, personality and LSDA | PASS_METADATA: 15 function scopes, 4 FDE/CIE joins, 3 wrapper tables |
| BF06 | Separate ordinary result, Swift error, native unwind and fatal exits | PASS_LOCAL_PATH_CLASSIFICATION; full failure restoration UNKNOWN |
| BF07 | Resume and separate INIT/REFRESH obligations | PARTIAL; no admission or fallback-exclusion proof |
| BF08 | Independent byte validation and separate critical review | PASS_SCOPED; runtime/native product tests NOT_RUN |

## Exact evidence and scope

[Packet](research/builder_failure_delta_profile.json),
[critical review](research/builder_failure_delta_review.json).
Installed Dyld.framework UUID `17fac087-ed7c-383e-b311-5b1616caec98`, cache parent UUID
`f2e86c53-6052-388b-ba71-5a0c9b569413`. Original ranges have cache path/offset, raw
bytes and SHA256. Parent/subcache UUIDs match the retained mapping receipt. Preferred
VAs, file-export targets and personality-pointer decode are not live bindings.

Three new LC_FUNCTION_STARTS-bounded functions contain 700 bytes  / 175 words. LLVM's
independent decode matches each original word/address. Twelve relevant retained code
bodies were compared with their original cache bytes; unchanged unrelated bodies were
not rerun. The three original metadata sections (`__unwind_info`, `__eh_frame`,
`__gcc_except_tab`) total 12028 bytes and are retained with hashes. Their owned synthetic
bundle was only passed to LLVM metadata tools, never loaded or offered as a plug-in.
Compressed compact rows were independently compared with llvm-objdump output; the four
referenced DWARF records were also decoded directly and compared with llvm-dwarfdump.

## Partial initialization and helper effects

Builder init `0x24171e640` starts with zero pointer/count pairs, calls aligned allocation
with alignment 16 / size 96 and immediately passes x0 to `0x24171e57c` at `0x24171e6d0`.
No null-result test occurs between allocation and this call. The local SDK declaration
of malloc_type_aligned_alloc is nullable; its header digest is retained. This is not a
proof of installed allocator failure, a native fault or recovery. Under a null result
and invalid low-address-storage premise, the constructor's first field store cannot
complete normally; cleanup/resume is not promised for such a fatal path.

| Helper | Local effects / normal exit | Open obligation or fatal boundary |
| --- | --- | --- |
| `0x24171e57c` (196 bytes) | Initializes allocation fields, a signed table pointer and empty nested arrays; calls `0x241717b98`; increments builder +0x78, stores allocation into selected slot of builder +0x70, returns original allocation | Mandatory capacity helper unknown; authenticated-pointer failure BRK; allocation validity and capacity not proven |
| `0x24171e6e8` (412 bytes) | Selects cleanup using top 3 bits of member +0x10; cases 0/2/3/4 perform local stores and conditional free/buffer cleanup; common exit tail-calls free(member) | Invalid members/ownership, PAC traps and nonstandard free effects not covered |
| `0x24171568c` (92 bytes) | Uses optional signed pointer at argument +8; free if nonzero; clears fields +8/+16/+24; returns normally | Authentication failure BRK; backing ownership/validity required |

The constructor initializes fields through allocation +0x58, consistent with the
96-byte request, conditional on a successful allocation. Its builder append sequence is:
`0x24171e628` stores incremented count, then `0x24171e62c` stores the member pointer.
That order is not an atomic publication, general exception guarantee or proof that the
unknown capacity helper provided suitable backing storage. Before that append the new
allocation is not yet a member of this cleanup array. No cleanup for a failing capacity
call is established by the constructor's own exception metadata.

The destructor's table-pointer stores are not virtual calls. Its own body has direct
free/helper calls, not direct task-control, task reads, filesystem APIs or user callback
dispatch. The same is true of the buffer helper. This describes their inspected bodies;
it does not exclude allocator diagnostics/interposition or hidden effects of the unknown
capacity helper. No Swift release/deinit contract is inferred from a raw free call.

## Four cleanup loops

The same builder instance supplied to init is passed to cleanup `0x24171e884` before
resume. Each count is loaded from that builder; each loop calls `0x24171e6e8` on one
pointer, advances 8 bytes and subtracts 8 from the initial `count << 3` value until zero.

| Pointer / count fields | Call site | Local initialization |
| --- | --- | --- |
| +0x30 /+0x38 | `0x24171e8ec` | Both zeroed by builder init |
| +0x10 /+0x18 | `0x24171e940` | Both zeroed by builder init |
| +0x50 /+0x58 | `0x24171e994` | Both zeroed by builder init |
| +0x70 /+0x78 | `0x24171e9ec` | Both zeroed; selected constructor appends to this family |

Subsequent cleanup conditionally frees backing arrays. Zero initialization establishes
an empty initial state, not every later count's relationship to valid owned members.
The selected constructor provides a concrete fourth-family append; other population
paths remain outside this bounded delta. Multiplication/extent validity, reserve outcome,
member types and allocation/free compatibility remain premises for safe loop execution.
No arbitrary time bound or all-members-live guarantee is claimed.

## Native unwind: precise call-site coverage

Original compact rows have no LSDA/personality for the three new helpers, builder
init/cleanup, fallback, snapshot core, Swift task initializer, both bridges or both
selected ObjC IMPs: twelve selected function scopes. Rows can be coalesced across
functions; coverage was checked over each complete function interval, not by demanding
one new row per function. These facts do **not** constitute a nounwind attribute.

Snapshot core, task initializer and the two bridges use DWARF mode. Referenced FDE
offsets `0x350`, `0x318`, `0xe20`, `0xe50` resolve to the correct function intervals;
their CIE augmentation is `zR`, without a personality or LSDA augmentation. The remaining
selected non-wrapper functions use frame-mode entries. These tables describe stack
unwinding; they do not make fatal faults run ordinary cleanup.

Outer wrappers have personality 1 and LSDA. The file-level personality offset resolves
through cache pointer slot `0x29a5f6858` to the exact export `___gxx_personality_v0`;
live binding and runtime applicability remain unobserved. All decoded call-site actions
are 0 and type tables are omitted: cleanup-only associations, no catch type-chain claim.

| Actual selected call | Its LSDA landing pad |
| --- | --- |
| Legacy INIT `0x241719878` | None |
| Legacy REFRESH `0x2417198b4` | `0x241719950` |
| New INIT `0x24171c3cc` | None |
| New REFRESH `0x24171c298` | None |

This corrects the overly broad inference “the wrapper has cleanup, so this call is
covered.” Legacy REFRESH's pad joins the retained object-release route and
`_Unwind_Resume`; it contains no explicit task_resume. Other cleanup rows belong to
different calls in those wrappers. No wrapper-level cleanup has been shown to compensate
the fallback's suspend contribution. Release side effects remain separate, not assumed
to restore target suspension.

## Exit classes and suspend obligation

| Exit class | Evidence and warranted boundary |
| --- | --- |
| Ordinary helper completion | Conditional on valid storage and ordinary applicable free/copy/allocation contracts; reaches the caller's next instruction |
| Returned false from fallback | Normal fallback computes Boolean from earlier status at `0x24171cf98`; it is not the task_resume result. Its normal cleanup precedes that return |
| Swift error return | Core/initializer/bridges use explicit error-register/status branches and NSError conversion. Selected initializer error cleanup conditionally releases its acquired task-port reference |
| Escaping native exception before fallback cleanup | No selected local EH cleanup restores suspension. Enclosing wrapper metadata does not supply a universal resume route |
| PAC trap, invalid storage, stack-check failure, allocator fatal exit | Not ordinary Swift error or native cleanup; no automatic resume guarantee |

The fallback's normal flow still calls cleanup before self thread_resume or foreign
task_resume. Those call results are not independently checked. A normal Boolean true
therefore does not establish successful restoration of the initial stop state. Apple's
published [task_suspend](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/man/task_suspend.html)
and [task_resume](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/man/task_resume.html)
describe suspension-count operations. A failed suspend followed by a successful resume
is a conditional accounting concern, not an observed outcome or proven feasible pair
for the installed kernel. Kernel source correspondence remains UNKNOWN.

INIT acquires a task-port contribution and invokes core with previous snapshot=nil
before creation returns. REFRESH loads an existing task and previous snapshot and calls
the same core. The selected resource/error branches differ; neither path has a certified
all-native/fatal cleanup summary. A successful snapshot or later metadata sample excludes
no intermediate fallback. Required branch inputs/stability for each invocation are
unobserved. Disposable failure authority does not validate a stale q0 sample.

## Assumptions, critical review and stopping boundary

Conditional summaries accept ordinary ABI/dispatch without relevant interposition,
valid local storage and matched allocation/free ownership, and standard local library
contracts. They do not assume allocation/Mach success, fixed latency, absence of unknown
destructors/callbacks, fatal cleanup, successful resume or continuous stop freshness.
Published LLVM [swifterror/nounwind descriptions](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/llvm/docs/LangRef.md)
and [exception-handling model](https://llvm.org/docs/ExceptionHandling.html) clarify those
distinctions; no original IR nounwind attribute is recovered from absent LSDA.

Separate review corrected wrapper-callsite attribution, distinguished coalesced compact
rows from function identities, and rejected no-LSDA==cannot-throw, destructor==unknown
virtual callback, count initialized==all subsequent members valid, and Boolean true==resume
success. Unknown region/parser/once effects, deinit/lifecycle, raw patch/protection/cache,
register freshness and closure remain in the existing service envelope.

**Finite stop reached at the unexpanded capacity helper.** No similar fixture, AE attach,
blanket kernel proof or automatic transitive extension follows. Reopening requires a
concrete bounded summary/proof for that helper or a mechanism/profile that avoids the
identified obligation; runtime remains unadmitted in either case until other gates close.
C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED. No new D/C, retain, C→D, generation,
vector-membership or startup-writer witness. Native product tests/scanner/CI: NOT_RUN;
no product behavior changed. No push/merge/release; approval remains unconsumed.
