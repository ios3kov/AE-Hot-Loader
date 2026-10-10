# C1 minimal scalar handoff preparation — 2026-10-10

## Contract and current result

Largest useful bounded continuation of module/provider research, following the
user's supplied retrospective-attribution review. Baseline6de79cc, research branch,
rules11.1.0/source04b6068. Product goal unchanged: ordinary late-add, real installed
key, ApplyEffect and marked frame without restarting. This block is preparation,
not a live startup graph. C1 PARTIAL / private append BLOCKED / C2 NOT_RUN.

| Task | Observable criterion | Result |
| --- | --- | --- |
| MS01 reconcile AI advice | Separate postponed attribution from reconstructing missing history | Applied; attachment preserved in private Evidence |
| MS02 unwrap arguments | Find actual scalar values rather than wrapper addresses | File-confirmed provider/owner registers and routine/owner registers |
| MS03 generation origin | Identify allocation→constructor→owner boundary | File-confirmed104-byte allocation, constructor thunk and Boost owner call; live lifetime UNKNOWN |
| MS04 exact candidates | Verify original file hashes, UUIDs and every selected instruction word | af62f2a:25 sites/3 images PASS_FILE_BYTES_ONLY |
| MS05 implement | Fixed site/field projection; no live authority from equality | New collector and unsigned-scalar projection; no debugger data reads or target execution |
| MS06 regression | Reject extra fields, malformed scalars, dirty source and address-based claims | 5 new tests;88 combined tests PASS on final implementation |
| MS07 review | Selected code scope, source fidelity, explicit missing gates | 2-file scanner0 findings/0 omissions; separate final review |
| MS08 live capture | Natural paired operations and independently attributed own module | NOT_RUN; existing live transport admits only its owned fixture, not this Adobe profile |

## Concrete corrections to the minimal experiment

**Constructor x2 is an InterfaceRef wrapper address, not P.** The selected
constructor loads the underlying pair atce7c. Atce80, x24 is the interface pointer,
x23 its control owner, x19 the routine. It then queries the PluginImpl interface:
ceb4 calls a virtual target, ceb8 is its candidate normal-return PC, cebc stores
returned x0 at R+48. cec4 stores the retained interface/owner pair at R+50/+58.
The interface pointer and queried PluginImpl pointer must remain distinct; adjustment
or shared dispatch is not ruled out by address equality.

**SetRoutineDescH x1 is a Boost pair wrapper address, not R.** It naturally loads
x9/x8 at5e278, making the routine/control pair available at5e27c. It stores that
pair into FCSpec+c0/+c8 at5e290. x0 is the destination FCSpec. Capturing only x0/x1
at function entry would miss the transfer we need.

**Routine has a concrete allocation candidate.** PLUG_RegisterRoutine calls
operator new with104 at724c; return7250 supplies the allocation address.72d4 calls
the C1 constructor atd030, whose one-instruction thunk branches to C2 atcd78.
72d8 is the candidate normal return.72e4 passes the routine to the Boost owner
constructor,72e8 is its candidate return. RegisterRoutine's output wrapper is
carried in x19; do not confuse that wrapper with its stored routine pointer.
An observed allocation would seed a generation; constructor entry alone does not
cover destruction, failed construction or placement reconstruction.

**Late resolver candidates are concrete but unpaired.** At10bd0 x19=R,
x0=queried provider and x8=virtual target. At10bd4 x0 is candidate return E,
before storing into R+8. Under the normal ASL branch,24674 carries x0=bundle and
x1=CFString object;24678 carries candidate resolver result. Neither this CFString
pointer nor a nonzero result proves the function name EffectMain. No string read,
pointer mask or synthetic resolver call is admitted.

## Fixed file packet and scope

`python3 experiments/ordinary_discovery/collect_module_scalar_sites.py` requires
clean source and the existing three image SHA pins. It verifies UUID/image bytes,
25 instruction words and final image/source stability, then emits sites.json in a
fresh private owned directory. It never invokes LLDB, launches/attaches a process,
reads target memory or installs breakpoints. Its packet is **not a live profile**.
The projection accepts only each site's exact register set and uint64 values;
outputs always remain UNATTRIBUTED_SNAPSHOT/lineage UNKNOWN/generation UNKNOWN.
Zero pointers and equal scalar values cannot change those statuses.

Sites are before-instruction stops. An after-store address listed in the plan does
not by itself prove the previous store executed. A real experiment needs paired
instruction execution with verified stop reason, unchanged process/image identity,
same thread generation and normal control flow. Virtual-call returns require a
nested invocation stack and explicit refusal on ambiguous unwind/reentry. No
unobserved slot mutation may be inferred away across the later resolver interval.

LLVM documents SBThread instruction stepping and thread IndexID, and SBBreakpoint
hardware classification. These are tools, not completeness guarantees. Installed
Apple LLDB/debugserver stepping behavior and hardware capacity remain unverified
for this new plan. The25 sites must not simply be armed with silent software fallback.
[LLVM SBThread](https://lldb.llvm.org/python_api/lldb.SBThread.html),
[LLVM SBBreakpoint](https://lldb.llvm.org/python_api/lldb.SBBreakpoint.html).

## Next executable experiment and stopping conditions

First implement and admit one **short same-process scalar survey**, with a stated
hardware/step budget and existing safe event/detach handling. Start with the
allocation/constructor boundary and routine pair transfer. Capture only registers
at the reviewed instruction sites; record PC/image, process birth, thread IndexID,
stop and invocation IDs. Own-object attribution is a later claim, not a condition
that lets the collector silently read unknown payload first.

Before live launch, establish: permission for this preselection scalar scope,
actual code mapping/word checks, legal hardware/step behavior, explicit call pairing,
stop/deadline limits, safe detach and launch identity. Current broad user permission
covers relevant app interaction; it does not establish these technical prerequisites.
No new authorization question is pending; the blocker is implementation/admission.

The initial survey may establish candidate executed transfers. It does not establish
full object lifetime, all-thread mutation coverage or writer→SDK lineage. If natural
resolution occurs, add independent own build/live image witness and resolver lineage.
If it does not occur under resource-only startup, terminate as
NO_NATURAL_RESOLVE_OBSERVED/own attribution UNKNOWN, not a failed hot-load proof.
Do not force-load merely to obtain an anchor. If shared E selects several registrations,
retain group attribution and refuse selection of one D. A later independent test of
normal apply/render, if needed, has its own declared purpose and gates.

Mandatory negatives: pointer reuse after destruction/reconstruction, changed provider
version, missing transfer, wrong thread/invocation, shared dispatcher, unexpected
unwind and budget loss. Replay negatives verify the validator only; they are not
actual Adobe failure behavior. No restart/preload/proxy can count as late-add success.

## Evidence

Final implementation af62f2a; preceding e7999c6 preserves the initial18-site packet.
Final25-site packet: build-ae-hot-loader/module-scalar-sites-0p58th49/sites.json.
88 tests PASS; selected2-file scanner PASS with0 omissions, release not assessed.
No AE execution, private call, installed plugin change, apply/render, push, CI,
merge or release. Existing transport/startup/profile sources remain unchanged.
Private archive receipt follows; previous Evidence stays unchanged.

Private archive: `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-scalar-handoff-af62f2a.zip`

SHA256 `4d22089248b84a818c64b1eada05d25d026d56e78fbabc242d65408bf52411a0`; 16896 bytes/13 members. CRC and member hashes PASS; prior archive digest unchanged.
