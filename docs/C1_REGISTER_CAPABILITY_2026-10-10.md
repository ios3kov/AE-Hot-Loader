# C1 — advertised registers and self task-read capability — 2026-10-10

## Scope and acceptance

Baseline clean b45a9aa, branch research/ordinary-plugin-discovery; adopted Rules
11.1.0 at04b606845e0f73ab28b9807bb45682eae4d6ce34 (helper/native diagnostics,
Development gate). Production-engineering and context-discipline applied with
behavior-testing and native-code-review references. User authorized the largest
useful bounded block and a compact English consultation question.
C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN. No AE launch/install, target
expression, private host call, security change, push, CI, merge or release.

Acceptance: preserve baseline; inspect existing metadata; make one bounded
advertised-register query on the exact owned debugserver; pair actual remote
requests/responses; test self acquisition of the publicly declared TASK_READ_PORT
and successful/count-checked thread/template reads; verify cleanup; refresh the
file-only writer candidates; test refusals; independently review actual receipts;
preserve exact source/Evidence and reconcile the next action. These are separate
criteria, not evidence of AE registry publication.

## Task / check / Evidence reconciliation

| Task | Observable check and Evidence | Result |
| --- | --- | --- |
| RC01 baseline/rules | Clean b45a9aa; existing status/rules/branch retained | PASS scoped continuation |
| RC02 prior metadata | Earlier preserved remote log contains no qRegisterInfo requests | PASS inspection; absence of debug registers could not be inferred |
| RC03 implementation | Optional eager standalone survey, exact source binding; historical modes retained | PASS source review / execution |
| RC04 actual metadata | scalar-step-1t9j_k6e, source515054d: qRegisterInfo0 through qRegisterInfoa4; E45 at a4 | PASS complete advertised list:164 entries /165 requests |
| RC05 independent pairing | metadata-review.json matches every CLI response to ordered remote packet pair | PASS; no BVR/BCR/MDSCR names advertised |
| RC06 complete control | Four visits/15 edges, both branches/atomic41→42, five Continue operations; exit0/oracle and absence | PASS owned control; physical armed-state readback still BLOCKED |
| RC07 self right | self-task-read-dqj1ofta at2d0dc68 and8ourqw0i at30f82f4: TASK_READ_PORT return0, audit return0/count8 | PASS SELF_ONLY; no right transferred |
| RC08 self state/cleanup | task template and one identified thread each return0/count130; all BVR/BCR0; Mach/VM releases succeed; process absent | PASS unarmed self queries only |
| RC09 writer candidate refresh | module-scalar-sites-3p04mzhi at30f82f4:25 fixed sites /3 exact images | PASS_FILE_BYTES_ONLY; live admission BLOCKED |
| RC10 refusals/regression | Metadata malformed/error/bounds/duplicate/mismatch/missing-pair tests; owned native unexpected argument returns2 | PASS; full scoped regression196 tests14.714s |
| RC11 scanner/final review | register-review-qg1qvs6r:10 Python files, zero findings/omissions; C++ separately arm64 Werror compiled and ownership/ABI reviewed | PASS scoped checks; no whole-product readiness claim |
| RC12 preservation/status | Exact per-commit sources, raw packets, receipts, reviews, failed build, archive CRC and linked status | PASS bounded block closure |

## Exact observations and limits

