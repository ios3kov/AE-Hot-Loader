# C1 — first post-insertion failure edge — 2026-10-10

## Scope and outcome

Baseline16b4c0c63d2d9ec430253b8e964aa15310535787, clean
research/ordinary-plugin-discovery; Rules11.1.0 pinned
04b606845e0f73ab28b9807bb45682eae4d6ce34. Development gate, Critical native
ownership/exception review; production-engineering/context-discipline applied.
File-only analysis; no AE launch, target memory, breakpoint, private call,
installation, security change, push or publication. C1 PARTIAL; ordinary append
BLOCKED; C2 NOT_RUN. Physical observer admission remains BLOCKED.

**Result: UNKNOWN_FIRST_POSTINSERT_FAILURE_VISIBILITY.** New evidence establishes
which cleanup the selected post-insertion calls use. It does not establish a
complete rollback or a realizable post-failure reader-reachability counterexample.

## Tasks / acceptance / actual checks

| Task | Acceptance / evidence | Result |
| --- | --- | --- |
| PF01 baseline and pins | Existing report, exact current FLT hash/arm64 UUID before and after inspection | PASS |
| PF02 insertion and first call | Fresh RegisterNewFilter5014–53f0 bytes; end store5098 precedes indirect50a8 | PASS file order |
| PF03 exception routing | Compact unwind entry5014 identifies LSDAa7548; bounded decoding of original call-site table | PASS selected static routing |
| PF04 cleanup and lock | Fresh block51e8 and ScopedLock498c; imported Unlock is a transitive unresolved boundary | PARTIAL |
| PF05 reader and ownership | Fresh GetFilterFromIndex4b9c–4c4c reads vector+30/+38 and copies/retains stored owner | PASS selected file operations; full lifetime UNKNOWN |
| PF06 failure/visibility hypothesis | Do not guess throwing virtual target, allocator contract, transitive cleanup or executed path | UNKNOWN at named edges |
| PF07 separate final review | 352 decoded instruction words independently matched original image; source hash unchanged; two-file Python scanner exit0 | PASS scoped checks |
| PF08 evidence/status | Original disassembly, compact unwind, raw LSDA/decoder, source/helper and final review archived; linked current status | PASS bounded closeout |

## Exact image and captures

Original `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`:
SHA-256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
Evidence: `build-ae-hot-loader/publication-failure-16b4c0c`.
LLDB creates only a file target with `--no-dependents`; no inferior launched.
Original image hash/UUID invariant before and after all captures.

## Selected insertion and failure boundary

On the fast append lane, incoming wrapper x19 contains descriptor and control
block.5014 captures registry receiver x20;5054 locks registry+50.5068/5070 copy
owner pair into the vector slot;5080 increments its owner count when nonnull.
5098 stores new vector end to registry+38.509c–50a8 then loads descriptor vptr,
slot+30 and performs an indirect call. The slow append call5094 is a separate
pre-publication failure question; it is not conflated with postinsert failure.

The first postinsert **candidate** is50a8. Exception-table coverage is not proof
that its effective virtual implementation can throw. The ordinary concrete
vtable candidate and exact failure contract need a separate justified binding;
raw chained-fixup pointer bits are not treated as runtime addresses.

After normal50a8 return, the body scans the returned name. For name length>=23,
511c calls imported MemoryRecycler::Allocate. Its actual failure semantics remain
UNKNOWN here.51b4 explicitly calls a length-error throw helper, but its huge-length
path predicate is not established as reachable for a valid ordinary descriptor;
this cannot substitute for proving the first realizable failure.

## Newly decoded exception table

`llvm-objdump --macho --arch=arm64 --unwind-info` reports function5014,
encoding54000007, LSDAa7548. The next LSDA startsa75a4, bounding the copied92
bytes. Header is `ff 9b 59 01 50`: omitted LPStart (function base), type-table
encoding retained, ULEB call-site encoding and80-byte table. The bounded decoder
supports only this format; nonzero action entries are not classified.

