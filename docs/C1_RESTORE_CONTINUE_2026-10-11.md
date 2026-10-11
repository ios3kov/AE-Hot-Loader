# C1: bounded restore-and-continue profile — 2026-10-11

Baseline 023ab8d67624f0d4d5a0ead7847138e1e3a0c6e6, branch
research/ordinary-plugin-discovery. Rules11.1.0 pin04b6068 unchanged.
Context-discipline and production-engineering behavior/native-review guidance applied.
Exactly one new owned runtime episode; AE NOT RUN. No push/merge/release.

## Requirements and reconciliation

| ID | Observable requirement / task | Check and result |
|---|---|---|
| RC01 | Separate continuation authority, prohibit failure Kill | PASS controller gates and negative controls; terminal default retained |
| RC02 | Distinct return-producing original instruction and actual callback edges | PASS native build, six words, one direct call per edge and ordered main calls |
| RC03 | Owned stop/attribution, full q0, immediate raw restoration | PASS actual selected stop14 and trap→original receipt |
| RC04 | Exactly one explicit Continue with unchanged captured context | PASS original PC0x1048dc4f4, q0/register checks, raw restoration before c |
| RC05 | Genuine return, subsequent callback, normal exit | PASS owned RETURN→SCOPE_COMPLETE→NEXT_CALLBACK; status0 and W00 |
| RC06 | Automatic debugger closure and collector return | FAIL already-exited debugserver queried as live; collector preserved |
| RC07 | Repair observed defect without relabeling run | PASS two regression cases and all-event budget correction and validated-capture requirement; corrected runtime NOT RUN |
| RC08 | Separate critical review and prospective AE boundary | PASS source-bound review; AE still NOT ADMITTED |

Implementation: continuing_fixture.cpp, continuing_adapter.py, continuing_lifecycle.py,
continuing_worker.py and run_continuing_integration.py; backward-compatible explicit
mode in terminal_controller.py. Nine continuing test methods. Capture/restoration
40s, completion10s and shutdown5s are distinct bounded phases. Continuation is consumed
before requesting it; failure cannot retry, skip PC, invoke private routines, Kill or
live-detach. Every received process event now consumes the fixed128-event budget.

## One actual episode and the observed defect

Private output: build-ae-hot-loader/continue-integration-pae2k1sw.
Binary SHA82523805aebc1b82621898216e69be2e9a9cd8576bdb0a6be8e04953bb310dbb,
UUIDbb8ae465-96a3-4279-904a-6a826029f462. Target77187 arm64,
backend77188 arm64e, exact pinned Apple2103 runtime. Original site word003c084e
returns the loaded first word; historical terminal fixture/binary remains unchanged.

Captured q0=887766554433221100ffeeddccbbaa99. The one-frame anchor/operands are
fixture-specific. Selected deletion is journal line7093; the sole post-deletion
execution request c is line7111. No post-deletion Kill, live-detach, register-write,
step or vCont request appears in the raw command journal. Backend service operations
and earlier startup execution requests remain in scope; hardware-only is not claimed.

The fixture emits exactly:

```text
RETURN 1 1 0 1122334455667788
SCOPE_COMPLETE 1 1 0 1122334455667788
NEXT_CALLBACK 1 1 0 1122334455667788
```

NEXT_CALLBACK is called by main after owned_callback returns, corroborated by the
bounded compiled direct-call order. SCOPE_COMPLETE alone precedes callback return
and would not prove it. The subsequent callback is an owned cooperative control;
it does not establish a comparable Adobe Idle contract or reentry exclusion.

Exit event/status0 and W00 were consumed. debugserver then exited naturally. The
closure implementation incorrectly demanded its live OS identity afterward, yielding
`test host is absent`. Result.json remains REFUSED. Independent elevated process
inspection confirms target77187/backend77188 absent; Python collector77180 initially remained
in its preservation loop. The user authorized termination of only that collector;
it was already absent before action. Independent ESRCH checks confirmed all three
PIDs absent; no signal was sent. Its disappearance mechanism was not established. Target/backend absence does not rewrite automatic closure FAIL.

## Repair and final review

NaturalExitClosure now accepts an independently absent backend before destroying the
SB debugger. A present PID must still match its recorded identity; a replacement PID
refuses before destruction. No termination of an unrelated process is added. Tests
cover natural backend exit and PID reuse, in addition to live-process refusal.

All9 continuation,30 terminal and6 raw-journal methods PASS. Python syntax, native
compilation and diff checks PASS. Scoped scanner74files, exit1: retained reviewed
false positive run_terminal_integration.py:21, local profile dictionary with no
network/auth route. No suppression or unrelated fix. Release readiness not assessed.

Corrected private candidate prepared at build-ae-hot-loader/continue-integration-tkb7d8lo;
NOT RUN. Source hashes differ from the actual episode because closure/budget repairs
were applied afterwards. No second actual runtime attempt in this pass.
[Receipt](research/restore_continue_receipt.json) and
[separate final review](research/restore_continue_review.json) preserve that distinction.

## Finite next step

All three PIDs are now independently absent. One corrected owned closure run can test RC06; do not repeat q0 as a new scientific
finding. Before AE integration, specify the actual host subsequent-callback boundary,
fresh plugin binary/ancestry, same-run mapping/binding/access/backend admission and
orderly host quit/exit without an unvalidated live detach. No gate installed in AE.
Hardware-only route remains STOP_CURRENT_HW_OBSERVER_ROUTE. C1 PARTIAL, late
registration BLOCKED, C2 NOT RUN. Actual AE D/C, C→D ownership, strong retention,
live vector membership, generation continuity and startup-writer identity UNKNOWN.

## Targeted external consultation

Ask only after supplying this checkpoint and raw receipt; avoid another generic fixture:

> One owned software-breakpoint episode captured the pair, restored the original
> instruction, continued once at unchanged PC, and produced a paired return, a
> subsequent callback and normal zero exit. The backend exited naturally; our closure
> check wrongly queried its live identity. That repair passes regression tests but
> has not run. For prospective AE25.6/macOS arm64 integration, what minimal genuine
> host-side receipt would establish that the previous Idle invocation has returned,
> excluding nested reentry, without issuing a second Match? Specify a finite normal
> quit/exit closure order that avoids an unvalidated live detach. Keep actual D/C
> ownership and startup-writer generation UNKNOWN; distinguish public contracts,
> pinned implementation evidence and assumptions.
