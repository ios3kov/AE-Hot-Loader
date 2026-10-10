# Opt-in Match PRE/POST integration — 2026-10-10

Baseline e0de1fe, research/ordinary-plugin-discovery; Rules11.1.0/source04b6068.
Context Discipline and Production Engineering/native/behavior review applied.
C1 PARTIAL; ordinary late registration BLOCKED; C2 NOT RUN. No private call,
descriptor/registry data read, Apply/render or debugger is added.

## Acceptance and implementation

| ID | Requirement | Result before full candidate build |
|---|---|---|
| SI01 | Preserve plain/leased profiles; opt-in bounded capture only | --snapshot-match requires --leased-match; debugger/resource profiles incompatible |
| SI02 | Two pinned image identities and residency | Episode owns NOLOAD AEGPDriver/FLT, regular attribution anchors, exact UUID/native subtype and copied public header extents |
| SI03 | Validated envelopes and finite range budget | Public readable segments plus current mapping checks;37 ranges/3340 bytes; per-range16384 and snapshot32768 caps |
| SI04 | Same typed captured Match invocation | Existing Once/Invoke unchanged; PRE in begin hook, POST after paired successful end; shared process/birth/episode/thread/key/table/output context |
| SI05 | Binding attribution without private invocation | Slot targets equal held FLT base+f674/fe30; personality equals dlsym through held NOLOAD libc++; dladdr actual provider/symbol recorded |
| SI06 | Retain partial Evidence and refuse unsupported/changed results | Four separate private journals; strict decoder rejects absent/malformed/pairing/bounds/byte/binding/ordering/close failures |
| SI07 | Suites released before leases | SnapshotScope member precedes Suite members; destructor closes leases only after their destruction; no instrumentation lock across SDK |
| SI08 | Owned behavior and exact candidate verification | Focused decoder controls, self-copy ASan/UBSan, metadata/NOLOAD controls, actual observer syntax; full clean-source build pending |
| SI09 | Separate final review and reconcile status | Boundaries below; exact candidate Evidence to be appended after build |

## Source and scope

Episode.hpp copies public headers and manifested code/exception metadata/import
slots through mach_vm_read_overwrite in its own process. Its callable identity
probes are documented dlopen/dlsym/dladdr and VM queries; it never invokes an
Adobe identity anchor, a private reader or a personality function. The third
NOLOAD libc++ lease lets attribution follow an actual re-export rather than
assuming a libc++ implementation address. Capture uses a10-second monotonic
budget, existing main-thread/reentry/project permission predicate and no worker
suspension. Borrowed dladdr text is copied with bounded length; leases span it.

Generated MatchSnapshotConfig.hpp contains fixed file ranges/bytes and digest
bound to pinned image hashes/UUIDs. It contains encoded disk words only in the
separate build manifest; runtime slot expected_hex remains null. Metadata.hpp
now returns readable segment ranges in addition to executable ranges. Original
plain-profile behavior is preserved; fake SDK tests strip snapshot/lease macros.

Decoder receipt.py requires37 complete rows, all three attributed slot samples,
exact same call identity, pre/call/post ordering, file-byte equality, PRE/POST
sample equality, readable mapping coverage and successful close. Equal samples
are UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE. The selected implication only concerns
key703/status0; another first returned key refuses this boundary.

## Checks and known boundaries

Five synthetic journal tests cover positive bounded status, identity/order/claim
corruption, byte/binding/mapping changes, equal wrong bytes/encoded slot samples,
and missing/duplicate/extra fields. They use an independent numeric fixture and
require no Adobe installation or runtime. Six export tests, five existing Match
receipt tests and seven portable startup tests pass. Actual native self-copy
control passes ASan/UBSan copy/change/eight refusals. Owned NOLOAD and public
metadata controls were rerun after the readable-range change. Actual observer
syntax passes native arm64/-Wall/-Wextra/-Werror against SDK25.6_61.

Separate review identified and repaired an initial CI dependency in the new
synthetic tests (they originally read proprietary files), replaced two mapping
queries with one, bounded dladdr strings/journal size, and required exact FLT
path in the decoder. Both Capture and decoder preserve file-word/live-target
separation. The scanner cannot inspect native headers; they receive manual
review and actual compilation instead. No whole-product readiness claim.

These checks do not prove behavior of the newly integrated Episode in AE. Full
observer build, in-host runtime copies, target attribution and cleanup remain
pending. Ordinary personality/unwinder semantics, code/binding continuity and
absence of fabricated/nonlocal completion remain explicit premises. No pointer
mask is used; arm64e/PAC profile is a compile-time refusal.

Necessary entry would be DERIVED and conditional on the pinned CFG/dataflow and
execution premises. Direct entry observation, retention, D/C identity, spanning
owner, writer/member identity and safe late add remain UNKNOWN.

## Finite next action

Build the clean candidate with --leased-match --snapshot-match and exact SDK,
review the generated manifest, test receipts and fresh machine-code Invoke edge.
Only then admit one owned read-only AE episode. If PRE fails, Match is not called;
if POST/closure is incomplete, no necessary-entry receipt is accepted. Do not
replace a refusal with a debugger/private call or reuse historical runtime data.

## Targeted English question

Audit Episode.hpp, SnapshotScope in CalibrationObserver.cpp and receipt.py at
the identified source revision. Find a concrete defect in image-envelope
validation, lease/suite destruction order, same-call PRE/POST pairing or refusal
handling that would invalidate this bounded read-only episode. Distinguish
source/owned-control evidence from AE runtime evidence. Do not request allocator,
kernel, hardware-debug-state or full-unwinder proofs for this entry-only scope.
