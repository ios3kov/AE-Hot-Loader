# C1 — stopped publication to explicit-thread register read — 2026-10-11

## Scope and finite result

Baseline `1ca963f83f07ab2bce8be23b22b8e1c47eef9f39`, clean
`research/ordinary-plugin-discovery`. One FILE_ONLY continuation of the
[pending-exception/cache review](C1_PENDING_EXCEPTION_NEON_2026-10-11.md), using
the supplied single-client, all-stop recommendation. Acceptance: identify the
publication/event/read ordering, label installed edges versus contracts and
assumptions, assess the exception thread's next receive and cache handoff, and
stop if an essential capture-interval premise remains unenforced.

**STOP_CURRENT_SINGLE_CLIENT_ALL_STOP_CAPTURE_PROFILE.** The notification chain
has concrete local anchors. It does not establish a guard spanning completed stop
reply through q0 extraction. After a completed bundle the exception thread can
return to Receive; another completed stop bundle can invalidate the cache before
SetState rejects a redundant stopped transition. Stop-count is therefore not a
bundle-generation token. This identifies a structural gap, not an observed race,
stale q0, reply to our exception or execution of our reader.

No RSP client/backend implementation, plugin/gate integration, fixture or AE/debugger
launch. Existing disposable authorization remains unconsumed. AE_allowed=false,
runtime_allowed=false. C1 PARTIAL; C2 NOT_RUN; hot registration BLOCKED.

[Machine packet](research/rsp_publication_read_profile.json) and
[separate final review](research/rsp_publication_read_review.json) retain scope,
exact bytes and the decision. Production-engineering native/concurrency review and
context-discipline applied. Rules 11.1.0 remain pinned to
`04b606845e0f73ab28b9807bb45682eae4d6ce34`; accepted modules reused unchanged.

| ID | Acceptance | Inspected result |
| --- | --- | --- |
| PR01 | Exact installed file and independent decoding | PASS: 18 new + 8 context bodies, 5072 instruction words; 2 tables/72 bytes |
| PR02 | Publication, event consumption and stop-reply path | PASS_LOCAL_STRUCTURE; actual event identity/configuration and applicable runtime bindings remain premises |
| PR03 | Explicit-thread p route and relevant cache handoff | PASS_BOUNDED_STRUCTURE; dynamic handler/provider correspondence and cache continuity UNKNOWN |
| PR04 | Exception-thread next receive and rebundle | PASS_LOCAL_ROUTE; next event occurrence and interleaving NOT_OBSERVED |
| PR05 | Installed/contract/assumption ordering diagram | PASS_SCOPED; no notification ACK promoted to capture guard |
| PR06 | Finite mechanism decision and no runtime expansion | STOP; single-client sequencing insufficient to establish this profile |
| PR07 | Separate final review and preservation of history | PASS_SCOPED; product/runtime/CI checks NOT_RUN |

## Exact evidence and applicability

Debugserver:
`/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/Resources/debugserver`.
Fat SHA256 `6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`;
arm64e slice SHA256 `eb12cf0c3d8d19d369bd13f6e080e40d49ab27bfd19c720cfc59c2458b5d6250`;
UUID `d187fc8c-fc25-3ded-a691-4040fefd4201`. All addresses are preferred **file** VMs.
LC_FUNCTION_STARTS supplies extents. Original words match retained disassembly and
fresh LLVM decoding of owned synthetic byte wrappers, never loaded/executed.
15 selected words, 7 conditional targets and 20 direct B/BL edges were additionally
checked against original bytes. This is byte/edge verification, not formal proof
of every instruction's transitive effects.

New scope: PThreadEvent constructor, Set/Reset/Wait functions and predicates;
SetState; DNB event wrappers; status thread; main runloop/state handler;
QThreadSuffixSupported and suffix comparison helper; UpdateThreadList; Notify stub.
Context: packet dispatch, p, last-signal/stop-reply, exception loop/bundle, register
selection and VFP getter. A complete body is retained for decoding; analysis is
limited to the named relevant routes, not every alternative or callee.

