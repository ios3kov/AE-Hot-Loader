# C1 — distinct sites and pinned outer continuation

Date2026-10-10; branch `research/ordinary-plugin-discovery`.
Clean baseline `29f06e0` from the preceding owned control.
Rules11.1.0/source `04b606845e0f73ab28b9807bb45682eae4d6ce34` retained;
PROCESS§1, TOOLS and relevant native/behavior testing guidance applied.
Scope: owned diagnostic helper Development and bounded internal Validation.
No AE launch, attach, project mutation, private registration or frame request.
**C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.**

## Result and scheduling scope

The final two fresh launches passed the requested distinct-site control:

- `PASS_FIXTURE_DISTINCT_SITE_PAIRING` in both outcomes.
- `PASS_FIXTURE_OUTER_CONTINUATION_REMAINS_ARMED` for the controller's
  **logical breakpoint schedule** in both outcomes.
- `PASS_FIXTURE_UNEXPECTED_CHILD_UNWIND_DETECTED` for the throwing outcome.

H0 initially observes A, moves once to RA, and is never retargeted/deleted by
the controller until final cleanup after exit. H1 follows outer entry→B→child
entry→RB. This schedule is identical in both runs. No catch breakpoint is used.
All six sites are distinct. Child normal completion reaches RB; the exception
is caught inside outer and reaches the same genuine outer continuation RA.

This proves logical scheduling in this fixture. It does **not** prove that RA's
physical BVR/BCR stays enabled at every instant: LLDB internally removes/restores
hardware points for its own operations. Physical per-thread/template coverage
remains UNKNOWN, and hardware-only/no-additional-memory operation remains
uncertified. The preceding observer-admission boundary is unchanged.

## Acceptance / tasks / checks / evidence

| ID | User requirement and task | Check and actual result |
|---|---|---|
| PO01 | Distinct A/B/RA/RB and entries | PASS: original image six-site manifest, two decoded BL targets, prologue/epilogue bytes and saved disassembly |
| PO02 | No inlining or tail-call replacement on selected edges | PASS: explicit out-of-line assembly wrappers, real BL to noinline C++ entries, preserved normal epilogues; native build O0/fno-optimize-sibling-calls/Werror |
| PO03 | Outer catches child exception and normally returns | PASS: throw run RA captured `{id1,outcome1,outer-SP}`; bounded cleanup/catch/driver receipts match |
| PO04 | Outcome selected after entry and not supplied to collector | PASS: atomic child-entry notice binds PID/stop/id2/H0; supervisor randomly selects from remaining N/T only after reading that notice; neutral episode manifests both use `mode=pinned` |
| PO05 | Pin outer continuation throughout child scheduling | PASS_LOGICAL: exactly H0 call→return; same pinned breakpointID3 before every subsequent Continue, including both child boundaries; no controller deletion or retarget of RA |
| PO06 | RB binds actual child ID/nesting/SP | PASS: child call→entry values match; RB captures id2/outcome0 and the child caller-SP; parent RA uses a different SP and address |
| PO07 | Pending child at RA is a discontinuity, not normal child return | PASS: immediate UNKNOWN_PENDING_RECEIPTS journal event; later receipt reconciliation separately retires child2 as UNWOUND and outer1 as NORMAL |
| PO08 | Same two-slot schedule with workers runnable | PASS: identical six logical arm operations in both runs; SB hardware/one-location/count≤2; all-thread Continue, no explicit suspension or selected Step; both episodes have worker-progress receipts |
| PO09 | Refuse ambiguity, wrong pairing and invalid receipts | PASS:14 pinned unit tests and12 real-receipt VALIDATOR_REPLAY negatives; missing cleanup/catch cannot classify an unwind |
| PO10 | Regression and separate final review | PASS:55 relevant tests, previous normal/reentry/unwind fresh runtime matrix, offline pin/receipt/ACK reviews, native listings and supported-scope static scan |
| PO11 | Bounded failure and cleanup | PASS for observed clean exits/absence; deadlines35s observer/55s supervisor, event cap256, packet4MiB/server16MiB, fixture watchdog12s. Actual timeout or exception escaping outer NOT RUN |
| PO12 | AE admission and product registration/render | NOT RUN; physical debug-state UNKNOWN, genuine construction→writer→SDK lookup NOT PROVED, late add/render gates retained |

The selection mechanism is cooperative fixture supervision, not debugger
expression, register mutation, breakpoint-command payload read or target fstat.
Collector code never reads the choice file or the supervisor's outcome receipt.
Supervisor and fixture use their own ordinary file I/O. The collector only
captures admitted GPR/SP metadata and later the supervisor reconciles the
fixture's final journal. No cross-runtime timestamp comparison establishes
ordering; the entry notice→supervisor publication dependency establishes it.

