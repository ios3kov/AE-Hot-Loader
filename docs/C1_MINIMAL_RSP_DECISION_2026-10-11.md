# C1 — minimal RSP / installed debugserver feasibility — 2026-10-11

## Scope and result

Baseline7275e83, research/ordinary-plugin-discovery, rules11.1.0. User requested only
file analysis of five obligations; no client implementation, target/debugger run or
AE launch. Acceptance: inspect installed mechanisms, separate upstream locator from
installed evidence, identify bounded mandatory effects and reach a finite decision.

**STOP_CURRENT_MINIMAL_RSP_READER_PROFILE.** Removing LLDB framework eliminates its
client-side CompleteAttach/plugin/thread-plan/event-removal machinery from the proposed
architecture. A concrete smaller *admitted* profile does not follow: the pinned server
still performs unvalidated first-stop frame reads and conditional dyld-service queries;
full continuation/closure effects remain open. No new RSP client or similar fixture.
This stops this proposed receipt under current scope, not all RSP or debugserver use.

## Exact file evidence

Pinned installed debugserver refreshed SHA256
6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9.
Reviewed fat arm64e slice UUID d187fc8c-fc25-3ded-a691-4040fefd4201,
selected by subtype2 masked of capability bits. This matches the slice family used in
retained owned fixtures; actual AE backend mapping/architecture remains NOT_RUN.
All addresses below are preferred file VM, not live addresses.

[Decision and extract/hash index](research/minimal_rsp_decision.json). Bulk disassembly
and symbols retained locally under build-ae-hot-loader/rsp-review-7275e83; bounded
function extracts include bytes and instruction addresses. Ten BL/B destinations and
four immediate constants independently decoded from file-backed Mach-O bytes, rather
than trusting symbolized disassembly alone. Existing13 failure-policy extract hashes
also rechecked. An initial byte-check scratch command had a numeric-token syntax typo;
corrected command completed all14 checks. No earlier failure presented as PASS.

## Five obligations

| ID | Inspection result | Admission boundary |
| --- | --- | --- |
| RSP01 attach→first stop | PID vAttach branch +0x520bc; DNBProcessAttach +0x52530; success calls last_signal +0x52024, then SendStopReply +0x50758 | Full AttachForDebug task/exception/thread effects unresolved; removal of LLDB is not removal of server attach machinery |
| RSP02 stop reply reads | Installed positive frame-read and dyld-helper routes below | Initial frame addresses are not validated owned anchor/frame ranges; dyld query/cache footprint not closed |
| RSP03 q0, Z0/z0 | Register dispatcher and VFP-state capacity; software set/clear branches below | Applicable exact q0 mapping/provider, actual successful raw patch/restoration receipts still prospective |
| RSP04 two continuations | Bare c reaches DNBProcessResume; server resume replies exceptions and processes thread actions | One client request is not a complete count of backend thread/task transitions; signal/exception policy unresolved |
| RSP05 closure | Known disconnect matrix still applicable, approved disposable consequences recorded | Success quit/exit/absence and identity-bound exceptional closure unimplemented; not solved by transport policy |

### Stop reply has its own frame reads

SendStopReplyPacketForThread begins +0x619ec. On the inspected successful stop-reason
route, it calls ReadStackMemory at +0x63134 with w3=2 at +0x63130. This call is outside
the earlier QListThreadsInStopReply optional thread-info block: skipping that option
or jThreadsInfo does not remove this call on the inspected route.

ReadStackMemory +0x65b94 obtains the generic FP through DNBThreadGetRegisterValueByID
at +0x65bf8. Failure/zero FP can mean no memory reads. Otherwise each requested record
is twice the reported register width (+0x65c7c), DNBProcessMemoryRead at +0x65c94.
The loop is limited to two attempted records for this call; addresses come from FP
and then the first loaded previous-FP word. If width8, the maximum requested total
is32 bytes. This conditional bound is not proof of valid stack storage or admission
of arbitrary frame-chain addresses before capture validation. No target stack was read.
The installed helper uses map-based storage, unlike the vector-based upstream locator;
source similarity is not asserted as exact correspondence.

