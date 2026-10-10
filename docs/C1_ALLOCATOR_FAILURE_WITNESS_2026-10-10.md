# C1: conditional allocator failure route — 2026-10-10

Status: **PARTIAL_CONDITIONAL_STATIC_FAILURE_ROUTE**. C1 PARTIAL; ordinary
append BLOCKED; C2 NOT RUN. This is a file-only continuation of
[C1_PUBLICATION_FAILURE_EDGE](C1_PUBLICATION_FAILURE_EDGE_2026-10-10.md),
starting at clean `70663ac02526d783534684264427ca6c2127850c` on
`research/ordinary-plugin-discovery`. Rules 11.1.0 pin
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.

## Acceptance and results

| Item | Observed result | Limit |
|---|---|---|
| FW01 concrete ordinary getter | PASS file binding: ctor → vtable slot → two-instruction getter | Actual writer receiver and preservation UNKNOWN |
| FW02 allocator import | PASS original FLT stub/indirect import → pinned dvacore definition | Live binding/interposition NOT RUN |
| FW03 concrete allocator failure | PASS conditional small, initialized, disabled-mode branch: malloc NULL → bad_alloc throw machinery | Actual mode, malloc failure, successful exception construction NOT RUN |
| FW04 local unwind | Prior RegisterNewFilter cleanup51e8 releases ScopedLock and resumes | Requires phase-two unwind; uncaught termination differs |
| FW05 caller unwind | PASS LSDA AddEffect call8bd8c → cleanup8cbbc, action0 | No named enclosing catch established |
| FW06 transitive compensation | UNKNOWN: shared_ptr virtual dispose/destroy and system unlock backend not closed | No global no-rollback claim |
| FW07 postfailure genuine SDK reader | UNKNOWN | Internal slot presence is not SDK enumeration acceptance |
| FW08 independent final review | PASS 2440 unique words match original bytes; image hashes unchanged; scoped three-file scanner has zero findings | Host/fault-injection/sanitizer tests NOT RUN |

## Exact original files

- FLT SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
  arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
- dvacore SHA256 `cb6faaf5b745903b80b44105b658ab68186d5065ae47c8a57c9b23e26aa8ecb0`,
  arm64 UUID `4427999d-3db3-3964-82f7-18df4fa24d76`.
- Full application paths and installed MacOSX27.0 fixup header identity are in
  `FLT-pin.json`, `dvacore-pin.json`, `SDK-header.json`.

No inferior was created. LLDB used file targets with `--no-dependents`; no AE
launch, target memory, private invocation, installed-file mutation or security
change occurred. Static preferred addresses are not live ASLR addresses.

## Getter binding

Constructor5cae4 computes primary address pointd5c80 at5cb00/5cb04 and stores
it at5cb0c. Slot+30 isd5cb0. Apple dyld_info fixup decoding reports rebased
value5e0fc; actual chained metadata identifies DYLD_CHAINED_PTR_64_OFFSET6.
This is not a guessed low-bit mask. Getter5e0fc is exactly `add x0,x0,#0x40;
ret`; this concrete body has no throwing call. Its applicability at50a8 is
conditional on the receiver being this ordinary FCSpec with this vptr. The
complete receiver provenance/preservation to the writer is not established.

## Concrete conditional failure

FLT511c binds through stuba6954 to dvacore MemoryRecycler::Allocate28a8c.
The long-name branch uses N>=23. For illustrative N=31, its integer arithmetic
requests33 bytes. This is a conditional input example, not a witnessed host
name or a proof that all writer prerequisites hold.

With initialization complete and the allocator-enabled byte zero:
MemoryRecycler's <=8192 branch calls GetActualAllocationSize2bef4. Its disabled
branch2bf24→2bf48 returns the requested size unchanged, hence33. The recycler
stores the actual-size output at28c60 and tail-calls SmallBlockAllocator at28c90.
SmallBlockAllocator2bb78, disabled small branch2bbf4→2bc00, calls malloc(33).
NULL reaches2bcc8→2bd10: allocate an eight-byte exception, construct
std::bad_alloc, then __cxa_throw at2bd2c. Exact imports are recorded in
`resolved-imports.json`, with the original three-instruction stubs captured.

This establishes actual machine-code failure handling rather than inferring
fallibility from a function name. It does not establish that this mode/input
occurs in AE, that exception allocation succeeds under OOM, that a handler is
found, or that a live failure invokes phase-two cleanup. Enabled allocator
virtual callbacks, initialization and large-size routes are outside this
selected conditional branch. Their closure is not silently assumed.

The decoded SmallBlockAllocator throw-site and MemoryRecycler tail-site rows
have no local landing pad. RegisterNewFilter's previously decoded row covers
511c and selects51e8/action0. In phase two, that local route releases ScopedLock
and calls _Unwind_Resume. It does not itself erase the appended vector slot.

## Unlock and caller boundary

Pinned dvacore RecursiveMutex::Unlock252ce0–252d00 decrements mutex+80,
conditionally clears mutex+a0, and tail-calls the imported libc++ recursive
mutex unlock stub2fef64. There is no direct registry erase in these eight
instructions. Exact system backend implementation/side effects are UNKNOWN;
there is no claim of transitive purity.

AddEffect8b2d4 calls RegisterNewFilter at8bd8c. LSDA b5be0 row8bd84–8bd90
selects landing8cbbc/action0. That landing saves the exception, invokes the
shared_ptr destructor4918 on stack+90 at8cbc4, and resumes at8cbcc. It is cleanup,
not a named catch or a conversion to a returned error.

Destructor4918 decrements control-block+8; when the previous count is1, it calls
virtual dispose at4950 and potentially virtual destroy at4974. Those targets
and any alias to registry state are unresolved. Therefore caller cleanup
cannot be labeled compensation-free. Even assuming the earlier appended owner
keeps the count above1 needs a full owner/alias invariant, not only the local
increment instruction. Enclosing handler, persistent membership and subsequent
genuine Effect Suite lookup remain UNKNOWN.

## Review, evidence and bounded next step

Fresh original-byte review deduplicated repeated AddEffect capture addresses:
2019 FLT and421 dvacore instruction words, total2440, all matched. Captures
include a small adjacent Metrics getter; it is not part of the allocator path.
An initial function-name lookup refused duplicate nlist aliases before capture;
unique address boundaries were then used. One decoder command had an indentation
error before execution; the saved bounded parser subsequently ran successfully.
Neither failed preparation is presented as a successful check.

`decode_failure_tables.py` independently reads bounded LSDA byte ranges and
records selected rows in failure-tables.json. It supports the observed header
formats and does not decode unrelated action chains. Scanner result is scoped
text hygiene only, not native semantic verification or runtime acceptance.
No production source changed; old test-suite passes are not reused as evidence
for this new failure conclusion.

Artifacts: `build-ae-hot-loader/failure-witness-70663ac/` (ignored).
Next bounded question: close the actual shared_ptr control-block provenance
and the first enclosing catch/continuation before asserting no compensation;
keep runtime phase-two and SDK reader acceptance separate.

## Immutable private archive

Source/document commit `d73d048073ba48e7f5a5c3e78478703bce8731c4`. Archive `AEHL-allocator-failure-d73d048.zip` in
`private-evidence-2026-10-10`, SHA256 `f1304375843020d980b41b88412e6b842f62d026a5960c56f8d8362a68608b80`,
980657 bytes, 36 members; CRC and inventory PASS. The archive excludes
this later receipt paragraph, avoiding a self-referential digest. Local only.
