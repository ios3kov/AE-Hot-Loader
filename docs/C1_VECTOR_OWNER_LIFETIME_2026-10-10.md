# C1 — appended vector-owner lifetime frontier — 2026-10-10

## Outcome and scope

**PARTIAL_CONDITIONAL_VECTOR_OWNER_ROUTE.** The appended vector pair contributes
to the same control-count protocol used by the reader and destructor, assuming a
valid owning input. Concrete slot replacement, pop-back and registry destruction
operations are now identified. Successful vector relocation has a local move
route preserving the pair contribution rather than releasing it.

**Publication→SDK-lookup uninterrupted ownership remains UNKNOWN.** This block
neither observes that interval nor proves all mutation admission/reentry closed.
Actual incoming control-block type and its ownership of D remain UNKNOWN.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

Clean baseline `2e79897be2de385eecb143e9ce16ecd03d670de6`, branch
`research/ordinary-plugin-discovery`; Rules11.1.0 pinned
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Development/file-only, bounded native
ownership review with context-discipline and production-engineering. No AE launch,
inferior, process memory, private invocation, install, security change or push.
Prior null/kernel investigation remains parked; compensation remains UNKNOWN.

## Requirements, tasks and checks

| ID | Observable acceptance / actual evidence | Result |
|---|---|---|
| VO01 | Restore clean baseline/status/rules and preserve prior obligations | PASS |
| VO02 | Verify original FLT SHA/UUID before and after analysis | PASS |
| VO03 | Match append increment, reader increment and destructor decrement protocol | PASS conditional file operations; actual valid owner UNKNOWN |
| VO04 | Separate vector/map/temporary contributions and replacement targets | PASS bounded direct ledger |
| VO05 | Identify concrete vector mutators and their arguments/stores | PASS selected replacement/pop/destruction routes |
| VO06 | Identify root construction/deletion lifecycle | PASS file route; session-long exclusion UNKNOWN |
| VO07 | Trace successful relocation of old vector pairs | PASS conditional local move route; actual execution NOT RUN |
| VO08 | Locate direct callers in exact original text | PASS direct B/BL survey only; indirect/cross-image coverage UNKNOWN |
| VO09 | Bound descriptor-owning control candidate and counterexample to type-name inference | PASS candidate constructor/dispose relation; selected input binding UNKNOWN |
| VO10 | Independent byte, instruction target and source pin checks | PASS 1684 fresh unique words, 2592 with revalidated reuse |
| VO11 | Separate final review and offline scanner dispositions | PASS scoped review; scanner exit1 retained, one false positive |
| VO12 | Reconcile report/status/plan and archive identified evidence | PASS bounded closeout; full invariant UNKNOWN |

## Original file and evidence

Original FLT:
`/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`.
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
Private artifact directory `build-ae-hot-loader/vector-owner-2e79897`.
Original_image/verify/inventory helpers inspect original files; LLDB creates
arm64 file targets with no dependents and never launches an inferior.

13 complete fresh bodies: constructor4598–46cc, destructor46cc–4918,
ReplaceByNewerFilter5854–5c34, ReplaceEffectWithMissingInstance5c34–606c,
vector slow append1571c–1595c, shared_ptr destructor4918–498c,
Birthd7ac–dae0, Deathdb08–de04, lazy wrapper99268–993a4,
DisposeFCSpec9a258–9a4d8, owner constructor92ab8–92b90,
normal owning dispose6b5dc–6b5f4, null-deleter alias leaf117c8–117cc.
Additional AddEffect8bff0–8c114 is only a local caller window.
1684 fresh unique words and earlier normal-completion receipts total2592 unique
words, all matched current original bytes. Original file remains unchanged.

## Ownership ledger

