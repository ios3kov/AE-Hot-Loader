# C1 — asynchronous READY attach candidate — 2026-10-11

## Bounded block

Source b801bf9, agreed research branch, clean before this block. Rules11.1.0 unchanged.
Candidate: exact-PID async SBTarget.Attach with resume_count=0 and future independent
producer RELEASE. No target creation, debugger process, attach, plugin rebuild or AE run.

| Requirement | Result |
|---|---|
| AA01 public selector and actual API route | PASS file-only; not a tested invocation recipe |
| AA02 initial error preserves host/backend ownership | BLOCKED; policy response ignored at caller, backend failure disposition unestablished |
| AA03 bounded attach-completion services | BLOCKED; selected callback targets/effects and public-event actions unresolved |
| AA04 explicit finite decision | STOP_CURRENT_ASYNC_READY_ATTACH_PROFILE |
| AA05 independent RELEASE corrections | PASS design review; implementation NOT_RUN |

## Installed evidence

Same pinned arm64 framework SHA256:
59a092a94971b6282269ee2c7763e58e31c8a2819a51cce17c8813e64c934086.
Extracts and hashes: [decision](research/async_ready_attach_decision.json).
All addresses are file preferred VM addresses; no live mapping claimed.

SBAttachInfo wrapper exposes SetWaitForLaunch(bool,bool), not SetAsync.
The second bool is stored at info+0x1b0 by instruction0xf018. SetProcessID
stores at info+0xc0 (0xe774). This permits preparation of a PID-bound candidate
without using name/time coincidence as selection. The combination was not run.
SBTarget::Attach calls helper at0xa7148; helper calls Target::Attach at0xa7434.
Target reads info+0x1b0 at0x43c3d8. Its true branch skips the synchronous listener/
wait/Destroy error block; that local improvement is real but is not whole-path safety.

Backend DoAttachToProcessWithID:

```
0x7c2578 EstablishConnectionIfNeeded
0x7c2594 Status::Success / branch
0x7c259c load policy from info+0x1af
0x7c25a4 SetDetachOnError(policy)
0x7c25a8 onward prepare attach request; no test of returned policy status
```

SetDetachOnError sends/waits at0x7aa0c4 and returns a success/error result.
The caller does not propagate that result. This does NOT show the setting failed,
that the backend detached, or that AE was killed. It means a successful outer attach
receipt alone cannot certify acknowledgement of this failure-disposition policy.
Even an acknowledged setting needs its exact backend effects established separately.

Process::Attach's PID route sets its internal detach-related byte at0x3ee7e8
before backend attach; failure route resets debugger PID and constructs error.
Debugger bookkeeping is not host-process exit evidence. The retained Process::Attach
extract ends before ConnectRemote; nearby Halt/Destroy instructions were excluded
from this function's claims rather than misattributed to attach.

Completion handler zero-count branch calls CompleteAttach at0x3ed7bc.
Its positive-count branch sets resume-request state at0x3ed770. Zero count excludes
only that local request. CompleteAttach retains virtual service calls, JIT attach
at0x3ee074 and OS-plugin discovery at0x3ee1cc. Actual selected target/effect contracts,
backend disconnect handling, consumed public-stop actions, supervisor and normal
AE quit remain unclosed. No whole-kernel zero-execution expansion follows.

[LLVM Process.cpp](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/source/Target/Process.cpp)
was used to locate candidate paths, not as a version-matched guarantee.
Installed bytes are the evidence for the listed local operations.

## RELEASE and refusal

Updated [independent RELEASE contract](research/independent_match_release_contract.json):
producer-owned frozen activation is authoritative; incoming tuple/digest only compares
against it. Supervisor responsibility ACK remains separate from execution RELEASE.

A future dedicated refusal catch must precede the generic IdleBody catch, mark protocol
failed/episode consumed, unwind owned resources under the active guard and then use
outer FinalLeave/scalar return. No Match retry, success witness, or ObserveMarkerStartup
on RELEASE refusal. Existing generic catch does ObserveMarkerStartup, so it must not
be silently reused as this narrower failure path. These are prepared requirements,
not implementation or AE cleanup evidence. Historical binary/ancestry unchanged.

## Final review and stopping decision

Rechecked SHA, extract hashes, API selector stores, executed-call opcodes and ignored
policy return. Reviewed function boundaries and qualified virtual/runtime effects.
JSON/admission flags and diff check PASS. No source implementation changed, so native
build/scanner/runtime tests NOT_RUN; none would close these installed backend gaps.

**STOP_CURRENT_ASYNC_READY_ATTACH_PROFILE** under the current preservation/service
requirements. No repeated fixture/AE experiment; no automatic switch to CLI attach,
async polling or another front end sharing these backend obligations. Reopen only
with new concrete failure-disposition/service evidence. No assertion that async attach
is universally unsafe. Current observer integration remains blocked.
C1 PARTIAL; C2 NOT_RUN; direct D/C, C→D ownership and writer correspondence unchanged.
