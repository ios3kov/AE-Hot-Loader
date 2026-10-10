# C1 — exact-topology Mach rendezvous — 2026-10-10

## Historical scope / acceptance before runtime (5480dff)

Clean baseline c8538f9, research/ordinary-plugin-discovery. Adopted Rules11.1.0
source04b606845e0f73ab28b9807bb45682eae4d6ce34; Critical native IPC/lifetime,
Development gate; production-engineering/context-discipline and native/behavior
references applied. No AE operation, installation, security change or publication.
C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN.

New optional eager standalone channel mode preserves historical profiles.
Same-controller native library saves and temporarily replaces one null registered
slot, preserving other entries. Normal LLDB/debugserver launch; fresh target
main retrieves that slot and sends one COPY_SEND self task-read descriptor with
fixed version/phase and64-hex nonce. No direct spawn substitute, injected call,
bootstrap service or numeric-port IPC. Controller restores registration at the
launch stop and authenticates launch-name token / kernel sender trailer /
received-right token before adoption. A denied name-right query is BLOCKED,
not a reason to accept nonce/PID alone. Omitted mode never sends to a live slot.

Accept channel delivery, external state reads and physical coverage separately.
Expected empty queue before main; capability must be present before the measured
window. Match exact process/stop, independent parent topology and thread IDs;
record complete widths/return counts. Equal censuses are not a closed thread set,
future inheritance or software-fallback proof. Negative wrong-nonce message must
be destroyed; omitted registration must not yield an accepted right.

Tasks: MR01 baseline/rules; MR02 SDK/ABI; MR03 native channel and fixture;
MR04 optional profile/controller integration; MR05 refusal tests/build;
MR06 positive exact-topology run; MR07 omitted registration; MR08 wrong nonce;
MR09 independent protocol/state/cleanup review; MR10 regression/scanner;
MR11 source-bound private Evidence; MR12 status/reconciliation/next question.
The original task-read delivery criterion was not met. The task-read send hit
EXC_GUARD; current modes explicitly refuse that payload. The transport-only
controls below do not replace that criterion or certify physical state reads.

## Runtime reconciliation

Runtime source: `9ffcb51326ff8c03c482d0549019f456f3421091`, clean research branch.
No AE launch, plug-in installation, security setting change, publication or
forced process termination. C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN.

| Task / requirement | Evidence and actual result | Status |
| --- | --- | --- |
| MR01 baseline/rules | c8538f9; Rules11.1.0 pinned above; branch and clean source verified | PASS |
| MR02 SDK/ABI | Seven exact local SDK header hashes per profile; 112-byte message assertion; native arm64 C++17 Wall/Wextra/Werror builds | PASS bounded ABI/build |
| MR03 native channel | Same-controller stash preserved/restored; receive/send/name rights and lookup VM released | PASS observed controls |
| MR04 integration | Fresh standalone Xcode LLDB2103 → actual debugserver2103 → fixture; parent topology and kernel sender audit token recorded | PASS exact owned topology |
| MR05 refusal/build | Five readback parser tests; guarded original modes removed; malformed argv0 fixed; corrected transport mode admission | PASS affected checks |
| MR06 positive | Ordinary inbox send-right accepted; launch and sender audit tokens equal; 4 visits/15 scalar edges, oracle/exit0/absence/cleanup | PASS channel only; task-read delivery BLOCKED |
| MR07 omitted | SLOT_ABSENT, no send; all checkpoint queues empty; no accepted right; 15 edges and cleanup | PASS |
| MR08 wrong nonce | Send succeeds, first message NONCE_REJECTED and destroyed; later queues empty; no accepted right; 15 edges and cleanup | PASS |
| MR09 independent review | 34 separate receipt checks across 3 controls, source digest checks, ABI/ownership/bounds/cleanup review | PASS scoped review; hardware state NOT_RUN |
| MR10 regression/scanner | 719 repository tests150.932s/exit0; 18-file Python scanner zero findings/omissions | PASS scoped checks |
| MR11 preservation | Exact per-commit sources, failed attempts, native logs, profiles and reviews; ZIP CRC and member hashes verified | PASS preservation |
| MR12 status/next step | Linked current status and production plan; task-read failure retained as blocker | Bounded block closed; original capability objective BLOCKED |

### Exact successful controls

Paths are under `build-ae-hot-loader/`; all three profiles bind runtime source
9ffcb51 and hash their exact source files, binaries, library and SDK headers.

| Mode | Directory | Controller / fixture / debugserver PID | Initial receipt |
| --- | --- | --- | --- |
| transport-positive | scalar-step-p5p7gxs2 | 27306 / 27311 / 27312 | CHANNEL_RIGHT_ACCEPTED |
| omitted | scalar-step-7yjzlbi1 | 27608 / 27612 / 27613 | QUEUE_EMPTY |
| transport-wrong-nonce | scalar-step-ckxbse6x | 27873 / 27881 / 27882 | NONCE_REJECTED |

