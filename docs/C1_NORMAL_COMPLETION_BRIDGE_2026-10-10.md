# C1 — conditional normal completion to selected reader — 2026-10-10

## Scope and result

Baseline `c38d1889c92fb0a7cceac4e622d507a33ee49dd8`, clean
`research/ordinary-plugin-discovery`; Rules11.1.0 at
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Development/file-only;
production-engineering and context-discipline applied to bounded native ownership
and state transfer. No AE launch, inferior, process-memory read, private call,
installation, security change or push. Product contract unchanged.

**CONDITIONAL_STATIC_NORMAL_COMPLETION_BRIDGE**: the fast append and normal
writer lane can supply the same owner pair to the selected indexed reader,
provided the stated state/lifetime premises hold. This replaces further expansion
of the negative zero-preservation claim with a positive, bounded witness.
It does not close C1: C1 PARTIAL, ordinary append BLOCKED, C2 NOT RUN.

Null preservation and exceptional compensation remain UNKNOWN. The pthread/kernel
branch is preserved in its existing checkpoints; no absence-of-rollback claim is
made and no further kernel analysis was performed in this block.

## Acceptance and executed checks

| ID | Acceptance / procedure | Result |
|---|---|---|
| NC01 | Restore clean baseline, adopted rules, skill/native review and prior reader evidence | PASS scoped restoration |
| NC02 | Original FLT file SHA/arm64 UUID unchanged before and after captures | PASS |
| NC03 | Revalidate complete writer and indexed reader, rather than relying on supplied address labels | PASS file captures |
| NC04 | Follow name-map argument owner, unique/duplicate result and descriptor index | PASS direct operations; helper transitive preservation conditional |
| NC05 | Separate preference normal return, writer return and actual registration readiness | PASS distinction; readiness UNKNOWN |
| NC06 | Join vector slot to indexed reader selection/owner acquisition | PASS conditional static witness |
| NC07 | Check name-reader/index correspondence and exact numbering | PASS conditional correspondence |
| NC08 | Independently match original instruction words and arithmetic domain | PASS 950 unique words; 32767 formula cases |
| NC09 | Separate final review: reject unsupported binding/lifetime/guard/rollback claims | PASS bounded review; live prerequisites unresolved |
| NC10 | Two-helper scanner, evidence inventory, plan/status and local commit | PASS scoped text checks; host/product tests NOT RUN |

## Exact source and private artifacts

