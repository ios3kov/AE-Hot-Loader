# Match snapshot preparation and exact FLT export — 2026-10-10

C1 PARTIAL; actual necessary reader execution UNKNOWN; ordinary late append
BLOCKED; C2 NOT RUN; AE NOT RUN. Baselineeb7b932a603f3bcc68bddda0218a41ec20afe18a.
Research branch; Rules11.1.0/source04b6068. Context Discipline and Production
Engineering/native review applied. Scope: pinned file analysis and owned native
self-copy preparation. No AE observer integration/install/launch/attach or private
call, descriptor/registry read, Apply/render, preferences change, push or release.

## Acceptance and ten completed steps

| ID | Required result | Evidence/status |
|---|---|---|
| SP01 | Restore branch/status/pinned file and claim boundaries | PASS clean eb7b932 baseline; historical SDK run remains separate |
| SP02 | Exact FLT export classification | PASS FILE_ONLY: raw terminal00f4ec03, flags0, offsetf674 |
| SP03 | Additional file variant/interpose/relocation metadata | PASS FILE_ONLY inventory: no variant commands, local interpose sections or section relocations in selected slices; other writers UNKNOWN |
| SP04 | Installed dyld file identity | PASS FILE_ONLY arm64e slice identity/source1387; loaded dyld NOT CAPTURED |
| SP05 | Primary source comparison with correspondence boundary | PASS bounded research; published commit behavior inspected; installed correspondence UNKNOWN |
| SP06 | Finite PRE/POST range manifest | PASS FILE_ONLY:36 ranges/3332 bytes per snapshot; selected unwind encodings independently cross-checked |
| SP07 | Fault-reported bounded self-copy implementation | PASS OWNED native; only mach_task_self, checked envelopes/mappings/exact count |
| SP08 | Refusal and copied-storage/change controls | PASS ASan/UBSan: actual self-copy/change and8 refusals;6 Python export-parser tests |
| SP09 | Exact-source regression and separate final review | PASS source14a41c1:11 Python tests + native controls; scanner scope limited |
| SP10 | Preserve Evidence, plan/source/report and finite next action | PASS source-bound receipts and archive; AE integration NOT IMPLEMENTED |

## New file findings

FLT original SHA256227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256,
UUIDc8786a71-e313-3b20-9494-359fb56d705a. Exact export trie terminal for
`__Z13FLT_InqPFInfosPK13FLT_FCSeqSpecP10FLT_PFInfo` lies at trie offset392(decimal),
trie slice-fileoff0xfb868; raw00f4ec03 decodes flags0/address0xf674. The selected
record is regular, non-weak, non-reexport, without stub/resolver flags. This does
not exclude runtime interposition or substitute for the slot actually used.

Both pinned AEGPDriver/FLT arm64 subtype0 slices have no LC_FUNCTION_VARIANTS or
LC_FUNCTION_VARIANT_FIXUPS commands, no local interpose-named section and zero
section relocation records. This is a bounded file inventory, not a proof that
all external/dynamic patch mechanisms are absent. Previous chained-slot findings
remain applicable. Added the other Match helper stub98c10→slotb44e0; expected FLT
count export is a regular flags0 export atfe30. Both slot addresses are independently
decoded from the complete ADRP/LDR/BR instruction triples.

`/usr/lib/dyld` whole-file SHA256
373fce2b3689c2113d5341a6bba735e9f970401ba64896c0a6379680192f1cdf.
Its selected arm64e slice has CPU0x0100000c/subtype0x80000002,
UUID74e52480-c2bd-3c8d-812d-95fe2b74a096 and LC_SOURCE_VERSION1387.0.
This is disk identity, not the actual dyld mapped into an AE episode. The metadata
tool initially rejected arch=arm64 for this file; enumerating supported slices
correctly distinguished arm64e from the Adobe native arm64 profile.
Host inventory: macOS26.6.2/build25G83, Darwin25.6.0/xnu12377.161.14~5.

## Source comparison, intentionally bounded

