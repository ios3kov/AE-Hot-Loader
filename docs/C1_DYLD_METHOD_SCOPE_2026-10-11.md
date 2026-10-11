# C1 — installed Dyld.framework method scope — 2026-10-11

## Scope and decision

Baseline `b626f79b63640cc4d5a0c4ce2a3b012b1d197ab1`, clean
`research/ordinary-plugin-discovery`. Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34`; production-engineering native review
and context-discipline applied. This follows the
[provider/patch review](C1_RSP_PROVIDER_PATCH_2026-10-11.md), preserving its evidence.
No AE, debugger, fixture, task API invocation, installation or client implementation.
One disposable-session approval remains unconsumed.

**FILE_RECEIVER_AND_OWN_METHODS_IDENTIFIED.**
**STOP_AT_SNAPSHOT_FALLBACK_EFFECTS; SERVICE_PROFILE_PARTIAL_NOT_ADMITTED.**
`AE_allowed=false; runtime_allowed=false`. The concrete new frontier is the snapshot
fallback's suspend/resume scope and cleanup, plus the remaining transitive provider
effects. This block does not reject every possible role-based profile or close the full
backend service envelope. It does not treat a normal metadata branch as a proven runtime
precondition.

Acceptance criteria were receiver/method attribution; init-result handoff; relevant task,
queue, read/retry and cleanup effects; bounded original-byte verification; a separate
critical review; durable findings without expanding into all runtime/kernel behavior.

| ID | Criterion | Result |
| --- | --- | --- |
| MS01 | Class reference, own methods and relative IMP metadata | PASS_FILE_METADATA; live dispatch NOT_RUN |
| MS02 | Actual init result supplies second message receiver | PASS_FILE_DATAFLOW; superclass return-class identity unresolved |
| MS03 | Selected init ownership, immediate snapshot and nil-queue branch | PASS_SELECTED_INSTRUCTIONS; full resource/async summary PARTIAL |
| MS04 | Snapshot reads, retry counter and local buffer cleanup | PARTIAL; transitive summary not closed |
| MS05 | Fallback selection and suspend/resume operations | PASS_IDENTIFIED_FILE_PATH; execution NOT_RUN |
| MS06 | Whole provider/backend service admission | BLOCKED; remaining callees/lifecycle effects |
| MS07 | Original ranges, decode, numeric edges and SDK offsets | PASS_SCOPED_FILE_CHECKS |
| MS08 | Separate critical review, checkpoint and status reconciliation | PASS_SCOPED_REVIEW; product readiness not claimed |

## Original-file evidence

[Byte/metadata packet](research/dyld_method_scope_profile.json) retains original range
bytes, SHA256, cache path/file offset, numeric edges and decoded pointers. Preferred VAs
are file coordinates, not live addresses. Local analysis artifacts are under
`build-ae-hot-loader/dyld-method-b626f79`; synthetic Mach-O bundles were solely decoder
inputs and were never loaded.

| Identity | Installed-file value |
| --- | --- |
| Cache parent UUID | `f2e86c53-6052-388b-ba71-5a0c9b569413` |
| Dyld.framework image base | `0x2416c8000` |
| Dyld.framework UUID | `17fac087-ed7c-383e-b311-5b1616caec98` |
| libobjc UUID | `03bd9e32-cf0a-37b0-898a-3ce8de06d842` |

Parent/subcache identities were checked against the retained mapping receipt. No fresh
whole-cache hash or installed-kernel source correspondence is claimed. The 26
LC_FUNCTION_STARTS-bounded ranges contain 2965 instruction words; all LLVM-decoded words
and addresses match original cache bytes. Re-reading 204 unique recorded ranges verifies
their retained hashes/offsets. Eighty distinct nonzero pointer slots have v5 chain
membership records. Import attribution additionally checks the complete four-instruction
authenticated stub, rather than only its ADRP/ADD prefix. These are file export targets,
not live bindings.

Relative method interpretation uses Apple's pinned
[objc4 metadata definitions](https://github.com/apple-oss-distributions/objc4/blob/fb265098298302243cd7eeaa1f63f0ba7786dd9a/runtime/objc-runtime-new.h)
and [dyld optimization header](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/objc-shared-cache.h).
The installed header has version16, signed relative-selector-base field at +40;
selector base `0x1faa4dda0`. The method header is `0xc000000f`, count10, stride12.
Selectors use that shared base; type/IMP offsets use their respective field addresses.
These published layouts corroborate the bounded decode, not a source match for the
installed Objective-C runtime. Pointer decoding checks each selected chain/page under
the [pinned cache format](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/mach-o/dyld_cache_format.h).

## MS01–MS02: receiver and dispatch candidates

Class-reference slot `0x2900f7978` decodes to `_DYProcess` at `0x299c6e730`, agreeing
with the independently decoded framework export. Its class_ro is `0x299c6eb28`,
base method list `0x2417211d0`, superclass NSObject `0x1ecf35ed8`, metaclass
`0x299c6f4a8`.

| Selected own method | Installed IMP |
| --- | --- |
| `initWithTask:queue:error:` | `0x2416f5d38` |
| `getCurrentSnapshotAndReturnError:` | `0x2416f6438` |
| `.cxx_destruct` | `0x2416cc6ac` |
| `initWithInternal:` | `0x2416f6544` |

The own list also includes queue accessors and notification registration methods. Their
presence does not prove invocation on the selected nil-queue route. The metaclass list
has one entry, `processForCurrentTask`; this is not a global absence-of-initializers proof.
No separate `__objc_catlist` section appears in the captured framework section inventory;
categories from other images and runtime mutation remain outside this pass. NSObject's
tagged list-of-lists header reports 214 lists and is explicitly **NOT_EXPANDED**. Its
empty `methods` array in the packet represents that scope choice, not absent methods.

The legacy wrapper at `0x24171982c` calls objc_alloc, supplies task in x2 and queue=nil
in x3, then sends init at `0x241719878`. Selector-reference slot `0x2900f7e48` decodes
to `initWithTask:queue:error:`. It saves the returned x0 in x19 at `0x24171987c`.
After the error check, x19 supplies the snapshot receiver at `0x2417198b0`; send site
`0x2417198b4` uses the selector decoded from `0x2900f7e10`.

The init bridge calls objc_msgSendSuper2 with the current `_DYProcess` class and `init`
at `0x2416f5d04`, and propagates its actual result. Thus no unsupported “init necessarily
returns the original self” premise is used for the handoff. Applying the own snapshot
IMP to that returned receiver is conditional on ordinary applicable dispatch and the
receiver's class; the installed superclass/category outcome is not certified here.
The file GOT slot `0x29a5fc200` decodes to `0x180095800` for objc_msgSend; no live method
cache/binding stability follows.

## MS03: init already does work

`0x2416f5d38 → 0x2416f5c20 → 0x2416d5f24`:

1. The bridge zeroes its internal ivar (installed offset8), allocates an 88-byte Swift
   object and invokes its initializer. Error paths include partial-class cleanup.
2. At `0x2416d5fb4`, mach_port_mod_refs receives self task, the incoming task port,
   numeric right0 and delta1. Status is checked; success stores task at +0x20.
   The local SDK confirms right0 is MACH_PORT_RIGHT_SEND. Apple's
   [Mach port interface](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/mach/mach_port.defs)
   describes reference changes; that source is not matched installed-kernel evidence.
3. Queue is stored at +0x40. The initializer immediately calls the snapshot core
   `0x2416d6170` at `0x2416d6028`, with no previous snapshot. Creation is not merely
   task-reference storage, even before the second explicit snapshot request.
4. The selected snapshot-error path deallocates the task-port contribution at
   `0x2416d60a4` only when the original acquisition status was zero. Other release/
   deinit effects remain transitive obligations; universal balanced cleanup is unproved.
5. On success, snapshot is stored at +0x50. Nil queue branches at `0x2416d6100` to
   `0x2416d6144`, skipping the queue-specific once/setSpecific branch. This excludes
   those local operations on that branch, not all asynchronous/runtime activity.

The refresh bridge `0x2416f62fc` loads internal task +0x20 and prior snapshot +0x50,
calls the same snapshot core at `0x2416f6370`, and wraps a successful result. NSError
conversion, reference operations and generated runtime helpers are not silently reduced
to passive operations.

## MS04–MS05: snapshot and concrete fallback effects

Core `0x2416d6170` contains a task_info flavor17 request with capacity5 words, 368-byte
and 224-byte metadata helper requests, and a counter initialized to100. The selected
counter/back-edges bound that loop only, not every helper or the whole snapshot lifecycle.
The buffer helper `0x24171fa68` allocates locally; self-task uses local memmove, while
the foreign-task branch calls mach_vm_read, copies returned data and deallocates the
local OOL mapping. A once block at `0x24171fa10` reads sysctl
`hw.optional.arm.FEAT_MTE4`. No target descriptor/control-block read is introduced by
this analysis. Snapshot-role allowances still require complete selected summaries.

**Correction to the interim interpretation:** the 64-bit path loads timestamp into x23
from copied metadata +0xb8, and compact-info address/byte size into x26/x27 from
+0x130/+0x138. The SDK layout was verified by compile-only static assertions with an
explicit sysroot. The tests at `0x2416d62c0`/`0x2416d62c4` and `0x2416d62f4` select
fallback when the size or timestamp is zero. They are not tests of infoArray/count.
The normal compact read passes x26 as address and x27 as request at `0x2416d637c`.
The alternative format also has zero tests before fallback; no 32-bit layout certification
is claimed by the 64-bit SDK check.

Fallback call `0x2416d68b4 → 0x24171c44c` has the following installed operations:

| Site | Selected operation / boundary |
| --- | --- |
| `0x24171c4e0` / `0x24171c4e4` | Compare target task with self; foreign task branches to `0x24171c540` |
| `0x24171c4f8` | Self path enumerates threads with task_threads |
| `0x24171c528` | Self loop calls thread_suspend for threads other than mach_thread_self |
| `0x24171c544` | Foreign-task path calls task_suspend |
| `0x24171c554` | Builder initialization `0x24171e640`; local body reviewed below |
| `0x24171c580` | pid_for_task |
| `0x24171c848` | mach_vm_region in a region traversal |
| `0x24171cad0` | proc_regionfilename with 1024-byte local output request |
| `0x24171ce74` | Builder cleanup `0x24171e884`, before resume; local body reviewed below |
| `0x24171ceb4` | Self normal cleanup calls thread_resume |
| `0x24171cee8` | Foreign-task normal cleanup calls task_resume |
| `0x24171cefc` | Self thread-array mapping deallocation |

Suspend status is not separately tested before subsequent work; after task_resume the
branch at `0x24171ceec` tests w19, an earlier status, rather than the returned w0.
This establishes those local status-consumption facts, not failure occurrence or an
actual unbalanced suspend. Normal cleanup contains resume; that is not all-failure/
unwind restoration. Builder callees, other region/parser/once helpers, indirect effects
and abnormal exits must be accounted for before permitting this service role. Naming
the work “snapshot” is insufficient to certify its behavior. This is separate from
controller Continue.

The FilePathVMa and UUIDVMa import labels in this slice are metadata accessor exports,
not proof of filesystem reads. File-target attribution alone cannot provide complete
accessor/callback/deinit summaries.

## Separate critical review and finite next boundary

[Review record](research/dyld_method_scope_review.json) distinguishes byte checks from
semantic scope. Corrected preliminary mistakes: selector-base origin, guessed import
labels, superclass inventory interpretation and the fallback field names. The final stub
validator checks ADRP/ADD/LDR/BRAA as a complete sequence. An initial compile-only check
could not locate SDK headers without a sysroot; the explicit SDK invocation passed.

Rejected inferences: own metadata==live IMP; queue=nil==no async work; init==no snapshot;
100 iterations==whole-provider bound; normal resume==all-exit restoration; pointer export
name==runtime binding; missing own category section==no runtime categories; successful
decoding==service admission. No matching kernel, global ObjC frame condition or blanket
allocator proof is substituted for missing local evidence.

Two additional complete bodies were reviewed in the same block. Builder init
`0x24171e640` initializes local pointer/count fields, then calls
malloc_type_aligned_alloc with alignment16 and size96 at `0x24171e6c8`, invokes
`0x24171e57c` and stores its result at +0x88. Cleanup `0x24171e884` contains four
count-driven member loops calling `0x24171e6e8`, conditional buffer cleanup at
`0x24171568c`, free calls and pointer-authentication failure traps. These are concrete
local effects; the three named helper bodies and allocator/runtime failure semantics
are not summarized by their callers. Thus the initial two missing method bodies are
now retained, while the transitive failure/unwind boundary remains open.

Next work is finite: decide whether this fallback is permitted by a concrete service
role, and if so summarize the three identified builder/cleanup callees and relevant failure/
unwind edges. Alternatively, justify a conditional profile excluding it, including how
that condition would be established for both initialization and refresh. Do not exclude
fallback merely because a past snapshot succeeded. Then reconcile remaining notifier,
patch/protection/cache and backend lifecycle obligations already identified. No repeated
fixture or AE attach can replace this file/service decision.

C1 PARTIAL; C2 NOT_RUN; hot registration BLOCKED. Executed D/C load, completed retain,
C→D ownership, live vector bounds, generation continuity and startup-writer correspondence
are unchanged. Native product tests, scanner, CI and AE/debugger checks: NOT_RUN in this
file-only block. No push/merge/release.

Focused English consultation (supply this packet):

> The installed `_DYProcess` initializer and refresh both reach a snapshot core whose
> zero timestamp/compact-info-size fallback calls task_suspend (foreign task), then
> builder init at 0x24171e640 and cleanup at 0x24171e884, then task_resume. Their local
> bodies expose aligned allocation and helpers 0x24171e57c, 0x24171e6e8, 0x24171568c.
> Suspend/resume statuses are not separately checked. What minimum finite slice and
> explicit ordinary-library assumptions close the failure/unwind service summary?
> Compare explicitly permitting this fallback with
> conditionally excluding it; specify how exclusion could be justified for both calls
> without another generic fixture. Separate file-level assumptions from live applicability;
> do not expand into global kernel/allocator/ObjC proofs or infer safety from normal resume.
