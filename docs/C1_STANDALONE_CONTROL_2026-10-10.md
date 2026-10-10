# C1 — exact-Xcode standalone single-owner control — 2026-10-10

## Brief and acceptance

C1 PARTIAL; append BLOCKED; C2 NOT_RUN. Continue from clean5fddecc on
`research/ordinary-plugin-discovery`. Canonical rules remain11.1.0 source
04b606845e0f73ab28b9807bb45682eae4d6ce34; scoped helper/FFI diagnostics in
Development gate. Production-engineering behavior/native review and
context-discipline applied. Existing writer→installed key/publication/render
requirements retained; no AE launch, installation, private call or release.

Observable acceptance: exact native Xcode Python/bindings/LLDB mapped;
actual server identity equals configured pinned executable; fresh isolated
bootstrap without a target; one public control owner; one pending execution
request; four visits/15 expected edges; branch and LDADD oracle; detached state
before destruction; independent process absence and preserved failures.
Hardware restoration/thread coverage/fallback prevention remain separate gates.

## Tasks, checks and results

| ID | Requirement / action | Check and result |
|---|---|---|
| SC01 | Restore source/status/authorization | Clean5fddecc, agreed research branch; old failure/Evidence retained |
| SC02 | Query exact Xcode executable | Version2103.0.34.103; -P and interpreter-info identify bundledPython3.9 |
| SC03 | Verify ABI and loaded implementation | Actual arm64 CPython3.9.6; SOABIcpython-39-darwin; pinned wrapper/native module and mapped LLDB/Python3 verified |
| SC04 | Review initializer and lifecycle | Installed wrapper calls Initialize at import; no second Initialize; Destroy/Terminate only after smoke no-target or detached state |
| SC05 | Separate executable launcher from runtime | File-only otool confirms Python.app MH_EXECUTE depending on Python3 MH_DYLIB; both pinned by hash; extension modules are not extra runtimes |
| SC06 | Implement standalone route | No RunCommandInterpreter/REPL; Create(False), async, own launch listener, StopAtEntry initial event; actual server observed |
| SC07 | Durable single-owner control log | Flush/fsync before dangerous calls; pending request guard; wait/event metadata and strictly newer accepted stop ID; reacquire thread after resume |
| SC08 | First complete same-source control | scalar-step-szycgmbk at clean9bedb28:2+4+7+2 edges PASS; 20 accepted stops; one owner; backend/no-memory claim limited as below |
| SC09 | Independent repeat | scalar-step-7fpkcs4x same clean9bedb28: same15 edges and complete cleanup PASS |
| SC10 | Independent journal review | Both complete journals PASS; rejects old/restarted stops, another owner, overlap, failed/missing return, incomplete cleanup |
| SC11 | Review server journal | Each run launch6/monitor8 hardware enables with zero SetDBGState results; explicit software requests11+12; physical/all-thread restoration UNKNOWN |
| SC12 | Regression and static scope | Clean06e62b1:183 tests PASS30.904s;7-file scanner0 findings/0 omissions; diff check PASS |
| SC13 | Safe retirement | Fixture10181/10419 and server10182/10420 independently ABSENT; debugger processes exited0; state9 detached before Destroy |
| SC14 | Final scope review/Evidence | No AE bridge claimed; exact archive recorded below; no push/CI/merge/install/release |

## Runtime and source bindings

Actual configured framework:
`/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/LLDB`
SHA25659a092a94971b6282269ee2c7763e58e31c8a2819a51cce17c8813e64c934086.

Actual server:
`/Applications/Xcode.app/Contents/SharedFrameworks/LLDB.framework/Versions/A/Resources/debugserver`
SHA2566e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9.
Runtime.json records all wrapper, launcher, Python runtime and executable hashes;
bootstrap.json records mapped paths, version and ABI. Service UUID/slice remain
NOT_CAPTURED; the whole-file hash and observed process identity are used.

Implementation history:6235938 initial route;4874881 durable discovery and
foreign-thread guard;9aa4b68 narrower image classification;9bedb28 separate
Python launcher/runtime;560f1b1 independent review;06e62b1 final test cleanup.
Both live controls bind9bedb289b4f6643375a28ce2c39b510d14fb11bb. Every source
hash in those profiles still matches the final06e62b1 candidate. New offline
review is separately bound by review_sha256; it was not part of the live runtime.

## Preserved setup refusals

- scalar-step-99xogcfu at6235938: LLDB --version subprocess timeout before
  runtime/bootstrap/target creation. Do not infer a Python3.14 incompatibility.
- scalar-step-3jw89nm7 at4874881: smoke refused because the first filter included
  Python extension images as runtimes; no debug target created.
- scalar-step-p1r7o4k8 at9aa4b68: smoke refused because Python.app executable was
  classified as a second runtime. Error and runtime manifest preserved; no target.

These were checker defects/early refusals, not AE or fixture crashes. No
preferences, system installation or toolchain selection changed.

## Limits and interpretation

Both event logs contain zero DefaultEventHandler records. This is absence within
observed log scope, not proof of every internal Apple thread. Primary/private
state workers remain part of LLDB. External control.jsonl has one owner,15 STEP
requests,4 CONTINUE requests and one LAUNCH, each completing at a fresh stop.

Two standalone passes make this control usable for continued owned research;
they do not prove the cause of the earlier CLI crash or eliminate all races.
No paired CLI counterexperiment was run. Bootstrap PASS proves configuration,
not async stepping; full owned results establish only these exercised windows.

Collector explicit target-data memory reads remain0. LLDB/debugserver internal
memory requests, expedited memory and service Z0 points are actually present.
Do not call this a no-memory-access or purely-hardware-debugger experiment.
An explicit service Z0 is not automatically fallback from selected Z1. Conversely,
zero SetDBGState results without target-thread identities do not prove all-thread
restoration or prevention of fallback. Logger prefix denotes server threads.

## Next bounded step

Keep the reliable standalone route. Determine the exact restoration boundary for
two selected points before unrestricted Continue, including target-thread binding,
batch operation success and latest removal/reinsertion ordering. The hypothesis
that suspension plus closed scalar windows permits restoration before general
Continue rather than immediately after every step needs a specific admission
argument; it is not adopted here. Unknown Apple contracts remain UNKNOWN.
Do not launch AE until remaining applicable transport prerequisites are met.

Primary rationale: [LLVM standalone scripts](https://lldb.llvm.org/use/tutorials/implementing-standalone-scripts.html)
and [LLVM Process.cpp](https://github.com/llvm/llvm-project/blob/main/lldb/source/Target/Process.cpp).
Installed wrapper and actual runtime logs take precedence for local identities;
LLVM main is not the source identity of Apple2103.

## Private Evidence

`/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-standalone-06e62b1.zip`
SHA256 `395d2172d132f727b8475043fe1254fe0e54a7733ec57d5a452f4d575cc341ee`;566801 bytes;155 members;ZIP CRC integrity PASS.
Contains five attempt directories, final scoped review/regression, all live-profile
source files, offline review/tests and the two user-provided AI inputs.
Prior archives remain unchanged. Final diff review found no additional source
defect; pending host/hardware checks are explicitly retained above.
