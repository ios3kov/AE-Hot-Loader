# C1 — adopted conditional scope and retained native-call adapter

Baseline `f894a59`, research branch; Rules11.1.0/source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained. User accepted the clarified
recommendation with **«действуй по твоей рекомендации»**: prepare one conditional
terminal reader experiment using A01. This adopts a labelled assumption, not an
observed host property, another acquisition trial or permission to launch AE now.
The earlier finite gate finding remains valid. No repeated gate or kernel pass.

## Adoption and scope

**A01:** for one exclusively owned disposable AE episode, assume the original
child remains the same process image/task from before acquisition/corroboration
through its exact terminal child wait. Every eventual capture/cessation conclusion
must carry this assumption. PID/birth/path/gate observations do not prove it.
Detected loss/contradiction still retires the episode and forbids guessing cleanup.

Preparation may proceed under A01. Actual operation authority, exclusive original
child wait, private contribution retention, routing, other-thread/patch/cache
effects, message provenance, ancestry and receiver/resource closure remain separate
mandatory gates. No production-readiness or startup-writer identity claim changes.

The next bounded implementation fills the concrete raw-call seam: a separate
`RetainedTerminalOperations`, exclusively held by `TerminalSessionOwner`, and a
private prepared Mach provider. The old acquisition-only veneer and NativeTaskControl
are preserved. No launcher, IPC receiver, patcher or admitted provider is added.

## Requirements and checks

| ID | Observable acceptance |
|---|---|
| RA01 | Record A01 as user-adopted, one-episode/preparation-only; no executable admission flag reads the document |
| RA02 | Raw acquisition and PID outputs initialized in retained adapter storage; reserve one acquisition for the original PID on a worker; ambiguous/error/nonzero anomalies never guessed Owned |
| RA03 | Explicit successful contribution passes to the owner without deallocation; no second reference is created; actual acquisition join precedes lifecycle disposal |
| RA04 | Same-worker one-shot PID corroboration; one borrowed termination attempt; no raw-call overlap or name substitution |
| RA05 | Disposal only on lifecycle thread, for the recorded known contribution, once; cleanup independent of acquisition expiry/revocation; failures/ambiguity never retried |
| RA06 | Integrate adapter into actual-thread owner tests: pending termination does not block exact wait, but contribution release waits for actual join and conditional cessation |
| RA07 | Compile exact Mach signatures against selected SDK; private real provider permanently unadmitted; inert provider test invokes no native target operation |
| RA08 | Preserve all current owner/gate/old-provider pins and preflight; sanitizer checks, scoped scanner and separate final review |

The raw-call provider contract ends output access when its call returns. The
adapter/owner must remain alive while any call is pending. The adapter stores
identity/classification for the **one returned contribution**; it owns no extra
Mach user reference. Higher-level joins, episode/interval and post-mutation
cessation gates are `TerminalSessionOwner` responsibilities. No exposed name,
clock timeout or source-level policy label discharges those gates.

## Sources and ABI boundary

Use the installed SDK's `mach_traps.h` for task_for_pid/pid_for_task, `task.h`
for task_terminate and `mach_port.h` for mach_port_deallocate. C++ compile-time
type checks compare each exact function pointer and port/result representation.
The build receipt pins the selected SDK settings and five directly relevant Mach headers; it does not pin the whole transitive SDK/compiler runtime. No new Adobe API is used.

Primary public context: [Apple task_terminate](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/task_terminate.html)
describes task-directed termination, while [port deallocation](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_port_deallocate.html)
describes release of a local user reference. These are API context, not matched
kernel/service permission or bounded-return evidence. Fresh entitlement-page
retrieval was unavailable to the web reader; eligibility is not upgraded by this
pass. Native provider returns false for acquisition/termination admission.

## Verification and remaining work

**RA01–RA08 PASS within the preparation/injected scope.** Retained build receipt:
`build-ae-hot-loader/retained-terminal-m_vzob2t/build-receipt.json`.

- 18 distinct scenarios in plain, ASan+UBSan and TSan: **54 PASS executions**;
  all runtime diagnostics empty. Several scenarios contain multiple negative variants.
- 34 unchanged owner scenarios PASS in the adjacent plain regression. The earlier
  owner sanitizer receipts remain historical; this pass does not relabel them.
- Exact selected arm64 SDK API type/constant assertions compile. SDK settings,
  five relevant headers, compiler and binaries pinned. Linked Mach imports are
  recorded, not evidence that their calls executed.
- 105 protected current source/evidence pins and the older owner source snapshot
  verify unchanged. Original executable preflight still refuses with the same nine
  blockers. Its older debugserver profile is preserved, not reused as a Mach gate.
- Scoped scanner exits 0/no findings in supported text scope: **only two files**
  scanned; three C++/header files unsupported. C++ acceptance comes from separate
  source review, compiled injected behavior and sanitizers, not that scanner.
- Native acquisition/termination/disposal, actual child wait, Mach receive/send,
  routing, target-memory/register operations and AE launch **NOT_RUN**.

### Separate final review

Reviewed the actual candidate header, private provider, test harness and build
script after successful tests, against RA01–RA08. Checked reservation before
raw effects, retained initialized output storage, exclusive contribution transfer,
actor/name/overlap gates, no retry on uncertainty, admission revocation cleanup,
actual owner joins, and independence of terminal wait from a pending termination.
No additional adapter defect identified within the declared contracts.

The first plain run exposed a **test harness defect**: its success cleanup helper
had not retired capture before asking the unchanged owner to release. Corrected
that helper and the disposal-failure setup; the fresh three-configuration run and
regression then passed. Failed evidence remains at
`build-ae-hot-loader/retained-terminal-peb_v37v/commands.json`.

Residual boundaries deliberately remain open:
- Raw-call output access must end on return/exception; thread-safe admission
  queries must be prompt and non-reentrant. No cancellation or bounded return promised.
- `TerminalSessionOwner` enforces actual joins/interval/cessation. Calling the
  adapter directly does not enforce that outer lifecycle. Tests use such access
  only for explicit actor/name/busy refusal checks.
- Fabricated UNKNOWN test records may die after their threads join. No test
  demonstrates indefinite retention of a real unknown right; the persistent
  native driver is still absent.
- Private native acquisition/termination provider returns literal false, with
  no configuration switch. The A01 document is checked only by the offline build;
  no executable observes it as runtime permission.
- Same-task association/A01 values in tests are injected, not measured. No rights
  admission, allocation generation, C→D binding or startup-writer bridge is established.

C1/DP07 **PARTIAL**, C2/DP08 **NOT_RUN**, `AE_allowed=false`.
No live authorization consumed.

Next concrete component after this adapter: retained receiver/envelope ownership
and actual joins, with separately reviewed native receive/error disposition.
Then the exact durable original-child driver/caller and remaining arming/capture
gates. No full Mach observer can be connected on the strength of adapter mocks,
A01, an older released task right or a repeated generic fixture.
