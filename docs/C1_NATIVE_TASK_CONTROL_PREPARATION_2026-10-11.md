# C1 — native task-control preparation — 2026-10-11

## Result and scope

**PASS_PREPARATION_CHECKS; ACQUISITION_NOT_ADMITTED.** A separate C++17 supervisor
core, guarded Mach adapter, preparation executable and reproducible build/check
script now exist. This advances the [task-control contract](C1_TASK_CONTROL_CONTRACT_2026-10-11.md)
from design to compiled, offline-verified implementation. It is **not a working
AE launcher**: native spawn, acquisition admission and final-wait integration are
absent. No acquired task right, direct D/C observation or writer bridge was obtained.

Baseline `de0223667e58eb328374b1cd4eda3c809331c52e`, clean research branch;
Rules11.1.0 `04b606845e0f73ab28b9807bb45682eae4d6ce34`. User's “do” authorized
preparation/build/signature inspection/refusal checks without AE. Critical
prospective ownership/security mechanism, Development delivery. Production-engineering
behavior/native review and context-discipline applied to this bounded scope.

AE/debugger/process-fixture launch, native task-right acquisition/query/termination/
deallocation, attach, install, security/entitlement mutation, CI and publication:
**NOT_RUN**. Own inert executable and injected-operations test executables were run.
The linker supplied its ordinary local ad-hoc signature; no signing command changed it.
The approved disposable AE episode remains unconsumed. Existing controller/preflight/
profiles stay byte-identical; `AE_allowed=false`, `runtime_allowed=false`, v2 not adopted.
C1 PARTIAL/C2 NOT_RUN; DP07 PARTIAL/DP08 NOT_RUN.

## Actual implementation

- [Supervisor core](../experiments/ordinary_discovery/TaskControlSupervisor.hpp):
  one thread owns commands; acquisition, exceptional termination and local-reference
  disposal are separately reserved before effects. Task-reference state is distinct
  from BSD wait authority; the prospective attach boundary revokes wait authority.
  No API restores it by PID, task-name equality or a topology label.
- [Native adapter](../experiments/ordinary_discovery/NativeTaskControl.cpp), with
  [declarations](../experiments/ordinary_discovery/NativeTaskControl.hpp): exact local
  SDK prototypes for `task_for_pid`, `pid_for_task`, `task_terminate` and
  `mach_port_deallocate`. Its immutable admission flag is false; **each method itself
  refuses before its syscall**, as well as the core refusing before invoking it.
- [Preparation entry point](../experiments/ordinary_discovery/task_control_supervisor.cpp):
  only `--describe` is accepted. It exercises the native core's unadmitted guard without
  a child, clock call or task operation. PID, launch, terminate and additional/live
  arguments are refused. Environment variables cannot enable the native route.
- [Native tests](../tests/task_control_supervisor.cpp): 26 tests use injected API
  outcomes and continuous-tick clocks, including reentry, another thread, wrong PID,
  scope/admission loss, interrupted effects, stale-name replay and expired deadlines.
- [Build/check script](../experiments/ordinary_discovery/build_task_control_supervisor.py):
  fresh output directory, source/header hashes, strict native build, CLI checks,
  read-only signature/UUID/import inspection and ASan/UBSan checks. It does not run
  an acquisition trial or change entitlements.

One reference can remain **Owned** after identity/permission/deadline loss; command
retirement does not erase it. An uncertain acquisition/disposal remains **Unknown**.
There is no destructor replay or PID signal fallback. A returned termination success
is only that API outcome; no terminal status, absence, final reap or complete episode
success is inferred from it. Dropping a local reference need not terminate the task.

## Artifact identity and rights boundary

Retained final build:
`build-ae-hot-loader/task-control-preparation-_gg6sw4v/aehl-task-control-preparation`.

| Property | Inspected result |
|---|---|
| Architecture | Mach-O arm64 |
| UUID | `74D68F6C-3D1F-4C9D-8EA8-D1AE6B434B26` |
| SHA256 | `9c34e8a977501f61c47a4a94995b4a71cdbee65739711e5058c70a899eb72b77` |
| Compiler | Apple clang21.0.0, clang-2100.3.34.2; target arm64-apple-darwin25.6.0 |
| Build | C++17, arm64, O0/debug, Wall/Wextra/Wpedantic/Werror; selected local SDK |
| Signature | Ad-hoc/linker-signed; flags `0x20002`; strict verification returns0 |
| Entitlement query | Successful `codesign -d --entitlements -`; no entitlement payload returned |
| Dependencies | libc++ and libSystem; no LLDB framework |

