# C1: genuine controller boundary — 2026-10-11

Baseline `752f12d`, research/ordinary-plugin-discovery; adopted rules11.1.0.
Context-discipline and production-engineering workflow, behavior/native references
applied. User authorized this finite implementation/integration block. No AE.

## Acceptance and actual results

| ID | Criterion | Result |
|---|---|---|
| TI01 | Requirements placed before release, at capture and cleanup | PASS code/contract review; restoration_procedure replaces future restoration success |
| TI02 | Exact retained executable/debugger, genuine READY and loaded instructions | PASS one real episode: target68865 arm64, debugserver68866 arm64e |
| TI03 | Actual original→trap activation before one RELEASE, explicit SIGSTOP policy | PASS raw journal and stop/suppress policy readback |
| TI04 | Integrated adapter accepts stop, q0 and fixture ancestry | FAIL/REFUSED: unexpected stopping thread; no q0 accepted |
| TI05 | Restoration failure cannot become observation PASS | PASS actual CONFIRMED_FAILURE_TERMINATION, result remains REFUSED |
| TI06 | Exact owned target and backend absence | PASS independent OS absence checks, worker exits; no AE closure operation |
| TI07 | Correct the observed integration defect and review affected checks | PASS23 offline terminal methods +6 journal checks; correction runtime NOT RUN |

## Scope and implementation

`run_terminal_integration.py` reuses the preserved owned executable from
`sw-terminal-_d4n6erq`: SHA ebac4a4a…/UUID a150c0dd… and unchanged six instructions.
No new generic q0 fixture or native plugin rebuild. It prepares an exact private
profile and source hashes, then runs once using the pinned Xcode2103 isolated Python,
framework and debugserver. No attach, expression, private function, step or AE launch.

`terminal_owned_worker.py` supplies the actual launcher, process PID/birth/executable,
backend child identity, loaded instruction sample, genuine READY and frozen anchor.
SIGSTOP is explicitly stopped and suppressed through the native signal policy;
initial continuation reaches READY, selected patch is installed afterwards, then
one controller RELEASE issues Continue. There is no IPC RELEASE token in this
retained fixture. This sequence is not the AE gate's complete admission.

`terminal_owned_adapter.py` specializes the same SB lifecycle for the retained
fixture's one16-byte frame and72-byte anchor (88 capture bytes). It does not reuse
or relax the AE eight-frame manifest. READY reads and prepatch code reads are
separate, and LLDB service/cache reads are not hidden inside that88-byte bound.
`terminal_owned_lifecycle.py` checks exact process/backend identities, kills only
the stopped owned disposable fixture, independently requires OS absence, destroys
the backend owner and checks server absence. Permission errors cannot mean absence.
AE executables are refused by this closure profile.

On restoration failure, separately authorized terminal disposal can close resources.
It uses a separate5-second disposal budget, without renewing capture or reporting
restoration success. It is not permission to force terminate AE or a foreign process.

## One actual integration and preserved failure

Evidence directory: `build-ae-hot-loader/terminal-integration-o1wq2enw`.
Original profile/source hashes, raw logs, result and worker output remain intact.
[Digest/reconciliation receipt](research/terminal_integration_receipt.json).

Backend journal establishes intentional selected installation after READY and before
RELEASE. Protocol reports T05 for selected thread13348410/PC0x1020104f4. The adapter
nevertheless refuses `unexpected stopping thread`. The run did not retain per-thread
reason diagnostics, so the exact reason-state discrepancy is UNKNOWN. Treat an
asynchronous event/reason timing mismatch as a hypothesis, not a proved root cause.

The removal request returned locally but its raw receipt was unavailable before the
fixed deadline. During subsequent terminal teardown the complete journal establishes
selected restoration before Kill. This is separately reconciled; it cannot change
online refusal or manufacture a capture. The raw Kill route itself performs internal
suspend/resume/signal operations; no claim of zero backend transitions is made.
There is no collector Continue/step request after the reported selected hit.
Process68865 and server68866 absence are independently confirmed. Worker68864 exits.

## Correction and separate review

The SB adapter now waits for a delivered corresponding SBProcess stopped event,
validates its process UniqueID and then requires a fresh StopID. It no longer treats
GetState/GetStopID polling alone as sufficient event completion. It retains thread
reason diagnostics before refusing attribution. Native method declarations were
checked in the exact2103 wrapper. This change is OFFLINE VERIFIED / NOT RUNTIME RUN.
No second launch was made in this finite block.

23 terminal methods and6 raw-journal methods PASS. Negative tests include foreign
process events, unknown closure, failed restoration with authorized disposal,
permission-denied absence, and an incorrect fixture frame. Python syntax and diff
checks PASS. Static scanner inspected68 files and reported one heuristic candidate:
`vibe.no_ratelimit_auth` at runner21. This is a reviewed false positive: a local
profile dictionary with authorization wording, no HTTP/auth route or network server.
Scanner raw exit1 remains preserved; zero findings is not claimed.

Critical review keeps two boundaries explicit: all caller-supplied gate booleans are
trusted scoped obligations, not generic authentication; source changed after the run,
so its original profile establishes runtime applicability, not current-source success.
[Source-bound final review](research/terminal_integration_review.json).

## Finite next step

Determine how the exact2103 public SB event lifecycle exposes a stable stop reason
and flushes a queued selected BreakpointDelete without resume. Use this actual journal
and current listener correction, not a generic fixture or hardware-only proof.
A corrected genuine integration must pass before any AE attempt. AE launcher, host
operation allowance and configured candidate remain unimplemented/unadmitted.
C1 PARTIAL; startup-writer identity, C→D, retention and generation continuity UNKNOWN;
late registration BLOCKED; C2 NOT RUN.

Consultation:

> Apple LLDB2103 async SB integration: after one Continue from a real SIGSTOP gate,
> debugserver reports T05 at the intended site/thread, but polling GetState/StopID
> led to `unexpected stopping thread`. BreakpointDelete's batched z0 appeared only
> during later terminal teardown. We now consume matching SBProcess stopped events
> before inspecting reasons; correction has not run. What exact supported event
> sequence makes thread stop reasons coherent, and what flushes queued software
> removal while stopped without Continue/step/detach? Separate documented guarantees
> from implementation hypotheses. Use this failed run; no hardware-only detour.
