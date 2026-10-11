# C1 — pending exception to NEON freshness — 2026-10-11

## Scope and finite decision

Baseline `a044c9a801ae2d024a6a4fdf3f7578554fa6a575`, clean
`research/ordinary-plugin-discovery`. One FILE_ONLY continuation of the
[reserve summary](C1_BUILDER_RESERVE_2026-10-11.md), applying the supplied correction:
provider task_resume is not itself a reply to an outstanding breakpoint exception.
Analyze pending-message storage, actual send, internal resume, stop predicates,
thread selection and NEON cache. No RSP client, plugin/gate integration, fixture,
AE/debugger launch, exception-port changes or live memory/register access.

**STOP_AT_PENDING_EXCEPTION_AND_CACHE_EPOCH_SERIALIZATION.** Installed local paths
are identified. The invariant that the selected reader exception remains unanswered
through metadata services and the selected q0 fetch is not established. Neither a
demonstrated stale capture nor a demonstrated release of this reader is claimed.
The current observer remains unadmitted; do not run another equivalent fixture or
automatically expand all thread/exception mutators.

[Machine packet](research/pending_exception_neon_profile.json),
[separate final review](research/pending_exception_neon_review.json).
Production-engineering native/concurrency review and context-discipline applied.
Rules 11.1.0 remain pinned to `04b606845e0f73ab28b9807bb45682eae4d6ce34`;
the accepted entry/process/engineering modules were reused unchanged.

| ID | Acceptance question | Actual result |
| --- | --- | --- |
| PN01 | Exact installed scope and independently decoded bytes | PASS: 10 new + 8 reused functions, 1876 words |
| PN02 | Storage, reply construction and actual send distinguished | PASS_LOCAL_STRUCTURE; MIG dispatch transitive no-send behavior remains a premise/frontier |
| PN03 | Concurrent/internal reply and termination routes assessed | PASS_BOUNDED_CLASSIFICATION; uninterrupted selected exception wait UNKNOWN |
| PN04 | Thread/architecture/cache selection and invalidation traced | PASS_LOCAL_STRUCTURE; same-episode object/port/cache-epoch continuity UNKNOWN |
| PN05 | Kernel/state/ABI premises distinguished from installed evidence | PASS_SCOPE; 4 SDK constants/size assertions compile-only; live bindings NOT_CAPTURED |
| PN06 | Finite admission decision and retained product boundaries | STOP; AE_allowed=false, runtime_allowed=false; approval unconsumed |
| PN07 | Separate critical review against original requirements | PASS_SCOPED; runtime/CI/product tests NOT_RUN |

## Installed identity and evidence limits

Debugserver path:
`/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/Resources/debugserver`.
Fat SHA256 `6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`;
arm64e slice SHA256 `eb12cf0c3d8d19d369bd13f6e080e40d49ab27bfd19c720cfc59c2458b5d6250`;
UUID `d187fc8c-fc25-3ded-a691-4040fefd4201`. Addresses below are preferred file VMs,
not live addresses. Function starts come from this image's LC_FUNCTION_STARTS;
raw words match retained disassembly and fresh LLVM decoding of owned byte wrappers.
Wrappers were never loaded/executed. Packet retains all 18 exact extents, offsets,
raw bytes, digests and direct edges. Verification adds 17 fixed words, 5 branch
targets and 8 call edges; the four SDK assertions generate no executable.

Symbol/stub attribution is file-only. No installed-kernel proof, live architecture
vtable target, provider binding or applicable runtime instruction interval is
established. Published LLVM source is a comparison, not provenance for Apple2103:
[MachProcess.mm](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/MacOSX/MachProcess.mm)
and [MachException.cpp](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/MacOSX/MachException.cpp).
Source correspondence remains UNKNOWN. Their separation of construction, queued
messages and later reply motivates the slice; local conclusions below use installed bytes.

## Received message, constructed reply and unanswered exception

