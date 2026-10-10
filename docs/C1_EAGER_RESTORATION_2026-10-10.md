# C1 — owned eager-restoration experiment — 2026-10-10

## Scope and acceptance

Baseline clean2f3bdde on research/ordinary-plugin-discovery. Rules11.1.0 source
04b606845e0f73ab28b9807bb45682eae4d6ce34, helper/FFI diagnostics, Development gate.
Production-engineering/context-discipline applied. C1 PARTIAL; append BLOCKED;
C2 NOT_RUN. No AE launch/install/private call/security change/release.

Retain the standalone default profile and its Evidence. Add a separate eager
profile, setting target.process.use-delayed-breakpoints false before launch and
requiring exact successful readback. Refuse unsupported/failed/unhonored setting.
Use the existing two hardware sites and four visits/15 scalar steps.

At the first executed edge of each visit, while stopped and before any later
resume, save the remote-log prefix and a controller checkpoint. Query only the
exact owned fixture PID/birth/executable through an observer helper:
task_for_pid, task_get_state(ARM_DEBUG_STATE64), task_threads,
thread_info(THREAD_IDENTIFIER_INFO), thread_get_state(ARM_DEBUG_STATE64).
No target-memory reads, state writes, extra target calls, or security weakening.
Capture full BVR/BCR widths/counts and release observer rights. A rights refusal
is READBACK_BLOCKED, not permission to obtain the debugserver port by guessing.

Acceptance is split: configuration; complete control/cleanup; protocol
restoration before controller checkpoint; thread-identified raw readback;
interpretation of A/B configuration; task template; subsequent handoff.
Neither equal censuses nor LLVM main establishes installed Apple inheritance or
absence of software fallback. A prefix collected after public stop establishes
ordering before the controller marker, not an atomic pre-return API guarantee.

## Tasks

ER01 baseline/rules; ER02 acceptance/profile; ER03 setting discovery;
ER04 separate eager implementation; ER05 negative tests/native compilation;
ER06 owned15-edge run; ER07 restoration ordering; ER08 rights query;
ER09 thread/template evidence; ER10 continuation/cleanup; ER11 regression/scanner
and separate review; ER12 archive/status reconciliation and next question.

## Results and reconciliation

| ID | Check / Evidence | Result |
| --- | --- | --- |
| ER01 | clean2f3bdde, rules source/branch/status recovered | PASS scoped continuation |
| ER02 | Separate profile; default historical mode retained | PASS implementation |
| ER03 | Actual Apple2103 setting accepted; true→false readback before launch | PASS configuration only |
| ER04 | Sources/profile/helper hashes bound to owned fixture; no AE admitted | PASS scoped implementation |
| ER05 | Five configuration refusal tests; native arm64 Werror build | PASS |
| ER06 | scalar-step-6bgtywue clean a0f55d2:4 visits/15 edges, branches2 and atomic41→42 | PASS owned windows |
| ER07 | Four first-edge prefixes: z1/OK → isolated step → T05 → Z1/OK, no extra resume before marker | PASS protocol order only |
| ER08 | Observer task_for_pid at four stops returned5 | BLOCKED readback rights; refusal captured |
| ER09 | Thread-bound ARM_DEBUG_STATE64 and task template | NOT_RUN after rights refusal; physical coverage UNKNOWN |
| ER10 | Fifth ordinary Continue; public exit0, oracle PASS, safe exited state10 before Destroy; processes absent | PASS bounded completion; hardware preservation through resume UNKNOWN |
| ER11 | Clean a0f55d2:192 tests12.508s; scoped7-Python scanner0 findings/0 omissions; native manual review/build | PASS scoped verification |
| ER12 | Separate acceptance/diff review, source hashes still match, private250-member archive CRC, status linked | PASS closure of this bounded block |

Implementation commits643ed82 (profile/observer); ce03a64 (birth formatting matches
existing receipt without zero padding); a0f55d2 (bounded completion plus offline
protocol review). Final live source a0f55d2d5354e6826ad4106f195f74c0d4f639fd.
All live-profile hashes remain unchanged at documentation closure.

