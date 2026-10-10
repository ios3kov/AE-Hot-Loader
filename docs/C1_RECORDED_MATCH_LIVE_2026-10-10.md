# C1 — Strict Match decoder and one owned live receipt, 2026-10-10

## Outcome

**RECORDED_LOCAL_MATCH_COMPLETED in actual AE.** The owned SDK traversal returned
key703 from Next(NONE); the captured typed Match value was journaled and invoked,
returning `CINEMA 4D Effect`. Its dladdr metadata points to AEGPDriver, relative
offset42554. This closes the logged-local-value vs reloaded-slot ambiguity for
this selected public call. It is **not** a direct callee-entry or downstream FLT
observation and does not identify an earlier startup publication.

The selected receipt is for the first enumerated effect (key703), **not our own
effect** (key796). The separate three-sample traversal saw our marker key796,
count787 and unchanged blank project revision1. Do not join those two selections.

Baselinea54fcd2; exact candidate
`ff19cb2bb5fcff40d87ac4f13393e696bef7d7ca`, clean research branch at build.
Rules11.1.0/04b606845e0f73ab28b9807bb45682eae4d6ce34 remain adopted; prior skill
workflow/context/native/scanner guidance applied. User authorized strict checking
then one controlled AE run and already authorized normal quit of owned sessions.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN. Apply/render/private calls
NOT RUN; no debugger, push, merge or release.

## Requirements and actual checks

| ID | Scope / acceptance | Result |
| --- | --- | --- |
| ML01 | Strict schema, bounds and call/process/suite pairing | PASS decoder controls; missing/extra/duplicate/unterminated/oversized records refused |
| ML02 | Independently record same-run Next key before Match | PASS live lookup-key input0, returned703, error0, same table/process/build |
| ML03 | Capture and invoke one typed value, bounded output/error/reentry handling | PASS exact own-file call edge and live begin/end, no own reentry |
| ML04 | Fresh pinned SDK build and mandatory offline controls | PASS builder and native controls;30 Python tests including decoder/live controller |
| ML05 | One owned debugger-free read-only AE session | PASS PID69616/build/run, three observations; no Apply/render |
| ML06 | Reject modified copies of the actual records | PASS7 VALIDATOR_REPLAY refusals; not actual AE failure executions |
| ML07 | Normal quit, absence and exact own installation retirement | PASS fresh PID/birth/executable, empty UI, Command-Q, independent absence; other entries unchanged |
| ML08 | Separate review, archive and status reconciliation | PASS exact source/artifact/raw receipts; unresolved claims retained |

## Implemented decoder and journal refinement

`match_receipt.py` accepts exactly the declared fields/schema and a4096-byte
record bound. It checks build/PID/birth, common call/episode/thread/key/table/
buffer identity, EffectSuite5, first-call ID1, successful Next(NONE) and the exact
SDK25.6_61 Match capacity48. It validates key→episode→begin→end monotonic order,
successful return, no own reentry, bounded nonempty name bytes without embedded
NUL, and an eight-byte little-endian native arm64 pointer representation equal
to the recorded address. Unknown PAC interpretation is refused by this profile.

Provider address/base/offset and bounded absolute path must agree. dladdr metadata
is still NOT_ACQUIRED; loaded UUID and mapping continuity must remain UNKNOWN.
The decoder does not infer executable-image integrity, descriptor identity or
all host reentry. It preserves the public returned name as bytes.

CalibrationObserver::Next now records successful initial Next output in
`lookup-key`; Match records table and timestamps in begin/end. The existing
typed-local call is preserved. The controller requires the recorded_match native
test for new candidates, decodes the four fixed records in observation mode and
does not promote invalid/incomplete records to its overall PASS. Historical
candidates without recorded_match retain their old scope; no retroactive claim.

Four decoder unit tests cover a valid receipt and a mutation/malformed-record
matrix. Seven additional real-record replay controls alter copies only:
Next input/key, begin phase, end reentry/output validity/error and provider
ownership. All are refused; raw live originals remain unchanged.

## Exact build and actual process

Run `ce7e0056b5e04cb89cdb4aa922003531`.
Build ID `ff19cb2bb5fcff40d87ac4f13393e696bef7d7ca:ce7e0056b5e04cb89cdb4aa922003531`.
Manifest SHA256 `abaaabb1d2b7ff59449c92f3a98fa45b3142d74bd96b94b3c59fad2de333c1d2`.
Observer SHA256 `354cc5c52bd4fcea6a143274ad7ef992815acbeeb944536bf1d48434bcb9bb2c`.
Fresh own Invoke entry13ab4, indirect call13ad8 (`blr x8`, bytes00013fd6).
Once passes the same captured SP+18 value to Begin and Invoke in the own file.
Raw call/ret words and disassembly were checked before launching this artifact.

PID69616, exact birth/executable in `live/launch.json`; request submitted once
after owned readiness and fresh exclusivity checks. Default trace_identity=false;
no LLDB. The runner's exit1 is its preserved-host convention despite reportPASS,
not a failed SDK operation. Its initial result's manual-close status was not
overwritten: supplemental normal-quit-retirement.json records the actual closure.

## Closing and preserving the session

After native cleanupPASS/cleanup_safeYES, UI showed Untitled Project, no items,
no composition and empty Render Queue. Independently revalidated only PID69616's
birth/executable and absence of another AE/aerender before Command-Q. The following
AX request returned procNotFound after quit; independent process inventory
confirmed absence. No force, signals, save discard or second AE launch.

Only the exact two unique diagnostic bundles were moved to
`live/retired-installation` after hash/inventory checks. Other plug-in entries'
inode/mtime/mode matched the original baseline. Nothing was deleted.

## What is and is not established

```text
same-run enumerated key → captured typed local → paired public call result: PASS
recorded address → dladdr path/base/offset: PASS metadata only
first-call pointer → own compiled indirect-call operand: PASS selected file edge
loaded UUID / mapping generation / integrity: UNKNOWN
actual downstream FLT indexed-reader/retain execution: UNKNOWN
own startup writer → own descriptor → this lookup: NOT_PROVED
descriptor lifetime / usable state / published-member continuity: UNKNOWN
ordinary late-add → key → Apply → real frame: NOT RUN
```

## Separate final review and next task

Review checks the actual run and artifact, not just the tests: first effect vs
own effect are separated; caller intent is not labelled callee entry; pointer
representation is not a PAC authentication claim; dladdr ownership is not a
residency lease; unchanged project/runtime cleanup is not descriptor lifetime.
Scanner exit0 covers four changed Python files with no omissions/findings;
native changes were covered by full SDK compile/tests and file review.

Private evidence: `build-ae-hot-loader/recorded-match-live-checks` and the exact
startup-calibration run directory. Existing builder controls include ASan/UBSan,
inert/SDK backend/request/async-frame tests with Adobe_calls=0; actual AE receipts
remain separately attributed. No further unrelated test expansion was needed.

Next finite task: establish an admissible lifetime for loaded-image UUID/segment
metadata access, or collect an independently admitted image-generation receipt.
Do not register permanent dyld callbacks in this AEGP without a lifetime contract,
infer continuity from before/after snapshots, repeat enumeration alone, or treat
this successful public receipt as admission for private LLDB windows. The
previous allocator/kernel and all-mutator detours remain deferred.

Private archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-recorded-match-live-ff19cb2.zip`; SHA256 `a1ee30158e2cd8f92f77eb840dee2380b0b4e9d53cb93fd3580d57ef410c98f3`.
22 preserved files plus digest manifest; CRC and all member digests PASS.