At Apple commitfd8d0c4d52320ebf64db34f3cb280310d905c5ae,
[MachOLayout.cpp](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/common/MachOLayout.cpp)
sets lazyBind=false in forEachBindTarget_ChainedFixups. In
[Loader.cpp](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/dyld/Loader.cpp),
applyFixupsGeneric has non-lazy chain walking and page-in-linking alternatives.
That supports distinguishing chained materialization from classic first-call
lazy symbol binding for this inspected implementation. It does not establish
which branch AE used or absence of later application/instrumentation writes.
Attempts to obtain a matching1387 source tag did not establish correspondence;
fetch/search failures are not proof that the tag/source does not exist.
No installed-loader source or machine-code equivalence claim is made.

## Implementation and manifest

New [prepare.py](../experiments/match_snapshot/prepare.py) validates pinned files,
regular exports, architecture/subtype and generates fixed ranges with expected
file bytes. It never loads Adobe code or starts/attaches a process. It records
exact source hashes, clean/dirty state, file identities and disk dyld separately.

The36-range manifest contains3332 bytes: full selected Match/stubs/InqPFInfo/
checker/GetInstance/reader bodies, three bounded LSDAs, two runtime slots, and
only selected compact-unwind headers/index/page/encoding/personality/LSDA rows.
Selected encodings agree with the previous independent llvm-objdump receipts:
Match04000001, InqPFInfo54000007, checker5400001f, reader54000003.
The runtime slots have expected_hex=null and distinct encoded file_word_hex;
encoded disk words can never qualify as expected live targets. Per-range cap16384,
manifest snapshot cap32768. This is a preparation manifest, not AE admission.

New [ReadSelf.hpp](../experiments/match_snapshot/ReadSelf.hpp) checks a caller-
validated envelope before access, requires a single readable mapping covering
exactly the requested span, copies through mach_vm_read_overwrite into owned
storage, requires success/exact count, re-queries mappings and releases acquired
region object rights. There is no remote task-port input or raw target dereference.
Returned copies always retain the claim UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE.
Region equality, alignment, byte equality, leases and ASan are not writer locks
or proof of continuous code/binding stability. Image identity, manifest/envelope
admission, leases and call/return pairing remain the integration's responsibility.

## Actual owned checks and final review

Verified clean source14a41c13d912ef1df970b17af413b63a92d8126b.
[Native control](../tests/match_snapshot_self.cpp) actually allocates owned pages,
copies known bytes, changes the source, verifies copied storage independence and
changed samples, then refuses: zero length, oversized span, address below envelope,
overrun, uint64-end overrun, PROT_NONE, readable/unreadable mapping crossing and
unmapped storage. Fresh compiled source passed -Wall/-Wextra/-Werror and ASan/UBSan.
No Adobe code is loaded by this control.6 export-parser tests independently cover
regular target, five unsupported flags, absent symbol, extra payload, truncation
and duplicate command. Five existing Match receipt tests remain PASS: total11.

Separate final review found the first manifest omitted the count helper stub/slot;
added them, decoded both stubs and rebuilt on the clean source. Checked compact-
unwind association, copying boundaries, object-right release, fake disk-pointer
promotion, snapshot/continuity distinction and actual-runtime claim scope.
The selected scanner examined2 supported files, excluded1 unsupported file
(the native header); it found no issues in its scanned scope. The native header
received the separate source review and actual sanitizer control. Scanner source
identity is null/release_readiness=not_assessed; no whole-product certification.

Exact receipts: build-ae-hot-loader/match-preparation-eb7b932/final-controls.json;
final manifest: build-ae-hot-loader/match-snapshot-preparation-nsljogvu/manifest.json.
Initial dirty-source manifests and failed/missing source searches remain historical.
No foreign material, installation or user process was modified/deleted.

## Finite next block

Integrate one opt-in diagnostic episode into the existing observer: both validated
NOLOAD image leases/public identities, manifest ranges tied to those bases, PRE,
existing genuine typed Match call/paired return, POST, suite release then leases.
Require exact slot target attribution and refuse unsupported/unresolved/changed
samples; no locks across SDK. Preserve initial slot binding and metadata samples.
Review/decode the whole receipt before any derived necessary-entry claim.

Runtime target, code bytes and metadata remain NOT CAPTURED. Installed-source
correspondence and continuous stability are UNKNOWN; conditional analysis must
state its assumptions. Direct reader observation, retention, publication/member
identity, safe late add and C2 render are not supplied by this block. No new AE
launch was attempted with the unintegrated capability.
