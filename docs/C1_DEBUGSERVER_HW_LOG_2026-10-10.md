# C1 — installed debugserver operation journal — 2026-10-10

## Scope and acceptance

C1 PARTIAL; private append BLOCKED; C2 NOT_RUN. This block implements the
AI-suggested server journal on an owned scalar fixture. It does not invoke AE,
private registration, installation or publication. Baseline clean `3c5854b`;
branch `research/ordinary-plugin-discovery`; adopted rules v11.1.0 unchanged.

Acceptance: identify the actual server process/executable; preserve fresh launch
and monitor logs; require monitor operation response OK; inventory ordered
requests/backend results without treating ACK/OK as physical restoration;
retain failures and ensure no owned process remains. Adobe admission requires
additional restoration/thread/fallback and reliable event ownership evidence.

## Actions and results

| ID | Action / requirement | Result / Evidence |
|---|---|---|
| SJ01 | Verify primary LLVM logging and ARM64 backend sources | File/source review; implementation rationale, not installed Apple guarantee |
| SJ02 | Fresh prelaunch `LLDB_DEBUGSERVER_LOG_FILE/FLAGS=0x801a26` | Owned logs appeared; no reused output path |
| SJ03 | First control, source `2f38a7c` | REFUSED: all-process ps timeout; detach PASS, late receipt preserved; retained LLDB2370 terminated with explicit user approval |
| SJ04 | Replace broad ps with bounded own-child libproc metadata | Source `8d02d58`; second control REFUSED on ambiguous arm64 service slices; fixture detach/absence/values PASS |
| SJ05 | Identify universal service using bounded stable whole-file hash | Source `7484432`; actual debugserver PID4476, birth1791641867.386543; executable Xcode LLDB Resources/debugserver; SHA2566e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9; UUID/slice NOT_CAPTURED |
| SJ06 | qGDBServerVersion and two monitor operations | Actual response `name:debugserver;version:2103;`; mask and fresh logfile each response OK |
| SJ07 | Full four-visit/15-edge control | FAIL/INCOMPLETE: six edge receipts then LLDB exit-11; no complete result or detach receipt; debugger.log identifies WillPublicStop→DoOnRemoval→DefaultEventHandler stack |
| SJ08 | Preserve actual server operations | Two byte-preserving inventories: launch6 HW enable/6 zero results/11 explicit Z0; monitor4 HW enable/4 zero results/9 explicit Z0; all-thread restoration UNKNOWN |
| SJ09 | Improve failure receipts and command checks | Clean source `7a69f80`; write owned-process identity before later work; require exact monitor response OK; new changes NOT runtime revalidated after crash |
| SJ10 | Negative cases | Seven focused tests PASS: OK-only, partial request, next-request pairing, nonzero backend, batch/remove order, non-UTF8 bytes and budget; parser is inventory, not admission validator |
| SJ11 | Process cleanup and scope review | PID2370/2378/3375/4443/4474/4476 ABSENT checked; scope scanner4 files/0 findings/0 omissions PASS; no AE launched |
| SJ12 | Regression/archive/reconciliation | See final verification and private Evidence below |

## Source and artifact bindings

Implementation commits `2f38a7c`, `8d02d58`, `7484432`, `7a69f80`.
Live instrumented attempt binds clean source7484432, not the later receipt/parser
changes. Earlier control15-edge PASS at328d0c0 remains historical and unchanged.

Owned attempt directories under `build-ae-hot-loader`:
- `scalar-step-8y22xvrg`: ps refusal and delayed safe detach result.
- `scalar-step-dpvnx__t`: ambiguous arm64 slice refusal, supervisor PASS cleanup.
- `scalar-step-fg047mss`: actual server identity/monitor replies, six edge files,
  prelaunch and monitor logs, LLDB crash stack and copied diagnostics, absence
  review, offline `server-log-review-byte-preserving.json`.
- `server-log-review-7a69f80`: exact four-file source digest and scanner output.

The server log contains arbitrary packet bytes. Initial strict UTF-8 decode
refused; the preserved inventory uses latin-1 byte-preserving decoding and binds
original SHA256. It never reads target data; logs may contain internal debugger
memory packets. Explicit Z0 requests are service points, not proof that selected
Z1 fell back. Conversely, zero SetDBGState is not an all-thread/future-restoration
contract. The logging transition splits epochs; no continuity claim across gap.

## Review and next action

Separate final review: no full journal PASS, no live AE bridge, no inferred target
thread from logger prefix, no prevention of fallback, no claim that the crash was
caused by monitor commands. A new control must first address ownership of stop
events: the crash stack is in Apple's default event handler despite a dedicated
launch listener. Inspect shadow/hijack delivery and ProcessEventData removal
semantics; consider a standalone SBDebugger collector without the CLI handler.
Test this hypothesis only on the owned fixture before any AE profile. Logging
cannot make a failed collector safe. Full publication/load-context/rollback/render
requirements from the production plan remain open.

Primary rationale:
- https://github.com/llvm/llvm-project/blob/main/lldb/tools/debugserver/source/RNBRemote.cpp
- https://github.com/llvm/llvm-project/blob/main/lldb/tools/debugserver/source/MacOSX/arm64/DNBArchImplARM64.cpp
- https://github.com/llvm/llvm-project/blob/main/lldb/source/Plugins/Process/gdb-remote/GDBRemoteCommunication.cpp
LLVM main is not an exact source match for the installed Apple service.

## Final verification and private Evidence

Broad regression:169 tests PASS in128.647s (six initial parser cases included);
final parser suite:7 tests PASS in0.195s. The seventh case was added during the
broad run, so do not label the broad run an exact170-test clean-head result.
Scanner binds clean7a69f80 four-file bytes:0 findings,0 omissions.
Private archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-server-log-7a69f80.zip`: SHA256 `dd440aaa7446af46625035a06fce5ccd4dbb05d2c2311faf11dcd0e22eec9847`; ZIP integrity PASS.
Final receipt/command-check changes have NOT_RUN live verification.
No push, CI, install, merge or release performed.
