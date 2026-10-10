# C1 — writer-input construction candidates — 2026-10-10

## Outcome, scope and acceptance

**PARTIAL_CONDITIONAL_CONSTRUCTION_ROUTE.** Two concrete construction episodes
create an owning FLT_FCSpec pair. Local argument-formation operations connect the
FiltSetup pair to AddEffect and its registration argument. The selected AE episode,
intervening call effects and uninterrupted descriptor generation remain UNKNOWN.
This is stronger than an unrelated owning-family example, but not a same-run witness.

Baseline `1212672b7d1e0184db98d84e83fdf5454eb462ff`, clean research branch
`research/ordinary-plugin-discovery`. Rules11.1.0 pinned
`04b606845e0f73ab28b9807bb45682eae4d6ce34`; context-discipline and
production-engineering applied to bounded provenance/ownership review.
Development/file-only. No AE launch, inferior, foreign process-memory read,
private invocation, installation, security change, push, merge or release.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

Acceptance is to locate actual candidate constructor-selection, managed-pointer,
disposal and local transfer slices, not select the executing instance by assumption.
Stop at unresolved provenance/effects instead of expanding kernel preservation.

| Task | Evidence / result |
|---|---|
| IC01 | Restore clean branch/status/rules and prior obligations — PASS |
| IC02 | Pin exact original image before/after — PASS |
| IC03 | Trace AddEffect incoming argument to RegisterNewFilter — PASS local route; intervening effects UNKNOWN |
| IC04 | Locate FiltSetup fresh versus supplied-owner branch — PASS file branch |
| IC05 | Trace descriptor allocation and constructor — PASS conditional normal episode |
| IC06 | Trace C allocation, counts, managed D, pair formation — PASS conditional constructor |
| IC07 | Bind selected constructor address points/dispose/deleting destructor — PASS original-file chain |
| IC08 | Locate three FiltSetup→AddEffect argument formations — PASS local transfers |
| IC09 | Locate callers selecting fresh versus supplied-owner setup — PASS bounded caller windows |
| IC10 | Locate NotifyFilterLoadingDone construction candidate — PASS local episode; executed selection UNKNOWN |
| IC11 | Independent words/branch checks, scanner and separate final review — PASS bounded checks |
| IC12 | Reconcile status/plan/report and private archive — documented below |

## Image and coverage

Original `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`:
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
Evidence `build-ae-hot-loader/input-owner-1212672/`.
File-only LLDB targets use no dependents and disable symbol scripts; no inferior.

3896 unique captured instruction words match original bytes; eight complete
selected bodies and additional bounded caller windows. Some instructions overlap
previous evidence; this number is not a count of new findings/instructions.
17 direct edges independently decoded. The complete bodies are AddEffect8b2d4–8cc70,
FiltSetup8d250–8ef8c, owner constructor92ab8–92b90, descriptor constructor5cae4–5cbec,
constructor thunk5cc60–5cc64, descriptor destructor5cc64–5cd3c,
deleting destructor5cd40–5cd54, and control dispose6b5dc–6b5f4.
Complete capture does not certify every path or transitive callee.

## Episode A — fresh FiltSetup owner

At8d298, x4==0 chooses fresh allocation; x4!=0 selects supplied D=x4/C=x5.
The supplied lane retains C when nonnull at8d2a8 and stores the pair at SP+170
at8d2ac. Its reaching constructor is outside this local episode: UNKNOWN.

Fresh lane8d2c0 requests0x220 bytes, calls operator-new stub8d2c4, preserves the
allocation in x24 at8d2c8 and calls FLT_FCSpec constructor8d2cc→5cc60→5cae4.
After normal return,8d2d0/4 passes wrapper SP+1b0 and D=x24 to92ab8.
8d2dc loads its16-byte output;8d2e0 copies it to the long-lived local pair SP+170;
8d2e4 takes D into x24. This pair copy has no second retain at that point: treat
it as the selected local contribution, not two independently owning wrappers.
SP+1b0 is subsequently reused for other temporaries; do not track its stale pair
as another spanning owner.

## C owns the constructed D on this constructor's normal route

92acc initially stores D/null in the wrapper.92ad4 allocates24-byte C;
92ae4 initializes strong/weak32-bit counts to1;92af0 stores managed D at C+10;
92af4 stores C in wrapper+8. Raw ADRP+ADD(+16) resolves C address point e3668.
The last-strong dispose slot e3678 decodes to6b5dc in the same original image.
6b5dc loads managed D from C+10 and tail-dispatches D's virtual slot+8.
This is managed-D disposal, distinct from weak-count C deallocation.

