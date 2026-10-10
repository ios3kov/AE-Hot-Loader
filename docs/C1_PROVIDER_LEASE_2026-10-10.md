# Bounded provider lease — 2026-10-10

Stage C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.
Baseline fa3510fb2ae608f8f9d37a70da3d07928826eb2d, research/ordinary-plugin-discovery.
Risk Critical for native residency/metadata; Development gate, no release/push.

## Acceptance and tasks

| ID | Required observable result | Current evidence/status |
|---|---|---|
| LP01 | Exact pinned provider has a concrete regular, non-resolver, non-reexport anchor | PASS FILE_ONLY: arm64 export trie flags0, GPMain_AEGPDriver +0x7fcc |
| LP02 | Missing/unloaded images refuse; lease spans initial-handle release; final close balances | PASS OWNED: two fresh retention processes and two absent controls |
| LP03 | Installed headers, OS/compiler and source identity preserved | Owned collector manifest; exact candidate build pending |
| LP04 | Bounded metadata parsing; UUID, segment/range arithmetic and malformed refusal | PASS FILE_ONLY under ASan/UBSan, five malformed controls |
| LP05 | Acquire NOLOAD/FIRST handle, validate anchor/base, copy readable public metadata | New separately flagged observer; AE NOT RUN yet |
| LP06 | Genuine returned key and captured typed Match execute inside validated lease | Decoder updated; 5 decoder +26 controller tests PASS; AE NOT RUN yet |
| LP07 | Suite releases precede final module close; close receipt and unchanged project | C++ member ordering reviewed; AE NOT RUN yet |
| LP08 | Separate final review, evidence preservation, status reconciliation | Pending actual build/run review |

## Implemented scope

`--leased-match` is opt-in and incompatible with debugger/route-discriminator modes.
The controller rechecks pinned AEGPDriver file identity before installing the owned
candidate. An absolute configured path is used, never a stale dladdr pathname.
ProviderScope is declared before the acquired suites and destroyed after them.
It acquires RTLD_NOLOAD|RTLD_LAZY|RTLD_LOCAL|RTLD_FIRST, resolves the verified
GPMain_AEGPDriver export without invoking it, attributes its base/offset, then
queries the current readable self mapping before copying only 4920 public header
bytes. Exact arm64 header57/4888, UUID and executable __TEXT extent737280 must agree.
The typed Match local is separately attributed to the leased base/range.
The existing three read-only samples remain; no Apply/render/private call.
The finite lease spans the backend scope, including these samples; it is not
limited to the one Match instruction. Own Idle reentry guard is not a global
host reentry exclusion. PAC/arm64e execution is not admitted by this profile.

Normal loader semantics plus no arbitrary external remapping are premises of
residency. VM query checks current accessibility; it is not a universal atomic
mapping guarantee. Segment protections are declarations, not current executable
page measurements or code-integrity evidence. A module lease is not descriptor
ownership or host-service validity. Balancing dlclose may allow terminators.
No persistent dyld callbacks, NODELETE, fallback load, or private handle reads.

## Sources and bounds

Apple archived dlopen(3) documents ref-counted NOLOAD handles and FIRST lookup:
https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/dlopen.3.html
Apple dlsym(3) documents address lookup and names without Mach-O underscore:
https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/dlsym.3.html
Installed SDK dlfcn.h/mach-o headers are pinned in the collector. Archived docs
are interface evidence, not installed dyld implementation matching.

The selected public key is not necessarily our marker's key; never join the
first lookup to the own marker merely because both occur in one run. Loaded
AEGPDriver UUID does not prove downstream FLT execution, descriptor identity,
writer publication continuity, or hot registration.

## Next checkpoint

Build exact clean candidate, review actual compiled call and metadata access,
then one owned empty-project observation if process inventory is clear. Preserve
all failure receipts; a missing lease-end must refuse, never be inferred.
