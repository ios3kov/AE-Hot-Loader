# C1: lookup owner versus appended owner — 2026-10-10

Status: **PARTIAL_STATIC_OWNER_ORIGIN_AND_NULL_RELEASE**.
C1 PARTIAL; ordinary append BLOCKED; C2 NOT RUN. Baseline27f14bcf20d07266dd0bf363f5da3753942b3926,
branchresearch/ordinary-plugin-discovery, Rules11.1.0 pinned at
04b606845e0f73ab28b9807bb45682eae4d6ce34. Continuation of
[C1 allocator failure witness](C1_ALLOCATOR_FAILURE_WITNESS_2026-10-10.md).
Scope: file-only W1–W7; no enclosing-handler expansion, AE launch or target-memory read.
The user authorized the complete bounded block. Applied context-discipline and
production-engineering/native ownership review, with a separate final claim review.

## Important correction to the working hypothesis

The cleanup owner is the output of an earlier FindFilterPtr lookup. The owner
passed to RegisterNewFilter is AddEffect's incoming owner. Their control blocks
must not be identified merely because both use the same shared_ptr type.
For a successful lookup miss, the output is explicitly empty. This offers a
shorter conditional proof than a presumed redundant strong reference.

## Acceptance W1–W7 and executed work

| Window | File evidence | Outcome / remaining gate |
|---|---|---|
| W1 frame and cleanup argument | AddEffect prologue8b2d4/8b2f0 and cleanup8cbc0/8cbc4 | PASS: inline owner at stable AddEffect SP+90, entrySP−2b0 |
| W2 local definition | x8=SP+90 at8b848, FindFilterPtr4c4c call8b850; callee saves x8 in x19 at4c6c | PASS producer binding; preservation across intervening calls UNKNOWN |
| W3 argument-to-slot | incoming x0→AddEffect x19→writer x1 at8bd88; writer saves at502c and copies fields5064–5070 | PASS fast-path value provenance; no join to lookup output established |
| W4 acquisition/copy/move | nonzero control pointer increment at5080 before end publication5098 | PASS fast-path copy pattern, source not zeroed; slow path NOT ANALYZED here |
| W5 preservation/unwind | immediate prewriter18-instruction window, previous selected failure cleanup51e8 and AddEffect cleanup8cbbc | UNKNOWN transitive calls/aliases; no end-to-end empty-owner persistence claim |
| W6 complete release CFG | destructor4918–498c, decoded null branch492c→4978 | PASS_STATIC_ZERO_CONTROL_BLOCK_BRANCH; callbacks4950/4974 unreachable if control field is zero at destructor entry |
| W7 encoding | constructor candidate92ab8 writes two32-bit ones at control+8/+c; increment and release use32-bit fields | PASS candidate initialization, actual C binding UNKNOWN; not needed for null branch |

Thirteen substantive operations completed: restore accepted scope and pins;
normalize frame; bind lookup output; capture complete lookup; identify hit/miss
stores; trace writer input; classify fast append copy; inspect full release;
independently decode null branch; inspect constructor candidate; inspect
preservation helper candidates; verify original words and perform scoped scanner;
review claims and save immutable evidence/documentation.

## Exact instruction findings

AddEffect frame reserves60 bytes then2e0 bytes, total340. Its working SP+90 is
entrySP−2b0. The cleanup passes the address, not a pointer loaded from that slot.
SP restoration belongs to the normal epilogue; the selected cleanup operates
with the allocated frame. RegisterNewFilter's SP+90 is a separate frame/location.

FindFilterPtr4c4c receives the result address in x8 and saves it in x19 at4c6c.
Its normal miss route reaches4f40: `stp xzr,xzr,[x19]`. Its hit route copies
node+38 and node+40 into the two output words at4f18/4f20, and conditionally
increments control+8 at4f30. Both normal routes converge through the normal
unlock/epilogue. Miss means this internal name-map lookup missed, not a proof
that the genuine installed-effect SDK enumeration lacks a key.

At8bcb0 AddEffect loads the lookup object's first word from SP+90.
Its null branch8bcb4 jumps8bd80; eligible input proceeds via8bd84/8bd88 to
RegisterNewFilter8bd8c. There is no direct incoming normal edge to8bd80 other
than this null branch in the captured body. Nevertheless object-null alone is
not control-null: an aliasing owner can have a null object and nonzero control
block. It is the proven successful miss store4f40 that supplies both zeros;
its preservation to cleanup remains a separate obligation.

