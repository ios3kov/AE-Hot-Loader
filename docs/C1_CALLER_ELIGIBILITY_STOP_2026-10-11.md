# C1 — current caller eligibility: finite stop — 2026-10-11

**ACQUISITION_NOT_ADMITTED; STOP before native acquisition.** The supplied
consultation agrees with the current candidate boundary. Direct parenthood binds
an acquisition PID to a child only under an established unreaped-child interval;
it is not debugger authorization. The native preparation at `f471bd3369afe5bf6ab576b4963cd7f193848d59`
remains useful and unchanged. No new build or generic acquisition trial is warranted.

This continuation is read-only source/file review plus checkpoint reconciliation,
using context-discipline and production-engineering scope/review guidance.
Accepted Rules11.1.0 source `04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.
It does not adopt the consultation's proposed authorization/signing scope.

## Fresh evidence

The official [Apple debugging-tool entitlement page](https://developer.apple.com/documentation/BundleResources/Entitlements/com.apple.security.cs.debugger?language=objc)
was checked again. It describes caller entitlement, target Get-task-allow
conditions, and administrator authorization for a non-root debugging app.
It does not establish an automatic grant to our current ad-hoc caller, promise
that acquiring from one's direct child suppresses authorization UI, or make
caller authorization sufficient for every target. Its Xcode setup uses Hardened
Runtime and the Debugging Tool exception. This is API guidance, not an installed
kernel/AE policy proof or a promise that an ad-hoc copy obtains effective privileges.

Read-only signature inspection of the **selected installed AE file**, not a process:

| Field | Result |
|---|---|
| File | `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/MacOS/After Effects` |
| SHA256 | `464ad678ca19ba78478e2989c42f42bea3fd95e51c9180c1556c53c973457df6` |
| Existing v2 file pin | Matches |
| Signature output | Ad-hoc, flags0x2; CodeDirectory20400 |
| Entitlement query | Exit0; no entitlement payload returned |
| Target runtime policy | UNKNOWN; no process launched or queried |

Both command results are retained in
`build-ae-hot-loader/caller-eligibility-review-qstaq82i/target-signature.json`.
An empty file entitlement query does not classify all effective process policies.
No installed-kernel DENIED or universally impossible result is inferred.

**New planning consequence:** adding an entitlement to the caller and accepting
an administrator dialog cannot yet be presented as a demonstrated solution for
this target. The selected AE file also lacks an observed Get-task-allow payload.
The applicability of the documented route to this exact caller/target pair is
still missing. Merely relaxing the no-UI condition would not close that gap.

## Reviewable proposed scope delta — not adopted

If a different authorization scope is later selected, the concrete candidate is:

1. Preserve the current binary, receipt and permanent runtime refusal. Prepare a
   separate caller copy; its prospective entitlement would be
   `com.apple.security.cs.debugger=true`, following a supported signing/Hard-Runtime
   setup. Whether a local ad-hoc identity suffices must be established, not assumed.
2. Establish target eligibility **before** presenting a runtime plan. If the
   route requires changing the AE signature/entitlements, refuse it under the
   current target-preservation boundary. Caller privilege and target eligibility
   require separate evidence.
3. Name the applicable authorization service, interactions, lifetime and refusal/
   deadline behavior. A prospective standard administrator dialog is a scope
   change, not approval already granted by “do.” Do not automate credentials or
   change SIP, taskgated configuration, debugger-access preferences or AE signing.
4. Only after that plan is concrete and authorized, prepare the actual direct-child
   lifecycle/one-shot acquisition adapter. Task identity remains separate from
   target/backend terminal status, final waits and full normal closure.
5. Keep AE launch blocked until those operational gates pass. A potential admin
   authorization is neither a successful acquisition nor an observer admission.

No scope-change approval is requested yet: target applicability and the actual
signing/service route remain unresolved. Do not request permission for a supposed
fix whose prerequisites are unavailable. Reopen only with concrete new eligibility
evidence or an explicit reviewed scope change; no more generic builds, signature
checks or acquisition trials on the unchanged pair.

## Acceptance and separate final review

- **PASS_FILE_ONLY:** selected AE SHA matches the existing pin; two signature/
  entitlement commands returned0; raw outputs retained.
- **PASS_RECONCILIATION:** no direct-child/entitlement/admin-to-permission inference;
  no task-right-to-final-reap substitution; conditional new scope remains a proposal.
- **PASS_PRESERVATION:** candidate source/build/report and eight protected
  controller/profile artifacts unchanged; old preflight still refuses with nine
  blockers. Runtime flags false, v2 unadopted and episode unconsumed.
- New tests/native build/scanner: **NOT_RUN**, checkpoint-only change. AE/debugger,
  task operations, signing/entitlement changes, authorization interaction and
  security changes: **NOT_RUN**. CI/push/merge/release: **NOT_RUN**.

Separate final review added the target-eligibility gate to the proposed plan;
otherwise it would have overstated caller signing/admin authorization as enough.
File metadata is kept distinct from effective runtime policy. C1 PARTIAL/C2 NOT_RUN;
DP07 PARTIAL/DP08 NOT_RUN; direct D/C, generation continuity and startup bridge
remain unchanged. Existing topology and retention STOPs remain.
