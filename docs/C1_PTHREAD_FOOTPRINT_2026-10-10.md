# C1 — cached pthread targets and remaining footprint, 2026-10-10

Baseline 909a60f, research/ordinary-plugin-discovery; adopted rules 11.1.0
remain pinned at 04b606845e0f73ab28b9807bb45682eae4d6ce34.
Continues [UC01–UC14](C1_UNLOCK_CACHE_BACKEND_2026-10-10.md) and
[NP01–NP14](C1_NULL_PRESERVATION_2026-10-10.md).
Scope: bounded original-file reads, compilation of layout assertions, and LLDB
file targets on owned synthetic containers. No inferior, AE launch, live-process
read, private function invocation, install, security change, push or release.

## Correction accepted

The latest supplied consultation retracts an unconditional memory frame
condition based solely on pthread documentation. This block adopts that
correction: no unrelated-storage-preservation PASS follows from API names,
valid usage, callee-saved x19 or non-overlapping arguments alone. The previous
checkpoint's proposed contract-summary option is superseded to that extent.
A locality premise must be explicit, or supported by the actual implementation.
Full normal-return preservation of C remains UNKNOWN.

Attempts to retrieve the supplied POSIX.1-2024 mutex and condition pages returned
403. They are not claimed as independently reviewed primary-source clauses.
No additional general-contract assumption is silently accepted.

## Acceptance and performed steps

| ID | Observable requirement / check | Result and boundary |
|---|---|---|
| PF01 | Restore baseline/rules/current obligations | PASS; clean 909a60f, no product-scope change |
| PF02 | Determine full pthread object extents | PASS for installed SDK declarations: mutex64, condition48, alignment8; runtime applicability conditional |
| PF03 | Corroborate libc++ class layout | PASS SDK sizeof mutex64/condition48/recursive_timed_mutex128; SDK27.0 is not OS26.6.2 version-matched evidence |
| PF04 | Trace actual libc++ call arguments | PASS: pthread mutex argument M; condition argument M+40; local unique_lock dereferences its own M pointer |
| PF05 | Identify original cached pthread image | PASS: header/ID/UUID and original image table |
| PF06 | Read original export trie/function starts | PASS: exact exported targets and bounded body endpoints; no standalone pthread substitution |
| PF07 | Decode three libc++ stubs | PASS: ADRP/ADD/LDR/BRAA reaches the specified original slot |
| PF08 | Qualify authenticated slot format and chain membership | PASS: slide version5, page size16384, each slot occurs in its page chain |
| PF09 | Verify target decoding independently | PASS: installed SDK bitfield declarations compiled into LLVM constants equal all three targets; no binary executed |
| PF10 | Capture pthread and nearest local helpers | PASS: 28 windows, direct-branch depth≤3; broader/transitive coverage not asserted |
| PF11 | Independently verify all captured pthread bytes | PASS: 1408 original instruction words equal LLDB file-target decoding |
| PF12 | Inspect direct normal fast-path writes | PASS bounded footprint ledger; state/branch feasibility in AE NOT RUN |
| PF13 | Name the remaining external frontier | PASS: 15 edges to ten distinct primitive names; bodies/bindings beyond this frontier UNKNOWN |
| PF14 | Check original recursive-mutex constructors | PASS: 30 words; required constructed storage through M+80 corroborates field ranges |
| PF15 | Refresh explicit FindFilterPtr output-address ledger | PASS: 202 reused words equal current FLT; no full no-escape verdict |
| PF16 | Pin current source/cache/header bytes | PASS: streaming hashes, original image UUIDs, compiler/OS/SDK receipts |
| PF17 | Helper hygiene and separate final review | PASS for inspected static criteria; full preservation/late-registration not admitted |
| PF18 | Save checkpoint, plan reconciliation and private archive | Local source/document commit and later archive receipt below |

## Original cached bindings

