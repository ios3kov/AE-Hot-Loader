# Exact Match manifest review packet — 2026-10-10

C1 PARTIAL; runtime necessary reader execution UNKNOWN; late append BLOCKED; C2 NOT RUN.
Baseline `64a398a`; file-only follow-up to Astra. No AE launch, integration or target read.

Acceptance: verify all original rows against pinned files; identify personality reference; supply actual rows/edges and explicit proof boundaries; preserve original evidence.

## Exact range list

Original:36 rows/3332 bytes. Proposed addition: row37,8 bytes;37/3340.
All addresses below are unslid image VM offsets; length is decimal bytes.
Repeated compact-unwind rows are retained intentionally to preserve the original manifest.

| # | Image | Start | Length | Purpose |
|---|---|---|---|---|
|1|AEGP|`0x42554`|268|Match: Entry, argument transformation, status propagation and normal-return routes.|
|2|AEGP|`0x98c40`|12|FLT-stub: Match import stub: loads AEGP b4500, branches through x16.|
|3|AEGP|`0x98c10`|12|count-stub: Count helper stub: loads AEGP b44e0, branches through x16.|
|4|FLT|`0xf674`|1132|InqPFInfo: Wrapper: zero local pair; direct checker call; cleanup/return.|
|5|FLT|`0x97ecc`|1232|checker: Input validation; GetInstance/reader calls; catch and status dataflow.|
|6|FLT|`0x458c`|12|GetInstance: Complete ADRP/LDR/RET leaf; ordinary language-exception exclusion premise.|
|7|FLT|`0x4b9c`|176|reader: Selected entry and complete body; retention is a separate claim.|
|8|FLT|`0xa74e4`|32|reader-LSDA: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|9|FLT|`0xa8624`|92|info-LSDA: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|10|FLT|`0xb6a94`|80|checker-LSDA: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|11|AEGP|`0xb4500`|8|FLT-import-slot: Runtime binding sample, never compare encoded disk word to live target.|
|12|AEGP|`0xb44e0`|8|count-import-slot: Runtime binding sample, never compare encoded disk word to live target.|
|13|AEGP|`0xb1228`|28|AEGP-unwind-header: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|14|AEGP|`0xb1294`|24|AEGP-42554-level1: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|15|AEGP|`0xb2ba8`|12|AEGP-42554-page: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|16|AEGP|`0xb34b8`|4|AEGP-42554-entry: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|17|AEGP|`0xb124c`|4|AEGP-42554-encoding: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|18|FLT|`0xc78e4`|28|FLT-unwind-header: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|19|FLT|`0xc7960`|24|FLT-f674-level1: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|20|FLT|`0xc9cfc`|12|FLT-f674-page: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|21|FLT|`0xc9e84`|4|FLT-f674-entry: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|22|FLT|`0xc7914`|4|FLT-f674-encoding: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|23|FLT|`0xc7bdc`|8|FLT-f674-LSDA-index: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|24|FLT|`0xc795c`|4|FLT-f674-personality: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|25|FLT|`0xc796c`|24|FLT-97ecc-level1: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|26|FLT|`0xcacfc`|12|FLT-97ecc-page: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|27|FLT|`0xcbbf8`|4|FLT-97ecc-entry: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|28|FLT|`0xc7918`|4|FLT-97ecc-encoding: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|29|FLT|`0xc99c4`|8|FLT-97ecc-LSDA-index: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|30|FLT|`0xc795c`|4|FLT-97ecc-personality: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|31|FLT|`0xc7960`|24|FLT-4b9c-level1: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|32|FLT|`0xc9cfc`|12|FLT-4b9c-page: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|33|FLT|`0xc9d40`|4|FLT-4b9c-entry: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|34|FLT|`0xc790c`|4|FLT-4b9c-encoding: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|35|FLT|`0xc79ec`|8|FLT-4b9c-LSDA-index: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|36|FLT|`0xc795c`|4|FLT-4b9c-personality: Selected compact-unwind/LSDA lookup metadata; verify association to function.|
|37|FLT|`0xcd578`|8|personality-import-slot: Runtime binding sample, never compare encoded disk word to live target.|

## Code edges and exits

The structured local packet preserves exact expected bytes and decoded external direct edges/indirect sites. The table below enumerates those sites; targets without expanded bodies are bounded semantic premises, not verified runtime bindings.