ExceptionThread receives at `0x10007f0a0`, dispatches CatchExceptionRaise at
`0x10007f15c` and calls ExceptionMessageReceived at `0x10007f26c`. Its receive loop
later calls BundleComplete at `0x10007f10c`; it is independent of the RSP command
handler. Task-remapping, receive-error/cancellation and exit branches exist. This
does not prove a prospective episode avoids them.

CatchExceptionRaise (`0x100071260`) passes Message+0x400 to mach_exc_server and
sets/clears the current-message global. This identifies dispatch/reply construction,
not a direct send in that outer body. Internal MIG handlers were not expanded;
the ordinary non-sending dispatcher contract cannot be silently presented as an
installed transitive proof.

ExceptionMessageReceived holds recursive mutex Process+0x358; pending vector
begin/end/capacity are Process+0x340/+0x348/+0x350, member stride 0x828. For the first
message it calls Task::Suspend at `0x100078cc0`; it then appends/copies the message
and publishes end at `0x100078d18`. The vector helper is summarized conditionally
under ordinary valid-storage/vector semantics. Its exceptional exit unlocks and
unwinds. Neither storage nor task suspension alone establishes unanswered status.

Message::Reply has the actual send site `0x100071488`: buffer Message+0x400,
send size read from +0x404, flags 0x41, receive arguments zero. Installed SDK
compile-only assertions identify 0x41 as MACH_SEND_MSG|MACH_SEND_INTERRUPT.
Signal-update predicates can first invoke ptrace; this is distinct from the send.
No local retry loop encloses the send.

ReplyToAllExceptions (`0x100077f5c`) holds the same Process+0x358 mutex. It maps each
message's thread port at +0x804, obtains its resume signal and calls Message::Reply
at `0x100078054`. On the inspected ordinary path, send status controls diagnostics,
not preservation of the pending item. After owned-data cleanup it resets vector end
to begin at `0x1000780a0`, even without a success-only guard. A message may remain
in the vector briefly after sending. Conversely, clearing it does not certify a
successful send or a particular kernel disposition after send failure.

## Internal resume and the selected stop predicate

PrivateResume (`0x1000772ec`) locks Process+0x358, calls ReplyToAllExceptions at
`0x100077364`, prepares thread resume, publishes running/stepping state and calls
Task::Resume at `0x10007739c`. Thus **exception reply precedes task resume** on this
local normal path. A provider's task_resume is a separate operation, not this route.

BundleComplete holds Process+0x358 while preparing the stop. It calls
ProcessDidStop at `0x10007910c`, notifies each matching exception, then calls
ThreadList::ShouldStop at `0x1000791b4`. The installed predicate at
`0x1000791b8..0x1000791c0` is:

```text
auto_resume || !should_stop → PrivateResume at 0x1000791c8
otherwise                 → SetState(stopped=4) at 0x100079248
```

The auto-resume contribution comes from pending/sent interrupt fields
Process+0x640/+0x644 and this bundle's signal/count predicates. A plain assertion
that the client sent no Continue does not establish those fields or decisions.
Soft-signal/exec-detection predicates can also clear thread lists/change architecture;
the selected genuine breakpoint classification must exclude those branches using
its actual exception fields, not a generic SIGTRAP label.

The bounded ShouldStop review supplies a useful positive local rule:
MachThread asks its architecture object for current PC, then FindByAddress in the
process breakpoint list. If that returns a member, `0x100080074` returns true before
the other architecture/state predicates. ThreadList::ShouldStop returns true when
any iterated thread does so. Conditional on actual current-thread membership,
applicable PC provider, recognized selected breakpoint and auto_resume=false, this
bundle takes its stop branch. These are not prospective runtime receipts, and do
not prohibit a later internal resume or teardown.

Direct B/BL inventory finds PrivateResume callers in Resume, Kill and BundleComplete;
ReplyToAllExceptions callers in PrivateResume and Detach. This is a local xref aid,
not a proof excluding indirect calls, transport-loss teardown or other exception
handlers. The earlier [backend disposition review](C1_DEBUGSERVER_PRESERVATION_2026-10-11.md)
is retained; disposable failure authorization does not prove successful-capture freshness.

