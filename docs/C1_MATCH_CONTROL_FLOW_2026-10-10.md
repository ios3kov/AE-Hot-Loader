# Selected Match control-flow frontier — 2026-10-10

C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN. AE NOT RUN in this block.
Baseline 9afd533c648ad4a9ad1b248aeb82c29c4ee951bd, research/ordinary-plugin-discovery.
Rules11.1.0/source04b6068; Context Discipline and Production Engineering applied.
Scope: bounded original-file control-flow/exception analysis, Development delivery.
No native observer change, install, process launch/attach, target memory read,
private call, Apply/render, preferences change, push, merge or release.

## Acceptance and reconciliation

| ID | Required result | Evidence/status |
|---|---|---|
| CF01 | Restore exact source and distinguish historical SDK result | PASS: clean baseline; prior leased run remains db71501/run5f4fb4be |
| CF02 | Refresh exact files and five function boundaries | PASS FILE_ONLY: hashes/UUIDs below;705 instruction words independently agree with file bytes |
| CF03 | Identify actual ordinary call/argument route | PASS FILE_ONLY: Match → FLT import → checker → indexed reader under stated premises |
| CF04 | Search successful-return bypasses in ordinary CFG | PASS bounded node-removal checks; error paths and input premises separately reviewed |
| CF05 | Inspect relevant exceptional routes and stubs | PASS FILE_ONLY: three bounded LSDA call-site tables; catch boundary narrowed; action types not decoded |
| CF06 | Separate entry from strong acquisition completion | PASS distinction: concrete reader normal-return branches bypass +0x4c10 |
| CF07 | State exact missing runtime evidence and stop boundary | PASS specification below; actual necessary reader execution UNKNOWN |
| CF08 | Independent review, evidence preservation and current-plan update | PASS bounded review/hash manifest; no runtime certification |

## Exact file inputs