Use Q for registry, D/C for descriptor/control and V for its vector at Q+30.
The preferred fast append copies D/C to old end and atomically adds1 to C+8 at
5080. Reader4c10 adds1 to the same C+8 before output. Destructor4938 subtracts1,
and only a previous value1 reaches dispose4950. Thus the vector adds a distinct
count contribution under valid control-block/counter premises. Count overflow,
invalid control, aliasing and races are not certified by the instruction match.

Normal unique-name map construction moves its retained temporary pair into
node+38/+40 and clears the temporary. Duplicate-map branch5350 replaces only
the map pair and releases the displaced map contribution. It does not itself
replace the vector slot. If old and new share C, contributions must still be
accounted for independently. Prior writer-completion preservation conditions
remain explicit; callbacks/reentry are not closed by this ledger.

## Concrete operations that can break membership/generation continuity

### ReplaceByNewerFilter5854

It locks Q+50 at589c. Old owner argumentx1 is savedx21; incoming new ownerx2
is savedx19.58a4 reads signed index D_old+218;58a8 gets vector begin;58ac
computes its slot.58c0 retains the incoming C;58c4 reads the displaced slot C;
**58c8 replaces the vector D/C pair**.58d8 releases the displaced contribution,
with virtual disposal possible on the last-count branch. Later5b50 replaces the
name-map pair,5bac copies old index to incoming D and5bb8 applies preferences.

One direct original-text caller is AddEffect8c04c. Its local preceding window
compares old/new virtual+38 values after masking sign at8c030/34; if old>=new,
8c03c skips replacement. Otherwise it passes earlier lookup owner SP+90 and
incoming ownerx19 with registryx20. This is a conditional static version-selection
route, not evidence that replacement ran for our effect. Earlier lookup/input
provenance and virtual bindings in AE remain open.

### ReplaceEffectWithMissingInstance5c34

Locks Q+50, retains an existing name lookup output, and invokes
RegisterEffectIfMissing at5e1c. It compares pre/post vector byte length at5e20–30.
If length changed, it takes the last D/C pair5e34 and retains its C when nonnull,
then releases the last vector contribution at5e5c and **shrinks end by16** at
5ea0 (null-C lane also writes end5ed0). It writes that selected pair into the old
member's indexed slot at**5eb8/5ec4** or**5ee4/5ef0**, releases the displaced slot
C at5f00 and copies the old index into incoming D at5f48. Final local-owner
releases are separate contributions. This can preserve slot numbering while
changing its descriptor generation.

One direct caller is lazy wrapper99268: following its catch/error-handling lane,
nonzero translated/status value at9932c leads to GetInstance99330 and replacement
9934c, then another DoLazyGlobals99354. Actual exception selection, same member,
callbacks and entry admission during our gap remain UNKNOWN. This static route
is not labelled rollback for the earlier RegisterNewFilter failure.

### Registry destruction and root reset

Birthd87c allocates0xf8, constructs Q atd888 and publishes root e9a30 atd88c.
GetInstance458c/4590 reads that root. Deathdb88 loads it, checks nonnull,
**db90 invokes destructor**,db94 deletes Q and**db98 clears root**.
This is concrete lifecycle, not proof that death only occurs after our lookup.

Destructor locks Q+50. It first copies/retains each vector owner and calls
DisposeFCSpec4740; later reverse traversal releases the actual vector
contributions at47bc.47fc sets end=begin, then map destruction and unlock follow;
vector allocation is deleted at48ac. DisposeFCSpec9a258 also invokes canonical
unregistration9a314, GPU setdown9a320 and global setdown9a344. Object memory
ownership and usable descriptor state are therefore separate: a still retained
D may already have undergone host setdown. Transitive callback effects remain
UNKNOWN; no private teardown is invoked by this research.

## Relocation is not automatic loss of ownership

The successful slow append1571c allocates new vector storage and copies/retains
the new input at15794/157a8. Existing pairs are moved backwards into new storage.
Scalar lane15884 loads one pair,15888 clears old C,1588c stores the pair in the
new slot,15890 clears old D. Vectorized lane15840–5c performs paired loads/stores
and clears old pairs.158a0/4 publishes new begin/end/capacity; old storage release
loop checks now-null C and skips decrement, then deletes old storage1591c.

