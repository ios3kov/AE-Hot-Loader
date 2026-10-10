# C1: owned terminal software-load observation — 2026-10-11

## Decision and scope

**OWNED_TERMINAL_DEMONSTRATED_RECONCILED. AE NOT RUN / NOT ADMITTED.**
One direct executed q0 load was captured in an owned disposable arm64 fixture.
The complete retained backend journal proves selected restoration while stopped,
before terminal Kill. The run's online restoration ACK failed because it sampled
an asynchronously updated journal too early. That original result remains intact;
the separate offline reconciliation does not claim the corrected collector ran.

Baseline: `research/ordinary-plugin-discovery`, parent
`e5ce07d3f0c33652adb7aa892425cb9df4574f7e`; rules11.1.0 at
`04b606845e0f73ab28b9807bb45682eae4d6ce34`.
The prior hardware-only route remains STOP_CURRENT_HW_OBSERVER_ROUTE.
This is an intentionally separate software profile, not a hardware fallback.

## Observable acceptance and results

| ID | Criterion | Actual result |
|---|---|---|
| ST01 | Fresh owned executable/instructions and exact debugger files | PASS: native compile, six exact words, SHA/UUID profile; pinned2103 framework/server |
| ST02 | Process birth, actual server architecture and gate/thread identity | PASS: target14109 arm64, server14110 arm64e; proc_pidinfo subtype; READY thread12401503 |
| ST03 | Lower raw original→trap, exact write/cache and protection cycle before RELEASE | PASS: original023c084e →000020d4; separate successful four-byte write/cache; RW→RX |
| ST04 | Executed q0 load and bounded Invoke attribution | PASS: PC0x1046384f4, stop14, exact thread, q0 oracle, operand registers, frozen72-byte anchor and16-byte saved frame |
| ST05 | Terminal restoration before destruction, no consumer resume | PASS JOURNAL RECONCILIATION; online ACK NOT PASSED; corrected online adapter runtime NOT RUN |
| ST06 | Exact disposable target/backend closure | PASS: SDK Kill while stopped, absence confirmed; no AE access |
| ST07 | Refusal regression and final critical review | PASS offline checks; runtime admission remains limited to observed owned episode |

The two q0 words are distinct fixture constants, not real descriptor/control-block
pointers: `1122334455667788 / 99aabbccddeeff00`. Raw little-endian16 bytes:
`887766554433221100ffeeddccbbaa99`. No dereference of these values occurs.

Fixture code at the load is exactly:

```text
stp x29,x30,[sp,#-16]!
mov x29,sp
ldr q0,[x0]
sw_consumer: mov x2,v0.d[0]
ldp x29,x30,[sp],#16
ret
```

A single direct Invoke call, fresh instruction manifest and saved frame establish
this local edge. SIGSTOP provides an owned cooperative release boundary. This
fresh fixture does not test the older READY/RELEASE gate or supersede the historical
AE seven-frame ancestry manifest. There is one selected software point; debugger
service points and internal memory operations also exist. Collector-level72+16-byte
reads do not describe total backend traffic.

## Three attempts, preserved separately

- `sw-terminal-7wc0gh7m`: default sandbox task_for_pid failure, no RELEASE/capture.
  Backend exit reporting disagreed with the suspended OS target. Exact stopped
  target13444 and controller13443 were verified and externally cleaned; server13445
  absence confirmed. `supervised-cleanup.json` retains this distinction.
- `sw-terminal-pich6pyh`: owned READY and actual server arm64e established, but log
  decoding refused before RELEASE. Backend log contains non-UTF8 bytes. SDK terminal
  cleanup and server absence confirmed. Lossless Latin1 decoding now preserves bytes;
  accepted receipt fields still use strict ASCII grammar.
- `sw-terminal-_d4n6erq`: RELEASE and direct q0 capture succeeded. Online removal
  verification initially refused; full journal proves restoration before Kill.
  No repeat run was made after reconciliation.

All directories are private local evidence under `build-ae-hot-loader/`. The tracked
[reconciliation](research/owned_sw_terminal_reconciliation.json) records their final
run's exact evidence hashes. Binary SHA:
`ebac4a4a6daaee54c08fd7b2f4ffad5857b9d51a1cefe3637b49cc58981ef2f5`;
UUID `a150c0dd-89bd-44bb-a895-612d9402b028`. Universal server SHA:
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`.

## Restoration reconciliation

Final journal line6990 is the selected T05 stop. Line7063 requests batched
`jMultiBreakpoint` removal, including the selected `z0,1046384f4,4`.
Lines7064–7079 prove: lower raw trap read, successful RW protection, four-byte write,
cache flush, RX protection restoration, lower raw original read and Disable success.
Kill appears at line7113. No execution request occurs between this selected stop
and Kill. Other service point removals do not substitute for selected-site proof.

`review_sw_terminal.py` performs offline reconciliation only. Original
`capture.json`, `result.json`, `closure.json` and journals are unchanged. The worker
now waits for a completed selected removal within the original fixed deadline,
without resume, step, PC rewrite or deadline renewal. Parser failures never become
successful ACKs merely through timeout. This correction has offline tests, not a
new runtime validation.

## Verification, defects and remaining limits

Six focused test methods cover installation failures, wrong address/extent/task,
cache failures, read substitution, incomplete journals, late site mutation, COW
fallback and failed protection restoration. Python syntax checks pass. Replaying
the full retained final journal passes independent stop→removal→Kill ordering and
identity checks. Three mutated journal replays with c, C00 and vCont;c packets are refused.
Scoped engineering scanner inspected59 files, found zero findings and does not
assess release readiness. [Separate final review](research/owned_sw_terminal_final_review.json)
binds the corrected source hashes and the actual checks.

Separate final review corrected: UTF8 assumptions, global installation counting,
asynchronous removal sampling, and supervisor success despite a refused closure.
Current source hashes differ from the captured worker profile; run profile hashes
remain authoritative for runtime attribution. Updated source is not retroactively
runtime certified. Raw journals remain local; tracked digest receipt is an index,
not a replacement for those logs.

No AE integration, normal Match completion, ownership semantics, live vector bounds,
D generation, C→D binding or startup-writer correspondence follows from this result.
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.

Next finite block: specify AE-specific SW service-operation/terminal-cleanup admission,
then prepare a fresh owned plugin gate and ancestry only if that scope is accepted.
An AE stop cannot reuse this fixture's two-frame contract. The corrected online ACK
must be verified as part of any subsequently authorized runtime block; do not repeat
an owned test just to produce the same q0 result.
