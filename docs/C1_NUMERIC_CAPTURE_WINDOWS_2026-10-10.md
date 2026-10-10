# C1 — finite construction-to-writer observation windows — 2026-10-10

## Outcome and acceptance

**PARTIAL_STATIC_NUMERIC_WINDOWS.** Eighteen local candidate windows now have
ordered PCs, original words, successors, operands and selected-path instruction
counts. A full capture schedule is not admitted: actual branch/invocation/resource
selection, skipped-interval contracts and physical hardware coverage remain open.
Counts below describe instructions executed IF their stated path is selected; they
are not observed counts, whole-function sizes or a total runtime budget.

Baseline clean `381bb16aa4058f55a210ab8815ff68a918eed10e`, branch
`research/ordinary-plugin-discovery`; Rules11.1.0 source04b6068 retained.
context-discipline and production-engineering/native review applied.
Development/file-only: no AE/inferior/process-memory read, target expression,
private invocation, installation, security change, push/merge/release.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

Acceptance: reuse verified construction evidence, produce exact local windows,
classify alternative AddEffect branches, identify the first unresolved transfer,
check observer compatibility, separately review and preserve the bounded result.
Do not turn an unknown skipped interval into a fictitious step-over.

| Task | Result / evidence |
|---|---|
| NW01 restore baseline and retained obligations | PASS clean381bb16/status/AGENTS |
| NW02 verify original image identity | PASS SHA/UUID before and after |
| NW03 allocation and fresh-branch window | PASS exact3 local instructions to stub |
| NW04 descriptor call/thunk/nested call/return windows | PASS conditional exact windows; pairing NOT RUN |
| NW05 owning constructor/formation windows | PASS conditional exact windows; allocation intervals UNKNOWN |
| NW06 SIMD pair-transfer distinction | PASS instruction relation; no SIMD payload capture admitted |
| NW07 classify three AddEffect alternatives | PASS bounded branch predicates; actual lane UNKNOWN |
| NW08 AddEffect input and writer consumption | PASS local windows; long path UNKNOWN |
| NW09 inspect postsetup and bound descriptor leaf candidates | PASS original file bodies/fixups; actual targets UNKNOWN |
| NW10 identify skipped-interval and observer gaps | PASS explicit seven open interval contracts |
| NW11 word/count/scanner/separate review | PASS file checks; live observation NOT RUN |
| NW12 status/plan/Evidence closeout | documented archive below |

## Original image and private manifest

FLT path `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`;
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
Private directory `build-ae-hot-loader/numeric-windows-381bb16/` contains
capture-manifest.json, addressed words, raw file-only disassembly, verifier,
source pins and helper scanner. Manifest is preparation data, not a collector profile.

6512 unique words revalidated, including old receipts;165 captured words from
postsetup and four leaf bodies. These are coverage counts, not new-findings counts.
Original bytes unchanged. No dependents or symbol scripts loaded in LLDB file targets.

## Exact candidate windows

PCs are FLT file addresses. End is a stop BEFORE the next instruction; a called
stub/target entry is counted only as the endpoint, not as an executed callee.
RET steps count only the RET itself and require independently matched invocation.

| ID | Selected PCs / terminal stop | Conditional count |
|---|---|---:|
|fresh select + allocation call|8d298→8d2c0→8d2c4→a7158|3|
|allocation return to D constructor|8d2c8→8d2cc→5cc60|2|
|D constructor thunk|5cc60→5cae4|1|
|D constructor prefix|5cae4…5cb60→a678c|32|
|D constructor suffix|5cb64…5cba8→8d2d0|18|
|owner call arguments|8d2d0…8d2d8→92ab8|3|
|owner prefix|92ab8…92ad4→a7158|8|
|owner suffix|92ad8…92b04→8d2dc|12|
|pair transfer|8d2dc…8d2e4→8d2e8|3|
|first PiPL boundary|8d2e8…8d2fc→8d300|6|
|resource AddEffect argument|8e3e8…8e404→8b2d4|8|
|provider AddEffect argument|8e670…8e68c→8b2d4|8|
|spec11 AddEffect argument|8e040…8e05c→8b2d4|8|
|AddEffect entry|8b2d4…8b308→458c|14|
|AddEffect retained local copy|8b30c…8b324→8b328|7|
|writer argument|8bd84→8bd88→8bd8c→5014|3|
|writer prefix|5014…5054→a6d44|17|
|writer consumes pair|5058…5070→5074|7|

Branch conditions are explicit in the JSON: fresh x4==0; nonnull PiPL and owner
where stated; no taken null-owner branch in retained arguments; available vector
capacity on writer consumption. All call returns require same-thread/nesting/
continuation pairing and rejection of unwind/reentry ambiguity.
No total step count is supplied: skipped callees, path decisions and loops are
not covered by summing disjoint candidate windows. Runtime counts are NOT RUN.

The last window exposes D and C through actual LDR instructions and copies them
into the selected slot, but stops before retain and end publication. It does not
certify append ownership, publication or later SDK lookup. Its lock interval is open.

## Pair formation and SIMD boundary

The owner constructor's final stores expose C in x0, managed D in x20 and wrapper
in x19. At8d2dc/8d2e0 the completed16-byte pair transfers through q0;8d2e4 exposes
D in x24. Capture of SIMD payload is not part of the scalar profile. Executed PCs
plus proved instruction semantics/source lifetime can support a transfer relation;
they cannot replace unknown source storage validity or prove arbitrary bytes.
Later natural scalar loads expose C at8e3e8/8e670/8e040. Equal C endpoints alone
remain insufficient to establish lifetime between them.

