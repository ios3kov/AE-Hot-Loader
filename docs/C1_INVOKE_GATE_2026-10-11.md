# Owned Invoke gate — 2026-10-11

Baseline f27f222eb71f6a5332fb963fa24c90f734fb43fd, research/ordinary-plugin-discovery.
Rules11.1.0 pinned04b6068; context-discipline and production-engineering applied:
scoped state/IPC contract, native safety review, behavior tests and separate final
spec/quality review. Adjacent rules checkout has advanced; canonical selected
rules were reread at the adopted pin. Preparation/owned validation only.

## Acceptance and reconciliation

| ID | Requirement → implementation/check | Result |
|---|---|---|
| IG01 | READY originates inside actual Invoke, frozen72-byte anchor with kernel-thread identity, FP/SP, typed function/key/output | PASS owned normal transport case and compiled stores |
| IG02 | Private bounded message transport, matching one-shot RELEASE; no callback pumping | PASS real socketpair/two-thread control; fixture permission only |
| IG03 | Timeout, foreign episode/call, cancel, malformed/oversized input, queued duplicate, consumed gate, broken channel prevent call | PASS corresponding17-case program; calls/output explicitly checked |
| IG04 | Revalidate thread/FP/SP/deadline before indirect call; exception is not normal completion | PASS changed-context and late-admission cases; executed exception case |
| IG05 | Rebuilt call edge/frame offsets, exact artifact identity | PASS fixture only; complete prospective AE chain NOT REBUILT |
| IG06 | Native safety and retained Match/receipt regression | PASS strict native compile, ASan+UBSan, existing C++ test and Python14 cases |
| IG07 | Final independent spec/quality review and status reconciliation | PASS scoped review below; AE/hardware admission remains BLOCKED |

Source: experiments/startup_calibration/InvokeGate.hpp, tests/invoke_gate.cpp,
tests/run_invoke_gate.py. Existing RecordedMatch.hpp and AE plugin remain unchanged.
Reproduce with `python3 tests/run_invoke_gate.py /absolute/fresh/output-directory`.
Runner refuses to overwrite an evidence directory, imposes60-second subprocess
limits, captures command outputs, source/binary hashes, UUID, full fixture Invoke
instructions, and verifies frame/captured-function stores. Evidence:
build-ae-hot-loader/invoke-gate-final-f27f222/verification.json and disassembly.txt.
Earlier development evidence stays in invoke-gate-f27f222; final candidate uses
the final directory above. No installation, AE launch or debugger attachment.

## Protocol and lifetime contract

Single producer thread owns Gate and lifecycle. Dedicated connected SOCK_DGRAM
socketpair is private to the owned fixture; this is not an authenticated external
service. Borrowed channel descriptors must remain valid for the gate episode;
Gate and anchor remain alive until controller/observer closure. No cross-thread
reads of mutable lifecycle are permitted. Fixture joins controller before reading
its copied READY; it does not race reads of the live anchor.

Preparing→Ready→Released→Completed, or Refused. Reusing a consumed Gate refuses
without another call. Anchor is written once and never changed on replay/refusal.
READY is80 serialized little-endian bytes:8-byte opaque anchor address followed
by nineu64 anchor fields (version/episode/call/thread/key/function/output/FP/SP).
The address receipt does not admit reading it. Anchor contents are72 bytes.
RELEASE is24 bytes: fixture-kind1/episode/call. Kind2 is cancellation. No raw
struct padding travels. Larger datagrams are detected using a25-byte receive.
A monotonic absolute deadline bounds READY/RELEASE and final pre-call admission.
It does not impose a timeout on the called function itself.

The controller's positive case receives and validates READY before RELEASE.
Negative decoder controls preload messages deterministically; this private-fixture
protocol does not authenticate a real hardware activation, nor reject every
matching response queued before READY. Future AE controller must withhold RELEASE
until its separately admitted observer activation completes. Socket delivery is
not an atomic memory-snapshot, observer read permission, or process/thread mapping
proof. Fresh private endpoint/token namespace is required per episode; no endpoint
or token reuse across live production episodes is admitted by these controls.

Queued duplicate refusal occurs at the pre-call queue check. A duplicate arriving
after that check cannot retroactively cancel a call: the consumed Gate instead
prevents a second invocation. Exception after RELEASE sets Refused, leaves anchor
retained, and propagates; it does not invent successful normal completion.
No nested callbacks are intentionally pumped during the blocking wait.

## Compiled fixture boundary

Unsanitized control UUID: UUID: A9585DB4-E03B-34A2-84F9-A2F26E147A30 (arm64) /Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/work/AE-Hot-Loader/build-ae-hot-loader/invoke-gate-final-f27f222/control.
Invoke entry VM `0x1000013a4`; one typed `BLR x21` at
`0x10000148c`, continuation `0x100001490`.
Frame allocates0x90; saved FP/LR at SP+0x80; FP=SP+0x80.
Actual code moves incoming function x3→x21, serializes output/FP/SP,
returns from ReadyAndWait, rechecks context/deadline, and passes key/output to
that captured x21. These are the fixture's addresses, not FLT or rebuilt plugin
addresses. Original seven-frame reference remains historical; an AE-integrated
Invoke gate would require rebuilding/revalidating its entire owned ancestry.

## Separate final review

Spec review: all scoped owned-gate requirements mapped above. Actual READY
originates in Invoke. No hardware ACK, live SDK call or D/C observation is claimed.
Quality review: detected missing final context/deadline recheck, repaired it and
reran affected tests and final build. Added explicit include and serialized anchor
location; oversize/zero-size/channel/replay paths fail closed. Lifetime is controlled
by fixture scope and controller join. One producer thread is a precondition, not
an atomic multi-caller facility. No descriptor memory is read. ASan/UBSan cover
owned executed paths; uninstrumented host behavior and TSan NOT RUN.
Text scanner in invoke-gate-f27f222/scanner.json has no findings for its supported
scope but lists unsupported files; native header coverage relies on manual review,
strict compilation, disassembly and executed sanitizer controls, not scanner PASS.
No shared resources need cleanup; fixture closes socketpair and joins its worker.
Historical/private build evidence retained; no merge, push or release.

C1 PARTIAL. Observer NOT ADMITTED. Direct reader-load observation NOT CAPTURED;
C→D ownership, spanning generation continuity and startup-writer identity UNKNOWN.
Late registration BLOCKED; C2 NOT RUN. Next bounded decision: establish an admitted
single-site observer activation acknowledgment and thread/register/read contract,
or choose a different permitted observation mechanism. Do not repeat the gate
fixture merely to claim hardware coverage.
