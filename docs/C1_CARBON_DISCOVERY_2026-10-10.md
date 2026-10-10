# C1 natural Carbon file operations — 2026-10-10

Baseline: `0c91226d4e2e282ecb789c327d5e584d5c836423`, research branch.
Rules: v11.1.0 / `04b606845e0f73ab28b9807bb45682eae4d6ce34`.
Stage: bounded owned micro-helper / Development; no Adobe execution.

## Requirements and acceptance

| ID | Requirement / acceptance | Check |
| --- | --- | --- |
| ND01 | Preserve previous FSRef counterexample and old collectors | Baseline comparison; existing focused regression |
| ND02 | Fresh own Carbon chain, two distinct byte-identical files, no producer identity calls/logging inside chain | Source review; normal native completion and independent controller fstat |
| ND03 | Observe named natural candidate entry/normal-return, registers only, bounded hardware breakpoint budget | Actual owned LLDB run; source/binary/probe identity and events |
| ND04 | Refuse out-of-order/failed/partial marker chain; preserve unexpected stops | Focused tests and result journal |
| ND05 | Remove breakpoints, detach, verify normal completion/absence; no automatic kill | Supervisor receipt |
| ND06 | Separate limited survey from instruction/dataflow provenance and source identity | Review; source selector remains BLOCKED |

## Decision and limits

The two supplied AI answers are proposals, not runtime evidence. Use a two-pass
route: candidate survey first, identity output only after a concrete natural
target, ABI and output storage have been established. Full instruction-level
coverage is NOT_RUN in this first named-candidate survey. Stack context and the
own marker's stage are candidate attribution only, not continuous Carbon call
edges or proof that the fd belongs to the selected resource.

Explicit breakpoints require hardware mode; no StepOver/StepOut, interposition,
target expressions, calls to getters, or data-memory capture. Debugserver's
internal launch behavior is not independently certified as unpatched.
No FSIORefNum-to-fd equivalence, raw FSRef IPC, path matching or content hash is
admitted as an identity selector. Exact caller-normalized return PC and entry SP
pair a bounded synchronous candidate; unknown/nested/unwound paths refuse.

Named families are a search set, not an exhaustive inventory of hidden syscall
paths. No hits means UNKNOWN within coverage, never proof of absence. Runs for
different families are independent lifetimes and cannot be joined as one trace.
No file identity buffer is read in this stage; full fd generation coverage,
read destination/count/offset lineage and AE admission remain BLOCKED/NOT_RUN.

## Primary references

- [LLVM SBTarget](https://lldb.llvm.org/python_api/lldb.SBTarget.html): symbol/address resolution and breakpoint APIs; installed Apple API help must be checked separately.
- [Apple XNU syscall stubs](https://github.com/apple-oss-distributions/xnu/blob/main/libsyscall/custom/SYS.h): source reference, not identification of the running OS code.
- [Apple stat/fstat](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fstat.2.html): later identity contract; no buffer capture admitted here.

## Results

| Check / exact source | Result and limit |
| --- | --- |
| db5ba50 / PID 75301, own A→B chain | BOUNDED_CANDIDATE_SURVEY_COMPLETE: 17 ground-truth markers, one fstat entry and one normal return; both 1024-byte reads completed |
| fstat location | libsystem_kernel UUID C6A4A4CB-92E6-3BAF-AAE0-E8306259209A, file offset 62080; fd scalar 3, normal C return 0 |
| fstat context | `_resolve_and_stat_path` → XPC bundle resolution → system trace initialization → `os_log_create` → Carbon's daemon-log initialization; auxiliary candidate, NOT an admitted resource identity |
| db5ba50 lifecycle | Hardware breakpoints removed, detach PASS, independent process absence PASS, owned normal completion PASS |
| acb87f9 / fgetattrlist profile / PID 75452 | UNKNOWN: no probe/API events, timeout; detach PASS but process absence BLOCKED. No inference about fgetattrlist's presence or absence |
| Owned PID 75452 sampling | One-second stack remained in dyld's startup open, before own Carbon invocation. Cause UNKNOWN; no target data/payload captured |
| f5ce11d fixes | Handle already-stopped synchronous Launch, initialize even an empty candidate inventory only once, preserve pre-action stop and failed closure receipts |
| f5ce11d candidate | Compiled; actual corrected LLDB rerun NOT_RUN pending closure of the prior owned process |
| Focused checks | Five new marker refusal tests and ten unchanged FSRef initializer tests PASS; these are NOT a corrected observer runtime test |
| Old collectors | Byte-identical to 0c91226; historical counterexample and receipts unchanged |
| Scoped scanner | Three supported files, one C++ unsupported, zero omissions/findings. C++ reviewed and compiled separately; no readiness inference |

Initial eafe80a default-sandbox launch failed before observations; a subsequent
authorized own run rejected an incompatible `-K false` option for address
breakpoints. Both raw attempts retained; neither establishes file-API absence.
db5ba50 corrected that option. The later acb87f9 timeout is a different problem,
not a repetition of a successful file survey. PID 75452 remained live after the
old supervisor raised its absence failure; f5ce11d now persists that failure.
The cause of the startup wait remains UNKNOWN; the synchronous-stop fix is a
candidate to verify, not a demonstrated crash/hang fix.

## Independent final review and handoff

The one observed successful fstat is rejected as a source anchor: it can belong
to logging initialization. No stat buffer, fd identity, open generation or
resource-bound read lineage was captured. No source-selected status is emitted.
Explicit hardware breakpoint metadata does not certify debugserver internals.
The patched observer's actual runtime, natural fgetattrlist/getattrlist/read/
pread coverage and four-order identity matrix remain NOT_RUN.

Private receipts: `private-evidence-2026-10-10/AEHL-carbon-discovery-f5ce11d`
in the parent task workspace. Contains both AI inputs, all four owned attempts,
the one-second sample, original journals/binaries and scoped scanner. Pending
disposition: user authorization to terminate only PID 75452; no automatic kill.

Next: establish prior owned process absence, build a fresh clean profile, verify
the corrected initial-stop path, then survey fgetattrlist and pread. Only after
a useful natural target may the second pass define ABI/output extent and
continuous descriptor/read lineage. Do not join independent survey runs into
one proven lifetime, and do not launch AE on this evidence.

Product status unchanged: C1 PARTIAL, private append BLOCKED, C2 NOT_RUN.

## Continuation: launch-stop repair

PID 75452 was independently absent before the continuation; no termination or
signal was issued. `closure-authorized.json` supersedes its pending disposition,
without changing its historical failed absence check.

A fresh clean `369d1d8` fgetattrlist A→B run (`d7fee133da6c46eabce4fc457d575451`,
owned PID 78302) failed before any probe/API event. Launch reported stopped, but
thread inventory was incomplete; LLDB exited with signal 11 during its own
`ThreadList::WillResume` / private resume path. This is a debugger incident,
not a Carbon or AE result. Exact cause remains UNKNOWN. Independent subsequent
absence of the helper and debugger was confirmed; detach and normal completion
were NOT_PROVEN. Original crash output is preserved.

Correction under ND04/ND05: require explicit StopAtEntry and a process-owned
public stop event; validate isolated exec/SIGSTOP metadata before the first
continue. Never inspect frames based on Launch's state alone. If a verified
stop epoch is unavailable, preserve the debugger/result without attempting
breakpoint removal or detach. Existing generic collectors remain unchanged.
Twenty-seven focused marker, event, stop-metadata and cleanup tests PASS. Actual
corrected launch and natural fgetattrlist survey remain NOT_RUN until fresh clean
source is built and observed. No automatic retry or kill; no AE execution.