- **Match**: external direct edges: BL 4259c→98c10, BL 425dc→98b20, BL 42620→98c40, BL 4263c→98a3c, BL 4265c→9b2ec; indirect sites: none; RET sites: 0x42608.

- **FLT-stub**: external direct edges: none; indirect sites: BR 98c48/x16; RET sites: none.

- **count-stub**: external direct edges: none; indirect sites: BR 98c18/x16; RET sites: none.

- **InqPFInfo**: external direct edges: BL f6d4→97ecc, BL f70c→a57cc, BL f720→a57f0, BL f748→97ecc, BL f75c→a6bc4, BL f76c→a5aa8, BL f78c→a570c, BL f7a0→a7128, BL f7cc→a570c, BL f854→a6954, BL f8ec→11af4, BL f904→a7128, BL f90c→4918, BL f914→a5820, BL f944→a5c34, BL f954→f480, BL f96c→a6948, BL f984→a6948, BL f98c→5e104, BL f998→a7308, BL f9a0→5ce3c, BL f9b0→5ce3c, BL fa20→5e230, BL fa94→4250, BL fa98→4250, BL faa4→a6f6c, BL fab4→a6f24, BL fabc→4918, BL fac4→a5820, BL fac8→4250, BL fad4→4918, BL fadc→a5820; indirect sites: BLR f7bc/x8, BLR f7e0/x8, BLR f9d4/x8, BLR f9e8/x8, BLR f9fc/x8, BLR fa10/x8, BLR fa50/x8, BLR fa74/x8; RET sites: 0xfa90.

- **checker**: external direct edges: BL 97f7c→458c, BL 97f88→4b9c, BL 98060→a5808, BL 98064→a57e4, BL 98114→a5808, BL 98118→a57e4, BL 98188→56f30, BL 981a8→a5808, BL 981ac→a57e4, BL 981cc→a5808, BL 981d0→a57e4, BL 981f0→56f30, BL 9821c→a5808, BL 98220→a57e4, BL 98240→a57cc, BL 98258→a57cc, BL 98268→a72f0, BL 98278→a57fc, BL 982a4→56f30, BL 982f8→4250, BL 982fc→4250, BL 98310→a7188, BL 98328→a7188, BL 9832c→a5c7c, BL 98334→a7194, BL 98364→a5808, BL 98368→a57e4, BL 98388→a7194, BL 98390→a5820, BL 98394→4250, BL 98398→4250; indirect sites: BLR 97f3c/x8, BLR 97f60/x8, BLR 97fc0/x8, BLR 97fe4/x8, BLR 98010/x8, BLR 98034/x8; RET sites: 0x982a0.

- **GetInstance**: external direct edges: none; indirect sites: none; RET sites: 0x4594.

- **reader**: external direct edges: BL 4bcc→a6d44, BL 4c1c→a6d50, BL 4c30→4250, BL 4c3c→a6d50, BL 4c44→a5820, BL 4c48→4250; indirect sites: none; RET sites: 0x4c2c.

## Mandatory-edge boundary

Match key703 and nonnull output transform to index1/seq=null. Ordinary range/null rejection sets status3. Count helper must obey the validated ABI/local-state preservation summary; its actual slot is separately sampled. InqPFInfo zeroes the local owner before direct BL f6d4→97ecc. No intervening call exists. Checker flags2 and that zero field skip old-owner disposal; ordinary globals rejection returns2. GetInstance97f7c→458c and reader97f88→4b9c are direct calls, with no import stub.

Removing the selected reader entry is a bounded conditional bypass test, not a general feasibility certificate. Helpers/indirect calls on routes not excluded by validated predicates remain explicit ordinary call/return and caller-state preservation premises. Unknown conditions must not silently become observations.

## EH association and newly resolved reference

FLT unwind encodings: InqPFInfo54000007, checker5400001f, reader54000003. Each selects personality1 at c795c; raw78d50c00 gives image-relative GOT referencecd578, not executable text. Slot encodedae02000000001080 lies in __DATA_CONST/__got. Verified format6 chain membership (688-node prefix) selects import686, raw23000000818e00000000000000000000, nonweak ordinal35 `/usr/lib/libc++.1.dylib`, symbol`___gxx_personality_v0`, both addends0. This identifies the file import; runtime target and any provider reexport remain NOT CAPTURED. No arbitrary live-pointer mask or stub interpretation is used.

