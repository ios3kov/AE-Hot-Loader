# Reader-load reference manifest — 2026-10-11

Baseline d5143d78f14bd3f4b8caee0bc38f8ce89c38bf12, research/ordinary-plugin-discovery.
Rules11.1.0/source04b6068; context-discipline and production-engineering/native and
behavior guidance applied. Development/preparation only. No AE launch, attachment,
installation, private call or product source change. C1 PARTIAL; C2 NOT RUN.

## Acceptance and reconciliation

| ID | Requirement/check | Result |
|---|---|---|
| RL01 | Exact reference images and prologues, not guessed frame offsets | PASS file-only13 windows/verified pinned reference bytes |
| RL02 | Define load registers and bounded data access | PASS specification; register adapter/access admission UNKNOWN |
| RL03 | Decode exact ancestry to the owned typed caller | PASS reference7-frame calculation; live ancestry NOT CAPTURED |
| RL04 | Bind exact invocation and distinguish nested/unrelated hits | PARTIAL: required72-byte own record specified; implementation/anchor absent |
| RL05 | Determine activation and observer readiness before AE | BLOCKED by existing operational gates and unimplemented rendezvous |
| RL06 | Check arithmetic/refusal behavior against independent examples | PASS offline controls below; not runtime observation |
| RL07 | Separate final review, preserve evidence and plan | PASS preparation closeout; no executable collector handoff |

Machine-readable reference:
[reader_load_reference_manifest.json](research/reader_load_reference_manifest.json).
Evidence: build-ae-hot-loader/reader-load-plan-d5143d7/prepare.py, verification.json,
checks.json and final-review.json. Own reference binary is the retained exact run
 d6bad373/source eaaae77b; FLT/AEGP identities remain pinned. No prospective rebuild
is certified by historical own-code offsets. Preparation script has no target API.

## Stop and register contract

One fixed **hardware** execution site: FLT+4c00, stopped before its MOV.D executes.
The immediate ordinary predecessor4bfc loads16 bytes into q0. Under validated
stop semantics/applicable code and no PC fabrication, the register pair is the
load's result. The q0 adapter must preserve all128 bits; textual formatting or
an arbitrary register-name guess is not admitted evidence.

At this site x8 remains the masked candidate index; x9 remains vector begin;
x10 contains the earlier end-minus-begin arithmetic result. Effective address:
checked unsigned64(x9 + 16*x8), including the entire16-byte load extent. q0 bytes0..7 decode D,8..15 decode C under the
validated little-endian arm64 register representation. No slot/D/C dereference.
Capture PC/SP/x29/x8/x9/x10/x20/x21/x22/q0. x21 is Q, x20 is output address;
neither is followed. **Live LR is not the checker return**: Lock's BL has changed
it. Use the saved reader LR instead. At stop x29=S+20 and x20=S+40, where S is
reader SP. Recorded selected K supplies signed-short index K−702 only within the
previously validated positive lane; x22 low32 and x8 must agree with that lane.
Key796's candidate93 is an example, not a generated SDK key.

No vector-membership claim comes from this calculation or x10: B.HI allows the
equality boundary; allocation/consistent live bounds remain separate obligations.
D=0 is an observed empty word, not a nonempty-load PASS; C=0 does not negate the
load receipt and C!=0 does not establish ownership.

## Seven exact saved FP/LR reads

Offsets are hex relative to S; read only16 bytes per row, never full frames.
Parent values are checked, not followed arbitrarily. Bases are independently
validated live image load addresses, not inferred from saved return addresses.

| Frame record | Address | Expected saved FP | Expected saved LR |
|---|---|---|---|
| reader | S+20 | S+a0 | FLT+97f8c |
| checker | S+a0 | S+120 | FLT+f6d8 |
| wrapper | S+120 | S+1e0 | AEGP+42624 |
| Match | S+1e0 | S+210 | OWN+14d14 |
| Invoke | S+210 | S+270 | OWN+146e8 |
| Once | S+270 | S+660 | OWN+12318 |
| Backend::Match | S+660 | S+cf0 | OWN+10268 |

Derivation from original prologues: reader frame30/FP+20; checker80/FP+70;
wrapper80/FP+70; Matchc0/FP+b0; Invoke30/FP+20; Once60/FP+50.
Backend allocates20 then3d0, FP=its final SP+3e0; CaptureSelected allocates20
then670, FP=its final SP+680. Its call10264→Backend has continuation10268;
ordinary enumeration's other Backend call is not accepted. Tail stubs add no
frame on the selected validated route. The last parent pointer S+cf0 is checked
without reading CaptureSelected's frame record.

