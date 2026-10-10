# C1: null-field preservation ledger — 2026-10-10

Status: **PARTIAL_STATIC_NONINTERFERENCE_LEDGER**; NULL_PRESERVATION UNKNOWN.
C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN. Clean source baseline
`d5e850859be5d5fff1fda5dbb78355c830954eb4`, branch
`research/ordinary-plugin-discovery`. Adopted Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.
[Prior owner-origin and null-release evidence](C1_LOOKUP_OWNER_CLEANUP_2026-10-10.md).

## Scope and acceptance

User authorized the maximum useful bounded continuation. Scope is preservation
of the lookup-output control word from a completed successful miss store to
AddEffect cleanup, including first address exposure and relevant callee effects.
No enclosing-handler expansion, host launch, target-memory access, private calls,
security changes, installation, push, merge or release. Skills context-discipline
and production-engineering/native ownership review applied. Product goal remains
late ordinary genuine registration/apply/render in one process; this block is
only file evidence and does not satisfy that product criterion.

| Check | Result | Material limit |
|---|---|---|
| NP01 restore rules/branch/HEAD/current status and pin | PASS | Protected earlier evidence preserved |
| NP02 exact O and C frame ranges | PASS | Actual runtime frame NOT RUN |
| NP03 first explicit exact O-address derivation | PASS at8b848 | Containing-frame/interior/computed aliases not excluded |
| NP04 FindFilterPtr normal output-address uses | PASS direct instruction ledger | Transitive helper effects UNKNOWN |
| NP05 post-zero normal-return suffix | PASS path/argument capture | Imported Unlock backend remains unclosed |
| NP06 direct SP store overlap inventory | PASS no direct captured stores overlap C | Computed addresses/callees excluded |
| NP07 ordinary GetGlobalFlags2 body | PASS read-only leaf | Actual receiver/vptr applicability conditional |
| NP08 ordinary GetSpecVersion body | PASS returns object+a0, no writes | Pointer validity/runtime binding NOT RUN |
| NP09 SetGlobalFlags2 body | PASS writes uint32 object+a8 | Descriptor must be valid and disjoint from C |
| NP10 flags-zero EnforceFlagCombinations footprint | PASS conditional38-node graph, one read-only getter call | Zero flags/path not observed; other branches not admitted |
| NP11 writer/unwind frame separation | PASS direct frame arithmetic | Pointer-reachable writes and allocator/unwinder summaries UNKNOWN |
| NP12 identify concrete unresolved consumers | PASS named callsites below | Not a complete no-escape proof |
| NP13 scoped scanner and fresh bytes check | PASS two-file scanner,2415 unique instruction words | Not runtime/native semantic certification |
| NP14 separate review and evidence closure | PASS bounded claims | Full null preservation NOT ESTABLISHED |

## Exact storage and first exposure

Let A be AddEffect's allocated working SP. O is[A+90,A+a0), with control
field C=[A+98,A+a0), eight bytes. O is entrySP−2b0; the frame reserves340 bytes.
Cleanup8cbc0 passes O by address; destructor4928 loads O+8.

The first explicit exact derivation of O in the captured AddEffect body is
8b848, `add x8,sp,#90`, immediately before FindFilterPtr call8b850.
This does not mean the containing frame was inaccessible before8b848.
Earlier code forms pointers to local owners/strings and has virtual callbacks;
those require their own bounded access/escape summaries where reached.

FindFilterPtr4c4c saves incoming x8 in x19 at4c6c. The normal-path uses of this
output address are stores at4f18/4f20 on hit and the paired zero store4f40 on
miss. Entry4c58 saves the previous x19 before assigning O; it must not be
misclassified as a spill/escape of O. Exceptional landing pads overwrite x19
with the exception payload; those uses are not output-address forwarding.
At4c78 w8 is overwritten with1 before the first external call, so the original
x8 output-address value is not preserved as that call's explicit result-register
argument. x19 remains a callee-saved architectural register; that fact alone
cannot constrain an arbitrary native callee's memory access.

The completed miss writes both words zero at4f40. The normal suffix is:
4f44/4f48 guard check →4f4c mutex argument load →4f50 Unlock →4f54–4f68
restore/return. There is no direct post-zero store to C in that suffix.
This is not proof about a lookup that throws before zero initialization.
No explicit persistent heap/global/TLS store of O or explicit forwarding of O
as a normal helper argument was found in this body. Callee access through
preserved registers, frame traversal or other retained aliases remains outside
this direct ledger; no full no-escape verdict is claimed.

## Caller stores and positive leaf summaries

The artifact enumerates direct SP-based STR/STUR/STP extents in allocated
AddEffect code, accounting for register widths, byte/halfword variants and
paired/wide stores. None overlaps C. It is deliberately not a general alias
analysis: computed bases, frame-derived pointers, unknown output capacities,
callee writes and feasible-path selection remain separate. Prologue state
before the full allocation is excluded from this normalized-SP inventory.

Pinned original fixup rows bind candidate ordinary vtable slots:

- d5cd0 (address-pointd5c80+50)→5e12c GetGlobalFlags2:
  address object+a8, acquire-load32-bit word, return. No calls/writes.
- d5cc0 (+40)→5dec4 GetSpecVersion: return object+a0. No calls/writes.
- d5cb0 (+30)→5e0fc match-name getter: return object+40. No calls/writes.
- SetGlobalFlags2 direct target5e114 exchanges a32-bit field at object+a8;
  no further call or write in its three instructions.