| Call | Covered interval (exclusive end) | Landing | Action |
| --- | --- | --- | --- |
|5054 lock|5044–5058|51d0|0|
|5094 slow append|508c–5098|51bc|0|
|50a8 name call|50a8–51b8|51e8|0|
|511c allocator|50a8–51b8|51e8|0|
|51b4 explicit length throw|50a8–51b8|51e8|0|
|5254 map insertion|5248–5258|53cc|0|
|530c preferences|5304–5310|53b8|0|

Action0 with a nonzero landing is the cleanup convention described in
[LLVM libcxxabi's exception-table decoder](https://github.com/llvm/llvm-project/blob/main/libcxxabi/src/cxa_personality.cpp).
[LLVM compact-unwind definitions](https://github.com/llvm/llvm-project/blob/main/libunwind/include/mach-o/compact_unwind_encoding.h)
explain the index/LSDA format. These are explanatory format sources, not a claim
that LLVM main is the exact installed Apple personality implementation. Exact
Adobe table bytes and installed tool decoding are retained separately.

51e8 saves the exception pointer,51f0 calls ScopedLock destructor498c,
51f8 calls _Unwind_Resume.498c checks the lock flag;49a4 reads the held mutex;
49a8 calls imported RecursiveMutex::Unlock. No vector end rollback, slot clear,
map erase or descriptor-owner release appears in this local landing/destructor.
That absence does not prove no transitive mutation: Unlock and caller unwinding
are still unresolved. Failed unlock/termination is not an unlocked error state.

## Reader relation and strict inference limit

Selected GetFilterFromIndex locks registry+50, normalizes its signed index,
reads begin/end at+30/+38, loads the16-byte stored pair at4bfc and increments
its control-block owner at4c10 before returning it. This establishes a selected
indexed-reader route to the append storage; it does not create a public key.

If an inserted valid owner remains in the range and no unresolved callee or
caller changes it, this reader can select that slot with an admissible positive
index. Those conditions are not all established for an actual writer failure.
The descriptor's own index write5300 and map insertion5254 occur later; no SDK
key is synthesized from this intermediate state. Publication visibility and
completed registration therefore remain separate questions.

**Neither PASS_STATIC_COMPENSATION nor STATIC_POSTFAILURE_READER_REACHABILITY
is claimed.** The exact unresolved edges are effective target/failure contract
at50a8, allocator failure at511c, transitive Unlock and caller compensation.
No live failure path, object generation, own-effect selection or safe late-call
mechanism has been observed by this analysis.

## Final review / retained obligations

352 freshly decoded instruction words match file bytes. Bounded LSDA range,
unique selected call-site mappings and image invariance pass. Offline scanner
passes on decode_lsda.py and copied original_image.py; this is no binary-code
safety certification. No production source changed; full product regression,
AE/runtime, sanitizer, fault injection and live observer tests were NOT_RUN in
this documentation/file-analysis block. Previous719-test PASS remains bound to
its earlier source and does not prove these new static conclusions.

Next bounded task: identify the effective ordinary50a8 accessor and its failure
contract using original constructor/vtable/fixups; if proven nonthrowing, advance
to511c and its exact allocator error path, then resolve Unlock/caller cleanup.
Do not repeat generic singleton or channel controls. Live observer gates remain
unchanged.

## Next consultation (English)

Pinned FLT RegisterNewFilter stores vector end at0x5098, then calls virtual
vptr+0x30 at0x50a8 and MemoryRecycler::Allocate at0x511c. Actual LSDA covers both
with action0 →0x51e8 → ScopedLock::~ScopedLock(0x498c) → imported Unlock →
_Unwind_Resume; no rollback appears locally. How can we minimally establish the
first realizable postinsert failure and rule out transitive compensation? Specify
file-only evidence for ordinary virtual-target binding (including Mach-O chained
fixups), allocator failure semantics and Unlock/caller cleanup. Do not infer
throwability from LSDA, fabricate SDK keys or promote static paths into live proof.

## Private archive

`private-evidence-2026-10-10/AEHL-publication-failure-5571aeb.zip` (outside repo).
SHA-256 `fbdf163dc1471de40decf907e559b74e876d78a3420b4ce97a4755dd56fbd9d1`.
287771 bytes, 19 members; ZIP CRC and member hashes PASS.
Contains exact closure docs at5571aeb and raw file-only captures/decoder/review.
This archive-pointer edit is committed separately; earlier Evidence preserved.
