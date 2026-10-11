# C1 — disposable service boundary and parent RELEASE channel — 2026-10-11

## Scope / finite decision

Baseline bb2fd37, research/ordinary-plugin-discovery; rules11.1.0 unchanged.
Acceptance: bounded inventory reconciles the already approved disposable disposition;
no mandatory unresolved operation enables a launch; separate RELEASE transport from
Continue; parent owns sole noninherited writer; one write plus EOF/refusal; preserve
fresh candidate pins, historical STOP profiles and unconsumed one-episode authority.

**STOP_BEFORE_AE_SERVICE_ENVELOPE.** Reuse of installed async-attach findings closes
only a local selector/branch argument. The required actual loader/runtime/stop-service
and memory/internal-breakpoint effects remain unresolved. No new debugger run or
similar scheduling fixture is justified to infer those effects. A complete executable
AE launcher/controller was not built: implementation stopped at this mandatory boundary.

[Current eight-obligation inventory](research/disposable_service_envelope.json) is
separate from the historical preservation envelope. Accepted incidental kill/detach/
resume consequences remove the old preservation requirement only. Actual service
accesses, signal handling and successful/failure closure remain independent obligations.

## Implemented preparation

`disposable_preflight.py` verifies exact configured observer, fresh ancestry, framework,
debugserver and host-file SHA256; all matched. Approval is present/unconsumed. Missing,
duplicated or changed mandatory inventory, missing/mismatched pins and spent/malformed
authority are reported. CLI always stops before any live operation, exit2; there is no
execute flag, LLDB import, installation, process launch or termination. Even forged
CLOSED status labels cannot grant runtime admission. This is applicability, not a
loaded-code receipt, authority service or runtime safety proof.

`ParentReleaseChannel` implements the parent side of the existing native transport:
noninheritable read/write endpoints; explicit sole read fd for the direct child;
parent read closed after launch acknowledgement; writer never listed for inheritance;
one <=min(1024,PIPE_BUF) nonblocking atomic write and close for EOF. Empty/oversized,
partial/failed write and replay consume/refuse the channel, without retry. Refusal
closes writer without sending RELEASE. Close errors propagate; no unsafe close retry.
This helper alone does not validate activation/deadline/producer binding or prove
privacy against arbitrary duplicate writers. Only integration under a verified
launcher can establish those properties. Original child read is session-scoped;
child native ReleasePipe owns a duplicate, not the original.

Transport send is not Continue, child consumption or future hit/completion. Existing
controller release() remains unchanged and inapplicable as the new pipe RELEASE.
No producer/native binary changes; fresh ancestry remains applicable file-only.

## Closure branches / race boundary

Success requires accepted sample, raw restoration/protection/cache, unchanged stopped
context/PC, one explicit Continue, paired Match, cleanup, later natural Idle, fresh
blank/exclusive proof, normal quit while attached, matching exit and independently
confirmed target/backend absence. None is established by a successful RELEASE write.
Failure consumes authorization, closes unsent writer, forbids ambiguous Continue,
protects unknown work/identity, then uses only an evidenced owned-process action and
confirms absence. Missing closure stays UNKNOWN; no second launch.

PID/birth recheck followed by signal is not atomic identity binding. Direct-child
ownership without premature reap is a candidate, not an implemented solution. Apple's
[archived wait4/waitpid description](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/wait4.2.html)
describes selecting and collecting a child's termination status; it does not close
our whole traced-parent/PID-reuse/action interval. Published XNU main is not matched
to the installed kernel. No kernel transitive-proof expansion or target experiment.

## Checks / separate final review

PASS 10 preparation test methods: exact real-file preflight refusal; forged closure
labels; inventory/authority corruption; pin mismatch; endpoint flags; direct-child
one-read-only-end/EOF; one-shot/refusal; broken reader; injected EAGAIN/EINTR/partial
write each one attempt. The single Python child exited normally; fixture cleanup did
not need kill. These are owned transport/model controls, not AE/backend admission.
PASS 4 typed-call decoder regression methods. Tests/log hashes in
[review](research/disposable_preparation_review.json).

Scanner exit1: review_required, one unrelated heuristic `vibe.no_ratelimit_auth` at
run_terminal_integration.py:21. Reviewed exact location: local fixture profile.update
and source filename list, no authentication/HTTP route; false positive. No source
change justified. Scanner covers selected Python text, not native headers or runtime;
Git-index check not applicable at selected directory root. Not a global scanner PASS.

Separate review found strict bool/int episode-count confusion and fixed it; rechecked
changed tests, real artifact pins, source effect boundaries, pipe EOF/replay/failure
behavior and report/inventory consistency. No launcher/runtime claims upgraded.
Approval unconsumed; AE/debugger/install/Apply/render NOT_RUN. C1 PARTIAL; C2 NOT_RUN.
Direct D/C, C manages D, retain completion, live bounds, generation continuity,
startup-writer correspondence and late-add safety unchanged.

## Next finite decision

Do not repeat generic fixtures or policy-bit tests. Obtain a concrete bounded
service-operation contract for the actual async READY backend, or select a mechanism
with an already admissible operation scope. Implement live closure only after that
choice. Parent transport is reusable preparation; authorization need not be asked again.