AEGPDriver:
`/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Required/AEGPDriver.plugin/Contents/MacOS/AEGPDriver`
SHA256 `3d7a4a24505bb06d19509da4bacf963cf5e0b2b647a0791cbfdeccf6f496e778`,
arm64 UUID `a1e61d11-11e0-31e5-80fc-1a594c5d1f31`.
FLT:
`/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.

Function extents: Match42554–42660, InqPFInfof674–fae0,
checker97ecc–9839c, GetInstance458c–4598, indexed reader4b9c–4c4c.
LLDB target-create/disassembly is file-only. No process was created by LLDB.
Independent llvm-objdump output agrees with705 four-byte instruction words.
This objdump renders some atomic words as `.long`; these were checked as raw
little-endian words, not silently omitted. An initial invocation lacked the
required disassembly flag; an initial word parser omitted `.long`. Both failed
checks were repaired before the complete705-word result; neither was a PASS.
Direct BL encodings independently decode42620→98c40, f6d4→97ecc,
97f7c→458c,97f88→4b9c. Symbol/import names do not establish live binding.

## Ordinary route and meaningful error exclusions

Match saves key inw20 and output inx19. InqNumPF is imported at98c10.
Range failure and null output both reach425e0, which sets error3 before normal
return. The shared successful-range route reaches42610: key minus702, signed
short conversion, x1=0, x2=stack output;42620 calls InqPFInfo import98c40.
A nonzero result returns unchanged; zero permits the final U_CopyString call.
Thus ordinary Match success requires taking InqPFInfo, under ordinary call/return
semantics and preservation of the caller's live state. Key703 selects short1 in
this implementation; this is not a public key encoding contract.

InqPFInfo zeros its local owner pair atf68c. For (index1, seq=null), the XOR
validation succeeds and f6d4 invokes checker with w0=9,w1=2,x3=x4=x5=0,
x6=1,x7=&local pair. No intervening call occurs between initialization and this
checker call. Checker initially reads that zero control-block field and resets
the output; with that state intact, its old-owner disposal callbacks are skipped.

Flags2 enable the globals magic checks at98040–98058. Ordinary failure reaches
error reporting and sets w21=2 at9827c; ordinary success proceeds to97f68.
Other validation bits2/3/7 are clear. The output pointer is nonnull, so97f78
reaches GetInstance97f7c, then GetFilterFromIndex97f88. GetInstance's complete
body is ADRP/LDR/RET; it has no call or C++ throw instruction.

The private graph check removes42620 from the selected Match ordinary graph and
97f88 from the selected checker ordinary graph: neither graph retains a path to
its selected normal return. Branch specializations are explicit premises reviewed
against instructions; the checker is not a general feasibility solver, does not
infer observed predicates and does not model all callee effects.

## Exception boundary: the initially suspected bypass is narrower

Compact unwind associates reader4b9c with LSDAa74e4–a7504,
InqPFInfof674 witha8624–a8680, and checker97ecc withb6a94–b6ae4.
The three original call-site tables were decoded with bounds and ULEB checks.
Nonzero action entries were retained; their type tables were not decoded.

Checker's region97f7c–97f8c routes to98300/action7. Its landing code can extract
an exception's numeric value or call an exception translator, end the catch and
return normally. But this region contains only GetInstance and the reader call.
Under valid global storage and ordinary synchronous execution of the complete
ADRP/LDR/RET GetInstance body, it cannot introduce a C++ exception before reader
entry. An exception raised inside reader already establishes that entry.
The globals-check diagnostic calls before this region have no local landing pad
in this table; they cannot use this catch to manufacture a pre-reader return.
InqPFInfo's relevant checker-call exception route is cleanup then Unwind_Resume,
not a normal-success conversion. Match has no LSDA in its compact-unwind entry.

Therefore the visible local catch is not, by itself, a demonstrated bypass of
reader entry. This narrows the conditional static route. It does not establish
actual runtime targets, asynchronous nonlocal-transfer exclusion, arbitrary
alias writes, loaded-code stability, or exception-personality implementation
correspondence. Do not label a syntactic handler path a feasible observed failure.

## Entry is not retention

Reader initializes output to zero, checks index and vector range, then loads the
slot pair. Sign/range branches can jump to unlock4c18 before slot load. At4c04,
a zero control-block pointer goes directly to the pair store4c14, skipping the
strong increment4c10. These are explicit ordinary normal-return bypasses of
retention, independent of the exception catch discussion.
Even a future necessary-entry result cannot certify C nonzero, increment
completion, C→D binding, writer identity, vector membership or descriptor lifetime.
For this particular key1, a stronger proof must establish the actual slot/range
and owner conditions; generic bypasses are not asserted to have occurred in AE.

## Runtime frontier and smallest useful next packet

Reuse the genuine acquired-suite run5f4fb4be6e7a4e8da935a21d2d23a6f3:
source db71501, captured Match+42554, genuine key703, paired error0 and copied
CINEMA 4D Effect under the provider lease. It contains loaded public metadata,
not these loaded instruction/LSDA bytes or actual downstream bindings.
The own marker key796 is a separate selection and remains unjoined.

To derive necessary entry for a future same-run invocation, obtain through an
admitted bounded access mechanism:
1. Same-run mappings/identity and residency for the relevant AEGPDriver and FLT
   regions; verify the selected loaded instruction and exception-table bytes.
2. The actual binding reached by98c40, including any lazy resolver outcome.
   Also constrain other selected helper behavior where invocation/status
   attribution depends on it; file ordinals alone do not suffice.
3. A paired typed Match invocation with the verified arguments and normal return,
   plus a stated code/binding applicability interval and ordinary control-flow /
   local-state preservation premises. Own idle reentry guard is insufficient
   to exclude arbitrary host callbacks or asynchronous nonlocal transfers.
4. A bounded proof ledger applying the above branch/error/exception reasoning
   to those same-run bytes and targets. Label execution DERIVED, never direct.

The present metadata-only access contract does not admit these extra code,
LSDA or binding reads. Specify/validate their bounds and lifetime first. If an
actual binding or relevant control path is unresolved, stop at UNKNOWN; do not
launch another enumeration-only run. No allocator-body, kernel-footprint,
file-source or all-registry-mutator detour is required for this entry-only task.

Current statuses: selected conditional static route PASS FILE_ONLY;
actual necessary reader execution UNKNOWN; directly observed reader entry NO;
retain completion UNKNOWN; writer→same descriptor/member UNKNOWN;
ordinary late registration/apply/render NOT RUN.

## Format sources and final review

LLVM explains the personality-dependent exception tables and landing-pad model:
[Exception Handling](https://llvm.org/docs/ExceptionHandling.html).
Its [libcxxabi personality source](https://github.com/llvm/llvm-project/blob/main/libcxxabi/src/cxa_personality.cpp)
describes call-site offsets, omitted LPStart, action indices and cleanup entries.
These are format references, not a version-matched installed personality proof.

Separate final review checked success-status propagation, globals diagnostic
exclusion, zero-initialized owner/callback branch, local catch coverage, leaf
GetInstance, range equality B.HI and null-C retain bypass. Kept loaded-code,
runtime import, asynchronous control, descriptor/member and late-add claims open.
Historical artifacts remain unchanged. Build-local diagnostics are newly owned
and retained; no deletion or foreign installation/process state was touched.
Evidence: `build-ae-hot-loader/match-cfg-9afd533/`, with inputs, two disassemblers,
compact unwind, bounded analysis, instruction checks and hash manifest.

Validation: five existing Match receipt tests PASS; bounded diagnostic scanner
inventoried17 files with no findings. Its source identity is null and release
readiness not_assessed; it is a local diagnostic review only. Markdown links and
diff whitespace PASS. No native product source changed; native build/full runtime
regression NOT RUN, since this block changes documentation only.
Private archive21 members, CRC and per-file hashes PASS:
`private-evidence-2026-10-10/AEHL-match-cfg-9afd533.zip` in the task workspace;
SHA256 `8cbcc4690b6df65c683ec12d87928019e2fda5fa72f973800659b98c6aad4114`.