These summaries assume the ordinary receiver/vptr and valid nonoverlapping
object storage. They do not bind every virtual call in AE to those targets.

For the additional conditional input GlobalFlags2==0, EnforceFlagCombinations
8cc70 follows cc94→cea0, ceb8→cedc and cee8→cf4c. Version branches are both
retained; flag27 remains zero, bypassing the final output write. The bounded
normal graph has38 instruction nodes, with only callcf58 to vtable+40.
Conditional ordinary GetSpecVersion binding makes this a read-only call on
object storage; the remaining writes are Enforce's own frame saves. This closes
that selected footprint without assuming the whole function is pure. Zero
flags are a prospective input restriction, not an observed property of the
current calibration effect or an eligibility proof for AddEffect.

## Alias ledger and concrete unresolved boundaries

| Operation | Explicit access | Established boundary / missing summary |
|---|---|---|
| Earlier8b604 virtual callable | x1=A+20, another local owner; vptr+30 on cloned callable | Direct argument disjoint from O; receiver/retention/transitive containing-frame reachability UNKNOWN. A selected disabled-map miss can skip this call; it is not a universal blocker |
| FindFilterPtr output | x8=O, then x19=O | Direct output stores identified; full helper no-escape summary not established |
| Post-zero4f50 Unlock | mutex from registry+50; O remains in x19 | dvacore direct field writes known; exact imported libc++ backend summary unresolved |
| Prewriter8bc8c getter | input descriptor, vptr+50 | Ordinary concrete leaf read-only; receiver applicability conditional |
| Prewriter8bca0 Enforce | descriptor, false, output A+78 | Output word disjoint from C; flags-zero conditional footprint closed, other flags branches not admitted |
| Prewriter8bcac setter | descriptor and uint32 flags | Only descriptor+a8 field exchange, subject to valid/disjoint storage |
| Writer8bd8c | registry and incoming owner, not O | Storage disjointness and no indirect O access still required; pointer origin separation alone insufficient |
| Writer allocator failure | request/actual-size output, allocator state | Selected bad_alloc path previously established; hooks/error machinery access summaries incomplete |
| Writer cleanup51e8 | own ScopedLock at writerSP+50 | WriterSP=A−b0, this cleanup object is below A; backend calls/unwinder effects still unresolved |
| AddEffect cleanup8cbbc | same O to destructor | Null branch proven in previous block; only applies if C is still zero |

Incoming-owner storage outside O is a required valid-input invariant, not an
inference from register names. Writer's own frame[A−b0,A) and lookup's own
frame[A−80,A) are directly disjoint from C. This does not exclude writes via
registry, descriptors, global aliases or computed addresses. ABI register
preservation is not promoted to caller-local memory preservation.

## Primary-source check and version boundary

[LLVM libc++ mutex.cpp](https://raw.githubusercontent.com/llvm/llvm-project/main/libcxx/src/mutex.cpp)
currently implements recursive_timed_mutex::unlock using an internal mutex,
owner count and condition-variable notification. That supplies candidate
subcalls to inspect, not a bound on the installed Apple implementation. The
source is mutable main, not matched to the target system image. No system
backend PASS follows from this source. A recursive_mutex reference was rejected
as a substitute for the different recursive_timed_mutex type; the requested
timed-mutex draft section was unavailable in the browsing tool.

Standalone files `/usr/lib/libc++.1.dylib`, `/usr/lib/libc++abi.dylib` and
`/usr/lib/libSystem.B.dylib` are absent in this environment. This is only a
file-availability result, not a missing-library/runtime failure. No shared-cache
extraction, live memory read or broad system-library disassembly was performed.
Exact imported backend binding and an applicable contract/body summary remain
UNKNOWN.

## Verification and closure

Fresh file-target captures plus hash-compatible reused AddEffect bytes verify
2415 unique FLT instruction words; all equal original file bytes. The reuse is
explicit and deduplicated. Source file SHA256 remains
227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256;
arm64 UUIDc8786a71-e313-3b20-9494-359fb56d705a. LLDB used --no-dependents
file targets; no inferior was started. Two-file scanner has zero findings;
semantic validity was separately reviewed against NP01–NP14.

Review deliberately rejected these shortcuts: exact-O derivation means no
prior frame access; absent explicit O argument means callee cannot access O;
flags-zero conditional applies to all effects; recursive_mutex source proves
the imported recursive_timed_mutex implementation; direct-SP store inventory
proves full noninterference. None is used as acceptance evidence.

No product code changed. Host, runtime alias retention, executed failure,
sanitizers, genuine SDK lookup/apply/render: NOT RUN. Full null preservation
and no compensation by cleanup8cbbc across the complete selected path remain
UNKNOWN. This block shrinks the footprint inventory; it does not establish
late-add safety or product readiness.

Artifacts: build-ae-hot-loader/null-preservation-d5e8508.
Next bounded action: obtain an applicable noninterference summary at post-zero
Unlock4f50, or identify a precise supported alternative observation. Keep the
prelookup callable path restriction and other external-access summaries explicit.

## Private archive receipt

Source/document commit `76b69ee4b872e12be724fbde713ddfe197630c8c`. Archive `AEHL-null-preservation-76b69ee.zip` in
`private-evidence-2026-10-10`, SHA256 `41b9cc16e8c3c10a478e8e043f3d53bf22cc71681e0393cf486eee8e7af0fb5f`,
321027 bytes and 20 members; CRC/inventory PASS. Archived
documents exclude this later receipt paragraph. Local only.
