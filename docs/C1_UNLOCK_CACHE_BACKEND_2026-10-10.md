# C1 — installed cache unlock backend, 2026-10-10

Bounded continuation of NP01–NP14 in
[C1_NULL_PRESERVATION_2026-10-10.md](C1_NULL_PRESERVATION_2026-10-10.md).
Baseline 3840a97b5758d47349a8d67946159eb2745a3813;
research/ordinary-plugin-discovery; adopted rules 11.1.0 remain pinned.
Scope: original system files and owned synthetic decoding files. No inferior,
AE launch, target-process read, private invocation, security change or install.

## Acceptance and completed steps

| ID | Requirement / observable check | Result |
|---|---|---|
| UC01 | Identify installed OS and cache source | PASS: macOS 26.6.2 / 25G83, arm64e cache |
| UC02 | Establish parent/subcache membership from bounded header tables | PASS: all 12 subcache table entries match file UUIDs |
| UC03 | Find libc++ by original cache image table, not basename inference | PASS: exact install name at VA18040f000 |
| UC04 | Parse original Mach-O architecture, ID and UUID | PASS: arm64e, /usr/lib/libc++.1.dylib, f0fd393c-15bc-3c75-a19d-897f7b225c78 |
| UC05 | Pin actual code-bearing cache and parent | PASS: streaming SHA256, receipt below |
| UC06 | Locate recursive_timed_mutex::unlock provider candidate | PASS for installed-image export/tool binding; live AE import binding NOT RUN |
| UC07 | Capture complete bounded backend body and normal CFG | PASS: 120 bytes at 180436bec–180436c64 |
| UC08 | Separate incoming x19, receiver, local unique_lock and writes | PASS: direct footprint below; transitive noninterference UNKNOWN |
| UC09 | Resolve three direct BL targets independently | PASS: mutex::lock, unique_lock::unlock, notify_one targets match cache bytes |
| UC10 | Capture their bodies plus mutex::unlock | PASS: four additional windows, 41 instruction words |
| UC11 | Independently decode all five windows from original bytes | PASS: 71 words, owned file targets, no inferior |
| UC12 | Assess pthread capture provenance before accepting closure | PASS rejection: standalone universal file is not proven cached import target |
| UC13 | Final helper scanner and source pin checks | PASS: two-file scanner zero findings; FLT/dvacore unchanged |
| UC14 | Reconcile scope and remaining acceptance | Complete bounded file analysis; full preservation UNKNOWN; host NOT RUN |

## Original source binding

Parent cache UUID f2e86c53-6052-388b-ba71-5a0c9b569413, SHA256
7a024959c8c14d46e2964f975f2256b3f9efc2da950a31067d26ac7ac16498d4.
Code-bearing dyld_shared_cache_arm64e.01 UUID
bdc47927-6d80-3260-8906-0737385fd4b8, SHA256
2130d36b0a4a034cec46d44b9205e08d5bceca280509f90defe3d0ac3891496e.
The parent names this UUID and suffix; its image table names libc++; the original
image header supplies LC_UUID and LC_ID_DYLIB. The backend is at .01 file offset
3861484. Reads use cache mapping VA/file-offset ranges, not printed section VAs.

Native dyld_info resolves libc++ despite absence of a standalone dylib file.
That output can use the tool's own mapped cache; it is not represented as a
pure on-disk export-trie decode. Original file header and code-byte corroboration
are separate evidence. Export offset27bec plus original base18040f000 gives
180436bec. No claim that a particular AE process bound this image.