Every address/extent addition must reject wraparound, unaligned SP and unavailable
storage. Stack extent/lifetime/read access must be independently admitted for the
identified stopped thread. A readable VM range does not establish frame identity.
Pointer-authenticated or incompatible representation is refused; no ad hoc mask.
These formulas apply only to the exact reference bytes, normal active frames and
stated execution premises. Symbolized backtraces are not substituted for raw pairs.

## Exact invocation anchor is currently missing

Existing lookup-begin gives key/call/episode/output and pthread_self identity;
match_call_active is just a boolean. Neither supplies this invocation's Invoke FP.
The seven matching return sites alone could describe a nested similar call.

Proposed separately admitted own record: nine serialized u64 fields,72 bytes:
version, episode, call_id, kernel_thread_id, key, captured_function, output,
invoke_fp, invoke_sp. Publish/freeze it inside the exact Invoke activation before
its SDK call; retain its storage through completion/observer cleanup. Match the
record's Invoke FP=S+210 and Invoke SP=S+1f0. A same-address later stack generation
must not satisfy an old episode. Active ownership/reentry guard, one-shot episode,
publication ordering and normal completion join are mandatory.

This record is **UNIMPLEMENTED**. Its address/loaded image envelope and memory
publication contract are not established; it is a layout proposal, not permission
to inspect arbitrary memory. Existing pthread_self values cannot be equated with
LLDB's kernel thread ID. A supported version-matched producer/observer correspondence
must be validated independently. A new producer changes own machine code: repin
all affected owned prologues/calls/continuations before using the manifest.

## Activation and operating gates: no AE capture yet

Unconditionally enabling4c00 would also catch discovery's earlier ordinary Match
calls. Accepting the first hit during any active Match is wrong. Ignoring arbitrary
hits while promising refusal on unexpected hits is also a silent policy change.

Specify an owned, deadline-bounded PRE_CALL_READY→hardware-arm-confirmed→CALL
rendezvous outside the SDK invocation, after selection. It must prevent the selected
call racing ahead of activation and keep the record immutable; no implicit second
execution breakpoint, injected expression or software fallback. Its wait/resume,
worker policy, reentry and cleanup must be verified before AE. This is an additional
unimplemented capability, not a validated one-slot schedule.

Separate remaining gates: physical per-thread/template debug-state coverage;
LLDB internal Z0/memory-operation admission; exact q0 register adapter; owned-record
and stack read admission; loaded code/binding applicability; thread-ID correspondence;
paired completion and safe observer closure. Earlier own-fixture success does not
close them. Total data payload proposed is112 stack bytes+72 own bytes=184; this
excludes register/code/binding packets and incidental debugger traffic. It is not
a total observer memory-access budget or hardware-only certification.

Refuse on wrong process/birth/thread/site, bad frame/key/anchor, unrelated/nested
hit, duplicate selected hit, altered immutable record, missing normal completion,
unknown mapping/representation, retarget/backend failure or deadline exhaustion.
A zero-hit paired completion is not an executed-load receipt. Any refusal retains
partial evidence; it cannot be repaired by a second invocation under the old ID.

## Separate final review and next finite step

Reviewed the stack arithmetic against prologues, saved versus live LR, index operands
remaining at4c00, distinct enumeration/captured call sites, nested-call ambiguity,
historical own offsets versus future rebuild, and PRE_CALL activation race.
Four positive and12 negative offline controls test pair/index decoding, arithmetic extremes and wrong/shifted
ancestry/anchor; they validate the plan's calculations, not stop semantics or AE.
Scanner applies only to owned preparation code. Native build and AE NOT RUN.

Result: **REFERENCE_MANIFEST_PREPARED; EXECUTABLE_OBSERVER_NOT_ADMITTED**.
Do not rerun AE while the operational and invocation-anchor gates remain open.
Next decide one concrete admissible activation/observation mechanism; prototype on
owned code only if that decision can close a specific gate. No new generic fixture
or broad allocator/registry survey is authorized by this preparation result.

Question for Astra:

> Review the seven SP-relative FP/LR pairs and72-byte Invoke anchor above.
> Does exact Invoke FP/SP plus an immutable active episode exclude nested-call
> misattribution under the stated no-fabrication premises? Identify a concrete
> ambiguity. Also propose the smallest PRE_CALL_READY→arm→CALL rendezvous that
> prevents discovery hits and activation races without a second execution site.
> Keep the unresolved physical/backend/stack-access gates explicit; no AE admission
> or generation/retention claim follows from this reference plan.