For valid nonoverlapping allocations, unchanged source state, bounded successful
normal execution and no reentrant/concurrent interference, this transfers each
old ordinal's pair without losing its count contribution. A fixed slot address
is unnecessary. Allocator behaviour, all exceptional routes and actual execution
are not proved. The witness must follow the member relation rather than equate
old/new slot addresses or presume all growth paths safe.

## Actual C→D ownership still needs binding

Candidate raw-pointer shared_ptr constructor92ab8 stores input D in wrapper,
allocates24-byte C, initializes C+8/+c to1, stores D at C+10 and places C in
wrapper+8. Independent ADRP+ADD decoding gives vptr e3668. Original dyld_info
fixup decoding maps dispose slote3678 to6b5dc; that body loads C+10 and dispatches
D's virtual deleting-destructor slot+8. This is a candidate true-owning family.
It is not yet connected to our actual incoming writer C.

Original nlist also has `sp_counted_impl_pd<FLT_FCSpec*,null_deleter>::dispose`
at117c8, whose one-instruction body is RET. Therefore a counted pair / shared_ptr
name alone does not establish D's physical lifetime. Actual constructor/vptr,
owned target, aliases and selected object generation require an independent join.
The null-deleter symbol does not establish that our effect uses it.

## Caller survey and exact coverage limits

Original aligned __text survey covered165100 words for direct B/BL into seven
selected targets;11 references found. In this file it locates the calls named
above, plus RegisterNewFilter from AddEffect8bd8c, RegisterEffectIfMissing996f4
and RegisterCompoundEffect99a68. These are positive references, not a complete
mutation inventory or an exclusion proof. Indirect calls, callback bindings,
exports/other images, computed alias stores and unexamined container operations
remain uncovered.

A max-four-instruction ADRP+LDR/STR root survey produces candidates only; it
misses longer-lived base registers. Birth/Death root stores were separately
verified in full bodies, never inferred from search absence.

## Final review and next bounded step

Separate review rejected singleton=session lifetime, every C owns D, map
replacement=vector replacement, direct-xref inventory=all callers, no observed
reset=no possible reset, and pair relocation=fixed address. A preliminary vtable
page calculation selected unrelated fixup rows; it was discarded and replaced
by original ADRP+ADD decoding before any binding claim.

Scanner exit1 is preserved: one `vibe.no_ratelimit_auth` at inventory.py:30.
Inspected FALSE_POSITIVE: `register` is an ARM64 register-index JSON field in
an offline decoder, not an auth/network route. All3 helper files inventoried,
no omissions. This is text hygiene, not native execution certification.

Remaining invariant: the chosen owning contribution and descriptor state must
survive relevant slot replacement/pop/destruction/setdown until indexed reader
acquisition. A finite list of candidate mutators does not itself prove admission
closed. **Gap invariant UNKNOWN**, actual writer C→D binding UNKNOWN, genuine
same-run acquired-suite bridge NOT RUN, late-add/render safety NOT RUN.

Next: prioritize binding the independently selected ordinary input's actual C
constructor/vptr to D, then bound the startup-completion→first owned SDK lookup
interval against these concrete replacement/lifecycle routes. Do not resume the
kernel null-preservation branch or claim all-mutator closure from local scans.

## Private immutable evidence archive

Source commit `ada1a98aae2589dcc4065e8b72e178d1cb610fe6`. Local archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-vector-owner-ada1a98.zip`; SHA256
`cf9346ed4d4c2c1aaa3903ac8caa1dcbad98f072b0f50811fde07604be8d7adb`, 328598 bytes, 28 members.
CRC and every manifest member digest verified PASS. Archive contains bounded
file-analysis outputs, helpers and source documents, not the whole FLT binary.
Receipt is retained separately; no push or external publication performed.