Cache table layouts use [Apple's public dyld cache header](https://raw.githubusercontent.com/apple-oss-distributions/dyld/main/include/mach-o/dyld_cache_format.h).
The source is a format reference, not a substitute for the installed bytes.
Parent entries use the suffix-bearing 56-byte layout and matched file UUIDs;
all reads are bounded. Whole-cache extraction was unnecessary.

## Direct footprint and register roles

FLT FindFilterPtr writes zero output at4f40, then calls dvacore Unlock at4f50.
The earlier pinned wrapper writes receiver+80, optionally receiver+a0, then
passes unchanged x0 to its libc++ import stub. Its runtime binding is not observed.

Installed libc++ candidate body at180436bec:

- Allocates its own 0x30-byte frame and saves incoming x19 at SP+18.
- At180436c00 assigns x19=x0: x19 now names the mutex, not lookup output O.
- Constructs local unique_lock at SP with held flag SP+8.
- Calls mutex::lock, then decrements receiver+70 at180436c1c.
- On zero, clears receiver+78, unlocks local unique_lock, and notifies
  condition_variable at receiver+40.
- Otherwise, or if local held flag remains set, invokes pthread_mutex_unlock.
- Restores incoming x19 at180436c50 and returns at180436c58.
- Two later clang_call_terminate calls belong to exceptional exits, not the
  ordinary return; no executed exception or landing-pad transfer is claimed.

Direct writes are own frame plus receiver+70/+78. There is no direct dereference
of the incoming O-valued x19. Saving a pointer on the stack is not a write through
that pointer, and restoring it does not by itself preserve its pointee.
Disjointness from C still requires valid receiver/storage separation and valid
stack-frame assumptions; these are conditional, not runtime-proven here.

The nearest callees narrow the unresolved frontier:
mutex::lock invokes pthread_mutex_lock and throws on nonzero result;
mutex::unlock invokes pthread_mutex_unlock; notify_one invokes
pthread_cond_signal; unique_lock::unlock writes its own held flag after
mutex::unlock and has an invalid-held-state error path. Backend-generated
unique_lock uses its own frame. Pthread implementation, error machinery,
authenticated import target resolution, prior alias escape and concurrent
writers remain outside this footprint proof.

A wakeup can allow another thread to run. Direct body disjointness does not
establish the absence of an earlier escaped pointer to O or C. No noexcept,
callee-saved-register, race-free-C++ or generic LLVM-source shortcut is used.

## Verification, defects corrected and final review

cache_reader.py maps five bounded windows to original .01 bytes, records hashes
and independently sign-extends direct BL immediates. verify_decode.py creates
owned synthetic Mach-O containers and runs LLDB file targets with no dependents.
The containers are decoding tools, not original Apple images. All 71 displayed
instruction words equal the extracted original bytes.

Initial multi-window container generation overwrote its header for a function
at a page boundary. It failed; moving that payload into a second page corrected
it and the affected full check passed. The scanner rejected reuse of an existing
report filename; scanner-final.json is the fresh successful report. These
preparation failures do not count as PASS checks.

Separate final review checked actual receiver roles, both normal branches,
flag clearing, terminating exits, file/cache provenance, scope of byte checks,
and the unclosed pthread/escape frontier. It deliberately rejected assigning
the standalone pthread disassembly to the cached libc++ imports. No full
transitive write-footprint PASS is claimed. Scanner success is only text hygiene.

Artifacts: build-ae-hot-loader/unlock-cache-3840a97, private/ignored.
No product source changed. Host, actual import binding, valid mutex ownership,
escape/concurrency proof, executed failure, genuine SDK lookup/apply/render:
NOT RUN. Full null preservation remains UNKNOWN. C1 PARTIAL; ordinary append
BLOCKED; C2 NOT RUN. No push, merge or release.

Next bounded task: choose an applicable pthread contract summary with explicit
preconditions, or bind and inspect the actual cached pthread targets. Separately
close the no-escape invariant on the selected FindFilterPtr suffix; do not
replace that requirement with the absence of a direct O argument.

## Private archive receipt

Source/document commit `505bdbd187a66d7d65adacb77aeda1705ba5268a`. Archive `AEHL-unlock-cache-505bdbd.zip` in
`private-evidence-2026-10-10`, SHA256 `5b367c71bfb3e740cf4fc9b7f39ee7c766fbc18978b46b0ac5f52d4827d04eeb`,
1180850 bytes and 34 members; CRC/inventory PASS. Archived
documents exclude this later receipt paragraph. Local only.
