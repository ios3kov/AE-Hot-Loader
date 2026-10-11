# C1 — offline disposable supervisor core — 2026-10-11

## Decision and acceptance

Baseline `1654bbfb72504fe622ad66b0c3411832c16eafdd` on
`research/ordinary-plugin-discovery`. Rules 11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained. The user's “делай”
authorizes this offline implementation block. Context-discipline and
production-engineering behavior-testing/Python review applied. Prospective live
observer risk remains Critical; this change runs only owned offline model tests.

**PASS_OFFLINE_CONTROLLER_CORE; DP07 PARTIAL.** The new
[supervisor](../experiments/ordinary_discovery/disposable_controller.py) implements
immutable lifecycle/resource state, serialized effects and refusal rules.
[Tests](../tests/test_disposable_controller.py) exercise injected model adapters.
There is no real spawn/wait/signal, LLDB, patch, raw-register, restoration or quit
adapter. No executable AE launcher has been delivered. The default adapter refuses.

**STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY.** Attach revokes the initial target
child authority before any topology-dependent operation. `MODEL_EXCLUSIVE_CHILD`
is explicitly a test input, not evidence of the installed backend's parent/reaper
behavior. No further fixture, target trial or broad kernel analysis was performed.

Acceptance is limited to the following observable code/model behavior:

| ID | Criterion | Inspected result |
| --- | --- | --- |
| DC01 | Frozen state and ordered, immutable per-role receipts retain outcomes without RELEASE payload bytes | PASS model/code |
| DC02 | One command owner rejects cross-thread and recursive effects | PASS fault injection |
| DC03 | RELEASE, pre/post Continue and termination remain separate; uncertain attempts cannot replay | PASS adapter call ledgers |
| DC04 | Terminal wait retires signaling before the next event; ECHILD/wrong PID/ownership loss cannot reconstruct authority | PASS model/decoder |
| DC05 | Target/backend/channel closure is separate; signal success, backend EOF or partial resource closure cannot imply episode closure | PASS model |
| DC06 | Errors, interruption, expiry, foreign work and absent restoration refuse progress | PASS targeted tests |
| DC07 | Default adapter and existing executable preflight remain refusing; authority/history preserved | PASS offline/preserved bytes |
| DC08 | Separate final review against these criteria, with affected checks repeated after fixes | PASS bounded review below |

## Implemented boundary

The supervisor owns an immutable state and receipt sequence. Every attempted spawn,
RELEASE, Continue or signal is recorded before calling its injected adapter.
`POSSIBLY_MODIFIED` precedes the modeled installation receipt. The close ledger
does not retry an uncertain close; child-owned original and duplicate endpoints
remain session-scoped until terminal child evidence. A frozen receipt stores its
process role and resulting state, including terminal status and authority.

`SpawnRefused` denotes an adapter-certified failure before creation. Invalid output
or an interrupted/ambiguous spawn instead leaves creation UNKNOWN. No output PID is
used after failure. The pure wait decoder distinguishes pending, stopped and
terminal results using the local platform's status macros and rejects another PID.
EINTR is not automatically retried; ECHILD and malformed results revoke authority.
A confirmed signal request is not a death receipt. Terminal wait retirement and
receipt consumption occur in the same serialized transition.

Backend exit or ownership loss after attach revokes unresolved target disposition.
Foreign/unknown work blocks target and backend signaling and potentially
target-affecting control-channel closure. Local unsent RELEASE-writer closure can
still refuse the selected call. Authority cannot be repaired by a later topology
label, PID lookup or blank-project marker.

RELEASE confirmation means the injected contract reports one write followed by
writer closure; it does not establish producer consumption. Continue requires a
separate command. Post-capture Continue requires the modeled raw-restoration/context
receipt. Success additionally requires paired completion, cleanup, later Idle,
fresh blank/exclusive quit authorization, both terminal process receipts and all
resource dispositions. A retained conditional sample does not make a later failed
or incompletely closed episode successful.

The supplied finite, nondecreasing clock value cannot renew the episode deadline.
A fixed ten-second model cleanup allowance is separate. This core does **not**
implement an actual sleep-inclusive clock, per-phase caps, a watchdog/event queue,
or timeouts inside blocking adapter calls. Those remain live-integration work.

Injected adapters and observation facts are trusted testing boundaries, not a
sandbox against arbitrary Python code. Strings such as `RAW_INSTALL_VALIDATED`
represent a model assertion; this change does not independently validate raw bytes,
stopped state, frames or live topology. Conditional samples always retain A01–A04;
no model result grants `runtime_allowed` or `AE_allowed`.

## Verification and separate final review

- **PASS:** 32 new controller contract/fault-injection tests, including success
  order, reentry, wrong wait PID, backend loss, late watchdog, foreign work,
  interrupted irreversible operations and incomplete closure.
- **PASS:** five existing targeted preparation regressions: real preflight
  refusal, status-label refusal, parent endpoint flags/single-child boundary,
  failed/partial write consumption and writer-close EOF. These use local pipes
  or offline evaluation; the existing child-launch test was deliberately not run.
- **PASS:** Python compilation of both new files; scanner exit0 with two files,
  no omissions/findings, `release_readiness=not_assessed`.
- **PASS:** six protected preflight/channel/profile/approval/service artifacts
  byte-identical to baseline. Active preflight still reports
  `STOP_BEFORE_AE_LAUNCH`, nine blockers, both admission flags false and approval
  unconsumed. This implementation does not modify its gates.

Separate review found and corrected missing refusal boundaries: ownership could
otherwise be restored by a topology label; foreign work did not block all
backend-affecting actions; successful wait replies lacked PID correspondence;
backend ownership loss did not revoke target disposition; late install/spawn
receipts could reopen a refused phase. Receipts now retain role and immutable
outcome state. One test used a Linux SIGSTOP number; it now uses the local signal
constant. All affected tests were repeated after these corrections.

Reproduce controller checks with `python3 -m unittest tests.test_disposable_controller`.
Exact file/log pins and regression selection are in the
[machine review](research/disposable_controller_review.json). Local logs are retained
under `build-ae-hot-loader/disposable-controller-1654bbf/`; committed tests allow
reproduction without those ignored scratch outputs. Whitespace and new link/schema
checks cover the final candidate files. Historical status sections remain intact.

AE/debugger/Mach/fixture/native build/CI: **NOT_RUN**. No native source changed,
plug-in installed, external publication performed or disposable episode consumed.

## Remaining finite step

Before binding any real adapter, establish the selected launcher/backend's actual
parent and wait ownership across attach and teardown, or provide a concrete
permitted identity-bound action mechanism for that topology. Retained direct-child
ownership is only conditional on sole spawning/signaling/waiting, no other reaper,
no ignored SIGCHLD/SA_NOCLDWAIT and no unaccounted reparenting. This block supplies
none of those installed-runtime facts.

DP07 core and offline adapter boundaries are implemented; real adapter/topology,
clock/phase caps, observation/restoration and shutdown integration remain
NOT_IMPLEMENTED. DP08 remains NOT_RUN; profile v2 is still proposed and not adopted.
C1 PARTIAL, C2 NOT_RUN; direct D/C, C→D ownership, generation/member continuity,
startup-writer correspondence and safe late registration remain UNKNOWN/BLOCKED.
