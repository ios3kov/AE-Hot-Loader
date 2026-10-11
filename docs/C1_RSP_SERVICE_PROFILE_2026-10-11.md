# C1 — bounded RSP service-profile review — 2026-10-11

## Scope, acceptance and disposition

Baseline `05daa3efa9ddb29c153132d816bbe33f3b76aec3`, clean
`research/ordinary-plugin-discovery`; adopted Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. User authorized one maximum useful
bounded continuation and an English consultation question. This block is file-only:
no client implementation, installation, AE/debugger/fixture launch or target access.
Production-engineering workflow/native review and context-discipline applied.

**SERVICE_PROFILE_PROPOSED_NOT_ADMITTED; STOP_AT_DYLD_SERVICE_BOUNDARY.**
The previous STOP was about the prepared access scope, not inherent incompatibility
of debugserver with an attributed load receipt. Two FP-derived service reads and
full NEON-state acquisition are not intrinsically disqualifying. They are explicitly
separated below from collector evidence. This proposed broader allowance is not a
runtime permission or a silently changed active controller profile.

Acceptance: verify the installed dependency path; distinguish cache/target/self reads;
close the selected-stop array predicate; inspect unexpected-stop effects and the read
leaf; reuse applicable register metadata; specify finite allowances and residuals;
perform a separate final review and preserve all runtime gates. No requirement to
prove the whole kernel, every allocator or universal non-perturbation is introduced.

## Task/check/Evidence reconciliation

| ID | Bounded result | Check/status |
| --- | --- | --- |
| SP01 | Exact installed arm64e file and retained extracts | PASS file identity; AE backend mapping NOT_RUN |
| SP02 | Notifier cold/warm routes and cache storage | PASS file slice; runtime provider/cache applicability UNKNOWN |
| SP03 | Shared-cache query API families and self fallback | PASS constructor/caller dataflow; provider access scope UNKNOWN |
| SP04 | Selected PC exclusion and unexpected array route | PASS conditional branch proof; failure-path episode bound NOT_ESTABLISHED |
| SP05 | Memory-read chain, splitting, failure and buffer rewriting | PASS installed slice; unconditional low-level operation count NOT_ESTABLISHED |
| SP06 | FP/v0 metadata, NEON load and cache invalidation | PASS historical metadata/file slices; current-stop freshness NOT_RUN |
| SP07 | Separate service allowance and residual inventory | PASS proposal; technical runtime admission BLOCKED |
| SP08 | Independent raw-byte/hash review and scope reconciliation | PASS file checks; runtime checks NOT_RUN |

## Exact evidence

