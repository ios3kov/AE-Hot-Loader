# C1 — Natural owner overlap frontier, 2026-10-10

## Result

**FILE_ONLY_OWNER_SCOPE_FRONTIER.** The incoming/local owners have specific
release boundaries. AddEffect's internal retained copy is not a post-writer
spanning owner on the selected bounded normal-return graph: its release guard
precedes the writer. FiltSetup's argument copy and main local end at their
respective normal cleanup boundaries. No natural SDK invocation has been bound
inside those lifetimes. The registry name-map owner is the remaining selected
independent container candidate, with survival still UNKNOWN.

Baseline `b03b6a7d74bfb955d1b0cf96f2491670e194b296`, clean
`research/ordinary-plugin-discovery`, Rules11.1.0 pinned
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Context-discipline and
production-engineering/native ownership review applied. File-only development;
no AE launch, process memory, private invocation, injected retain, installation,
push, merge or release. C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.
Allocator/construction history remains deferred. Actual selected C→D binding
and descriptor usable-state lifetime remain required.

## Acceptance and performed steps

| ID | Acceptance / executed check | Result |
|---|---|---|
| OO01 | Restore exact baseline, current plan and accepted rules | PASS |
| OO02 | Revalidate original FLT SHA/UUID and saved instruction receipts | PASS file-only |
| OO03 | Locate AddEffect internal copy acquisition and release | PASS local operations |
| OO04 | Test release guard domination of writer in explicit normal-return CFG | PASS bounded graph; interprocedural/EH closure UNKNOWN |
| OO05 | Separate FiltSetup argument contribution from AddEffect local | PASS frame/scope distinction |
| OO06 | Locate argument normal release after AddEffect return | PASS static |
| OO07 | Locate FiltSetup main contribution's normal release/return | PASS static |
| OO08 | Inspect positive temporary→name-map move and vector/map separation | PASS conditional file route |
| OO09 | Separate later reader owner from a preceding spanning owner | PASS proof boundary |
| OO10 | Assess SDK invocation timing, usable state and member identity | UNKNOWN: no admitted same-run overlap witness |
| OO11 | Source verification, helper scanner and separate final review | PASS scoped checks only |
| OO12 | Preserve evidence and update plan/report/local commit | PASS local closeout; AE NOT RUN |

## Source and procedure

