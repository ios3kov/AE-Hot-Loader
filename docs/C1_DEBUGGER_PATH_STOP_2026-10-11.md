# Exact debugserver path: finite stop decision — 2026-10-11

Decision: **STOP_CURRENT_HW_OBSERVER_ROUTE**. The existing hardware-only profile
is not admitted; RELEASE remains false. This closes the requested investigation,
not C1. No new fixture, debugger session or AE launch was performed.

## Acceptance and scope

Answer five requested questions from the installed file and preserved logs. A
mandatory unresolved identity/coverage gate is a stopping result, not permission
to repeat a similar experiment. Baseline: research/ordinary-plugin-discovery,
939738fd6a6135ef3a9a4640dad537ce73d64932. Rules remain adopted11.1.0.
Context-discipline and production-engineering/native-code-review guidance applied:
reuse evidence, bound native slices, separate file findings from runtime claims.

## DP01 — Historical architecture: UNKNOWN

Historical server PID15869/birth1791645071.418195 has the same universal executable
SHA256 as the installed file:
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`.
Its retained identity explicitly says UUID NOT_CAPTURED and slice NOT_SELECTED.
Controller machine arm64 and fixture subtype0 do not identify the server slice.
Both installed slices were extracted,16 relevant functions each. arm64 UUID
9EF5F50E-5872-37CE-8C8C-5BB9B83B7724; arm64e UUID
D187FC8C-FC25-3DED-A691-4040FEFD4201. Neither is retrospectively selected.
Apple LLDB2103.0.34.103 source correspondence remains unestablished.

## DP02 — Installation/error/reply: PASS bounded file trace; runtime UNKNOWN

All addresses below are preferred arm64 file VMs, not runtime addresses.
EnableHardwareBreakpoint10007b040 reads ARM debug state with flavor15/count130,
selects a free BCR, stores BVR/control at10007b15c/160 and calls thread_set_state
at10007b19c. Conditional task_set_state is10007b1c0. The SetDBGState log at
10007b1f4 records the thread result x22. Thread failure returns index-1; a task
failure can be logged separately without changing the successful thread result.
The arm64e function100086054 has the corresponding split at1000861d4/1f8/22c.
Thus zero SetDBGState is not full task-template/selected-thread coverage evidence.

A new arm64 file-level finding closes the higher-level reply chain:

- ExecuteBreakpointRequest10005dcb4 makes hardware=true for request type1;
 10005dcc4 calls DNBBreakpointSet.
- MachProcess::EnableBreakpoint10006e228 requests hardware installation. A returned
 index-1 branches at10006e234 to10006e268, the software opcode route.
- This route reads original bytes, writes the opcode at10006e2a8, rereads and
 compares. Successful comparison reaches10006e374, marks enabled, calls
 NotifyBreakpointChanged and returns1 through10006e260.
- CreateBreakpoint returns the object on EnableBreakpoint success;
 DNBBreakpointSet maps nonnull to true. ExecuteBreakpointRequest success writes
 result tag0 at10005dd7c; HandlePacket_z emits OK at10004a950/964.

**Conditional on successful intervening calls, even Z1 can reach a software-patch
success reply in this file slice.** This does not establish historical fallback,
its frequency, or actual live bindings. No selected-site fallback was demonstrated
by the preserved traffic. The file finding prevents treating Z1/OK alone as a
hardware-only guarantee. No runtime instruction patch was made in this block.

## DP03 — Resume/removal/restoration: PARTIAL; preservation UNKNOWN

PrivateResume10006d1a8 invokes ProcessWillResume before MachTask::Resume10006d1d0.
Thread-list installation invokes the first thread with also_set_on_task=true and
later threads with false. That distinction is relevant to future-thread coverage.
The extracted thread/list and architecture resume functions expose state-dependent
stepping and watchpoint recovery. Watchpoint recovery is not evidence that the
selected execution breakpoint was removed or restored.

DisableHardwareBreakpoint10007bd4c clears the selected BCR at10007bdd4, writes
thread state at10007be18 and conditionally task state at10007be3c. Return predicate
10007be64/68 tests the thread result, not both results. ThreadDidStop10007ae3c
conditionally disables single stepping and handles watchpoint recovery. These
bounded functions do not close every virtual target, new-thread path, transaction
helper or actual resume interval. No claim of a complete transitive preservation
proof is made.

The historical protocol supplies explicit z1 removal and Z1 restoration requests;
its four restore-before-marker sequences are protocol evidence only. No BVR/BCR
readback covers the ensuing execution. Full physical preservation remains UNKNOWN.

## DP04 — Preserved-log correlation: PASS within stated scope

Reused the existing eager run scalar-step-6bgtywue and activation-decision-0527be6
inventory, independently rechecked inventory/excerpt hashes against its retained
final-review.json, and matched the historical universal server hash. Raw journal
scope excludes history replay:10 Z1/8 z1;24 Z0/22 z0;20 vCont;s/11 c. Launch and
monitor summaries record6/8 hardware enable calls and6/8 zero thread-result logs.
Four task_for_pid readback attempts returned5, without subsequent debug-state reads.
Logger-thread prefixes are not target-thread correspondence. Service Z0 activity
is not evidence of the selected Z1 fallback. Packet counts are not a prospective
single-site lifecycle budget or the debugger's total memory footprint.

## DP05 — Decision and next boundary

Mandatory gaps remain: historical slice selection, applicable live bindings and
selected-thread hardware coverage through actual resume; prospective backend
traffic/read/register/ancestry admission also remains incomplete. File review
cannot turn these into an unconditional or adequately supported conditional
activation acknowledgement under the existing profile.

**Stop this hardware-observer route.** Do not repeat the gate, eager restoration,
rights-transfer or equivalent fixture tests. Do not integrate READY/RELEASE into
the AE plugin or attempt4c00 capture under this profile. Any future observer needs
a separately reviewed mechanism/profile with explicit backend operation admission;
a software observer would entail code-write permission and different acceptance
criteria, not an automatic fallback. No such alternative is admitted here.

Existing conditional necessary nonempty-slot load remains supported only under
its recorded premises. Direct D/C load NOT_CAPTURED; C→D, strong retain, live vector
membership, generation continuity and startup-writer correspondence UNKNOWN.
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.

## Evidence and separate final review

Private retained extraction: build-ae-hot-loader/debugger-path-939738f/extract.py,
manifest.json,32 symbol-bounded excerpts and final-review.json. Manifest SHA256:
`48d57b940b56d9a063ca3894308f70a5f25237e79c366ae4050c64b98772667b`.
Full on-disk disassemblies are not bounded running-process memory captures.

Spec review: all five obligations answered, stop criterion enforced; AE integration
and direct reader capture NOT RUN. Quality review: verified32 excerpt hashes,
critical arm64 fallback/reply/register-result branches and prior inventory hashes;
kept alternative slices, on-file/live binding and protocol/physical distinctions
explicit. arm64e extraction is not independent certification of every arm64e
higher-level edge. No production code changed; functional tests not repeated for
this documentation/file-analysis result. Historical evidence remains unchanged.