Successful directory: build-ae-hot-loader/scalar-step-6bgtywue.
Controller15858; fixture15868 birth1791645071.416651; server15869.
Actual runtime bindings remain exact Xcode Python3.9.6/LLDB2103.0.34.103;
server executable SHA2566e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9.
macOS26.6.2 build25G83. Header hashes/selected compiler and SDK are in
build-ae-hot-loader/eager-review-a0f55d2/environment.json and toolchain.json.
The successful supervisor, four readback refusals, independent-control/ordering
review, raw packet/server logs, bootstrap/runtime identities and oracle are archived.

## Preserved attempts and limits

- scalar-step-e6ng2v0p at643ed82 and scalar-step-wkighvt8 atce03a64:
  setting readback false, but target exited before any owned window. Debugserver
  returned E96/no such process. No step/readback result; processes absent.
- scalar-step-fb6kbhao default-mode countercontrol atce03a64 in the same
  sandbox failed the same way. Therefore do not attribute this to eager mode.
- scalar-step-d3yof8q0 atce03a64 outside the sandbox:15 edges and four
  restore-before-marker sequences observed, detach PASS and process absence;
  post-detach stdout was empty. Fixture completion remained FAIL_OR_INCOMPLETE,
  exact cause UNKNOWN. This motivated observing exit while connected.
- scalar-step-6bgtywue at a0f55d2 outside the sandbox: complete owned oracle
  and public exit0 PASS. This does not retroactively establish the earlier cause.

The diagnostic report aehl-scalar-step-2026-10-10-161819.ips identifies PID4474,
not a process from this block: NOT_ATTRIBUTED here. All known fixture/controller
and observed server PIDs independently ABSENT. No forced termination performed.

Protocol receipts establish completion of Z1 responses before our stopped
controller marker. They do not certify target-thread BVR/BCR, task-wide template,
new-thread inheritance or absence of software fallback. Explicit service Z0 and
internal debugger memory are present, retained and not disguised as selected-site
fallback. Collector target-data ReadMemory/expressions remain0; the metadata
helper never reads task memory or writes state. Four checkpoints are not proof
for every step or the historical deferred configuration.

The scanner supports7 Python source/test files; the one C++ file is explicitly
unsupported by that scanner, separately compiled and manually reviewed for
identity checks, bounded output/counts, count validation and Mach right release.
The regression result is not a claim that successful Mach output parsing was
executed: all actual task_for_pid attempts refused before that path.

## Primary-source distinction and next step

[LLVM property definition](https://github.com/llvm/llvm-project/blob/main/lldb/source/Target/TargetProperties.td)
motivated the experiment; installed Apple command replies/packets establish the
local observations. LLVM main is not Apple2103 source identity.
[Apple task.defs](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/task.defs)
and [thread_act.defs](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/thread_act.defs)
use task_read_t/thread_read_t for selected-state reads. They do not prove current
port availability or ARM_DEBUG_STATE64 flavor policy. Installed SDK search found
no task_read_for_pid C declaration (only an EndpointSecurity mention and syscall
number); no guessed syscall/dlsym invocation, port-name transfer, root/security
change, server replacement or target injection was attempted.

Next establish a supported observer read-right acquisition or existing installed
server readback route, with exact target thread IDs and task template. If none
exists within current permissions, retain BLOCKED; do not turn protocol OK or
anonymous SetDBGState0 into physical coverage. Adobe observation stays NOT_RUN;
C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN. No push/CI/merge/install/release.

## Private Evidence

/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-eager-a0f55d2.zip
SHA256 `2012a3a11ac40c4f2cea79ea4be10ce999acf686e4026189d2155b35f0450daf`;
731926 bytes,250 members, ZIP CRC PASS. Contains five attempts, final verification,
exact per-commit live sources, offline review/tests and supplied AI advice.
Historical archives remain intact.
