# C1 — sole-owner Mach exception candidate — 2026-10-11

## Bounded result

Baseline `115455712fe0564ee7759ee391d85397ca7cb72a`, clean research branch.
Review the supplied external one-shot exception collector as a distinct candidate;
no implementation or runtime authorization is inferred from the consultation.
Production-engineering native ownership/concurrency review and context-discipline
applied; Rules11.1.0 source `04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.

**API_FEASIBLE_CANDIDATE_NOT_ADMITTED.** A direct message-thread state read removes
the specific debugserver notification/cache dependency. It does not yet establish
access, delivery, sole reply ownership, uninterrupted exception wait or closure
for the installed AE/kernel. Stop before implementation/runtime at those gates.
The prior [RSP STOP](C1_RSP_PUBLICATION_READ_2026-10-11.md) remains unchanged.

One useful narrower hypothesis is **self-thread registration by the owned AEGP**:
inside the selected natural callback, obtain the current-thread right and swap
only EXC_MASK_BREAKPOINT to an independently owned collector endpoint. The SDK
signature takes the local thread right and endpoint; it does not require a
pre-capture export of self TASK_READ. This is an API-level route, not a successful
registration/delivery witness or permission to change AE's exception routing.

| Criterion | Evidence / disposition |
| --- | --- |
| MO01 Exact scope, history and rules | PASS_FILE_REVIEW; current branch/HEAD verified; no runtime |
| MO02 Public message/state/routing declarations | PASS_DECLARATIONS; installed-kernel correspondence UNKNOWN |
| MO03 Local SDK types, sizes and counts | PASS: 14 arm64 C++17 syntax-only assertions; no executable |
| MO04 Explicit rights and single-sender design | PASS_DESIGN_CLASSIFICATION; implementation/actual ownership NOT_ESTABLISHED |
| MO05 Installation, restoration and failure closure | SPECIFIED_REQUIREMENTS; actual disposition UNKNOWN |
| MO06 Finite decision and separate review | PASS_BOUNDED_REVIEW; candidate NOT_ADMITTED; no collector/fixture/AE launch |

[Evidence packet](research/mach_sole_owner_feasibility.json) contains SDK/header
digests, compile input, assumptions, ownership ledger and final review. The current
stage remains C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED. Disposable episode
approval unconsumed; direct D/C, ownership/generation and writer correspondence UNKNOWN.

## Primary-source and SDK checks

Apple's pinned [mach_exc.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/mach_exc.defs)
declares the default exception request with task/thread ports and codes. Its
[thread_act.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/thread_act.defs)
declares thread state reads and thread handler swap; running-thread results may be
stale. [task.defs](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/task.defs)
describes task handlers as fallback after thread handlers. These establish API
structure, not correspondence to the installed kernel or success inside Adobe AE.
No installed kernel implementation or generated MIG server was certified here.

Local Xcode MacOSX.sdk declarations were checked directly. Compile-only assertions
verify EXCEPTION_DEFAULT=1, MACH_EXCEPTION_CODES=0x80000000, breakpoint mask;
GPR flavor6/count68/272 bytes; NEON flavor17/count132/528 bytes; 16-byte first vector;
and signatures for thread_get_state, thread_swap_exception_ports,
thread_set_exception_ports and mach_thread_self. The packet pins eight SDK files
and SDKSettings.json. Full state capacity is API service scope, not permission to
read arbitrary target memory. Successful return and actual returned counts are
still mandatory live receipt fields.

Earlier [self-read controls](C1_REGISTER_CAPABILITY_2026-10-10.md) and
[rendezvous controls](C1_MACH_RENDEZVOUS_2026-10-10.md) remain historical. External
task_for_pid returned5 in the reported fixture; self TASK_READ transfer produced
EXC_GUARD in another exact fixture. Neither proves this proposed exception-message
delivery succeeds or fails. Ordinary rendezvous send-right transport worked for
its historical topology only. Do not repeat the guarded payload or transfer its
PASS to a new collector/AE episode.

## Two access routes, one selected candidate

The consultation's task-level route first requires a usable AE task right, saves
old task routing, installs the collector and excludes thread-handler interception.
No independent admitted acquisition path for this new collector is established.
Debugserver's privileged access is not inherited by a new binary.

The self-thread variant instead needs only an ordinary collector endpoint delivered
to the owned AEGP before the selected call. Local mach_thread_self supplies the
registration input; thread_swap_exception_ports returns the prior masked routing.
If registration succeeds and the ensuing reader runs synchronously on that same
thread, thread-specific routing avoids reliance on task-level priority. Both
conditions remain live/implementation gates. The received exception request would
then supply state-read ports; it still needs independently bound task/thread
identity and correctly owned receive descriptors/reply right.

This variant does **not** solve global software patch safety: other threads may hit
the same patched host instruction without this thread's handler. It also does not
freeze anchor/frame memory, prove kernel-delivered sender provenance or exclude
outside thread-state modification. Keep those as separate obligations; no all-task
suspend, security change or unverified callback-safe guarantee is introduced.

## Rights and serialization ledger — design only

| Resource | Intended owner / interval | Release or refusal requirement |
| --- | --- | --- |
| Collector receive right | One external receiver through closure | No competing receive loop; finite queue/deadline policy; collector loss is not preservation |
| Endpoint send right in AEGP | Owned natural callback/registration scope | Ordinary endpoint transport; no task-right payload; dispose local reference after routing closure |
| Current-thread right | Owned AEGP from mach_thread_self | Release acquired reference after required routing/identity work; no guessed numeric-port IPC |
| Previous masked handler tuples | Registration owner from successful swap | Preserve mask/port/behavior/flavor and every returned reference; no silent fallback overwrite |
| Received task/thread rights | Collector's selected message episode | Authenticate exact identity; retain during read; dispose each owned reference once |
| Received reply right | Sole collector handler until final disposition | No send, forward, destruction or concurrent watchdog reply during capture |
| GPR/NEON result storage | Separate preallocated collector buffers | Validate return/count; immutable copy before reply; no shared register cache |
| Anchor/frame borrow and trap bytes | Separately proven exact episode | Existing boundaries require new applicable witnesses; no backend-proof inheritance |

The intended transition is:

```text
endpoint ready → own-thread route saved/swapped → permitted trap armed
→ selected message received/validated → reply retained
→ same message-thread GPR and NEON reads → immutable receipt committed
→ raw restoration/protection/cache confirmed → permitted reply
→ independently confirmed route/reference closure
```

Only declarations and candidate obligations are established. A receive/MIG wrapper
must be reviewed for descriptor adoption/destruction, automatic replies and callback
returns; its name alone supplies no ownership proof. Single sender excludes only
that collector's competing replies. Continuous exception wait also requires the
applicable kernel contract and exclusion/detection of outside abort, termination
or state mutation. Do not equate retention of a port name with that continuity.
The exact routing-restoration stage is not selected here: restoring it from the
collector before reply requires suitable received rights and saved tuples; restoring
it later inside AEGP requires successful continuation and protection of the intervening
delivery interval. The ordering above specifies raw trap restoration before reply,
not an established ordering solution for exception-route closure.

## Failure and finite frontier

Before valid receipt: malformed/unexpected identity/site, short/error state read,
deadline expiry or unavailable borrow refuses capture. Watchdog requests refusal;
it does not independently reply or resume. Deadline is not cancellation of a
blocked Mach call. No blind retry after ambiguous reply/restoration.

Unexpected exceptions require an explicit disposition. Forwarding to saved handlers
depends on their behaviors, rights and reply ownership; it is NOT_IMPLEMENTED, not
assumed safe. Restoring saved tuples must not overwrite an intervening legitimate
registration. A later get/check/set is not an atomic compare-and-restore protocol;
API swap alone supplies no ownership lease against other registrars.

A retained trap must be restored with applicable raw-byte/protection/cache evidence
before success reply. Collector loss, send failure, route-restoration failure or
identity loss cannot be relabelled safe continuation. Authorized disposable failure
consequences do not themselves implement closure. A valid local sample with failed
closure remains LOCAL_SAMPLE_ACCEPTED_EPISODE_FAILED only if its capture chain was
independently complete.

Finite stop: **STOP_BEFORE_LIVE_RIGHTS_DELIVERY_AND_REPLY_LIFECYCLE.** Public API
feasibility is established; a concrete delivery/sole-reply/restoration mechanism is
not. No collector implementation, generated server, patcher, fixture or runtime
trial starts automatically. Reopen with a bounded design resolving those specific
gates, rather than another equivalent debugserver test.

Separate final review retained the distinction between API presence and AE success;
between ordinary endpoint transport and task-right export; between local sender
serialization and kernel wait continuity; between selected-thread routing and
global patch safety; and between saved routing and race-free restoration.
Product tests, CI, sanitizer, Mach operations and AE/debugger are NOT_RUN: no
product or collector implementation changed.

## Focused next consultation

Can an owned AEGP use mach_thread_self + thread_swap_exception_ports for only
EXC_MASK_BREAKPOINT, sending exceptions to an external single-owner collector,
without exporting task rights beforehand? Give the minimal receive/MIG reply-right
lifecycle and restoration protocol. Address hardened-task restrictions, kernel
sender/task/thread authentication, concurrent handler replacement, and other threads
hitting the globally patched site. Distinguish documented contracts from installed-
build/live gates. No implementation or trial; stop at the first unsupported step.
