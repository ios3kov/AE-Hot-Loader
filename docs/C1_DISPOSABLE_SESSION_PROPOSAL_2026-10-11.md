# C1 — disposable-session proposal — 2026-10-11

## Decision to review

Prepared at fda0a43e2bb07c134f9e217c28fbc9d6c0a8b6b4 on research/ordinary-plugin-discovery,
with AE rules11.1.0 unchanged. User authorized preparing the concrete alternative,
not yet accepting its destructive failure disposition. No AE/debugger/fixture was run,
no plugin installed or rebuilt, and no previous runtime prohibition was modified.

[Machine-readable proposal](research/disposable_session_proposal.json).

The purpose is one executed local reader-load receipt at FLT+0x4c00: observe q0
already populated by4bfc, associate its D/C words and effective address with one
own-marker typed Match acquired through the genuine SDK. No D/C dereference.
This is a local observation experiment, not hot registration or a generation bridge.

## Proposed change requiring approval

For one freshly launched, identified, exclusively owned blank AE session only:

- Accept backend-triggered kill, detach or resume on attach/transport/debugger-owner
  failure, including failure before a policy ACK. These are possible consequences,
  not a promise of controlled preservation or of automatic cleanup.
- Permit controller termination of that same still-verified target and its identified
  owned helpers after failure/deadline when safe normal closure cannot finish.
- Permit loss of the disposable session and its test-only state. No user project is
  opened, no composition/Apply/render/late registration is included in this episode.
- Success still uses restored code, paired completion and ordinary quit. Live detach
  is not the planned successful exit; no implicit resume from an ambiguous stop.

This changes the failure acceptance criterion: target/session and debugger ownership
need not survive an experimental failure. It does not change collector access limits,
code/binding premises or other technical admission requirements.

Backend behavior after connection loss cannot reliably be intercepted by a later
controller identity check. Therefore verify exclusivity/blank project before attachment.
If controller cleanup later sees recycled PID, unknown project or unrelated work, it
must refuse termination. The proposal does not claim process isolation protects shared
AE preferences, ordinary crash recovery files or logging from the host's normal writes.
No deliberate reset, shared cache purge, third-party plugin change, security weakening,
PC edit, private host call or unrelated process action is proposed.

Approval, if given, applies to one reviewed episode and expires at closure/refusal.
It does not authorize retries or automatically set AE_allowed=true.

## Concrete sequence and acceptance

| Task | Observable result / prerequisite |
|---|---|
| DS01 freeze scope/disposition | Explicit approval of the above one-session failure consequences; pending |
| DS02 implement independent RELEASE/refusal | Forced stop return without valid RELEASE yields zero Match calls; valid tuple once; rejected replay/EOF/expiry; fixed deadline |
| DS03 rebuild configured candidate | Fresh hash/UUID, actual typed call, ancestry and immutable anchor/frame extents; historical inert binary not reused as proof |
| DS04 close technical service envelope | Bounded attach/exception/dyld/internal breakpoint/read/write/step policies and actual restoration/cache/protection evidence; unresolved required operation blocks attempt |
| DS05 prepare one owned episode | No other AE, fresh child PID/birth/executable/nonce, blank unmodified project; no unrelated attach |
| DS06 prepare observer then RELEASE | Actual policy and installation prerequisites accepted; missing ACK is refusal; RELEASE does not certify future execution |
| DS07 capture one attributed hit | Non-restarted public stop, exact thread/ancestry, active-call anchor, q0 and preserved address operands; ambiguous hit refused |
| DS08 restore and complete | Original4-byte site restored with actual cache/protection evidence and unchanged PC before explicit Continue; paired Match and guarded cleanup |
| DS09 verify natural later Idle | Same hook/session episode with no second Match; separately report host callback completion |
| DS10 close once | Success: ordinary quit and independent target/backend absence. Failure: approved identity-bound cleanup; no automatic retry |

Selected point is one software site; the stopped hardware route remains stopped.
A different frontend is not a replacement backend. Exact-PID asynchronous READY
attach is only the candidate to reassess under this changed failure scope; its old
profile remains STOP. No full attach/service safety claim follows from approval.

Proposed fixed phase caps: launch→verified READY180s; attach ACK20s; episode from
READY40s; paired return→cleanup10s; cleanup→later Idle10s; quit10s; failure cleanup10s.
The episode cap is not renewed by attach or debugger stops. Use elapsed time including
machine sleep; no timer silently authorizes resume. If process absence cannot be
confirmed after cleanup, stop and report it without launching again.
These caps are proposed policy, not observed OS responsiveness.

Current TerminalReaderGate.hpp sets Released after its stop callback returns. The
independent RELEASE contract is DESIGN_ONLY. DS02 must be implemented before transfer
into AE; a mere profile switch would retain the original authorization defect.
No parent/source identity is inferred from D/C equality. Fresh ancestry is mandatory.

## Evidence and separate final review

| Preparation criterion | Result |
|---|---|
| Exact baseline, no local changes lost | PASS baseline fda0a43; docs-only block |
| Existing preservation STOP retained | PASS old decision and admission contracts unchanged |
| Proposal separates approval from technical admission | PASS all runtime flags false; approval_received=false |
| Positive goal, sequence, failure/closure, limits defined | PASS document review; implementation/runtime NOT_RUN |
| Current missing RELEASE acknowledged | PASS source inspection; implementation NOT_RUN |
| Native build/scanner/AE checks | NOT_RUN; no implementation or executable change in this block |

Review specifically rejected: treating “делай” as force-termination approval; offering
only policy0 while initial/default failure might detach; claiming pure filesystem
isolation; treating kill as successful Match cleanup; applying old ancestry to a new
binary; implying approval alone admits unspecified backend service operations.
JSON/reference/diff checks PASS. [Review](research/disposable_session_review.json).
No hidden authority is added to the active runner. No installable artifact is handed off.

C1 PARTIAL; C2 NOT_RUN; late registration BLOCKED. A future valid sample can be
LOCAL_SAMPLE_ACCEPTED_EPISODE_FAILED if closure later fails; an overall PASS requires
all stated success obligations. Strong acquisition, C→D management, live vector bounds,
generation continuity and startup-writer correspondence remain UNKNOWN.

## Next action

Obtain the one explicit disposition decision. If approved, implement DS02–DS04 and
review their actual candidate before any host launch. If declined, retain the STOP
and continue conditional/static research without this direct observer. No additional
AI consultation is needed to make the user's scope decision.