Published [PThreadEvent.cpp](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/PThreadEvent.cpp)
and [header](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/PThreadEvent.h)
provide comparison for event masks and predicates, not provenance for Apple2103.
The [LLVM RSP extension description](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/docs/resources/lldbgdbremote.md)
describes thread suffixes; it supplies no capture-interval exception/cache lock.
Published-source correspondence, live import/vtable bindings and a same-run
execution receipt for this proposed route remain UNKNOWN/NOT_CAPTURED. Existing
historical logs do not become receipts for this unexecuted RSP transaction.

## Publication and two event handoffs

SetState holds Process+0x498 around state Process+0x490. If current state equals
requested state, the comparison at `0x100076a48` falls through the ignored-state
route: no state store, stop-count increment or new event publication. For a genuine
transition to stopped=4, state is stored at `0x100076b08`, stop-count Process+0x1bc
increments at `0x100076b1c`, and state locking ends at `0x100076b24`.

Two original 9-word tables at `0x10009e650/+0x24`, indexed by state-1, establish
**stopped=4: set mask 2, reset mask 1**. SetState calls SetEvents on Process+0x4d8
at `0x100076b30`, then the public-event object +0x558 at `0x100076b3c`; the latter
resets mask1 at `0x100076b48`. Tailcall `0x100076b7c` asks WaitForResetAck on +0x4d8.

Installed PThreadEvent SetEvents locks its own mutex, ORs bits at +0x70
(`0x100047f5c`) and notifies on change. WaitForEventsImpl uses a unique_lock,
predicate wait and final masked load before unlock. Given valid objects,
applicable predicate/bindings and ordinary mutex/CV semantics, this supports a
notification handoff. The event is a bitmask, not a selected exception-message ID.

ThreadFunctionProcessStatus waits for Process events (mask0x1b, set=true) at
`0x10004905c`, via DNBProcessWaitForEvents and Process+0x4d8. On the relevant state
notification it sets Remote/context events+0x78, mask1, at `0x100049178`, then calls
WaitForResetAck at `0x100049188`. Its ordinary loop resets Process events via
`0x10004902c`. Object correspondence and this branch's actual selection are required.

**ACK qualification:** constructor `0x100047ebc` initializes event+0x78 to zero;
WaitForResetAck loads that field and returns immediately when its intersection
with requested mask is zero (`0x100048460→0x1000484e4`). Actual later configuration
is not established here. When enabled, the reset predicate checks cleared bits;
it is not a capture-complete predicate. ResetEvents clears bits under locking and
has no notify_all call in its inspected body, so no universal waiter-progress
guarantee is inferred. The earlier working suggestion of an unconditional wait
is withdrawn. Neither enabled nor disabled notification ACK supplies a q0 lease.

## Main RSP dispatch and explicit-thread p

RNBRunLoopInferiorExecuting waits on Remote/context events. With both packet and
state bits present on the relevant stopped route, it handles the packet at
`0x100037f2c` **before** state handling at `0x100037f3c`, then resets state-event mask1
at `0x100037f4c`. Thus stop-reply-before-p is a client transaction requirement,
not unconditional event priority. Correct parse/handler selection is also a premise:
HandleReceivedPacket dispatches through a parsed member-function target; its p
table binding is not newly certified by this slice.

HandleProcessStateChange compares the current stop-count with Remote+0x70 at
`0x100037cd8`. Equal count skips notification; count1 also takes the first-stop
skip route. On the notify route `0x100037da4` calls NotifyThatProcessStopped.
Its one instruction at `0x1000619e8` branches to **HandlePacket_last_signal**
(`0x1000506cc`), not directly to SendStopReply. The stopped last-signal branch
selects current thread, updates Remote+0x228 and calls SendStopReply at
`0x100050758→0x1000619ec`. Existing stack/dyld/service effects of that builder remain
as previously reviewed; construction/send are not universally side-effect-free.

QThreadSuffixSupported sets Remote+0x316 at `0x10005a190`. HandlePacket_p itself
contains the enabled suffix parser: strstr at `0x10004ebcc`, hex conversion at
`0x10004ebe0`, selected ID in x27. It **does not call** the separately extracted
ExtractThreadIDFromThreadSuffix helper. Without negotiation it uses the current/Hg
field. On the supported, well-formed suffix route, x1 receives x27 at
`0x10004edfc`; set/index come from the selected register-info entry, and the actual
local call is `0x10004ee08→DNBThreadGetRegisterValueByID`. Getter failure has an
error route; success formats returned storage and sends at `0x10004eedc`.
This proves a file-level argument route, not a prospective q0 receipt. Reuse the
previous set2/index0/q0 mapping conditionally; do not infer it merely from p syntax.