Same pinned debugserver fat SHA256
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`,
arm64e slice SHA256
`eb12cf0c3d8d19d369bd13f6e080e40d49ab27bfd19c720cfc59c2458b5d6250`,
UUID `d187fc8c-fc25-3ded-a691-4040fefd4201`. Addresses below are preferred file VM.
Not live addresses, live binding receipts or proof that AE would use this slice.

[Machine-readable profile and provenance](research/rsp_service_profile.json).
31 bounded extracts retained under `build-ae-hot-loader/service-profile-05daa3e`;
all2871 instruction words compared independently with file-backed Mach-O bytes.
Seven direct branch destinations, two authenticated-call words and generic-FP table
entry separately decoded. This verifies extracts, not the correctness of every
semantic interpretation. The full prior disassembly/hash and source baseline retained.

## SP02–SP03: cold lookup is more than one pointer read

`DNBDyldNotificationFunctionAddr` at `0x10004168c`:

* Warm: load server-global `0x1000ae458` at `0x1000416b8`; nonzero returns it without
  executing the cold lookup. The inspected function does not key that cache by PID.
* Cold: `0x1000416dc → DNBSharedCacheRegionAddr → DNBGetSharedCacheInfo →
  MachProcess::GetInferiorSharedCacheInfo` at `0x100075dec`.
* Obtain address size; `0x10004171c → DNBProcessGetSharedLibraryInfoAddress →
  MachTask::GetDYLDAllImageInfosAddress`. The latter calls `task_info`, flavor17,
  input capacity4 words at `0x10007f37c`. A missing task port has a separate
  acquisition path; this path is not silently admitted.
* After the inspected range predicates, request pointer-width bytes from
  `all_image_infos + 8 + width` at `0x10004177c` (8 bytes for the established
  arm64-width case). `DNBFixAddress` normalizes; store at `0x1000417e4`, clear on
  rejected range at `0x100041808`.

These comparisons are not an independently validated allocation/bounds contract:
the base check permits equality with the upper endpoint and does not prove the added
field lies wholly in-range. The proposed allowance is an attempted metadata read,
not a claim of valid storage. Cold work can repeat when no nonzero cache is retained.

Constructor `0x100071c98` resolves names with `dlsym(RTLD_DEFAULT, ...)` into members:

| Member | Name requested | Calls on the inspected route |
| --- | --- | --- |
| +0x650 | `_dyld_process_info_create` | `0x100075e78`, target task / timestamp0 |
| +0x6a0 | `_dyld_process_info_get_cache` | `0x100075e90` |
| +0x698 | `_dyld_process_info_release` | `0x100076060` |
| +0x658 | `dyld_process_create_for_task` | `0x100075b70` |
| +0x660 | `dyld_process_snapshot_create_for_process` | `0x100075b88` |
| +0x668 | `dyld_process_snapshot_get_shared_cache` | `0x100075be0` |
| +0x670 | `dyld_shared_cache_for_each_file` | `0x100075c54` |
| +0x678 | `dyld_shared_cache_get_mapped_size` | `0x100075c60` |
| +0x680/+0x688 | snapshot/process dispose | `0x100075c70/0x100075c7c` |

The names and actual executed provider are different findings: provider availability,
binding and installed implementation remain UNKNOWN. Snapshot-family execution depends
on all required member pointers being present and successful preceding returns.
Its callback copies only the first supplied path, but does not stop provider iteration.
No caller-supplied image/file-count or target-read byte cap was found in this slice.

The fallback `GetDebugserverSharedCacheInfo` uses `mach_task_self_` at
`0x100075a18` for its `_dyld_process_info_create(...,0,...)`, followed by cache info,
release and a local cache-path query. Do not count this self query as an AE read.

Apple's published [dyld_process_info header](https://github.com/apple-oss-distributions/dyld/blob/main/include/mach-o/dyld_process_info.h)
describes timestamp0 as gathering full process info. This supports the semantic concern,
not installed source correspondence or a numeric access bound. The
[pinned LLVM MachProcess locator](https://github.com/llvm/llvm-project/blob/d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a/lldb/tools/debugserver/source/MacOSX/MachProcess.mm)
has both broad API families; it is not Apple2103 source identity.

Server-global cache scope means a proposed controller must use a fresh single-target
server and reject PID switching. That design prevents deliberate cross-target reuse;
it does not retroactively establish prospective cache lifetime, race freedom or binding.

## SP04: selected-stop exclusion does not bound every stop

In `DNBGetBinariesLoadedInfo`, `0x100041928/0x10004192c` compares stopped PC with
the returned notifier and exits on mismatch. Thus, **if** applicable fresh PC really
equals the selected FLT reader site and differs from the notifier, this invocation
skips the array loop. The preceding cold lookup still occurs.

For an unexpected notifier breakpoint, mode0 and nonzero count permit the loop:
count from generic arg2 is copied to x26; `0x1000419e0` requests width bytes from
generic arg3 plus successive `3*width` strides; `0x1000419c0` decrements count.
The inspected route has no independent small count cap. One successfully collected
image can additionally call `DNBGetLibrariesInfoForAddresses` at `0x100041a94`.
That additional image-detail path is not expanded after this finite stopping boundary.

Rejecting the stop or imposing a client deadline after the response cannot cap work
already performed by the server. No positive proof excludes such a stop throughout
the proposed episode. This is an unresolved failure-path scope, not evidence that
the path executed or that its ordinary inputs are malicious.

## SP05: read leaf and a separate patch-verification constraint

Installed chain:
`DNBProcessMemoryRead → MachProcess::ReadMemory → MachTask::ReadMemory →
MachVMMemory::Read` at `0x100083628`.

Each read iteration limits its requested extent to remaining logical bytes and page
remainder (`0x1000836cc–0x1000836f0`); `mach_vm_read` at `0x100083710` returns
a backend-owned copy, copied into the backend buffer and released with `vm_deallocate`.
An API error exits with accumulated bytes. PageSize can use task_info flavor22,
capacity93 words, or host_page_size fallback; page size is cached in MachVMMemory.
These are information queries, not extra collector slot/descriptor reads.

The logical frame helper permits at most two records: width8 means at most32 logical
bytes. This is **not** an unconditional total of low-level requested bytes/calls:
partial returns cause further iterations; no explicit zero-progress exit is present.
No feasible conforming zero-progress success is asserted. Exact count/progress premises
must come from the selected API contract or applicable implementation. Kernel/pager
physical page effects are not included in a logical byte bound.

Crucially, `MachProcess::ReadMemory` calls `RemoveTrapsFromBuffer` at `0x100072a64`
after a successful underlying read. It modifies the **returned backend buffer**, not
target memory on this path. A memory response routed through this function may show
original instructions while a software breakpoint is installed. It therefore cannot
independently establish the actual patch bytes. Future install/restoration acceptance
needs an admitted raw-read mechanism or a distinct implementation-backed witness;
ordinary `m`/`x` responses must not be assumed raw without their route being checked.
Historical patch receipts are preserved; this finding does not relabel them without
checking the actual accessor used in each.

## SP06: register granularity, mapping and freshness

Reused exact retained own-fixture metadata (`scalar-step-1t9j_k6e`): generic fp is
index29, bitsize64; index63 (`0x3f`) is v0/alias q0, bitsize128. Its packet evidence
is historical, not a prospective AE `p3f` mapping receipt. The installed generic-table
entry2 at `0x10009e770` also decodes to29.

ARM64 GetRegisterValue set2/index0 reads q0 from backend NEON cache at object+0x130
(`0x1000878bc–0x1000878c4`). Set2's GetRegisterState tail calls GetVFPState at
`0x100087f80`. GetVFPState requests flavor17 / capacity132 natural_t words;
528 bytes of register state, not target address-space bytes. Installed SDK declarations
and [Apple ARM definitions](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/arm/thread_status.h)
identify ARM_NEON_STATE64 and its structure-sized count.

ThreadDidStop invalidates VFP read status by writing -1 at object+0x27d0
(`0x100085e54`); successful GetVFPState writes its result status there. A later
same-stop query may use the cache. The inspected getter does not independently gate
q0 extraction on the returned state count; count use in its log is not validation.
This is a conditional freshness mechanism, not an observed stop-generation receipt.
Actual thread-object identity, dispatch through this provider, stop processing,
successful applicable state retrieval and no intervening execution remain required.

## SP07: explicit proposed service allowance and residuals

Proposed allowances, **separate from the264-byte collector manifest**:

1. At each accounted stop-reply helper invocation, attempt up to two read-only records
   derived from that thread's FP and first predecessor word, with proved width8.
   Addresses need not have been prevalidated as capture frames. Accidental overlap
   with other owned-process storage is possible; no intentional D/C/slot dereference.
2. Obtain the defined full NEON state for the selected stopped thread; retain q0 as
   sample data. Accept only exact metadata and fresh-stop/provider correspondence.
3. Task/page-size/shared-library information queries and page-split reads under their
   explicitly stated contracts. Keep logical ranges, service calls and physical
   side effects distinct; no claim of non-perturbation.
4. Named dyld metadata API roles only after provider/access scope is established.
   No automatic allowance for arbitrary snapshot/image scanning or unlimited retries.

Still open: selected dyld provider/binding/metadata scope; unexpected-stop notifier
array/details or its positive exclusion; complete stop-reply multiplicity;
memory-service progress/count premises; fresh register provider/stop correspondence;
raw patch/restoration witness; attach/initial-stop services; resume/exception/signal
policy; actual controller/pipe ownership; normal Match/cleanup/later Idle/blank proof/
quit/exit/absence and identity-bound failure closure. Existing one-episode kill/detach/
resume approval is unconsumed and not re-requested. It is not turned into a generic
service-access allowance or a new AE launch permission.

## Finite decision and next question

Stop at the two named dyld API provider families and unexpected-notifier array scope.
These are the indispensable unclosed dependencies of this proposed profile. Do not
re-run a generic fixture, write a new client, inspect every kernel helper or switch
automatically to a Mach collector. A role-based allowance might be proportionate,
but it must be stated honestly; a fixed numeric episode cap cannot be claimed from
the inspected caller. Current executable preflight remains unchanged and refusing.

Independent final review: verified all extract words/hashes, table value, direct edges;
checked self-versus-target fallback, global-versus-per-task cache, logical-versus-physical
read bounds, conditional API families, selected-versus-unexpected stop, cache-versus-
freshness, and proposed-versus-admitted scope. Two exploratory searches failed (shell
glob/no such file); corrected targeted reads succeeded. Neither failure is test evidence.
JSON/provenance/whitespace checks PASS. Source/native/AE/debugger/scanner checks NOT_RUN:
documentation/file analysis only. No behavior source changed or runtime gate relaxed.

C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED. No direct D/C observation,
ownership, retain completion, vector membership, generation or startup-writer bridge.
