# C1 — exact debugserver preservation decision — 2026-10-11

## Scope and acceptance

Baseline c15fd044d5d2855168b29cb2baaafcda1b736ed2, research/ordinary-plugin-discovery;
rules11.1.0 unchanged. File-only review and reuse of retained owned-fixture logs.
No debugger/target launch, attach, fixture repetition, plugin rebuild or AE operation.

| Requirement | Result |
|---|---|
| DP01 exact architecture/binary | PASS installed fat-file hash and retained arm64e selection; no new live mapping |
| DP02 policy parsing/defaults | PASS bounded installed instruction/file-data inspection |
| DP03 connection-loss disposition | PASS local branch matrix; whole stopped/zero teardown UNKNOWN |
| DP04 attach-failure preservation | UNKNOWN beyond reviewed local edges; no blanket no-op claim |
| DP05 retained log correspondence | PASS policy0 request/OK in both fixture logs; failure execution NOT_RUN |
| DP06 finite admission decision | STOP_CURRENT_DEBUGSERVER_PRESERVATION_PROFILE |

## Exact evidence

Installed debugserver:
`/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/Resources/debugserver`.
SHA256 `6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`.
Selected slice arm64e, as used in retained fixture evidence. Addresses below are preferred
file VM addresses, not fresh runtime addresses. [Decision and extract hashes](research/debugserver_preservation_decision.json).
The 13 bounded extracts remain local in ignored `build-ae-hot-loader/backend-policy-c15fd04`;
this report does not claim Git contains their bytes. Raw historical logs are preserved.

`QSetDetachOnError` handler at0x10005da94 accepts0/1. It stores context+0x188 at
0x10005dacc before sending OK at0x10005dae8. A missing response would not prove the
store failed. Malformed input takes the ill-formed branch; there is no third preserve
policy in this boolean handler.

Defaults have two layers: constructor clears context at0x100049808; file global
`g_detach_on_error` at0x1000ac4b8 initially contains1. Main's option branch can clear
the global at0x100038a00; main copies the selected global to context at0x100038c4c/50.
The packet can subsequently overwrite it. Neither constructor false nor file global
true alone identifies a particular episode's final policy.

## Connection loss and detach

The execution loop's read-thread-exit branch at0x100037f74 tests PID, running state and
context policy. For valid PID:

| Running state | Policy | Local operation |
|---|---|---|
| running | 0 | DNBProcessKill at0x100038010 |
| running | 1 | DNBProcessDetach at0x100037fec |
| not running | 1 | same Detach call |
| not running | 0 | no direct Kill/Detach in this branch; loop exits, whole teardown UNKNOWN |

Invalid PID takes no target operation in this branch. This is installed control flow,
not an observed disconnect or evidence that AE was killed.

`MachProcess::Detach` at0x100077d84 includes DoSIGSTOP, exception replies with resume
actions, exception-thread shutdown, ptrace PT_DETACH at0x100077e8c, MachTask::Resume
at0x100077ed8, and task clear. This establishes a resume request on this route,
not that any particular target instruction executed.

## Attach failures and retained episode

DNBProcessAttach calls AttachForDebug at0x10003cc28 and branches on its result.
AttachForDebug begins0x10007a1e0, includes PT_ATTACHEXC at0x10007a294 and error/failed
exception-thread routes. Whole exception-port/target preservation after failure remains
UNKNOWN. CleanupAfterAttach's folded implementation at0x100002f98 is RET only; that
local body does not summarize all attach failure effects. The nearby PT_KILL at
0x10007aa3c belongs to LaunchForDebug, not AttachForDebug, and is excluded from this claim.

Retained owned run `continue-integration-v8drnar8` has remote.log line21 policy0 request
and line22 OK; debugserver.log line24 receives that request and the next line sends OK.
Both raw-file hashes and exact lines were rechecked. This proves configuration in that
fixture episode, not AE configuration or execution of a failure branch.

Pinned [LLVM debugserver.cpp](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/debugserver.cpp)
and [RNBContext.h](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/RNBContext.h)
helped locate the policy/state paths. They are not source-matched to the installed Apple
binary; installed bytes support the local findings above.

## Final review and decision

Separate review: rechecked binary SHA, all13 bounded extract hashes, both historical
log hashes/exact policy lines and selected operation opcodes. Kept defaults distinct;
kept stopped/zero teardown open; excluded neighboring launch-only kill; separated
requested resume from observed execution. Log validation uses raw bytes and decodes
only the selected lines because unrelated retained bytes are not all UTF8.
[Review record](research/debugserver_preservation_review.json). JSON and diff checks PASS.
Native build/scanner, new fixture and AE checks NOT_RUN: no implementation changed.

**STOP_CURRENT_DEBUGSERVER_PRESERVATION_PROFILE.** Under the current requirement to
preserve target/session and debugger ownership on relevant failures while forbidding
kill/live detach, neither boolean policy closes the general obligation. A concrete
running-loss branch already conflicts with that profile; unresolved stopped/zero and
initial-attach paths do not repair it. No assertion of universal debugger unsafety.

Independent RELEASE still controls only the selected Match authorization; it cannot
prevent backend teardown or resume. No plugin gate integration, repeated attach trial,
or alternate front end sharing this unclosed disposition. Reopen only for a concrete
mechanism with an established permissible failure/service envelope, or an explicit
change to the experiment's failure-disposition scope.

C1 PARTIAL; C2 NOT_RUN; late registration BLOCKED. No direct D/C-load receipt,
C→D ownership, generation continuity or startup-writer correspondence was added.

## Next question for an independent reviewer

Pinned Apple debugserver arm64e has QSetDetachOnError:0 → Kill for a running target on
transport loss, and :1 → Detach, whose installed route requests MachTask::Resume.
Stopped/:0 exits the local loop; whole teardown preservation is UNKNOWN. Our profile
forbids kill and live detach. Is there a concrete supported mechanism preserving the
target state and debugger ownership on controller/transport failure? Give one positive
candidate with exact API/path evidence and bounded failure semantics, or recommend
abandoning this backend. Do not substitute ACK/RELEASE for backend preservation or
propose another generic attach test.
