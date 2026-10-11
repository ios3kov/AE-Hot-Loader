# C1 — finite READY attach decision — 2026-10-11

## Scope and acceptance

Baseline research/ordinary-plugin-discovery, source 06ae6b2fa7ed52343b3448af4410746217914460.
Adopted rules remain 11.1.0 at 04b606845e0f73ab28b9807bb45682eae4d6ce34.
Use context-discipline and production-engineering/native review: selected scope only,
source-bound findings, separate observer admission from host correctness.

| Task | Acceptance | Evidence/result |
|---|---|---|
| RA01 installed attach-error slice | Inspect exact arm64 code, not only upstream source | PASS file-only extraction and framework SHA pin |
| RA02 failure preservation | No unadmitted internal teardown before controller can retain live session | BLOCKED: installed synchronous unexpected-state branch calls Destroy(false) |
| RA03 independent selected-call barrier | Define READY/RELEASE independent of return from SIGSTOP | PASS design; implementation/transport tests NOT_RUN |
| RA04 attach services | Account for selected loader, stop actions, kernel handoff and closure | BLOCKED; finite stop triggered by RA02, no broader expansion |
| RA05 final admission decision | Keep AE false if a mandatory gap remains | STOP_CURRENT_SYNCHRONOUS_READY_ATTACH_ROUTE |

## Exact installed finding

Framework: `/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/LLDB`,
SHA256 `59a092a94971b6282269ee2c7763e58e31c8a2819a51cce17c8813e64c934086`.
Selected arm64 file slice; these are preferred file VM addresses, not a live mapping.
Raw opcodes and symbolized disassembly retained in
`build-ae-hot-loader/attach-decision-06ae6b2/`; digests in
[decision](research/ready_attach_decision.json).

Installed Target::Attach at 0x43c190 contains:

```
0x43c660 WaitForProcessToStop -> x21
0x43c69c RestoreProcessEvents
0x43c6a8 RunStopHooks(true)
0x43c6ac cmp w21,5
0x43c6b0 b.eq 0x43c740                  # bypass error cleanup on stopped result
otherwise GetExitDescription / construct error
0x43c930 x0 = retained process x24
0x43c934 w1 = 0
0x43c938 BL Process::Destroy(bool) at 0x3ed018
```

The async branch at 0x43c5f8/0x43c600 bypasses this wait/error block;
that does NOT certify asynchronous attach. It is a separate unreviewed profile.
`Process::Destroy` checks an internal byte, otherwise branches to DestroyImpl.
DestroyImpl has a flag-conditioned Detach(false) at 0x3e26a8 and virtual calls;
ProcessGDBRemote::DoDestroy contains KillProcess at 0x7c6b9c on its connected,
non-excluded branch. We did not establish the actual prospective process flag,
virtual target or runtime path. **Destroy(false) is not unconditionally Kill.**
However, external SB retention cannot prevent a call already inside Attach.
No applicable preservation invariant excludes this internal teardown route for
our proposed live AE failure. That is sufficient to refuse the current profile.

[LLVM Target.cpp at the supplied revision](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/source/Target/Target.cpp)
also exposes the candidate error route, but upstream correspondence is not the
basis of the installed finding. No kernel zero-execution claim is made.
SetResumeCount(0) is not promoted to process-wide execution prevention.

## Independent RELEASE design

[Contract](research/independent_match_release_contract.json) is DESIGN_ONLY.
Current TerminalReaderGate.hpp authorizes Match after stop returns and contextual
checks. This is unsuitable for the narrower authorization claim if attach can
cause that return. The historical binary/ancestry remains unchanged and inert.

Required new behavior: after ANY stop return, remain WAITING_RELEASE. Accept one
explicit controller RELEASE bound to session nonce, producer identity, episode,
call, thread, selected key, typed pointer, frozen-anchor digest and fixed deadline.
Only validated consumption moves to CALLING. Stop return, debugger attach return,
supervisor ACK and command success are never RELEASE. No deadline extension.

Use a dedicated authenticated private channel with bounded receive and original
absolute deadline. The existing responsibility-only supervisor channel is NOT an
execution channel. No debugger memory write or arbitrary file authorizes the call.
Missing/wrong/replayed/expired release, EOF, framing failure or changed context
must produce no Match call. Integration requires a concrete error/closure path;
bounded waiting alone does not certify safe main-thread AE behavior.

Future point hit/restoration/completion are observed later; RELEASE must not claim
these have already occurred. Rebuilding Invoke requires fresh compiled dataflow,
ancestry and lifetime review. No plugin changes, rebuild, install or AE run here.

## Separate final review and disposition

Checked exact opcode chain, source SHA and source caller. Rejected two overclaims:
Destroy always kills, and asynchronous attach is automatically safe. Reviewed
RELEASE for tuple/replay/deadline/failure boundaries and preserved admission flags.
JSON syntax, referenced extract hashes, opcode assertions and git diff check PASS.
Gate runtime/transport, live attach, public-stop completion, normal AE quit and
supervised failure handling NOT_RUN/NOT_ADMITTED. No generic fixture repeated.

**STOP_CURRENT_SYNCHRONOUS_READY_ATTACH_ROUTE.** No more similar attach experiments
or whole-kernel/no-execution expansion under this profile. A later profile must
positively close its failure disposition and service envelope before integration.
C1 PARTIAL; C2 NOT_RUN; direct D/C and startup writer correspondence unchanged.
The design is reusable preparation, not a new runtime witness.
