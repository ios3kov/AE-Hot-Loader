# C1 — separate signed caller preparation — 2026-10-11

Baseline `9aca9b9c4d17b57525f4978c9e3259e66151b7f0`, research branch; accepted
Rules11.1.0 source `04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.
C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

## Authorized change and observable acceptance

The user's “делай” following the recommendation to permit standard system
authorization adopts that **interaction allowance for the applicable future
acquisition path**. It authorizes this separate caller preparation. It does not
alter AE/security configuration or admit an AE launch, acquisition, attach or
capture before the remaining technical prerequisites. No repeated approval for
that same standard-dialog scope is needed. Credentials remain entered by the
user in the genuine system UI; no automated password handling is implemented.

1. Preserve the original inert caller, six sources, receipts/reports, eight
   operational artifacts and historical eligibility/service decisions.
2. Prepare fresh local caller copies with ad-hoc signing, Hardened Runtime and
   exactly one debugger entitlement. No identity/keychain/provisioning/security
   configuration mutation, installation or AE signing.
3. Validate requested vs embedded entitlement dictionary, strict signature and
   actual self-task query. A missing and a false control must differ from true.
4. Preserve immutable native refusal and reject PID/launch/authorization/live
   arguments; environment flags must not enable access.
5. Describe the direct acquisition interaction/error boundary without treating a
   self entitlement, caller-side authorization grant or compilation as AE access.
6. Separately review spec and native quality, link actual artifacts/checks and
   preserve independent identity, termination, final-wait and normal closure gates.

## Primary signing basis

[Apple distribution-signing guidance](https://developer.apple.com/documentation/xcode/creating-distribution-signed-code-for-the-mac/)
classifies Hardened Runtime entitlements among those macOS permits without a
provisioning profile. [Apple Hardened Runtime guidance](https://developer.apple.com/documentation/xcode/configuring-the-hardened-runtime)
lists Debugging Tool as a runtime exception and recommends the narrowest set.
The debugger entitlement page gives the caller/target/administrator context.
These justify preparing the entitlement claim; they do not promise an acquisition
grant for this ad-hoc identity. Local ad-hoc signing is preparation, not a
distribution signature or a privileged Apple-tool identity.

[SecTaskCreateFromSelf](https://developer.apple.com/documentation/security/sectaskcreatefromself(_:))
creates the current task's object; [SecTaskCopyValueForEntitlement](https://developer.apple.com/documentation/security/sectaskcopyvalueforentitlement(_:_:_:))
returns one task entitlement and distinguishes absent value from error. The new
CLI uses only those public self APIs. Copy/Create objects and returned CFError
have single owners; all branches release them. No public SecTask code-sign status
query marked unavailable on macOS is used.

## Prepared caller and actual acquisition route

`debugger_caller_preparation.cpp` adds only `--self-entitlement` to a separate
entrypoint. `--describe` verifies the existing immutable native gate; no task API
is called. `debugger_caller.entitlements` contains only
`com.apple.security.cs.debugger=true`. The build script produces fresh unsigned-
entitlement, false and true controls; it never overwrites the original candidate.

The permitted future route is **direct acquisition with possible system
authorization**, not AuthorizationCopyRights preflight-to-taskgated continuity.
That no-dialog continuity requirement is retired for this interactive variant;
the historical strict no-dialog STOP still applies to its original scope.

| Event | Required disposition |
| --- | --- |
| Self entitlement true | Signing input observed; eligibility UNKNOWN; no target operation |
| Future applicable task_for_pid returns success/right | Separate child-binding corroboration and owned-reference accounting required |
| Future task_for_pid returns failure | Retire one-shot attempt; no retry or root/policy fallback; reason UNKNOWN unless independently evidenced |
| User cancels system authorization | Refuse acquisition; do not manufacture a distinct cancellation code from a generic kern_return_t |
| Call fails with nonnull right/output or outcome ambiguous | Reference/accounting UNKNOWN; no presumed grant, no automatic replay |
| Prompt or acquisition overruns immutable deadline | Block subsequent operations; a local timeout is not proof that a service operation was canceled or returned |
| Successful acquisition | Does not admit attach/capture or replace terminal status/final reap |

The existing task-control core already retires failure/ambiguity and keeps
reference cleanup separate. No new Authorization Services call is inserted: its
OSStatus cancellation code must not be substituted for task_for_pid's Mach return.
Actual dialog cancellation, delay and backend closure remain runtime requirements.

## Verification and review

Final artifact:
`build-ae-hot-loader/debugger-caller-l000u7py/aehl-debugger-caller-preparation`.
SHA256 `8dc97277a59943b9b8cf1592f64902380082b663b72e9089292eb95fdecb8124`;
arm64 UUID `3B11CEB4-2C20-4DEA-AD54-5AACC360CCAA`.
Apple clang21.0.0/clang2100.3.34.2; C++17/O0/g/Wall/Wextra/Wpedantic/Werror,
selected MacOSX.sdk; Security/CoreFoundation plus existing C++/system dependencies.
Signature CodeDirectory20500, flags0x10002 (ad-hoc/runtime), no certificate/profile
or keychain access. Full commands, source/header hashes and variant receipts in
that directory; committed companion review binds the files and embeds the build
receipt. Earlier build `debugger-caller-xptap8s8` retained as superseded preparation.

- **PASS_BUILD_SIGNING:** fresh copies compiled, signed and strictly verified;
  the positive copy has exactly one Boolean debugger entitlement.
- **PASS_RUNTIME_SELF_ENTITLEMENT:** final owned helper PID94718 returned
  BOOLEAN_TRUE/error0; missing control returned ABSENT/error0, false control
  BOOLEAN_FALSE/error0. These are self-task observations, not an AE access grant.
- **PASS_REFUSAL:** ten invalid/live CLI cases across the signed true/false copies;
  both env-enable attempts leave the immutable gate/refusal unchanged.
- **PASS_SIGNING_SCOPE_TESTS:** six tests, including integer1/string true/extra
  capability rejection; source plist has the exact requested Boolean scope.
- **PASS_SCOPED_SCANNER:** code profile completed on two Python files, no findings,
  no omissions. Native C++ and entitlement file unsupported by this scanner;
  their actual source/plist/manual review and signing controls supply separate
  evidence. Scanner does not certify native code or target permission.
- **PASS_PRESERVATION:** original candidate, all21 previously retained artifact
  pins and four service-source snapshots preserved; existing preflight still
  refuses with nine blockers. No existing live adapter/profile changed.

### Spec review

All six preparation criteria covered. Standard interaction allowance is now
accepted for its future applicable path, not a no-dialog cache guarantee.
Acquisition eligibility remains **UNKNOWN**; acquisition, dialog/cancellation,
AE/debugger, attach, capture, target/backend terminal status and final reap are
**NOT_RUN**. Runtime flags remain false; profile v2 unadopted; AE episode unconsumed.
No direct D/C, C→D ownership, generation continuity or startup bridge follows.

### Native quality review

Reviewed both new native functions and CFResource constructor/destructor/accessor;
public SDK declarations and no-thread/no-callback execution. Create/Copy/error
references are released once on all branches; the static entitlement name is
borrowed. CF type is checked before Boolean access; null and error remain distinct.
CFIndex→long and pid_t→int use selected arm64 SDK representations; no size/buffer
arithmetic, external strings or foreign pointers are consumed. Owned gate remains
before every dormant Mach operation. Sanitizers **NOT_RUN** on the system-API self
probe; prior unchanged core sanitizer evidence is historical, not a new probe PASS.

Review caught Python's Boolean/integer equality alias: the initial dictionary
comparison accepted integer1 as True. Fixed by exact Boolean type/value checks,
added the independent negative cases and rebuilt/reverified fresh artifacts.
The builder uses structured argv, new isolated outputs, timeout and retained
return codes; no shell, privileged fallback, target or credential argument.

## Concrete next block

Prepare a separate direct-child acquisition lifecycle before any AE episode:
exclusive spawning/wait owner, selected child identity through acquisition,
immutable deadline with a concrete pending-dialog disposition, and owned-reference
closure. The direct acquisition may use the already-authorized standard system
dialog; cancellation/error must retire rather than retry. Actual caller/target
policy acceptance is still not established by the self query. Original topology,
retention and independent final-reap gates remain applicable to later debugging.

Focused question for Astra:

Our separate arm64 helper is locally ad-hoc signed with Hardened Runtime and only
cs.debugger=true. Strict verification passes; SecTaskCreateFromSelf plus
SecTaskCopyValueForEntitlement returns Boolean true, with absent/false controls.
Standard system authorization is now permitted; no AuthorizationCopyRights
preflight-to-taskgated guarantee is required. What is the smallest supported
direct-child task_for_pid lifecycle that handles a potentially blocking system
dialog without retry, preserves child-generation binding, and accounts for a
right returned after an immutable deadline? Distinguish cancellation from a
generic Mach failure; identify one concrete pending-call/cleanup mechanism or STOP.
Do not change AE signing/security, assume self entitlement grants AE access, or
use another unchanged generic acquisition trial.
