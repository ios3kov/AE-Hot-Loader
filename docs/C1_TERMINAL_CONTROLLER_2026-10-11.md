# C1: terminal reader controller — 2026-10-11

Baseline1006b22, research/ordinary-plugin-discovery; rules11.1.0/source04b6068.
Context-discipline and production-engineering behavior/native review applied.
**Scoped offline block complete. AE runtime BLOCKED / NOT RUN.**

## Requirements and results

| ID | Acceptance | Actual result |
|---|---|---|
| TC01 | Strict own READY fields, size, duplicates, u64 and call association | PASS decoder tests; actual AE READY NOT CAPTURED |
| TC02 | Verify READY → install → verify raw activation → recheck → RELEASE once | PASS simulated backend; no runtime schedule claim |
| TC03 | SB API adapter without implicit attach/launch/private call | IMPLEMENTED; exact local2103 bindings expose GetDebugger/GetAsync/GetStopID; integration NOT RUN |
| TC04 | New stop ID, selected thread/site, full q0, frozen anchor and eight saved frames | PASS adapter controls;200-byte owned read trace; actual AE NOT RUN |
| TC05 | Raw restoration while stopped; no resume repair; explicit closure acknowledgement | PASS simulated journal/negative controls; actual closure callback missing |
| TC06 | Actual current candidate cannot accidentally launch through preflight | PASS: BLOCKED_BEFORE_LAUNCH, UNCONFIGURED_INERT, RELEASE false |
| TC07 | Separate source-bound critical review and handoff | PASS offline [review](research/terminal_controller_review.json); no AE readiness claim |

## Implementation

`terminal_controller.py` owns the consumed one-shot lifecycle. Its seven gates are
trusted-caller evidence requirements, not authenticated capabilities or permission
granted by a JSON boolean. No existing launcher supplies them. Tests deliberately
use a simulated backend and synthetic gate values; their basis is labelled.

`terminal_sb_adapter.py` receives an already admitted stopped process, pinned
original instruction, identity checker and independently justified closure callback.
It has no launch, attach or Kill implementation. Selected point creation occurs only
after READY. Software installation uses lower raw journal receipts, separate cache
and protection verification, never ordinary trap-substituted SB readback. Polling
waits for complete receipts under the existing deadline, without execution requests.

Release records the current StopID. Waiting excludes the old stopped snapshot and
requires a new stop generation. Unexpected thread/reason/site refuses. `q0` uses
exact16-byte SBData extraction. Reads are72-byte immutable anchor and eight16-byte
records; no D/C or vector-slot dereference. Scalars/effective address are retained;
address arithmetic does not establish live vector membership.

Cleanup requires a verified stopped context and raw selected removal before invoking
the independently admitted close callback. Missing deadline, removal or explicit
True closure acknowledgement preserves an unconfirmed session and prevents PASS.
The adapter does not remove/validate all debugger service points itself: that and
backend teardown belong to the missing launcher/closure implementation. No alternate
resume, PC rewrite, single-step, fabricated SDK return or hardware fallback is added.

`terminal_controller_preflight.py` validates the actual retained candidate bytes and
fresh ancestry, then emits missing live gates. It contains no executable launch mode.
[Actual preflight](research/terminal_controller_preflight.json) is an admission refusal,
not a failed AE run. Candidate remains source37e0dd8, SHAa3b440e4… and unconfigured.

## Checks and separate final review

17 terminal test methods PASS:8 controller cases,5 SB adapter controls,4 existing
preparation/frame methods. Every missing gate blocks backend actions; failed raw
activation blocks RELEASE; foreign thread/ancestry cannot become capture; incomplete
restoration prevents close; absent closure ACK cannot become success. READY duplicate,
wrong call and oversized word refuse. New-stop, truncated q0, changed process identity,
exact200-byte reads and incomplete→complete journal controls pass. Six preserved
software receipt tests and syntax checks PASS. Scoped static scanner has no findings;
it does not certify runtime, API integration or release readiness.

Critical review corrected stale-stop acceptance, exception-free closure being treated
as confirmation, and premature installation success-label acceptance. Anchor FP/SP and
frozen contents are now checked before any saved-frame reads; the negative control
confirms that an unrelated SP causes refusal without those reads. Verified local
Xcode2103 Python binding declarations rather than guessing SB method availability.
No LLDB runtime, owned debugger fixture, AE or installation was invoked in this block.
The simulation does not test native LLDB event delivery, memory access, service traffic,
stop semantics or closure. Historical owned terminal success remains a separate result.

## Finite next decision

The current all-pre-RELEASE gate placement needs a focused review: configured candidate,
process identity, code applicability and operation admission are prerequisites; actual
future frame contents and completed cleanup are acquired later. Do not demand a receipt
for a future event before allowing it, or substitute predicted success for that receipt.
No gate is relaxed by this checkpoint. Runtime admission remains false.

Next work must implement the actual launcher/identity and closure boundary and decide
which predicates are permissions/contracts before RELEASE versus observations at stop
and cleanup. Reuse the compiled candidate/fixture evidence. Do not reopen the hardware
route or add an unrelated generic q0 fixture. If the exact required boundary cannot be
established, keep AE blocked and report that boundary. C1 PARTIAL, writer identity and
D-generation continuity UNKNOWN; late registration BLOCKED; C2 NOT RUN.

Suggested consultation:

> We have Apple LLDB2103 on macOS arm64, a compiled own-marker Match gate that
> publishes a frozen72-byte anchor then SIGSTOPs, an eight-frame ancestry manifest,
> and a one-site software controller. Controller/adapter tests are simulated; AE
> has not run. We currently require configured identity, loaded-code/binding evidence,
> admitted debugger service traffic, safe disposable closure, bounded stack access
> and prior restoration-runtime validation before RELEASE. Which are genuine
> prerequisites, and which are stop/cleanup observations? Identify any circular or
> unnecessarily strong gate and propose the smallest genuine integration test.
> Keep startup-writer identity UNKNOWN; do not reopen hardware-only proof or infer
> runtime admission from simulated booleans.
