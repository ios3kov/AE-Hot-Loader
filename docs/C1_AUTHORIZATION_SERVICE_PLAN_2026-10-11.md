# C1 — caller signing and authorization service plan — 2026-10-11

**Preparation complete; ACQUISITION_NOT_ADMITTED.** This bounded source/file pass
starts from `f0aac1332cdc1abad3b5494391abe6382f2e7517`. It changes neither the inert
native candidate nor the operational profile. Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` remains accepted. Context-discipline and
production-engineering scope, evidence and final-review guidance applied.

Acceptance: identify actual documented service/rights; distinguish target from
caller eligibility; specify signing/authorization alternatives without a speculative
grant; preserve artifacts and refusal; stop before an ungrounded runtime trial.

## New evidence and correction

1. [Apple staff, Processor Trace thread791270](https://developer.apple.com/forums/thread/791270):
   a Developer Tools Engineer's September2025 response says macOS26.1 permits
   tracing ad-hoc/unsigned processes, bringing it into line with debugging policy.
   The January2026 discussion reports a version discrepancy and suggests checking
   26.1 or26.3 beta. This is useful policy context, **not** a task_for_pid contract
   for our caller, installed25G83 or AE. The target's empty entitlement query does
   not establish denial or a need to re-sign AE. The earlier stop correctly left
   applicability open; any interpretation of that query as a mandatory target
   entitlement gate is withdrawn.
2. Installed `/usr/share/man/man8/taskgated.8` names `system.privilege.taskport`
   for callers with `com.apple.security.cs.debugger`; preliminary kernel checks
   precede the daemon's decision. `SecTaskAccess` is deprecated since10.14.
   The installed manual is evidence of documented roles, **not** a matched code
   proof of the entire service or an effective authorization grant.
3. [Apple AuthorizationCopyRights](https://developer.apple.com/documentation/security/authorizationcopyrights(_:_:_:_:_:)?language=objc)
   and the selected SDK's `Security.framework/Headers/Authorization.h` document
   failure with `errAuthorizationInteractionNotAllowed` when interaction is
   needed but not enabled. The header also warns that PreAuthorize may return
   success with a right marked `kAuthorizationFlagCanNotPreAuthorize`: that right
   is not currently authorized. Therefore preauthorization success alone is not
   a safe acquisition gate. No Authorization Services function was called.

Installed taskgated-helper documentation prohibits direct invocation. Installed
DevToolsSecurity documentation describes policy changes for **Apple-signed** tools;
it does not supply our separate caller with those privileges. Neither helper nor
policy-changing tool is an alternative proposed by this plan. Local file hashes,
paths and narrow findings are retained in the companion review.

## Concrete alternatives — design only

| Alternative | Preparation and acceptance | Current disposition |
| --- | --- | --- |
| Exact unchanged pair; strictly noninteractive | Requires already-applicable caller privilege and a documented service grant covering this target, without a new dialog | STOP; that contract is missing |
| Separate caller, standard debugging entitlement | Preserve original binary; prepare a separate non-sandboxed caller with only `com.apple.security.cs.debugger=true`, using a supported signing setup; retain effective entitlement/signing evidence and exact new identity | Candidate, not signed; ad-hoc effectiveness for this caller is UNKNOWN |
| Separately authorized standard system dialog | Same caller/target eligibility requirements; expose genuine system interaction, cancellation and refusal; never automate credentials | Candidate, not requested or performed; not a guaranteed remedy |
| Target re-signing, root fallback, changing SIP/taskgated/developer policies | Alters preserved target/security scope or bypasses unresolved prerequisites | Excluded from this plan |

The debugger entitlement page describes the Xcode Hardened Runtime/Debugging Tool
setup and possible administrator interaction for non-root callers. The forum's
ad-hoc **target** signing guidance does not prove our ad-hoc **caller** debugger
entitlement effective. No signing identity/certificate requirement is invented;
the applicable signing context must be established before constructing that copy.

## Finite service protocol to review before implementation

1. Fix the separate caller identity and evidence of effective debugger eligibility.
   Keep the selected AE file unchanged; no entitlement absence-to-denial inference.
2. If a no-dialog authorization preflight is applicable, use one explicit named
   right, no PartialRights, no PreAuthorize shortcut and no InteractionAllowed.
   Accept only the actual returned authorized right and success; any denial,
   interaction-required result, missing right or ambiguity refuses acquisition.
   This is a proposed caller-side check, **not an implemented or approved grant**.
3. Establish how that exact caller's authorization applies to the subsequent
   taskgated decision. An AuthorizationRef is not an input to task_for_pid; an
   unrelated successful rights request cannot prove shared session/cache applicability
   or suppress a later dialog. No such handoff/session contract was found here.
4. For a dialog-enabled variant, obtain authorization for the concrete interaction
   after the plan is technically applicable. Cancellation, error, deadline expiry
   or scope loss permanently refuses the attempt. No automatic interactive retry
   after a no-dialog refusal. Authorizing one operation does not authorize AE launch.
5. Preserve the supervisor's separate direct-child identity, one-shot acquisition,
   task-reference cleanup and independent terminal/final-wait requirements. Neither
   service authorization nor successful task acquisition closes those obligations.

**STOP this evidence pass.** There is no documented exact caller-to-taskgated
authorization continuity or caller-signing eligibility witness. Do not implement
an authorization helper, request an admin password, sign binaries, call task_for_pid,
or launch AE merely to replace these premises with a generic trial. A concrete
applicable caller/service contract is the reopening artifact; broad kernel expansion
and another unchanged acquisition test are not follow-ups to this block.

## Focused consultation question

For macOS26.6.2/25G83, we have a non-sandboxed arm64 supervisor (linker-ad-hoc,
no entitlements) and an unchanged ad-hoc AE target (no CS_RUNTIME or observed
get-task-allow payload). Installed taskgated(8) maps cs.debugger to
system.privilege.taskport. Apple staff thread791270 describes ad-hoc target support
as matching debugging policy. Is there a primary-source-supported caller-only
signing and authorization route for this pair? In particular, does a no-interaction
AuthorizationCopyRights grant of that right apply to taskgated's later task_for_pid
decision, or can the latter independently prompt/deny? Distinguish target policy,
effective caller entitlement and session continuity. Supply one applicable contract
or state STOP; no target/security changes or generic acquisition trial.

## Separate final review and verification

**PASS_SOURCE_REVIEW:** service right and no-dialog API boundary identified;
ad-hoc target/caller distinction and PreAuthorize caveat preserved. Eligibility,
session continuity and an interaction-free task_for_pid remain **UNKNOWN**.
**PASS_PRESERVATION:** six native sources, original executable/receipts/report,
eight protected artifacts and prior checkpoint unchanged; existing preflight still
refuses with nine blockers. Machine review retains those comparisons.

Final review explicitly rejected two tempting substitutions: Processor Trace
policy as exact task_for_pid eligibility, and successful preauthorization as a
grant carried into taskgated. No executable behavior changed; build/tests/scanner,
signing, authorization calls/dialog, task calls, AE/debugger, CI/push/merge/release
are **NOT_RUN**. Runtime flags false; profile v2 unadopted; approval unconsumed.
C1/DP07 PARTIAL, C2/DP08 NOT_RUN. Direct reader D/C, generation continuity and
startup-writer bridge remain unresolved; prior topology/retention STOPs preserved.