FLT `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`,
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`. PCs are unslid FLT file addresses.
Private preparation directory: `build-ae-hot-loader/owner-overlap-b03b6a7`.
6355 previously captured words were checked against current original bytes;
12 selected scope windows contain157 instructions. These are revalidated/reused
facts, not6355 new findings. No proprietary complete binary is added to Git.

The CFG covers the complete AddEffect body8b2d4–8cc70. Direct branches are decoded
from words; conditional successors are both included. BL/BLR are summarized as
normal return to the next instruction. RET/BR end a path. This **does not** model
callee effects, callbacks/reentry, exceptional edges or out-of-body nonlocal return.
Reachability from8b310 to8bd8c exists; removing8b6e4 makes that target unreachable.
Thus the guard dominates within this explicit model, not all dynamic execution.
For a nonnull unchanged selected C,8b6f4 decrements its local contribution;
null-C lane skips decrement. Unknown callee interference must not be hidden by
this conditional scope conclusion.

## Natural owner ledger

| Contribution | Acquisition/formation | Normal end / scope limit | Gap implication |
|---|---|---|---|
| AddEffect internal SP+20/+28 | copy8b314, retain8b324 | load/guard8b6e4/8b6e8, decrement8b6f4 before writer route | Do not use as post-writer pin; cleanup paths are separate |
| FiltSetup argument SP+20/+28 | resource pair8e3ec, retain8e3fc; call8e404 | return8e408, decrement8e41c | Can overlap writer under valid preserved-input premises; no later SDK overlap established |
| FiltSetup main SP+170/+178 | fresh owner transfer8d2e0, or supplied retain8d2a8 | load8ddec, decrement8ddfc; normal return8de70 | Enclosing lifetime only; no session-long claim |
| Vector contribution | retain5080, publication complete509c | replacement/pop/clear/destruction/transfer | Survival UNKNOWN; existing member-mutation frontier retained |
| Name-map contribution | temporary retain5244; unique insertion moves pair15aa4, clears source15aa8 | duplicate replacement5350 or map destruction/relevant mutation | Independent container candidate, not a demonstrated gap pin |
| Indexed reader result | retention complete4c14; output store complete4c18 | reader result's release/reset/use boundary | Starts too late to cover the earlier gap by itself |

**SP+20 in FiltSetup and SP+20 in AddEffect are different frame storage.**
Likewise AddEffect's SP+90 name-lookup output is not automatically a new owner of
the appended object: on the selected registration miss it cannot provide that pin;
on a hit its object identity must be established separately.

The original fresh wrapper SP+1b0 is reused after transfer into SP+170; its stale
pair bytes do not create another owning contribution. Counted control names and
nonzero C remain insufficient to establish actual D ownership: the previously
identified null-deleter counterexample remains applicable.

## Conditional positive successor chain

Selected valid input may overlap the vector contribution acquired at5080.
Writer then retains another temporary contribution at5244 and, on successful
unique-map insertion, moves it into node+38/+40 at15aa4 and clears temporary
owner fields at15aa8. The later temporary destructor therefore does not release
the moved contribution on that selected completed path. Duplicate-map lane5350
retains incoming C before replacing map pair and releasing the displaced owner;
that is a distinct route whose callbacks require effect closure.

This establishes **conditional local handoff operations**, not an uninterrupted
live chain. The useful next candidate is map-owned D while the reader acquires
its own owner. The map and vector are separate containers but share registry
lifecycle: root teardown can affect both. Map replacement can remove its pin.
Descriptor setdown may invalidate usable state even while storage survives.
Do not infer independence from teardown merely because storage is separate.

A natural FindFilterPtr hit can copy/retain the map owner at4f14–4f30; it only
helps if that actual invocation and result lifetime overlap the selected SDK
lookup. No such overlapping natural episode is established here. An injected
retain/private lookup is not substituted for this missing event.

## SDK timing, membership and stopping rule

Own harnesses use request-driven idle callbacks (for example ScopedDiscovery.cpp
Idle and PicaAvailabilityProbe.cpp Idle). Source-level callback registration is
not evidence of nesting inside FiltSetup. It supplies no guarantee that startup
local owners remain alive when a later request is handled. A hypothetical genuine
SDK call reentering before normal local cleanup could have overlap, but its actual
call path, legal context, input generation and observer admission are UNKNOWN.
No call was introduced or forced this block.

Even a spanning map/local owner proves at most D generation continuity. To say
that the reader consumed the published member, separately connect publication
ordinal Jpub to selected ordinal Jread across mutation/relocation. Later count/index
arithmetic remains an independent correspondence obligation; see
[writer→reader preparation](C1_WRITER_READER_CAPTURE_2026-10-10.md).

Stop at an unresolved actual C→D relation, missing owner scope across acquisition,
map replacement/teardown, descriptor setdown, unsupported callback effect or
unbound Jpub/Jread correspondence. Do not replace equal addresses with a claim
of uninterrupted ownership. Current independent spanning owner NOT_ESTABLISHED;
positive publication→genuine SDK handoff NOT RUN. Physical state and LLDB
internal-operation admission remain separate open gates.

## Final review and next bounded work

Separate review checked frame-local distinctions, release guard vs executed
nonnull decrement, caller-copy vs internal copy, normal graph vs exceptional
execution, and object-generation vs member/usable-state continuity. No universal
absence of spanning owners is claimed. The selected locals do not establish the
needed gap, and the name-map candidate remains conditional.

Next: determine whether a naturally surviving map owner and an actual SDK lookup
can be placed in one bounded lifecycle interval without map reset/setdown. If that
requires another unbounded all-mutator exclusion, retain UNKNOWN and reconsider
observation capability rather than restarting the allocator investigation.

Helper scanner: exit0, one helper inventoried; offline hygiene only. Product
code is unchanged; host/build/fixture tests NOT RUN. Private archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-owner-overlap-b03b6a7.zip`;
SHA256 `a2355f0d91c5d3c8cd9f4095dd71141332e8025b711c34b3f81d52825792be37`. Eight files plus manifest, CRC/all member digests verified PASS.