Source, four installed API-header hashes, commands, binary/test hashes and full
signature output are retained in the build receipt and committed
[machine review](research/native_task_control_preparation_review.json).
Earlier intermediate builds are retained as earlier source versions, not final evidence.

**Eligibility remains UNKNOWN.** No debugger entitlement was provisioned and no
authorization dialog was invoked. The signature metadata does not prove permission
to acquire an AE control right, establish effective future target policy, or borrow
debugserver privileges. The prior contract's primary-source entitlement/API context
remains applicable; no new installed-kernel eligibility proof is claimed.

## Requirements and acceptance reconciliation

| Contract | This block | Remaining operational requirement |
|---|---|---|
| TC01 | Actual binary/source/header/signature pins prepared | Acquisition eligibility and permitted service/authorization scope |
| TC02 | Core rejects missing child/identity premises | Real direct spawn; exclusive unreaped interval; SIGCHLD/reapers/exec accounted |
| TC03 | One-shot native API adapter and binding checks compiled | Same-run successful right and corroboration under intact interval |
| TC04 | Independent authorities, attach revocation and no PID fallback tested | Applicable real task-reference continuity |
| TC05 | Single reserved termination attempt and scope refusal tested | Actual usable right and still-owned disposable episode |
| TC06 | No outcome is promoted to terminal/reap evidence | Independent target/backend status, final waits and every resource closure |
| TC07 | Explicit one-shot reference retirement/disposal tested | Actual user-reference lifetime and durable operational cleanup |
| TC08 | Existing failure/admission/normal-completion criteria preserved | Whole launcher/capture/quit integration and runtime validation |

Binding flags are trusted **adapter inputs**, not a direct-child proof. `pid_for_task`
corroboration alone cannot repair a missing acquisition interval. Inspection methods
are owner-thread only; operations/clock must outlive the session. The fixed deadline
uses continuous ticks, with no renewal after expiry or rollback. It prevents new
commands; it does not cancel a blocking syscall. No live phase-budget conversion,
IPC, crash recovery, backend lifecycle or completed child-reaping implementation
was added. These limits must survive any later integration.

## Verification and separate final review

- **PASS:** 26 native injected-operations tests; same 26 under ASan/UBSan. These
  check exercised core paths, not kernel permission, Mach-right leaks or AE behavior.
- **PASS:** five CLI refusal cases, guarded description and environment non-enablement;
  strict signature check; final source hashes unchanged through build/checks.
- **PASS:** 32 existing controller tests plus five selected preparation regressions.
  Existing process-launch test deliberately excluded; selected pipe tests do not spawn.
- **PASS:** eight protected files byte-identical; actual old preflight still refuses
  with the same nine blockers and unconsumed approval.
- **PASS_PYTHON_SCOPE_ONLY:** scanner exit0 for the new build script. Five native
  files are unsupported by that scanner; they were manually reviewed and exercised
  by native tests/sanitizers. Initial whole-repository scan was **INCOMPLETE**, due
  to retained oversized/generated research material and budget limits; it is not a
  product readiness result. No historical files were deleted to make it pass.

Separate quality review found and corrected three concrete refusal gaps before
final verification: acquisition could continue corroboration after scope loss;
expired time could appear valid after a reset; adapter admission loss during a
call could permit a later query. The affected final tests cover these cases.

Final spec review confirms: independent module only, no old controller/profile
adaptation, no generic rights trial, no grant inferred from ad-hoc signing, no
task-termination-to-reap substitution. Native review covers bounded fixed storage,
integer/name widths, explicit reference disposition, owner affinity/reentry,
exception ambiguity and tick units. Actual Mach execution/ownership and host
integration remain **BLOCKED/NOT_RUN**, not covered by model results.

## Finite next boundary

The caller artifact gap is closed **only as preparation**. Stop before native
acquisition until a concrete unchanged-security eligibility/service route and
direct-child lifecycle adapter are established. Final-reap/normal-closure obligations
also remain open; do not recover them from task identity or dead-name observations.
Do not reopen broad kernel retention analysis or repeat the historical observer query.
Existing `STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY` and
`STOP_NO_NEW_SPANNING_RETENTION_EDGE` remain in force.

Focused consultation, if needed:

> Our standalone arm64 supervisor is linker-ad-hoc signed, flags0x20002, with no
> entitlement payload. Is there a documented noninteractive task_for_pid route to
> its own direct child without changing AE or system security? Separate caller
> eligibility from child identity and final reap. Cite primary Apple sources; if
> UNKNOWN, name one concrete missing eligibility artifact, not another generic trial.