## Thread selection, invalidation and q0 cache

ProcessDidStop holds ThreadList+0x18, calls UpdateThreadList and loops through
ThreadDidStop (`0x100082844`). MachThread invokes its architecture vtable slot+0x78
at `0x1000801ac`, then RestoreSuspendCountAfterStop. If the actual target is the
retained ARM64 ThreadDidStop, it sets NEON status at architecture+0x27d0 to -1 at
`0x100085e54`. Dynamic binding, selected thread-list membership and successful
ordinary completion of that route are separate premises. Suspend restoration and
architecture callbacks are not summarized as harmless epoch-preserving operations.

MachProcess::GetRegisterValue immediately forwards to its thread list. The list
selects a thread by stored thread ID, retains its shared owner and **unlocks its
own mutex at `0x1000817e8` before** calling the getter at `0x1000817fc`. It does not
hold the pending-exception mutex. Object retention keeps the selected object alive
under the ownership contract; it does not hold its exception unanswered or identify
the stop generation.

The architecture getter is another authenticated virtual edge. In the retained
ARM64 route, register set 2 reaches GetVFPState. With force=false and cached status
zero, `0x100084e84` skips kernel acquisition and returns the existing buffer.
Otherwise `0x100084ea4` requests thread_get_state with:

```text
port = architecture.backing_thread(+0x10).mach_port(+0x10)
flavor = 17, capacity = 132 natural_t, buffer = architecture+0x130
```

The installed SDK asserts ARM_NEON_STATE64=17, count=132 and sizeof(state)=528.
At `0x10008500c` the return status becomes the cache status; this body logs but does
not separately gate acceptance on the returned count. For selected set2/index0, the
q0 words are later loaded from architecture+0x130 in GetRegisterValue
(`0x1000878bc..0x1000878c4`). Register-info lookup and a conditional call_once occur
between state acquisition and this copy; their transitive effects are not closed by
the field/branch findings. This is
debugger-local state, not a descriptor/control-block read.

To derive a current-stop q0 result, the actual selected object/port must correspond
to the exception thread; current stop invalidation must precede successful acquisition;
and no intervening resume, register write, architecture replacement or stale-valid
cache path may invalidate the attribution. No inspected field binds this cache to
an explicit stop generation. Absence of such a field in this slice is not proof
that the complete backend lacks another epoch mechanism. Repeated equality, a
successful q0 response or retained object alone does not close the interval.

## Remaining boundary and separate critical review

Three obligations remain concrete and unresolved:

1. Selected-message identity and unanswered state throughout the metadata/provider
   window, including concurrent bundle/interrupt/resume and teardown disposition.
2. Current thread/object/architecture/port correspondence, stop invalidation and
   cache acquisition order through the same window.
3. Permissible service/closure behavior for all required operations and failures,
   independently of a cooperative RELEASE barrier.

The native review corrected three operand transcriptions in the offline word-check
expectations before acceptance. It also rejects: queue membership as proof of no
reply; task_resume as proof of reader execution; different locks as a demonstrated
race; reachable auto-resume as an observed selected-bundle release; no epoch field
in a bounded slice as a global absence claim; successful cached getter as fresh state.
The raw-bit and branch checks passed after correction. Historical evidence is unchanged.

This is the finite stopping point. No more generic fixture, all-mutator inventory,
kernel footprint expansion or automatic native client implementation. Reopen only
with a concrete supported sequencing/serialization mechanism that supplies these
missing obligations under an explicit operation/failure profile. A conditional local
summary may be reused, but cannot manufacture the missing executed episode.

AE/debugger/fixture NOT_RUN. Approval unconsumed. C1 PARTIAL, C2 NOT_RUN,
hot registration BLOCKED; direct D/C load, C→D ownership, generation continuity and
startup-writer correspondence remain UNKNOWN. No new question is needed about
task_resume alone; any consultation should target the exact unanswered-exception/cache
serialization obligation and offer a finite mechanism, not another equivalent test.