System remains macOS26.6.2, build25G83. Cache parent UUID
f2e86c53-6052-388b-ba71-5a0c9b569413; SHA256
7a024959c8c14d46e2964f975f2256b3f9efc2da950a31067d26ac7ac16498d4.
Original pthread image /usr/lib/system/libsystem_pthread.dylib is at
1804f9000, UUID a373f0b0-9880-326a-88b4-dd8be4e33072.
The code-bearing .01 hash remains
2130d36b0a4a034cec46d44b9205e08d5bceca280509f90defe3d0ac3891496e.
Slot-bearing .02.dylddata SHA256
 dc6bf44cce543831717e158914166bffc8a98f7015e38c5b2ea50bb2566dc541;
LINKEDIT-bearing .04.dyldlinkedit SHA256
0a403732b86c08b39daf6669532c3f5bb10bb12ef288b597e366a06f1b981b0b.
All complete used cache-file hashes are streamed; no whole-cache extraction.

| Function | libc++ stub | Slot | Original cached target |
|---|---|---|---|
| pthread_mutex_lock | 1804748f8 | 1ee5818a0 | 1804fa3fc |
| pthread_mutex_unlock | 180474918 | 1ee5818b0 | 1804fa944 |
| pthread_cond_signal | 180474868 | 1ee581788 | 1804fecc4 |

For each slot, mapping_and_slide metadata supplies version5 and value_add
180000000. Its page-start chain is traversed with bounds/cycle checks; each
selected slot is a member. Stored values are authenticated shared-cache
rebases, not signed runtime pointers to strip heuristically. Decoded target
also equals the actual original pthread export-trie entry. Clang's folding of
the local SDK struct supplies an independent bitfield-layout oracle.