Each launch-stop receipt has LAUNCH_TOKEN_BOUND, REGISTRATION_RESTORED and an
empty queue before natural main execution. Each final native cleanup receipt
is CHANNEL_CLOSED/cleanup=true, fixture exit0, oracle PASS and process-absence
PASS. Private operation journals distinguish begin/return. No admitted control
invokes the native channel read operation; `task_read_transferred=false` and
checkpoint `accepted=false` refer to the absent task-read capability, while
`channel_delivered=true` in the positive refers only to ordinary transport.

### Preserved failures and supersessions

1. `scalar-step-9fn0zjcq`, source5480dff: launch/name binding/restoration worked,
   but SetArguments omitted argv0. Fixture exited2 before channel initialization.
   This is not an inheritance or transfer failure. Fixed by3c93502.
2. `scalar-step-tkykxc7m`, source3c93502: sending the fixture's self TASK_READ
   descriptor stopped with EXC_GUARD before measured windows. Raw packet:
   `metype:c;mecount:2;medata:2000002000000c03;medata:1200000013`.
   This establishes refusal of this exact attempted operation; a broader claim
   about all task-read acquisition/transfer routes is UNKNOWN. No guard policy
   was disabled. Native close succeeded and debugger detach was PASS.
3. This failed fixture later existed as PID25985/PPID1/state Z (`<defunct>`).
   Fresh read-only process inventory still shows that exited zombie; controller
   and debugserver are absent. The original supervisor stopped before writing
   supervisor.json because process absence did not pass. The missing receipt
   is preserved as missing; it is not reconstructed as PASS. No signals sent.
4. 8907751 removed guarded payload modes and introduced explicit channel-only
   controls. The stale inner mode allowlist refused the first new request before
   process creation. 9ffcb51 fixes it and prevents a channel-close exception
   from skipping debugger finalization. Three completed runs use9ffcb51.

Historical self-read probes and register metadata remain valid only for their
earlier artifacts. Channel success does not admit all-thread/template physical
readback, future inheritance, fallback prevention or AE observation.

## Final verification and next step

Full repository regression: `python3 -m unittest discover -s tests` completed
719 tests in150.932s, OK/exit0, on9ffcb51 source (subsequent changes are docs only).
`regression-summary.json` records the actual tool completion summary; full test
stdout was not retained. This is not a live AE or hardware-read test.

Evidence closure directory: `build-ae-hot-loader/mach-rendezvous-closure-9ffcb51`.
`independent-review.json` has 34 passing control checks; `final-native-review.json`
records separate manual review and read-only process inventory. Scanner covers
18 Python files/171976 bytes with zero findings and no omissions; C++ is reviewed
and compiled separately, not covered by the Python scanner. No sanitizer or fuzz
campaign is claimed. The native read_state scaffolding is inert in admitted modes.

Next: decode the exact EXC_GUARD against applicable Apple definitions, then assess
a supported read-capability route without repeating the guarded send, weakening
security, or inventing private APIs. Keep the writer→genuine Effect Suite bridge
UNKNOWN and return to it only with an admitted observation method.

## Private archive receipt

`private-evidence-2026-10-10/AEHL-mach-rendezvous-9ffcb51.zip` (outside repo),
SHA-256 `170781a2d50d7e6ae6b4361193ff74275c44d42831b1821051bd32fd3bb66b29`.
2271273 bytes,508 members; CRC and individual member SHA-256 checks PASS.
Includes all five runtime attempts, exact sources for5480dff/3c93502/8907751/
9ffcb51/6f2803c, native logs, source/SDK profiles, scanner, manual final review
and regression summary. Earlier archives untouched. This final archive-pointer
edit is documentation only and is committed separately; archived closure docs
are6f2803c. No push, merge, release or publication was performed.

### Compact next consultation (English)

On macOS arm64, our fixture can acquire its self TASK_READ_PORT, but sending it
with COPY_SEND through an inherited Mach rendezvous produced EXC_GUARD:
`metype:c; medata:2000002000000c03; medata:1200000013`.
An ordinary send-right succeeds through the same exact LLDB2103/debugserver
launch; wrong nonce and omitted registration refuse correctly. What minimum
read-only evidence distinguishes an immovable-port guard from right/type misuse,
and what supported read-capability route could permit ARM_DEBUG_STATE64 readback?
Use installed SDK declarations and version-matched Apple XNU/LLVM sources. No
root, security changes, guessed private APIs or injected target calls. If no
supported route is established, say UNKNOWN rather than retrying the guarded send.
