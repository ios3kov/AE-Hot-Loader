# C1: AE software observer preparation — 2026-10-11

Baseline929c91c; rules11.1.0/source04b6068. Scope: offline preparation only.
No AE launch, installation, attach, code patch or render is authorized by this
candidate's existence. Hardware route remains stopped. C1 PARTIAL; C2 NOT RUN.

## Requirements and tasks

| ID | Requirement | Acceptance |
|---|---|---|
| AS01 | Keep ordinary enumeration outside the selected stop | Gate only in one-shot own-marker recorded Match; reader point installed only after READY |
| AS02 | Own immutable Invoke anchor, actual captured function/key/thread/FP/SP | Compiled stores and call edge; fresh binary identity |
| AS03 | Refusal before call on timeout, context change, stop failure or nested/replayed gate | Owned native controls check call count and state |
| AS04 | New code changes cannot silently launch through old runner | Normal runner rejects terminal_reader before host/install steps |
| AS05 | Recalculate fresh ancestry; retain external reader instructions | Exact own prologues/call continuations; no reuse of historical own offsets |
| AS06 | Specify backend/cleanup and remaining runtime admission | Separate explicit software contract; no implicit hardware fallback or fixture→AE inference |
| AS07 | Separate critical review and checks | Native controls, unchanged Match checks, full candidate compile; report missing runtime gates |

## Candidate implementation

Opt-in `--terminal-reader` requires selected snapshot Match and provider lease.
Default RecordedMatch is unchanged. For this flag only, recorded Invoke calls the
new terminal Invoke. A producer-thread-only Context owns callbacks/state; the
anchor is const stack storage in terminal Invoke. READY serializes its location
and nine fields to the private existing calibration journal, then SIGSTOP occurs.
No event pumping or private host call is added. The selected captured function
is invoked only after thread/FP/SP, deadline and existing host scope rechecks.

READY/SIGSTOP/resume establishes controller authorization, not point activation.
The observer must establish actual software installation before resuming. An
elapsed deadline while stopped refuses the call after resume. This does not
create a wall-clock timeout capable of unstopping AE automatically.

The ordinary runner refuses the new profile before any installation or launch.
Native tests inject a cooperative stop callback; they do not send SIGSTOP to AE.
At this initial source checkpoint, candidate plugin build and ancestry are NOT RUN;
subsequent retained evidence will update this report without rewriting history.

## Final candidate and checks

Second complete build at source37e0dd81c54a974e9685196fef4b385ab634efc5 passes
14 declared offline checks (native/fake SDK, recorded Match, gate, lease, snapshots).
The candidate remains UNCONFIGURED_INERT, uninstalled and NOT_ADMITTED. Binary
UUID56dd2da7-c35e-41ec-98bb-85948148acca, SHA
`a3b440e4aff6d71b1822efa9fd8c96ce6161699d4f382478cfb03614ea945684`.
Evidence: build-ae-hot-loader/startup-calibration-e530eb971d7c4ee996ceb5ec3af6388a.
First build e65bc016 did not complete the fake-backend test: terminal flags had
leaked into test adapters. The owned command runner's deadline/group cleanup
applied; flags are now stripped for fake adapters, with a dedicated mocked-stop
gate control. Neither build launched AE. Failed candidate artifacts are preserved.

Strict native gate controls and ASan/UBSan PASS. Four focused Python test methods
cover launcher refusal and frame arithmetic; six software receipt and six snapshot
receipt methods PASS. The actual final candidate manifest is rejected by the normal
runner before host fields/installation. Scoped scanners find no issues; they do not
certify runtime or release readiness. [Separate final review](research/terminal_reader_preparation_review.json).

## Eight-frame replacement

[Fresh file-only manifest](research/terminal_reader_candidate_manifest.json).
External FLT/AEGP SHA/UUID and seven relevant code windows were revalidated;
only their external first four frames are reused. The fresh own prologues and BL
edges establish these hypothetical normal active records relative to reader SP S:

| Record | Address | Parent FP | Saved LR |
|---|---|---|---|
| reader | S+20 | S+a0 | FLT+97f8c |
| checker | S+a0 | S+120 | FLT+f6d8 |
| wrapper | S+120 | S+1e0 | AEGP+42624 |
| Match | S+1e0 | S+330 | OWN+23ed4 |
| terminal Invoke | S+330 | S+360 | OWN+16ba4 |
| recorded Invoke | S+360 | S+3c0 | OWN+14a98 |
| Once | S+3c0 | S+880 | OWN+1247c |
| Backend Match | S+880 | S+f10 | OWN+10308 |

All offsets are hexadecimal. Terminal frame size150/FP+140; recorded Invoke30/FP+20;
Once60/FP+50; Backend4c0/FP+4b0; CaptureSelected690/FP+680. Terminal anchor must have
FP=S+330, SP=S+1f0. Its typed SDK call is BLR x8 at OWN+23ed0, continuation23ed4;
x8 is loaded from the incoming function's preserved local, w0 supplies key and x1
supplies output. This is compiled dataflow, not an observed SDK invocation.

Eight exact16-byte records plus72-byte anchor total200 collector bytes. The new
pure validator checks exact parent/return words, order, extents, anchor FP/SP,
alignment and overflow. Sixteen altered parent/return examples, reversed records,
missing frame, changed anchor and wrapped extent are refused. Passing arithmetic
alone establishes neither readable/live frames nor actual call attribution.
The final configured build may move these addresses and must be revalidated;
this UNCONFIGURED candidate cannot be silently substituted into a live run.

## Admission and finite next block

[AE-specific contract](research/ae_sw_terminal_contract.json): PREPARED_NOT_ADMITTED.
The owned terminal run had2035 lower read requests totalling42892 requested bytes,
maximum512 per request and seven distinct created breakpoint locations (selected
and debugger service). These are historical fixture counts, not an AE allowance
or a prediction. Its complete journal is retained in the prior owned evidence.
A200-byte collector limit does not account for those backend operations.

No same-run AE D/C receipt is claimed. Terminal capture does not require resuming
to a normal Match return; it also supplies no output acceptance, C→D relationship,
retain completion, live member bounds, generation continuity or writer identity.

Next: implement a dedicated controller/launcher that refuses this profile unless
fresh configured bytes, private READY, loaded mappings, explicit debugger service
scope and verified disposable-project cleanup all pass. It must install the selected
point after READY, validate the exact eight records, and wait for raw restoration
without resume or deadline renewal. Missing any obligation stops before RELEASE.
No additional generic gate fixture or hardware route investigation is needed.
AE launch and terminal cleanup remain NOT_ADMITTED in this block.