Format reference: [Apple cache slide structures](https://raw.githubusercontent.com/apple-oss-distributions/dyld/main/include/mach-o/dyld_cache_format.h).
Pointer bitfields come from the pinned installed SDK's mach-o/fixup-chains.h;
its newer shared-cache structs are absent from the fetched upstream main file.
This discrepancy is retained; main is not substituted for the installed header.
The binding is for on-disk cache contents, not observed AE PAC authentication,
loader overrides or actual process binding.

## Arguments and conditional object separation

Let M be the unchanged dvacore-to-libc++ receiver, derived from registry+50.
The backend passes M to mutex::lock. Its own unique_lock contains M; the
unique_lock::unlock path loads that pointer before calling mutex::unlock.
The direct mutex-unlock branch also loads M from the backend's local slot.
Notify passes M+40 to condition_variable::notify_one.

Installed SDK sizes and original constructor writes corroborate:

- pthread mutex / libc++ mutex: [M,M+40), 64 bytes;
- condition variable: [M+40,M+70), 48 bytes;
- count: [M+70,M+78), eight bytes;
- thread owner: [M+78,M+80), eight bytes.

Both original recursive_timed_mutex constructors write through M+7f. Their
initial mutex/condition signatures are static initializer signatures, not the
initialized MUTZ/COND signatures tested by particular pthread fast paths.
Therefore initialization/slow paths cannot be excluded merely by inspecting
these constructors. Actual initialized state, valid receiver storage and
non-overlap with C=[A+98,A+a0) remain runtime or caller-invariant premises.
The dvacore wrapper additionally writes M+80 and optionally M+a0; those
wrapper ranges remain part of the separation requirement.

Incoming O-valued x19 is saved in the backend frame, then x19=M. No normal
pthread argument setup uses that saved O value. This establishes direct
argument origin, not a theorem against frame discovery or hidden aliases.

## Actual implementation frontier

Mutex lock's selected ordinary initialized fast path writes eight bytes at
aligned(P+27) and aligned(P+1f); for 8-aligned P those are P+20 and P+18.
Mutex unlock's corresponding path clears P+18 and CAS-updates P+20, eight
bytes each. Other mode/initialization/contention branches lead to helpers;
none is silently discarded. The condition body also contains receiver-derived
CAS writes and multiple wake/initialization/error routes.

28 captured pthread body windows cover both public bodies and directly
identified local branches through depth3. All 1408 instruction words are
independently decoded. No unresolved register-indirect branch/call is present
in those captured windows. This does not cover their external stubs or assert
that every captured branch is reachable on the selected AE path.

The remaining 15 call/tail edges resolve by original indirect-symbol metadata
to ten distinct primitive names:
__ulock_wake, __ulock_wait, __psynch_cvsignal, __psynch_cvclrprepost,
__psynch_mutexwait, __psynch_mutexdrop, os_unfair_lock_lock_with_options,
os_unfair_lock_unlock, swtch_pri and thread_switch. Source spelling has the
normal additional Mach-O leading underscore in frontier.json.
Their actual cached target binding and user-memory effects are not yet closed.
Cold diagnostic ranges also write non-receiver bookkeeping storage. Thus the
captured implementation is not summarized as writing only its argument bytes.
No complete transitive footprint or unrelated-memory-preservation PASS follows.

## Output owner / escape ledger

202 current-original FLT words corroborate the reused FindFilterPtr capture.
The ordinary direct CFG has189 nodes; it conservatively permits conditional
branches and normal returns from calls. It is not an executed path or unwind
CFG. Explicit x19 uses are entry spill4c58, output assignment4c6c, output stores
4f18/4f20 and zero pair4f40, then restoration4f58. No direct publication of the
output address appears in that ledger.

Normal helper frontier includes Lock4c90, allocation4d00, length-error4d98,
recycle4f08 and Unlock4f50. For the previously selected long-name failure
scenario, do not replace this with a convenient short-name route that skips
allocation/recycle. Their transitive register/frame access and prior
containing-frame aliases remain UNKNOWN. After completed miss zeroing, Unlock
is the only direct external call before the ordinary return; that local fact
does not establish absence of aliases retained before the zero store.

## Final review and bounded verification

The two remaining local pthread callees at depth2 were captured at depth3,
adding78 words; the depth2 receipt remains separately preserved. Original
trie/start/slot data and source pins are retained alongside owned synthetic
containers. These containers are decoding aids, not original system images.

Preparation defects were corrected and affected checks repeated: a shared
string-pool read exceeded the bounded reader limit, so names are now read
individually with bounds; TBZ's bit-number operand was initially mistaken for
its branch target, so target selection was corrected; C++ layout assertions
were checked again with explicit C++17 and warnings as errors. None of the
failed attempts counts as successful acceptance. SDK cache-format header is
absent; the actual public format and local fixup-chain declarations were used.

Separate final review checked pointer encoding, chain membership, actual
export targets, caller arguments, full ranges, both fast/slow branches,
constructor initializers, original byte equality, escaped-alias gaps and SDK
version applicability. It rejected a contract-only frame guarantee, a low-bit
PAC guess, standalone-pthread substitution and short-name substitution.
The helper scanner inspected seven Python files with zero findings; three
C/C++ files were unsupported by its text policy and checked separately by
Clang layout assertions. Scanner success establishes text hygiene only.

The final receipt also records uname kernel build identity for any subsequent
source-version comparison; mutable XNU main is not a matched kernel proof.

No product source changed. Full postzero unlock preservation and complete
miss-to-cleanup null preservation remain UNKNOWN. Host bindings, initialized
object validity, legal ownership, no escaping alias/async writer, executed
failure, real installed-key lookup/apply/render: NOT RUN. C1 PARTIAL; ordinary
append BLOCKED; C2 NOT RUN. Development analysis only, not a Validation Build
or Release Candidate. Existing product and Evidence obligations are retained.

Artifacts: build-ae-hot-loader/pthread-footprint-909a60f (private/ignored).
Next bounded action: establish implementation-backed user-memory summaries
for the selected wake/drop primitives and bound unfair-lock initialization
paths; separately close the relevant retained-alias edge. Choose an explicit
path only when justified by the preserved caller scenario, not for easy PASS.

## Private archive receipt

Source/document commit `643bf0aa904e9b4e98f49dba4a90820cec4b8c2e`. Archive `AEHL-pthread-footprint-643bf0a.zip` in
`private-evidence-2026-10-10`, SHA256 `151b00772a6f14df17021a5c707421ae1b151e39b2715527a81ad40d8d254104`,
277064 bytes and 104 members; CRC/inventory PASS. Archived
documents exclude this later receipt paragraph. No whole cache files included; local only.