InqPFInfo→LSDAa8624; checker→LSDAb6a94; reader→LSDAa74e4, via included exact selected LSDA-index records. Match has no selected LSDA. Checker interval97f7c–97f8c selects landing98300/action7: GetInstance then reader call. Reader-thrown exception already establishes entry. Complete GetInstance is a three-instruction leaf; excluding ordinary pre-entry C++ throw requires valid storage and ordinary synchronous execution. InqPFInfo checker-call intervalf6bc–f74c selects cleanupfacc/action0.

Action/type-table interpretation remains NOT CERTIFIED. This packet does not use type matching to eliminate a pre-reader bypass: it excludes ordinary throwing before the direct reader edge under the leaf/storage premise. Personality/unwinder ABI semantics remain an explicit assumption. A runtime-binding claim additionally needs the new slot and target attribution; adding the row does not establish either.

Explicit model: applicable code/bindings remain stable; ordinary ABI helpers preserve invocation/local state; no signal/Mach-fault conversion, context editing, nonlocal recovery or foreign transfer fabricates paired completion. These are assumptions, not results of PRE/POST equality.

Reader RET can occur without strong acquisition. No retention, D/C identity, writer/member identity or descriptor lifetime follows from entry.

## Verification and next action

PASS FILE_ONLY:36 original ranges freshly match pinned files; all3 personality references agree; exact chained import resolved;37 rows total3340; slots expected_hex=null. Independent Apple dyld_info -imports confirms import0x02ae/from libc++. Scanner reviewed the owned file-only extraction script without findings; no native/host readiness claim. PASS separate review: distinguished GOT from code, file import from live target, leaf premise from asynchronous recovery, and entry from retention. Native/runtime checks NOT RUN: no native code changed and AE integration remains NOT IMPLEMENTED.

Evidence: `build-ae-hot-loader/match-manifest-review-64a398a/annotated-manifest.json`, `personality-file-binding.json`, `prepare_review.py`; original manifest is unchanged. Source format: locally installed Apple `mach-o/fixup-chains.h` format6/ADDEND64; prior CFG/LSDA disassembly retained in match-cfg-9afd533.

Next: review this exact packet once, then integrate the bounded same-run PRE/typed-Match/POST receipt. Do not return to allocator/kernel/global-mutator proofs for this entry-only claim.

## English question for Astra

Review the exact 37-row/3340-byte packet and edge annotations above. Under the explicitly stated ordinary ABI, valid-leaf-storage, stable-code/binding and no-nonlocal-transfer premises, identify one feasible paired Match(status=0,key=703) path that bypasses FLT+4b9c, or confirm only the bounded conditional entry claim. Does the checker action/type chain need further decoding if no ordinary exception can arise before the direct reader edge? Keep file personality import identification separate from its uncaptured live binding. Request only the smallest missing evidence; do not expand the whole loader/unwinder.

## Consultation accepted and generator updated

Astra's supplied review identifies no feasible status0/key703 pre-reader bypass
under the explicitly reported branch/dataflow and execution premises. This is
annotation review, not independent byte verification or live execution. Full
action/type-chain decoding is not required for this entry-only conditional claim
when ordinary pre-reader exception routes are excluded as specified.

The generator now produces37 rows/3340 bytes, automatically joining the shared
personality references to the additional runtime-slot row; exact reference and
GOT-section mismatch refuse. All original36 rows are unchanged, and every runtime
slot retains expected_hex=null. Fresh preparation: match-snapshot-preparation-uj_20kcs.
Six export-parser and five receipt tests PASS. Scanner scoped to preparation
reports no findings; native header remains outside its supported scope. No native
code changed, so native rebuild NOT RUN. Separate final review compared original
rows, the new encoded-slot/null-expected distinction and all runtime claim labels.

No further general AI consultation is needed before the bounded integration.
Remaining implementation: FLT residency/public identity, segment envelopes, PRE/POST
copies and target attribution around the existing typed call, plus receipt decoding
and refusal controls. AE integration remains NOT IMPLEMENTED; no runtime claim.
