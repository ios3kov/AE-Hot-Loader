# C1 — installed dyld providers and raw patch verification — 2026-10-11

## Scope and finite decision

Baseline `aa5af26702bc5ed1b3ca9b4db39d59b5dc96aa87`, clean
`research/ordinary-plugin-discovery`. Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`; production-engineering native review
and context-discipline applied. User authorized the next file-only block. No target,
AE, debugger, fixture, API invocation against a task, client implementation or installation.
The one disposable-session approval remains unconsumed.

**FILE_PROVIDER_CHAIN_ESTABLISHED; RAW_PATCH_VERIFIER_IDENTIFIED.**
**SERVICE_PROFILE_PROPOSED_NOT_ADMITTED; AE_allowed=false; runtime_allowed=false.**
This closes provider *file identification* and the internal patch-check candidate,
not actual dynamic bindings, the full provider service envelope or observer admission.
The earlier dyld boundary now has a specific installed framework-dispatch frontier;
no repeated attach/fixture is proposed to substitute for that missing analysis.

Acceptance: identify both API families in installed files; resolve relevant file-level
forwarding; separate target/self/file operations and conditional paths; examine raw
installation/restoration checks, shortcuts and emitted evidence; review the resulting
profile independently of byte/extraction validation; preserve runtime and C1/C2 limits.

| ID | Result | Evidence/check |
| --- | --- | --- |
| PP01 | libdyld and Dyld.framework identity and direct exports | PASS cache image commands and independent export-trie decode; live binding NOT_RUN |
| PP02 | Framework selector, vtable slots and fallback branches | PASS installed bytes and 10 v5 chain memberships; actual selection UNKNOWN |
| PP03 | Metadata operations, repeats and cleanup boundaries | PARTIAL installed slices plus cited contracts; framework method effects UNKNOWN |
| PP04 | Internal raw patch verification and distinct success branches | PASS file slice; actual emission/protection/cache/PC receipts NOT_RUN |
| PP05 | Separate role proposal, final review and finite disposition | PASS documentation/consistency checks; runtime admission BLOCKED |

## File evidence and independent checks

Same debugserver fat SHA256
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`,
arm64e slice SHA256
`eb12cf0c3d8d19d369bd13f6e080e40d49ab27bfd19c720cfc59c2458b5d6250`,
UUID `d187fc8c-fc25-3ded-a691-4040fefd4201`.

Installed cache image identities, confirmed from original cache load commands:

| Image | Preferred file VM base | UUID |
| --- | --- | --- |
| `/usr/lib/system/libdyld.dylib` | `0x1800df000` | `957f93b3-8805-39c7-9c51-edd1715f550e` |
| `/System/Library/PrivateFrameworks/Dyld.framework/Versions/A/Dyld` | `0x2416c8000` | `17fac087-ed7c-383e-b311-5b1616caec98` |

Cache parent/subcache UUIDs rechecked against the retained mapping receipt, not inferred
from a cache path. No fresh whole-cache hash is claimed. Relevant original byte ranges
have fresh SHA256 records. Preferred VAs and decoded on-disk pointers are not live addresses.

[Profile/provenance](research/rsp_provider_patch_profile.json). Local Evidence:
`build-ae-hot-loader/provider-patch-aa5af26`: 36 symbol-bounded ranges / 2102 instruction
words. Debugserver words compared with its exact Mach-O slice; cached-provider bytes
independently decoded by llvm-objdump in owned synthetic bundles, never loaded or offered
as plug-ins. Ten authenticated vtable entries individually checked for membership in
the version5 slide chain, including page bounds. Extraction validity is not semantic
closure of every callee. This 36-range set is distinct from the earlier Match manifest.

Exploratory errors retained: unsupported `dyld_info -help`; guessed initial debugserver
extracts included adjacent functions and were superseded by symbol bounds; the first
synthetic wrapper lacked LC_ID_DYLIB, then the decoder expected byte columns instead of
word columns. Corrected bundle type and word decoding passed. `dyld_info -objc` returned
an explicit inability to print live objc info for cached images; exit0 is not a method-map
PASS and is not evidence that the framework lacks those methods.

## PP01–PP02: both families may forward into the framework

The selected libdyld exports are direct (export flags0), rather than file reexports.
They are callable wrappers with a second implementation choice. The selector at
`0x1800e2188` uses once-token `0x1ea464860` and cached vtable `0x1ea464868`.
Its initializer `0x1800e21c0` calls an authenticated gAPIs virtual entry at vtable+0x410;
bit19 of its returned value controls skipping the framework load. The actual gAPIs
receiver/virtual binding and selected predicate are not established by this file pass.