Breakpoint exception path compares type6 at +0x6331c and calls
DNBGetBinariesLoadedInfo at +0x63344. That helper reads generic PC/argument state and
calls DNBDyldNotificationFunctionAddr at +0x41914 **before** comparing actual PC to the
reported notification address (+0x41928). A non-dyld breakpoint therefore does not by
itself exclude that query. Later array reads at +0x419e0 require further predicates;
they are not claimed executed for our reader. Full notification lookup/cache and
transitive image-read effects remain UNKNOWN; no generic memory allowance introduced.

### Register state is broader than one response

HandlePacket_p +0x4ea84 reaches DNBThreadGetRegisterValueByID at +0x4ee08. On the
applicable ARM64 VFP acquisition route, GetVFPState +0x84e50 passes flavor17 and
count132 to thread_get_state at +0x84ea4: state-buffer request capacity528 bytes,
not just a16-byte q0 response. This is register-state extraction, not a528-byte target
address-space read. A valid cached state can skip that syscall (+0x84e7c/+0x84e84).
No assertion that every p request performs it, or that returned count always equals
capacity. Final q0 ID/table/provider binding for a raw client is not certified here.

### Patch / continuation / closure

ExecuteBreakpointRequest +0x663cc distinguishes ASCII Z/z and type. Z0 invokes
DNBBreakpointSet at +0x665e0 with hardware=false; z0 invokes DNBBreakpointClear at
+0x66628. MachProcess::DisableBreakpoint +0x7879c retains memory-read/write checks
and breakpoint-list notification/removal. Existing owned raw four-byte installation,
restoration/protection/cache findings are reusable checks, not future AE receipts.
An OK response alone cannot substitute for them.

Bare c bypasses optional address parsing and calls DNBProcessResume at +0x50248.
MachProcess::Resume can enter PrivateResume; that calls ReplyToAllExceptions +0x77364,
ProcessWillResume +0x77374 and MachTask::Resume +0x7739c. The return value even has an
already-running acceptance branch; command success does not prove the desired fresh
execution transition. Two named client commands do not close signal suppression,
exception replies, thread-state actions, or independent server transition paths.

Running connection loss still selects Kill with policy0 or Detach/resume with policy1.
These consequences are approved only for the still-unconsumed one owned blank episode.
No repeat approval requested. They do not certify normal Match/cleanup/later Idle,
blank proof, normal quit while attached, matching exit and independent absence. The
PID/birth-to-action race and full exceptional controller closure stay unimplemented.

## Sources, review and finite stop

[LLVM pinned RNBRemote.cpp](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/RNBRemote.cpp)
used to locate stop-reply/expedited-read candidates only. The findings above come from
installed bytes and symbol boundaries, not an upstream version-matching assumption.
Separate final review rechecked exact binary/slice, branch destinations, helper loop
limit, optional versus ordinary read routes, VFP cache qualification, conditional dyld
array path and preserved approval/profile boundaries. JSON/hash/whitespace checks PASS.
Native/fixture/AE/scanner tests NOT_RUN: research documentation only, no production
source change; a scanner/runtime repeat would not validate these missing effects.

At least one mandatory pre-capture operation is outside the prepared access scope and
cannot be repaired merely by parsing or discarding its response. This meets the agreed
stop criterion. Do not build another client to discover the same gap at runtime;
do not automatically shift to custom Mach/in-process/hardware research. A genuinely
changed concrete operation profile or supported alternative would be a separate choice.

C1 PARTIAL; C2 NOT_RUN. AE/debugger/install NOT_RUN; approval unconsumed. No direct
D/C load, ownership, retain completion, generation continuity or startup-writer bridge.