## Exact final artifacts

Final source `fff0f3e95338f9a1a09fcef2a28989dc6ef85566`.
Evidence `build-ae-hot-loader/pinned-outer-jaezzfli/`.
FixtureSHA256 `d49b7cba9a17f1a66bf3f4930100d167f4c12ae6045bd533be604ce577e712da`;
UUID `3c7e3a8d-4305-42be-9b58-3758d4085ef3`.
Exact Xcode Python/LLDB bootstrap/hashes recorded; LLDB2103.0.34.103.

| Site | Original address | Original word |
|---|---|---|
| A |0x100000678|ae010094 — BL outer entry|
| outer entry |0x100000d30|ff8302d1|
| RA |0x10000067c|fd7bc1a8|
| B |0x10000068c|03000094 — BL child entry|
| child entry |0x100000698|ff0303d1|
| RB |0x100000690|fd7bc1a8|

| Run | PID / birth | Captures | Final classification |
|---|---|---:|---|
| episode0 |58487 /1791658023.65875|6|child NORMAL; outer NORMAL/outcome0|
| episode1 |58497 /1791658026.790256|5|child UNWOUND after receipts; outer NORMAL/outcome1|

The throwing collector result deliberately retains `child_pending=true` and
`child_exit=UNKNOWN_PENDING_RECEIPTS`. Its separate `oracle.json` records the
completed retirement. Raw observations are not overwritten with later inference.

Earlier owned matrix `pinned-outer-6vtz5yze` at source69a584a also passed, with
opposite outcome order (T thenN). Final reconciliation added explicit separate
child/outer retirement fields; the final two fresh runs verified that change.
Shared-controller regression `retarget-1mbo7n4f` at source3471465 passed all
three prior normal/reentry/planned-unwind modes. Shared controller bytes remained
unchanged between that regression and the final pinned matrix.

## Final review and exclusions

Offline review replayed the actual argument/SP values and stop generations,
checked live logical slots and pin receipts, exact schedule, pending request
discipline, supervisor notice digest/PID/stop binding, and worker/catch journal.
It rejected12 modified real receipts: delete/move RA, wrong outer SP, wrong
child identity, missing discontinuity, premature UNWOUND classification,
wrong choice stop, missing child cleanup, missing catch, outcome in manifest,
suspended thread and failed retarget. These are VALIDATOR_REPLAY controls,
not claims that the corresponding failure occurred in the real target.

No findings were reported in the scanner's supported source scope. C++ and
assembly were reviewed separately through warning-clean compilation, file
listings and actual normal/throw executions; scanner success is not native or
Adobe certification. All55 relevant tests passed. Every observed fixture and
debugger exited with confirmed fixture process absence before the next launch.

| Final run | Z1/z1 ACKed | Internal Z0/z0 | x / MultiMemRead / M |
|---|---:|---:|---:|
| normal |12/10|18/16|7/2/2|
| caught throw |11/9|15/13|6/2/2|

Internal LLDB software, memory and step-over operations remain visible.
The controller uses no own software fallback, expressions, target data-memory
reads, Finish or run-to. Logical H0 continuity does not erase LLDB's own z1/Z1
cycles or certify physical continuity. Internal operation range/purpose admission
and physical per-thread/task-template state remain separate open obligations.

More nesting, tail/nonlocal transfers, exception escaping outer, signals,
missing/ambiguous stops and deadline exhaustion are outside the accepted
positive manifest; they must refuse or remain UNKNOWN. This control does not
simultaneously observe RA/RB and an external catch with two slots, nor trace
every unwind instruction. It is not a registration or rollback witness.

## Next step

Map this proved logical scheduling pattern onto one selected static
construction→writer episode, with exact entry/call/continuation addresses and
explicit gaps/refusal boundaries. Preserve the existing physical-state and
LLDB internal-operation admission gates before attempting an AE capture.
Do not replace the missing actual owning-lifetime/SDK bridge with another
successful fixture or a logical pin receipt.

## Private evidence archive

`/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-pinned-outer-9a310cbf.zip`
preserves report snapshot9a310cbf, both pinned matrices and the previous-mode
runtime regression:156 files plus a source/artifact manifest. Size1160124 bytes;
SHA256 `78343deb89b0b15ae11c5d5c1f92ef03ea721e809b5cef8549d5291f5799e977`.
Every member digest/size and ZIP CRC were verified. Only owned fixture binaries
are included; no Adobe binary. This later receipt paragraph is outside that
archived snapshot, and does not change the recorded runtime source identities.