On the other branch: `0x1800e220c` calls dlopen with numeric flags4 and the file string
`/System/Library/PrivateFrameworks/Dyld.framework/Dyld`; `0x1800e2218` calls dlsym for
`_dyld_legacy_introspection_vtable`, then stores the result. Version>=3 permits another
gAPIs call (vtable+0x408) and writes through table+0x1a8. These are server-self loader
operations, distinct from target-task metadata reads. No claim that failure is harmless:
the local sequence loads through the returned table without a preceding null check.
Final dlopen/dlsym providers and interval stability remain prospective binding obligations.

The framework direct export `__dyld_legacy_introspection_vtable` is at `0x299c70078`,
version word3. Its original authenticated entries use slide-info5. Interpretation follows
the locally pinned `fixup-chains.h` 34-bit runtimeOffset/next/auth fields and Apple's
[pinned cache format](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/mach-o/dyld_cache_format.h).
Decoded targets below are unslid file targets; no arbitrary mask applied to a live PAC pointer.

| Requested API | libdyld entry | Table offset | Decoded framework entry |
| --- | --- | --- | --- |
| `_dyld_process_info_create` | `0x1800e5280` | +0x100 | `0x24171982c` |
| `_dyld_process_info_get_cache` | `0x1800e5ad8` | +0x110 | `0x241719608` |
| `_dyld_process_info_release` | `0x1800e5c4c` | +0x130 | `0x2417194bc` |
| `dyld_process_create_for_task` | `0x1800e2270` | +0x8 | `0x24171c388` |
| `dyld_process_dispose` | `0x1800e23d4` | +0x18 | `0x24171c328` |
| `dyld_process_snapshot_create_for_process` | `0x1800e2674` | +0x20 | `0x24171c254` |
| `dyld_process_snapshot_dispose` | `0x1800e2838` | +0x30 | `0x24171c130` |
| `dyld_process_snapshot_get_shared_cache` | `0x1800e29cc` | +0x60 | `0x24171bf44` |
| `dyld_shared_cache_get_mapped_size` | `0x1800e2bc8` | +0x58 | `0x24171bf84` |
| `dyld_shared_cache_for_each_file` | `0x1800e2d40` | +0x78 | `0x24171bcc0` |

The create/snapshot framework entries call selector-specific message stubs for
`initWithTask:queue:error:` and `getCurrentSnapshotAndReturnError:`. Message targets,
method summaries, retry policies and their resource/failure effects are not closed here.
Some dyld_info branch annotations reuse a Swift symbol name for several imports;
those labels are not accepted as final binding attribution. Numeric instructions and
validated selector-specific routes are retained; actual imported targets remain separate.

## PP03: scope, repetitions and cleanup

Apple's pinned [process-info header](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/mach-o/dyld_process_info.h)
specifies timestamp0 as full process info. Its [introspection header](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/mach-o/dyld_introspection.h)
defines process/snapshot disposal and callback-scoped values. These are SPI declarations,
not installed source correspondence or exclusive machine-level memory footprints.

The libdyld legacy fallback is explicit, **conditional on a null framework table**:
`0x1800e5344` task_info(flavor17, input5 words), then remote metadata buffering;
`w25=10` at `0x1800e5394`, with retry back-edge `0x1800e5428` after error and another
task_info. This bounds that outer loop, not all snapshot helper work or framework behavior.
RemoteBuffer::map `0x1800e44f0` calls mach_vm_remap_new at `0x1800e455c`, copies into a
server allocation at `0x1800e45b0`, deallocates the local mapping at `0x1800e45d0` (also
on allocation failure), and appends a terminator. create may retry once to a 4096-byte
page remainder when truncation is allowed. withRemoteBuffer frees the server allocation
on the inspected ordinary paths. Full image/path parsing and exceptional cleanup are not
silently covered by those local facts. The newer null-table route calls Atlas::Process
and getSnapshot; its transitive footprint is not closed by the API name.

Debugserver success route performs snapshot disposal at `0x100075c70`, process disposal
at `0x100075c7c`, and legacy release at `0x100076060`; its self fallback uses self-task,
not AE. At the snapshot-error check `0x100075b90`, the local failure route enters block
cleanup at `0x100075b98`, bypassing those success disposals. No explicit process-dispose
call occurs on that local route after successful process creation. Potential retained
resources are a failure-scope concern; an actual leak requires provider/result semantics,
not simply the branch shape. Do not certify universal cleanup.

