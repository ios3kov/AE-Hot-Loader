# Bounded provider lease — 2026-10-10

Stage C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.
Baseline fa3510fb2ae608f8f9d37a70da3d07928826eb2d, research/ordinary-plugin-discovery.
Risk Critical for native residency/metadata; Development gate, no release/push.

## Acceptance and tasks

| ID | Required observable result | Current evidence/status |
|---|---|---|
| LP01 | Exact pinned provider has a concrete regular, non-resolver, non-reexport anchor | PASS FILE_ONLY: arm64 export trie flags0, GPMain_AEGPDriver +0x7fcc |
| LP02 | Missing/unloaded images refuse; lease spans initial-handle release; final close balances | PASS OWNED: two fresh retention processes and two absent controls |
| LP03 | Installed headers, OS/compiler and source identity preserved | PASS: db71501d786662a38f6e20e4cf837dc6b39a364e candidate manifest and header hashes |
| LP04 | Bounded metadata parsing; UUID, segment/range arithmetic and malformed refusal | PASS FILE_ONLY under ASan/UBSan, five malformed controls |
| LP05 | Acquire NOLOAD/FIRST handle, validate anchor/base, copy readable public metadata | PASS AE: validated NOLOAD anchor + loaded UUID/range receipt |
| LP06 | Genuine returned key and captured typed Match execute inside validated lease | PASS AE: key703 → captured Match → CINEMA 4D Effect; 31 Python tests PASS |
| LP07 | Suite releases precede final module close; close receipt and unchanged project | PASS: suite-before-lease ordering, close_error0; empty project revision1; ordinary quit verified |
| LP08 | Separate final review, evidence preservation, status reconciliation | PASS: compiled-call review, independent decoder,7 VALIDATOR_REPLAY refusals,92-file archive hashes |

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

## Actual AE result and reconciliation

Implementation a0f46e367c6da7b469b749cc877d38ded7632162 had a fake-SDK build
refusal before installation: a second flag filter restored the leased flag into
the fake backend test. Fixed by db71501d786662a38f6e20e4cf837dc6b39a364e.
The failed run c179dc264d62483ea44482283c339f33 is preserved and not admitted.

Selected candidate source: db71501d786662a38f6e20e4cf837dc6b39a364e.
Run: 5f4fb4be6e7a4e8da935a21d2d23a6f3.
Manifest SHA256: c958648ee06167da0ce691f91f1136152b49a0750f1f2dc86ff97f8d52ded71d.
Observer SHA256: 2e988ea4b0b695a19a8ef57bd2ee5453884abf431a3602611c1b804864de4ea3.
Owned PID74605, birth1791663905159542, exact host executable/ready verified.
macOS26.6.2 build25G83, native arm64; SDK25.6_61.
Actual own Invoke entry+0x13ac8, saved typed pointer → BLR x8 at+0x13aec,
then normal return. File disassembly, not a debugger observation of callee entry.

Lease acquired at monotonic441701550ms; released at441704643ms (3093ms).
Anchor address6079217612, image base6079184896, offset+0x7fcc.
Loaded UUID a1e61d11-11e0-31e5-80fc-1a594c5d1f31.
Copied/validated4920 public metadata bytes; declared executable interval
[6079184896,6079922176). Runtime CPU type is checked as arm64; CPU subtype
is not journaled and must not be presented as an observed field.

Next(NONE) returned key703. Recorded typed Match address6079456596,
provider offset+0x42554, actual call interval441701559–441701561ms,
error0, no observed own Idle reentry, result `CINEMA 4D Effect`.
Status LEASED_LOCAL_MATCH_COMPLETED. Separate own-marker samples key796,
count787, blank revision1; never join these to key703's descriptor.

Module close returned0 after acquired suite destruction; native cleanup PASS.
Normal quit: fresh PID/birth/executable + native blank-project result + visual
empty Project/Composition/Render Queue review; Command-Q, no signals or discard.
Independent process absence and exact own-bundle hashes passed. Unique own
installation moved to live/retired-installation; other plugin entries unchanged.
The runner's original MANUAL CLOSE REQUIRED record is preserved; supplemental
normal-quit-retirement.json establishes authorized later completion.

## Evidence and final review

Candidate folder: build-ae-hot-loader/startup-calibration-5f4fb4be6e7a4e8da935a21d2d23a6f3.
- manifest.json, preflight.json, recorded-invoke-file.txt.
- control/lease-begin/end, lookup-key/begin/end/provider, suite, names0–2, result.
- independent-lease-receipt.json; lease-replay-controls.json (7 synthetic mutations
  of copied actual records, not actual failure executions).
- final-review.json; live/normal-quit-retirement.json; exact retired own bundles.
- Build's leased_provider manifest locates source/header/file/native fixture evidence.
- Scoped Python scanner exit0/zero findings; unsupported native sources separately
  compiled and reviewed.31 Python tests and exact built-in native controls passed.
- Parser ASan/UBSan covers file-buffer parsing, not Adobe or kernel internals.

Private archive:
/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-provider-lease-db71501.zip
SHA256 bbc5055eac5c470e3a55ae63b9dce91d3a4c3fff66e4f017867c6082a6677d5b.
92 preserved members plus SHA256 manifest; CRC/all member hashes PASS.
Contains private activation data; no upload/publication performed.

LP01–LP08 are reconciled for this bounded experiment. This establishes module
residency under the supported normal-loader contract during this new episode,
not historical continuity, arbitrary remapping exclusion, service/descriptor
lifetime, or a completed startup writer→registry witness. Downstream FLT
execution remains UNKNOWN; private registration, Apply/render and C2 NOT RUN.

Next: use the validated loaded provider/captured-call anchors to select the
smallest admitted observation of actual Match→FLT reader execution. Do not repeat
an enumeration-only run or restart allocator/kernel detours. A second module
lease/UUID record alone cannot prove that its function executed.