UpdateThreadList locks its list. It can skip refresh when stop-count is nonzero,
update=false and the list is nonempty (`0x100082078→0x100082444`). On refresh, the
task_threads route derives IDs, reuses an owner matching Thread+8 or constructs a
new Thread with ID/port arguments. Matching-owner retention at `0x100082194` does
not certify a stop generation or a refreshed port. Architecture constructor/provider
bindings are not expanded. As already shown, GetRegisterValue releases the list
lock before the architecture getter; a live owner alone is not a capture guard.

## Ordering diagram — one candidate episode

`I` = installed local edge, conditional on the stated route/objects/bindings.
`C` = ordinary valid mutex/CV/protocol semantics. `A` = required assumption not
established by this file-only packet. Arrows describe ordering obligations, not a
recorded live execution. Dashed paths require a later message and selected branches.

```mermaid
flowchart TD
    B[Selected bundle: ProcessDidStop / invalidation] -->|I: before SetState| S[SetState stopped transition]
    S -->|I: count and mask2 publication| P[Process event]
    P -->|C: valid event mutex / predicate handoff| T[Status thread observes state]
    T -->|I: SetEvents mask1| E[Remote context event]
    E -->|C: valid event handoff| H[Main state handler]
    H -->|I: notify branch / last_signal| R[Stop reply built and sent]
    R -->|A: client consumes complete reply before p| Q[Explicit-thread p dispatch]
    Q -->|I: suffix ID and retained thread route| G[Applicable architecture getter]
    G -->|A: same stop / successful applicable acquisition| V[q0 words returned]
    S -.->|I: conditional ACK return / bundle unlock| N[Exception thread next Receive]
    N -.->|A: additional message / completed bundle| B2[Another ProcessDidStop / invalidation]
    B2 -.->|I: state already stopped| S2[SetState ignores redundant transition]
    S2 -.->|I: no count increment / no new SetState event| U[Old notification cannot identify this bundle]
```

The client order R→Q does not establish absence of N/B2, internal reply/resume,
register writes, architecture replacement or teardown between B and V. A logical
epoch could be proved without an explicit epoch field, but that proof still needs
these concrete exclusions or a spanning serialization mechanism.

## Concrete next-receive frontier and decision

ExceptionThread calls BundleComplete at `0x10007f10c`. Under a live-task successful
BasicInfo branch it reaches `0x10007f214`, then `0x10007f044` (direct or via log),
resets local receive counters and returns to Receive at `0x10007f0a0`. The reviewed
loop does not await a client's capture-complete/Continue command there. If an ACK
wait was enabled and has returned, this next-receive path is available after that
notification handoff. Actual wake progress or a later message is not asserted.

The next completed bundle calls ProcessDidStop at `0x10007910c` before its SetState
call at `0x100079248`. Under selected-thread membership and applicable ARM64
stop-callback premises this can invalidate the NEON cache. If state remains4,
SetState's equal-state route publishes no new stop-count/event. Depending on that
bundle's predicates, the previously reviewed internal resume path is another
obligation. None of these file paths proves it happened during a reader capture.

Consequently a single serialized RSP client, retained breakpoint and explicit
thread ID close **client command attribution only**, not the required selected
exception/cache interval. Promoting environmental quiescence to an enforced or
observed property would hide the remaining premise. No concrete supported spanning
guard was established in this bounded review. This satisfies the requested finite
STOP criterion; do not repeat the fixture or automatically inventory all mutators.

Reopen only with a distinct concrete mechanism that supplies this guard, or an
explicitly narrower acceptance claim that leaves stop continuity conditional.
Replacement backend development is NOT_STARTED. Prior service/failure obligations
remain independent; a freshness premise cannot resolve them.

Final critical review corrected the Notify→last_signal edge and stopped event mask
to2; kept the inline p parser distinct from its namesake helper; withdrew an
unconditional ACK claim; separated same-state rebundling from a demonstrated race;
and retained dynamic-binding/handler-selection premises. History unchanged.
AE/debugger/fixture, CI and native product tests NOT_RUN (file-only research, no
product changes). Direct D/C load, C→D ownership, descriptor generation continuity
and startup-writer correspondence remain UNKNOWN.
