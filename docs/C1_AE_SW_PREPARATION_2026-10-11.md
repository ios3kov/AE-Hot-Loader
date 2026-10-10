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
