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

## Verified continuation results

The event-gated observer completed three independent A→B surveys on clean
`0e9104d0400ba21e7c5c2342b3b92d21e6ce9c52` and a fresh B→A pread survey on
`093774fc7976b8c3e4a741b5f468e8bef2c08052`. Initial isolated SIGSTOP metadata,
17 ordered ground-truth markers, breakpoint removal, detach, owned normal
completion, independent process absence and debugger exit 0 were confirmed in
all four. This verifies these bounded launches, not universal debugger safety
or the exact cause of the previous LLDB crash.

| Run / own PID | Natural observations | Interpretation |
| --- | --- | --- |
| bd0cb3227d50463a96db8112ded11184 / 79419 / fgetattrlist AB | One entry and normal return 0; two resolved locations | `rootless_check_trusted_internal` → XPC bundle/log initialization. Auxiliary candidate; not admitted as resource identity |
| 8ddbd31531e04e05a90197f247f0a81f / 79569 / pread AB | Two entries, each fd 3, request 1024, offset 0, return 1024 | Stack context `BasicRead` → `PBReadForkSync` → `FSReadFork`; concrete read candidate in each own invocation |
| 5e86b6055f694d7fad63ff0b8d27ff95 / 79658 / getattrlist AB | Ten entries/returns 0; two entries specifically during FSOpenFork | `getattrlist_retry` → `GetVolFSAttributes` → `FSMount::_getattrs/getattrs` → `GetFSRefAttributes` → `PBOpenForkSync` → `FSOpenFork`; concrete pathname-metadata candidate |
| 1e1049fada034b84b3fb6916819f474f / 79880 / pread BA | Two entries, same request/offset/return as AB | Reverse producer order repeats the read candidate. No file identity classification or four-order identity matrix claimed |

Target libsystem_kernel UUID: `C6A4A4CB-92E6-3BAF-AAE0-E8306259209A`;
pread file offset 9800, getattrlist offset 5684, fgetattrlist offset 18060.
Raw loaded addresses, scalar arguments, normalized continuation/SP and image
identities are retained privately. No metadata buffers, FSRef, pathname or
payload were read by the debugger; target calls remain zero. Named entrypoints
and stack context do not prove instruction-level lineage. Independent runs
cannot establish a shared descriptor generation.

An attempted reuse with a relative profile was refused before debugger launch;
a second attempt refused overwrite of its controller reference journal. Both
attempt logs remain preserved. Review found references were opened before
profile admission; `093774f` now admits the profile and family/order first.
The refusal regression verifies no controller open or debugger start. The fresh
BA runtime exercises this corrected path.

### Final acceptance review

- ND01 PASS: old startup/FSRef collectors byte-identical to `0c91226`;
  ten unchanged initializer tests PASS alongside the new tests.
- ND02 PASS for these own lifetimes: distinct byte-identical controller objects
  held open; both Carbon reads complete; source contains no extra identity calls.
- ND03 PASS only for bounded named entry/paired-return capture. Exact executed
  edges, file identity, fd generations and metadata output remain UNKNOWN.
- ND04 PASS within the selected refusal checks: 38 focused tests, no skips;
  preserved the real debugger crash and refused two pre-launch attempts.
- ND05 PASS for the four completed surveys. Historical failed detach/absence
  receipts are not relabelled; their subsequent independent absence is separate.
- ND06 PASS: no source-selector admission, no merged cross-run lifetime, no AE
  or late-registration claim. CI for this local block remains NOT_RUN.

Next experiment: in one fresh own lifetime, trace the selected FSOpenFork
metadata/open path into the specific pread descriptor. First establish whether
it comes from local open, descriptor duplication/transfer, or a preexisting
slot. Then admit only documented requested metadata fields with proven output
storage. A pathname result alone leaves open-binding/TOCTOU unresolved; repeated
fd 3 alone proves no identity. No extra fstat in producer and no raw FSRef IPC.

A focused research-only question about these alternatives was submitted in the
existing OpenCode session at the user's authorization; its reply is advisory,
not evidence or permission to execute its suggestions. User also authorizes
application buttons within this development; unrelated projects, destructive
operations, security settings and publication remain outside this block.

Private continuation evidence: parent workspace
`private-evidence-2026-10-10/AEHL-carbon-continuation-093774f`.
C1 remains PARTIAL; private append BLOCKED; C2 and AE execution NOT_RUN.

### OpenCode answer reconciliation

The existing research session returned an analysis-only answer. Adopt the narrow
next question: locate the executed definition of `pread.w0` in the actual
`BasicRead` implementation, identify its scalar storage/writer, then observe
that writer and the read forward in one fresh lifetime. Do not expand the named
metadata survey indefinitely or read an entire `FileRecord` from its name.

Three hypotheses remain open: local open; duplication/IPC materialization;
preexisting descriptor at the chosen window. The Apple XNU
[fileport manual](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/fileport_makeport.2)
was independently read: fileport_makefd can create a descriptor from a received
Mach fileport. This makes it a legitimate alternative search target, not proof
that the selected Carbon branch uses it. Published main is not an identity pin
for the installed OS. A wrapper result can describe the same underlying
acquisition; do not count XPC plus nested fileport returns twice.

Observation window starts before CFURLGetFSRef and includes the selected
FSOpenFork/FSReadFork/FSCloseFork. No filtering by fd 3; process-wide
close/replacement coverage is needed before accepting descriptor lifetime.
No acquisition hits with incomplete coverage means ORIGIN_UNRESOLVED, not
PREEXISTING. A pathname metadata result, stack, ordinal or same fd number alone
never admits file identity. Origin and file identity remain separate gates.

Scoped scanner: seven supported files, one unsupported C++ file, no omissions
or findings. C++ compile/source and actual owned results are separate evidence.
Continuation source commits and report are local; push/CI NOT_RUN in this block.

## Priority update: module/provider first

The later [module binding block](C1_MODULE_BINDING_2026-10-10.md) prioritizes a
load-independent provider or retrospective scalar provenance graph. This supersedes
fd-origin as the immediate next experiment, not its evidence or unresolved identity
gates. All ND observations above retain their original source and limits.