The writer input instead comes from AddEffect's incoming x0 saved in x19.
Fast append stores that input's object/control words into the slot, increments
nonzero control+8, then publishes the new end. This is an ownership copy pattern,
not a move clearing the source. The local lookup output can refer to an existing
record on other paths; same-control-block identity with the writer input is not
established generally. The slow append helper and replacement paths retain
previous UNKNOWNs and are not assigned this fast-path result.

Destructor4918 loads control at owner+8 into x20. Raw instruction decoding
independently confirms CBZ x20 at492c targets4978. From4978 the body restores its
frame and returns4984. No atomic decrement, virtual call, registry access or
external call executes on that zero branch. Thus:

```
control field zero at destructor entry
→ CALLBACK4950 UNREACHABLE
→ CALLBACK4974 UNREACHABLE
→ no append compensation by this owner release
```

This is a bounded conditional machine-code result, not an observed AE cleanup.
The full named result PASS_STATIC_NO_APPEND_COMPENSATION_BY_8CBBC_OWNER_RELEASE
is **not** claimed across lookup→failure→cleanup until preservation is closed.

For a nonzero control field, release uses32-bit LDADDAL−1 at4938, compares the
returned field value with1 at493c and gates callback4950. The weak-field release
and callback4974 are on the fallthrough path after4950; no alternative normal
predecessor bypasses that gate in the captured destructor body. Constructor
candidate92ab8 initializes control+8/+c to1 at92ae0/92ae4 and installs the
control-block vptr at92aec. It is not proven to construct the actual lookup
control block. The FCSpec object's getter vtable does not bind this control-block
vtable. No callback target is inferred from a class name.

## Preservation boundary and review

Selected immediate prewriter window8bc80–8bd8c contains18 instructions and calls:
virtual slot+50 at8bc8c; EnforceFlagCombinations8cc70 at8bca0; SetGlobalFlags2
5e114 at8bcac; writer5014 at8bd8c. Enforce receives an output pointerSP+78,
notSP+90. SetGlobalFlags2's captured three-instruction body only writes its
object field. A candidate ordinary slot+50 fixup mapsd5cd0→5e12c in the previous
original-image fixup report; its actual receiver applicability is not claimed.

Earlier normal-return calls, hidden aliases/reentry, output-storage bounds and
the transitive system unlock implementation remain outside the closed slice.
A list of direct slot mentions does not exclude computed aliases. No assumption
that all native callees are pure is introduced. Likewise no arbitrary-memory
corruption proof is substituted for the actual alias/contract question.

A conservative normal CFG inventory treats calls as returning except explicit
unwind/termination endpoints and selects the object-null branch. Other branch
choices are overapproximated; its724 nodes/104 calls are an inventory, not a
feasible execution or a preservation proof. Final selected18-instruction window
makes no beta-map feasibility claim. During review an illustrative empty-beta
root path was discarded after inspection of GetBetaPluginMap's initialization;
its successful construction populates entries, so emptiness was not admitted
merely to shorten a trace. Earlier exploratory summaries are not acceptance evidence.

Fresh captures plus hash-compatible reused AddEffect capture contain2627 unique
instruction words, all equal to original pinned file bytes. Repeated addresses
were deduplicated. FLT SHA256 remains
227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256,
arm64 UUIDc8786a71-e313-3b20-9494-359fb56d705a.
No product source changed. Scoped two-Python-file scanner: zero findings;
this is text hygiene, not native correctness certification. AE, fault injection,
sanitizers, genuine SDK lookup and render: NOT RUN. Old test passes are not
reused as runtime evidence. No push, merge or release.

Artifacts: build-ae-hot-loader/owner-cleanup-27f14bc, including original pin,
exact capture commands, disassembly, bounded analysis and scanner receipt.

## Next bounded question

Close preservation of the successful miss's null control field through the
selected calls and unwind, using concrete output/alias footprints. Do not try
to prove a redundant-local-owner invariant for an owner supplied by a different
producer. Enclosing handlers and postfailure SDK reader acceptance stay separate.

## Private archive receipt

Source/document commit `c1a931a53ca6f27cd74c2849227bbd36289c17af`; `AEHL-lookup-owner-c1a931a.zip` in
`private-evidence-2026-10-10`. SHA256 `dbdd7e693e84f35c8f4f6900d5c501aa2a1680ec351cf81c940c50820879f902`;
235561 bytes, 22 members, CRC/inventory PASS. This receipt is
added after archive creation; archived documents exclude this paragraph. Local only.