## Three AddEffect alternatives, not three sequential calls

After reaching8dfa0, descriptor virtual slot+40 produces a pointer. Conditional on
the freshly initialized FLT_FCSpec address point d5c80 remaining bound, the slot
fixup d5cc0 resolves to GetSpecVersion5dec4: ADD x0,D+a0; RET. The caller reads
its16-bit value. Value13 at8dfbc takes8e0bc; value11 survives8dfd8 into the localized
name branch leading to8e05c; other values take8e0bc. Actual value/target is UNKNOWN.
These numbers are observed machine predicates, not an SDK version interpretation.

At8e0bc, x23 is the supplied provider-interface wrapper. Null pointer/control checks
8e0c4/8e0cc lead to resource-property processing8e12c and the path-call8e288
(PLUG_RegisterRoutine resource/path overload). Nonnull provider follows the other
lane toward provider-call8e4e0;8e0dc can select it when the PiPL pointer
loaded from x22 is null. Other intervening branches/exceptions still apply. No complete path or
chosen effect is inferred from these predicates alone.

Resource formation later loads D/C and calls postsetup8e3e4 before AddEffect8e404.
Provider formation uses postsetup8e66c before AddEffect8e68c. The preparation lane
is fresh construction + resource8e404; that choice is not an actual AE selection.
The other two windows are retained as alternatives/refusal diagnostics, not folded
into the same receipt or total count.

## First open intervals and postsetup leaf distinction

The earliest continued call from the fresh-selection boundary is allocation
8d2c4→a7158, with normal return8d2c8. The first nested descriptor-construction
boundary is RecursiveMutex construction5cb60→a678c, normal return5cb64.
Owning-control allocation92ad4→a7158 returns92ad8. File call/continuation decoding
is complete; actual normal pairing, allocation generation and effects are not.
These are finite outstanding obligations, not a demand for whole-kernel analysis.

After owner formation the first unresolved indirect call is **8d300**, PiPL
vptr+30. The six-instruction boundary stops before BLR, exposing proposed target
in x8. Target identity and its effects/return cannot be certified by a guessed
symbol or by crossing it with Continue. No call to that target is proposed here.
Independent ordinary-effect source selector also remains UNKNOWN at this episode.

Full postsetup9284c–92ab8 capture has multiple indirect calls and owner releases.
Under the preserved descriptor address point, its first virtual+50 at9287c binds
GetGlobalFlags2 via d5cd0→5e12c (ADD, LDAR, RET). Match-name5e0fc and flags5e120
are also bounded leaves. Those local bodies contain no stores/calls and have2/3
selected instructions. This closes only candidate synchronous local leaf effects;
actual dynamic binding, validity and asynchronous interference remain open.
RoutineDesc-derived calls/release callbacks and other postsetup paths remain
unresolved. A bounded leaf does not certify the whole helper.

Seven skipped intervals remain UNKNOWN: D allocation, nested D mutex construction,
C allocation, setup to resource lane, postsetup, AddEffect to writer, writer lock.
Their required lifetime/pairing/effect contracts are in the private manifest.

## Observer incompatibility and separate review

Current scalar_step.py is fixture-only; successor admits only2 PLUG or7 FLT
instruction offsets. It captures x0/x1/x8/x9/x10/x11/x19 and suspends other threads
for its no-call fixture windows. New windows require additional GPRs and up to32
selected instructions, real call/return pairing and revised window control.
Stopped-state retargeting, physical hardware coverage and the new profile are
NOT_ESTABLISHED. Existing restoration/capability refusals are not superseded.

Do not preserve blanket worker suspension across a skipped call by assumption:
a lock/callee can need a suspended thread. Changing resume policy also changes
possible interference. Both belong to new observer admission, not to file-count
PASS. No implicit step-over/step-out, software fallback or larger runtime budget
is authorized by this planning artifact. Manifest has launch_ready=false and
no configured total step/event/deadline budget.

Independent raw-word/branch checks and helper scanner exit0 (2 files/11017 bytes,
no omissions/findings) PASS their bounded scope, not runtime readiness. Separate
review corrected the PiPL window to stop before unknown BLR rather than claim an
unknown target as a numeric successor. A caller-field description was also
corrected from an inferred routine pointer to the actual PiPL load [x22]. It rejected summed-window=dynamic total,
source-lane choice=executed branch, RET hit=matched return, no-store leaf=global
noninterference, and existing no-call fixture=call/retargeting admission.

Next bounded action: specify a smallest owned control for new call/return and
retargeting behaviour, with explicit worker policy and separate remaining hardware
coverage gap; do not launch AE with this preparation manifest. Alternatively,
resolve the selected PiPL target from admissible natural register observation
when such observation becomes available. Full construction→writer witness remains
NOT_ESTABLISHED; publication→SDK lifetime remains UNKNOWN.

## Private archive / closeout

NW12 PASS bounded closeout. Source commit `5b891fff7251324c1a5a9741a6455127ce0cbbc1`.
Local archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-numeric-windows-5b891ff.zip`; SHA256
`44f1da628e81866087ec4f92bd102cec5f0a6b829fe5aa643771f4363d826d76`, 276925 bytes, 23 members.
CRC and all manifest member digests PASS; receipt retained separately.
No whole binary, push or external publication. Product/observer sources unchanged.
