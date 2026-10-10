# C1 — One captured typed Match call, 2026-10-10

## Result

Implemented a finite public-SDK call receipt for the first Match requested by
the ordinary registry-observation traversal. One typed slot value is captured,
recorded and invoked once through the same local value. The new owned binary
has a verified indirect call consuming this captured value. **AE NOT RUN**:
this is preparation and offline verification, not a newly captured live receipt.

Source baseline3ca6e93; implementation commit
`3424d5131c387c4f303974923e633c56719fc9ff`, research/ordinary-plugin-discovery.
Rules11.1.0/04b606845e0f73ab28b9807bb45682eae4d6ce34 remain adopted. Relevant
context-discipline and production-engineering workflow/native/scanner guidance
applied. C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN. No install, AE
launch, private call, process-memory read, push, merge or release.

## Acceptance and checks

| ID | Requirement | Result |
| --- | --- | --- |
| RM01 | Capture one typed Match value and invoke it, no subsequent slot reload | PASS source and exact own-binary instruction review |
| RM02 | Finite begin/return receipt with same key/call/output storage and bounded valid output | IMPLEMENTED; live receipt NOT RUN |
| RM03 | Detect nested own Idle during episode, refuse clean classification; retain suite | IMPLEMENTED guard/lease scope; host reentry behavior NOT RUN |
| RM04 | Verify changed caller against real pinned SDK | PASS offline builder, syntax and native controls |
| RM05 | Review supported loaded metadata and avoid unsupported lifetime assumptions | PASS installed-header review; loaded UUID/continuity intentionally UNKNOWN |
| RM06 | Separate review, preserve exact artifact and outstanding claims | PASS scoped checks below; no live reader/lifetime promotion |

## Changes and pairing semantics

`CalibrationObserver.cpp` records at most one lookup per Backend in
registry_observation mode. The selection is the **first** Match in the genuine
NameProjection::Observe Next traversal, not necessarily our calibration effect.
Other traversal calls retain their previous behavior. No extra enumeration or
extra lookup is added to obtain this receipt. Existing opt-in trace behavior
remains separate; the current artifact has trace_identity=false.

`RecordedMatch.hpp::Once` captures its typed function argument, passes that
captured value to Begin, calls Invoke with the captured value and only then
calls End. Invoke is noinline with tail calls disabled so the owned binary has
a visible indirect-call/return edge. It has no access to the suite table.
The suite lease remains owned by Backend throughout.

`lookup-begin` is explicitly CALL_INTENT, not a callee-entry observation.
`lookup-end` records RETURN, API error, reentry status and output validity.
Both contain build/PID/birth, episode/call/thread, suite/version, opaque key,
declared Next provenance, capacity and caller-owned output address. Begin
includes the captured function's full representation bytes. A failure/exception
before End remains incomplete and is never repaired by a retry: the one-shot
flag is consumed before logging. Save failure refuses the operation/episode.

After a failed API call the output is not interpreted. A successful result uses
bounded strnlen and requires a nonempty NUL-terminated name within capacity.
End records a refusal-compatible invalid result before throwing if output or
reentry is invalid. No logging mutex spans the SDK call. The new guard detects
reentry of **our Idle callback**, not all host callbacks or private dispatch.

The key_origin field describes this caller's source route; no independent
per-Next call journal is manufactured. A future run must pair these receipts
with its same-run traversal/snapshot provenance, not reuse historical key796.
The existing supervisor has not been extended to certify these new records;
their strict decoding/reconciliation remains a subsequent finite task.

## Exact compiled call site

Build ID
`3424d5131c387c4f303974923e633c56719fc9ff:7200606e039b4a2c9d4b32aa2b850c8d`.
Offline output:
`build-ae-hot-loader/startup-calibration-7200606e039b4a2c9d4b32aa2b850c8d`.
Observer SHA256
`be333e01684b0e89882bdef931ee3a5c7f0f3b747fd424afa5d6f4e1cf9c7d6f`,
arm64 UUID `d9608e72-8af2-37c5-ac42-1a2820f263d3` (own file, not loaded AE image).