Descriptor constructor5cb00/4 resolves address point d5c80 and stores it at D
at5cb0c. Its slot d5c88 decodes to5cd40: call5cc64 destructor then tail-branch
to operator-delete stub a7128. The inner destructor restores D as x0 at5cd20
before its normal return, supplying the deleting wrapper's tail-delete argument. Hence this normal constructor family links C to
D destruction/deallocation, unlike the earlier null-deleter family.
This conditional binding requires successful constructors, valid allocations and
preserved relevant address points/state. Nested constructor/destructor call effects
and later D vptr changes are not exhaustively closed; nothing is executed here.

## Local pair transfers to writer input

Three AddEffect call sites form a retained local argument from the FiltSetup pair:

| Site | Pair source / argument storage / retain |
|---|---|
|8e05c|D=x24; C=SP+178; store SP+10 at8e044; retain8e054; x0=SP+10|
|8e404|D reloaded SP+170→x19; C=SP+178; store SP+20 at8e3ec; retain8e3fc; x0=SP+20|
|8e68c|D reloaded SP+170→x21; C=SP+178; store SP+88 at8e674; retain8e684; x0=SP+88|

These sites have different branch conditions. They are not three guaranteed calls
in one episode. Relevant postsetup8e3e4/8e66c, PLUG_RegisterRoutine8e4e0,
virtual calls, temporary releases and callbacks remain effect boundaries.
Direct local field accesses do not establish a whole-path no-interference frame.

AddEffect8b2f4 saves its incoming pair-address x0 in x19. It copies/retains a
separate local pair at8b310–324. Name lookup8b850 outputs at AddEffect SP+90,
which is not this incoming pair. On the miss/admission route8bd80–8bd8c,
x1=x19 is passed to RegisterNewFilter5014 with registry x0=x20.
This is the exact local argument relationship, conditional on reaching this route
with input pair intact. Callee-saved x19 proves neither pair-memory preservation
nor executed branch selection. Error lanes can repurpose x19; do not join them to
the normal argument route merely by register name.

## Caller selection and episode B

Bounded caller windows show PLUGScan8d084 and SetupAEPlugin8f1ac set both x4/x5
zero before FiltSetup, selecting its fresh branch if that call executes normally.
No actual AE invocation or chosen resource is established by these file calls.

NotifyFilterLoadingDone's local branch8f6ec chooses fresh allocation only when
w19 bit0 is clear.8f6f4 allocates0x220;8f6fc constructs D;8f708 constructs owning
pair at SP+80 with D preserved in x25. The normal local route sets flags/path;
8f7cc loads D/C from SP+80;8f7d8 retains C;8f7ec passes D in x4 and C in x5 to
FiltSetup. Thus a supplied-owner FiltSetup input can originate from an owning
constructor too. Do not label all supplied inputs non-owning or choose this
Notify branch without actual evidence. Earlier branch predicates, indirect calls
and intervening effects are not closed by these bounded windows.

Whole original aligned __text survey finds10 direct B/BL references into the three
selected functions. This only locates candidates: no indirect/cross-image exclusion.
Other owner-constructor callers99580/99a28 are not traced here.

## Review, limitations and next step

Independent verifier checks complete capture ranges, original words,17 raw branch
edges and two ADRP+ADD address points. Fixup rows are reused only under identical
original-image SHA/UUID; source fixup output hash is retained in verification.json.
An initial decimal range captured5cc40 rather than requested5cc60; it remains
in raw evidence and is excluded as constructor evidence. Corrected thunk capture
and complete implementation were checked before the constructor claim.

Offline scanner exits0 for both analysis helpers,6108 bytes, no omissions/findings;
release_readiness remains not_assessed. Separate final review rejects:
construction-family candidate=actual episode, no direct local store=no callee
mutation, callee-saved pointer=memory preserved, pair-bit-copy=extra retain,
and complete function capture=all transitive effects closed.

**Actual writer C/D construction episode: UNKNOWN.**
**Conditional constructor/disposal and local-transfer candidates: established.**
**Whole reaching normal path with interference closed: UNKNOWN.**
**Publication→SDK lookup lifetime: UNKNOWN; same-run SDK bridge NOT RUN.**

Next bounded step: choose an admissible way to select fresh8d2d8 or supplied
Notify8f708 episode, its normal return and argument-formation site in the same run.
If observer limits cannot capture this, retain the conditional static result and
first specify the smallest observation window; do not pretend endpoint pointer
matching proves a construction generation or resume kernel null preservation.

## Private archive / closeout

IC12 PASS bounded closeout. Source commit `a905462a28f7f701ad70c93045b7ff04ff47c245`.
Local archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-input-owner-a905462.zip`; SHA256
`34ca639dfe2f5832fc2477bda2db8537b1ffb1a1c632e33748632e379412c2ac`, 288904 bytes, 31 members.
CRC and all manifest member digests PASS; receipt retained separately.
No whole binary, push or external publication. Product sources unchanged.