The proposed role allowance is variable-size **loader metadata**: image lists/headers,
UUIDs, paths/cache files and necessary local buffers. Record target/self/file separately;
allow provider consistency retries under their verified implementation, without asserting
an arbitrary byte cap. Exclude effect descriptors/control blocks, arbitrary heap discovery,
private effect calls and process-wide dumps. An unknown method footprint is not admitted
merely by naming it metadata. Client deadlines cannot cancel an already executing provider.
Unexpected notifier-array/detail work remains a separate unresolved service route.

## PP04: raw internal checks and emitted evidence

Software EnableBreakpoint `0x1000783ec`:

1. Saved original bytes: direct MachTask::ReadMemory at `0x1000784b8`, count==length.
2. Direct MachTask::WriteMemory at `0x1000784d4`, count==length.
3. Direct MachTask::ReadMemory at `0x1000784f0`, count==length.
4. memcmp against opcode at `0x100078508`; only equality branches to `0x1000785a0`.
5. After enabled flag/notification, breakpoint-log mask0x200 controls the distinct
   `EnableBreakpoint ... : SUCCESS.` message at `0x1000785d0`.

For the selected arm64 provider, SoftwareBreakpointOpcode `0x1000849a8` returns
file constant `0x10009e760`, whose four bytes are `00 00 20 d4` (BRK#0).
Length4 must be established for the actual request; the architecture function's constant
alone does not validate arbitrary supplied length. The already-enabled branch returns
true at `0x10007848c` without this compare or distinct SUCCESS message. CreateBreakpoint
also increments an existing logical reference at `0x100078354`. Thus generic OK is weaker.

DisableBreakpoint `0x10007879c` has refcount/already-disabled/hardware shortcuts. On the
software work route it directly reads at `0x100078950`, compares against trap at
`0x1000789b8`, optionally writes the saved bytes at `0x100078a88`, then directly reads
at `0x100078a20` and compares against saved bytes at `0x100078a38`. Equality reaches
`0x100078a9c` and the distinct software `DisableBreakpoint ... => success` emission
at `0x100078af8`. If memory already equals the saved bytes after a trap mismatch, this
route may verify restoration without performing a write. A completed write claim needs
its own write receipt. Refcount early success alone is not restoration evidence.

These checks use MachTask directly, bypassing MachProcess::ReadMemory's trap-removal
buffer rewriting. MachTask logging reports address/request/returned count and optionally
dumps the actual backend buffer (mask0x40 for <=8 bytes, or broader0x80). The distinct
success log plus causally joined raw-buffer dumps is a concrete prospective witness,
not emitted evidence from this block. Avoid enabling broad0x80 merely to get four bytes.
Backend logging provides no universal call/StopID token: the controller must enforce one
outstanding request, unique session/site and reject incomplete/ambiguous/interleaved joins.
No ordinary m/x response can replace these raw-buffer records on the virtualizing route.

Protection/cache are independent: Write invokes region query, SetProtections(permission3),
WriteRegion and region destruction. WriteRegion contains mach_vm_write and cache-flush
vm_machine_attribute. Result accounting/byte comparisons do not establish successful
protection restoration or instruction-cache coherence. Fresh operation results and
unchanged stopped PC/context are required before any continuation; their actual receipts
and applicable teardown still NOT_RUN. No successful future hit is used as preflight proof.

## Final review and next boundary

Final review corrected two preliminary table offsets against the actual wrapper loads
(shared-cache +0x60; mapped-size +0x58), removed unrelated table entries and repeated
the affected raw-chain/extraction checks. Separate semantic review rejected: direct-export==direct-implementation; cache-file
pointer==live binding; legacy ten retries==framework bound; generic OK==verified write;
restored bytes==restored protection/cache; byte checks==AE admission. The role proposal
preserves these distinctions and all prior startup/ownership obligations.

Next finite work is the **identified framework dispatch and service summary**, including
its actual file-level receiver/method candidates and remaining notifier image-detail path,
plus the raw-log causal contract and protection/cache failure results. If their required
roles cannot be established, retain STOP; do not launch a similar test to manufacture
admission. No automatic client/custom backend or kernel-wide proof expansion.

C1 PARTIAL; C2 NOT_RUN; hot registration BLOCKED. Direct D/C, retain completion, C→D,
live vector bounds, descriptor generation and startup-writer correspondence unchanged.

Native tests, scanner and AE/debugger checks: NOT_RUN in this file-only block; no
implementation or executable behavior changed. No push/merge/release.

Optional focused consultation, with the bounded extracts supplied:

> Which installed-file evidence minimally resolves Dyld.framework’s
> `initWithTask:queue:error:` and `getCurrentSnapshotAndReturnError:` paths for this
> loader-metadata service profile, without expanding into a full Objective-C runtime
> proof? Distinguish a contract-based allowance from an implementation-backed footprint.