Original FLT path:
`/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`.
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`,
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
Private evidence `build-ae-hot-loader/normal-completion-c38d188` contains commands,
three fresh transcripts, source pin, independent verifier, addressed words,
verification and separate final review. LLDB creates file targets only with
`--no-dependents`; these are preferred file addresses, not live ASLR pointers.
No proprietary raw dumps are added to Git.

Seven complete relevant bodies plus a bounded constructor window were captured:
writer5014–53f0, indexed reader4b9c–4c4c, map helper15970–15b24,
FindFilterIndex4f74–5014, FindFilterPtr4c4c–4f74,
UpdateEffectFromPrefs5480–5854, GetInstance458c–4598;
additional ordinary getters5e0fc–5e144 corroborate prior bindings.
Constructor4598–4640 is only a partial incidental capture, not a complete proof.
950 unique words match original bytes. Selected direct branches/calls are decoded
from raw words; the positive index arithmetic is checked for counts1..32767.
Those arithmetic checks exercise formulas, not native code or a live registry.

## Witness objects and numbering

Let R be one initialized registry, D/Q the incoming descriptor/control pair,
B the vector begin and E its preappend end. Assume a valid aligned vector of
16-byte owner slots, enough capacity for the selected fast append, valid D/Q,
and no arithmetic overflow. Let old count n=(E−B)/16 and new count m=n+1.
For this positive witness restrict 1<=m<=32767, preserving positive signed16
reader indices. Other sizes/negative indices are not certified.

Writer5030 preserves R inx20;5034 chooses R+50 as mutex. After Lock5054:
5068 stores D at E;5070 stores Q at E+8;5080 increments Q+8 when nonnull;
5084 produces E+16;5098 publishes that end to R+38. The input pair is copied,
not cleared. The slow-growth helper5094 remains a separate unclosed lane.

Later52e8–52f8 compute `(low32(end)-low32(begin)) >> 4`, minus1;
5300 writes its low16 bits to D+218. Under the stated bounded valid-vector
premises this is **j=m−1**, a zero-based slot ordinal. It is not directly the
one-based index used by the reader, nor an opaque SDK installed key.

## Name-map publication and duplicate branch

50a8 calls descriptor vtable+30; ordinary concrete binding5e0fc returns D+40.
Actual ordinary receiver provenance in AE remains a premise. The writer builds
name plus owner pair at its own SP+20: D atSP+38, Q atSP+40, retaining Q at5244.
5254 calls15970 with R and that temporary pair.

The captured helper stores the owner pair into new node+38/+40 at15aa4 and
zeros the temporary pair at15aa8. It links the node at15abc, calls tree balancing
at15ae0, increments map size at15aec and returns new node/true at15b04–15b20.
The equality route returns the existing node/false at15a70→15b08.
Balancing120b8 and reset15b24 are named unclosed transitive boundaries; their
completed, valid tree state is a premise, not inferred from function names.

Writer preserves the result flag inx22. If its low byte is zero at52e4, the
existing node receives the incoming pair at5350 and the previous owner is
released before rejoining52e8. Thus **normal writer return does not distinguish
unique insertion from replacement of a duplicate name-map owner**. Use a fresh
unique match name and positive evidence of the true-result lane in a future run.
Unresolved release callbacks in duplicate/temporary disposal routes are not
silently declared harmless. The preferred witness uses successful unique map
publication with the move observed above and valid ownership accounting.

FindFilterPtr's successful name lookup reads node+38 and+40 at4f14/4f1c, writes
that pair to its output at4f18/4f20 and retains Q at4f30. FindFilterIndex reads
D+218 at4f94, adds1 at4f98 and returns signed16 at4ffc. Under preserved new-node,
name/index and owner state, this returns I=j+1=m, selecting the appended slot.
Tree search validity, actual lookup execution and uninterrupted state are
conditions; matching strings alone would not prove this transfer.

## Preference and return boundary

530c invokes5480 with R and the incoming pair. This body recursively locks
R+50, uses descriptor virtual getters and preference helpers. A nonzero
PREF_DoesKeyExist/GetTextPrefData result routes to exception construction and
throw at5790/57a4 or57b0/57c0. On its normal key-present lane5714 gets flags,
5724 changes bit27 and572c calls SetGlobalFlags2; prior concrete setter5e114
writes D+a8. Key-absent lane skips that update. It normally unlocks5770 and
returns5788. **Preferences here are read/applied to descriptor state; no claim
of a persistent preference write or universal effect readiness is made.**

Back in writer, normal530c return reaches guard5310, Unlock531c when held, then
ret5334. There is no checked scalar success result at this return; do not invent
an error-code contract. Complete normal execution and preservation through
virtual/imported calls, allocator recycle and Unlock are explicit premises.
Normal return alone does not prove there was no reentry or other mutation.

## Selected indexed-reader bridge

Given the completed and surviving state `(R,B,E+16,D,Q)`, invoke the selected
GetFilterFromIndex with **I=m** and valid output storage. It locks the same
receiver+50 at4bcc, computes `abs(I)-1` at4bd4–4bdc, tests bit15 at4be0,
loads B/end from R+30/+38 at4bec, and reads slot `B+16*(m−1)=E` at4bfc.
It therefore loads the writer's D/Q pair. It retains Q before publishing the
output pair:4c10 increments Q+8 and4c14 writes the pair; Unlock4c1c follows.
Lifetime after this acquisition still depends on a valid control block and
unmodified nested dependencies/code, not only on these local instructions.

This complete selected reader body **does not consult name-map, D+218,
preferences or loading flag R+48**. Those states matter to other selection and
initialization paths; they are not extra prerequisites invented for this reader.
A successful preference return is included to bound writer completion, not
because the indexed reader directly checks it.

Important guard precision:4bf8 is **B.HI**, not B.HS. It skips a slot greater
than count, allowing equality locally. The witness uses **slot=m−1<count=m**.
Do not generalize this to safe out-of-range indices, assert a host bug without
caller constraints, or rely on the reader to reject slot==count. The public
wrapper validation and its actual live binding remain separate.

## Remaining proof boundary and next experiment

This is a conditional static postcondition/read transfer, not a fully closed
transitive footprint or an executed registration. Required premises:

- Same valid initialized R, input owner generation and ordinary D/vptr; capacity
  and signed16 count bounds hold. Existing static GetInstance roote9a30
  correspondence is reused; live receiver identity is unobserved.
- Name-map insertion, preferences and unlock actually finish on the chosen lane;
  no callback/reentry/concurrent/asynchronous mutation invalidates selected state.
- D/Q, slot storage and nested code/data dependencies survive until lookup and
  resulting owner use. No claim of complete render/MFR reader coverage.
- A genuine acquired suite executes its actual key conversion and reader path;
  no synthesized key or direct private lookup substitutes for SDK enumeration.

Next useful work is a same-run causal witness for **ordinary receiver → writer
input → publication → normal completion → acquired-suite reader output**.
Observer admission remains unresolved; do not silently promote a proposed trace
into a permitted/working debugger route. A preinstalled startup effect is a
control, not late-add success. Later late-add acceptance still needs absent at
startup → natural enumeration key → apply → genuinely executed new-effect frame
in one AE process, plus concurrency/lifetime/recovery gates.

## Separate final review

Review rejected: return=unique insertion, zero-based index=public key,
B.HI=strict count rejection, normal preferences return=registration readiness,
retained descriptor=all-dependency lifetime, same file root=observed live
identity, unknown cleanup=callback reachability, and static bridge=hot-load.
Source hash/UUID and all950 original words were rechecked after analysis.
Two-file scanner exit0/zero findings establishes helper text hygiene only.
No product source changed; AE, sanitizer and live late-add/render checks NOT RUN.

## Immutable private archive

Source/document commit `f6dce519d99de32b1a8f7eb5f73b686a410f2a9b`. Local archive `AEHL-normal-completion-f6dce51.zip` in
`private-evidence-2026-10-10`: SHA256 `970c0d228bb9a28d22030c2260085c19f7d1b09e16dd1de6f4577d95463d4a7f`,
198140 bytes, 20 members; CRC and complete digest inventory PASS.
The archive excludes this later receipt and its own digest. No push/publication.