Selected Once body saves captured function at SP+18. At130c4 it passes that
value in x1 to Begin; at130cc it passes the same local in x0 to Invoke at **13490** (not a host address). The argument is stored at FP−8 and
loaded into x8 at134a8. **134b4: blr x8**, raw bytes `00013fd6`, then134c0 ret.
The helper's receiver is a function value, never the suite table. These are
preferred VM addresses of the exact owned file, not AE runtime stop receipts.

## Loaded metadata decision

Installed Xcode SDK `mach-o/dyld.h`, `mach-o/loader.h`, `dlfcn.h` hashes are saved
in `recorded-match-checks/sdk-headers.json`. Public dyld declarations provide
add/remove callbacks and their header/slide arguments. The remove callback is
specified after terminators and before unmapping. Image enumeration is described
as not thread safe; dladdr is thread safe but supplies no residency lease.
No public corresponding callback unregister is declared in the selected header.

No resident callback/state lifetime contract is established for this diagnostic
AEGP. Therefore no persistent dyld callback is registered and no returned header
is dereferenced for UUID/segments. On the native arm64 non-ptrauth profile,
`lookup-provider` describes the captured pointer with the existing dladdr helper;
metadata ownership remains NOT_ACQUIRED. With ptrauth_calls enabled this added
episode does not normalize or attribute the function address: UNKNOWN_PAC is
recorded; the original typed pointer is still invoked. That ABI is NOT TESTED.
No guessed mask, stripped-value invocation or authentication claim is added.

Loaded UUID, executable ranges, mapping generation/continuity and mapped-code
integrity remain UNKNOWN. This is a deliberate metadata boundary, not failure
of the typed local call implementation. dladdr path/base alone is not upgraded.

## Actual verification and final review

- Full clean-source offline builder passed: marker adapter/oracle,3 inert cases,
 13 backend cases,21 async-frame controls,14 request refusals/5 acquisition cases,
 5 clock scenarios, and the new recorded_match native test; Adobe_calls=0.
- New test under ASan/UBSan replaces the source slot during Begin and verifies
 the original captured callback alone executes; Begin refusal prevents invocation;
 nonzero callee status reaches End without reinterpretation as success.
- Exact SDK syntax check passed with Wall/Wextra/Werror.
- Python startup_calibration7 tests and startup_live26 tests passed.
- Scoped scanner exit0, no findings: selected Python builder inventoried; three
 native files are unsupported scanner types and are covered by native compile,
 tests and manual review instead. No runtime-safety claim.
- File-only disassembly plus independent Mach-O raw-byte check verified the
 selected blr and ret; callsite-verification.json pins the binary.
- Separate final review retains CALL_INTENT vs callee entry, failure output bounds,
 own Idle reentry scope, typed-pointer vs attribution, source vs runtime, and
 metadata snapshot vs mapping continuity. No cleanup of historical evidence.

The first builder attempt supplied an abbreviated commit and was refused before
building; retry used the exact full commit and passed. Source/artifact identity
was not weakened. Product source now changed, so prior live enumeration is history
only. Live SDK invocation and new journal parsing remain NOT RUN; no downstream
FLT execution, spanning owner, usable descriptor or publication identity proof.

Next: add the strict bounded decoder and refusal controls for these specific
begin/end/provider records, then prepare one debugger-free same-run lookup
observation under the existing owned-session prerequisites. UUID collection needs
a separately justified metadata-access lifetime; persistent callbacks are not
automatically admitted. Do not repeat enumeration alone or reopen allocator proof.

Private evidence archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-recorded-match-3424d51.zip`; SHA256 `801ae6ee3e2ef5482a25baed618a9e932b845c172811bd6e3977dcf4496cceb9`.
Six preserved files plus digest manifest; CRC and all member digests PASS.