Actual Apple LLDB2103.0.34.103 and debugserver executable SHA256
6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9.
Metadata groups: General Purpose Registers, Floating Point Registers, Exception
State Registers. The result excludes the attempted advertised-register route on
this connection; it does not prove that every server implementation lacks a
separate route. No guessed p register IDs, g-as-debug-bank inference or value
reads were attempted. E45 is both observed locally and the end response in
[LLVM RNBRemote](https://github.com/llvm/llvm-project/blob/main/lldb/tools/debugserver/source/RNBRemote.cpp).
LLVM main is not source identity for installed Apple2103.

Scalar controller20017, fixture20022 birth1791646233.827315, server20023.
Independent eager review still finds four protocol restore-before-marker
sequences. Its observer task_for_pid calls still refuse with5. Protocol Z1/OK
is not physical all-thread/template proof. No DefaultEventHandler records observed
in the selected log scope. Current collector/runtime source hashes still match
the515054d receipt after later independent-review/self-helper changes.

Self probe uses installed MacOSX27.0.sdk declarations and C++17/native arm64
-Wall/-Wextra/-Werror. OS26.6.2/build25G83. PID20108 and20436 completed, plus
controller/fixture/server independently ABSENT at final review. Header/source
hashes, compiler command, exact binary SHA and complete numeric return/count
results are in self receipts. The first515054d build failed because an assumed
`task_audit_token_data_t` was not declared; corrected to installed `audit_token_t`.
That failed build launched no probe and is preserved as a development error.

A self read port allows the observed self queries. It has not been transferred
through IPC, used by an observer against an armed target, or obtained inside AE.
The zero self BVR/BCR arrays do not validate breakpoint restoration, task-wide
inheritance, closed thread census or fallback prevention. Audit values are recorded
as defined data; array positions are not used as ad-hoc identity accessors.

The survey has256-request and12-second between-command limits, output bounds and
unchanged process/stop checks. HandleCommand can block internally: this is not
an individually timed remote-call guarantee. The existing65-second supervisor
preserves an unproven owner rather than force terminating it. Both actual runs
completed normally. The self process has an outer10-second run deadline.

## Next experiment: resolve the capability boundary, then the writer bridge

Do not build a full general IPC launcher merely because self acquisition works.
A fixture-only transfer could establish observer access to that cooperative
fixture, but cannot by itself establish access to AE. It changes the launch
contract to a gated child plus attachment and requires fresh refusal/lifecycle
verification before reusing the instruction-window claims.

A concrete alternative worth assessing is **cooperation from our existing owned
startup AEGP**, without target injection or calls into stopped frames: acquire its
host's self read port in a legitimate SDK callback and transfer a real Mach send
right to the controller. This is a HYPOTHESIS, not an admitted implementation.
Current code entry/idle hooks exist in CalibrationObserver.cpp and the discovery
probes. Their ordering relative to ordinary scan/publication is UNKNOWN. An idle
hook occurring after publication cannot retroactively admit earlier stops.
No bootstrap shared service, raw port-number IPC, root/security bypass, private
host call or source mutation to create an anchor is proposed.

Before implementation, decide whether an existing supported callback is early
enough and how to bind the received capability to kernel audit identity, exact
PID/birth, controller nonce and normal cleanup. If not established, keep the live
profile BLOCKED and retain the file-only candidate packet as preparation.

Once transport admission is met, use short observation windows rather than all25
sites simultaneously:

1. PLUG+0xceb8: retain admitted scalar x19 (routine), x0 (queried PluginImpl),
   x24/x23 (interface/owner). Observe the two executed edges through+0xcec0.
   The zero/store operations prove only those observed transfers; register
   equality is not independent provider identity or an allocation generation.
2. FLT+0x5e278: observe both null/non-null ownership paths through+0x5e294,
   including actual atomic old value where executed and FCSpec argument x0.
   Require same-process, identified-thread, invocation and normal-return pairing.
3. Add allocation-return/constructor/owner-transfer sites in separate bounded
   windows to establish object generations and links. Address reuse, free,
   unwind or unobserved mutation invalidates the join. File-only sites are not
   permission for unowned object-field reads.
4. Seek natural late entry resolution at PLUG+0x10bd0/+0x10bd4 or ASL+0x24674/
   +0x24678 as an independent anchor. Shared entry table/cache bypass remain
   competing branches; no forced resolve. Late E cannot fill a missing earlier
   edge merely by matching an address.
5. Extend the established graph through SetRoutineDescH → ordinary AddEffect/
   writer → actual acquired Effect Suite lookup for a known startup effect.
   Identify enumeration, match name and ApplyEffect by genuine suite slots on
   main thread. Mismatching objects may indicate an index/copy/adapter rather
   than disproving FLT. A startup bridge would still not prove late-call safety.

Separate remaining append gates: confirmed host load entry/context, actual render
read set and dependency lifetime, main-thread reentrancy, commit/partial-failure
rollback. Unregister of a committed record is outside append-only acceptance.

## Private Evidence

`/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-register-30f82f4.zip`
SHA256 `50b0c2f0fdab79e98bb784e7035564b22f49e57763343697db0a682a7142d009`;
486469 bytes,151 members, ZIP CRC PASS. Contains exact per-commit sources,
three self build/run attempts, scalar run and reviews, both site packets,
regression/scanner/final review and supplied rendezvous advice. This checkpoint
is committed separately after archive creation. Historical archives unchanged.
C1 PARTIAL; ordinary append BLOCKED; C2 NOT_RUN. No AE operation or publication.
