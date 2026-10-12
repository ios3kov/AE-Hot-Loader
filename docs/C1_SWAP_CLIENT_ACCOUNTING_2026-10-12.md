# C1 — Installed swap-client output accounting, 2026-10-12

**Decision: STOP_NATIVE_SWAP_REPLY_ACCOUNTING_UNESTABLISHED.** The bounded file-only pass is complete. The installed public client is not admitted as the EndpointSetupSession native provider: transport-error exits do not expose its local reply buffer or a complete imported-right/cleanup ledger. This is an accounting/admission decision, not an observed leak, proof that registration is denied, or a new kernel-policy conclusion.

Baseline: `535319b8ebc7990ffea947060254d5076aba0347`, branch `research/ordinary-plugin-discovery`. Adopted Rules 11.1.0 remain unchanged. Scope: installed client and five immediately relevant local helpers, local SDK/MIG comparison, retained artifacts and documentation. No AE launch/access, native task/Mach RPC/exception operation, debugger, signing/security change, retry, push or publication occurred. The inspection tools read files; generated clients were neither compiled nor invoked. A01 remains the adopted conditional assumption; A02 remains PROPOSED_NOT_ADOPTED. AE_allowed=false; C1/DP07 PARTIAL, C2/DP08 NOT_RUN.

## Acceptance and result

| Requirement | Evidence/check | Result |
|---|---|---|
| SC01 — identify exact installed candidate | Retained universal file, slice UUID/hash/segments, symbols and complete selected bytes | PASS file identity; runtime binding NOT_OBSERVED |
| SC02 — request and input contribution | COPY_SEND descriptor, actual request fields and direct RPC edge | PASS file dataflow; applicable native semantics conditional |
| SC03 — all public transport/reply-error exits | Complete client bodies; complete mach_msg2_internal, trap, reply-port cleanup, message destruction and port-destruction helpers | PASS bounded path inventory; full imported-right accounting UNKNOWN |
| SC04 — output writes and capacity | Exact copy/count/handler loop and absence of caller-count read | PASS file dataflow; native storage adaptation NOT_IMPLEMENTED |
| SC05 — finite decision without repairing uncertainty by trial | Stop at hidden reply/error boundary; route/ownership/output tracked separately | STOP native provider, not a host/runtime PASS |
| SC06 — preserve evidence and reconcile plan | 142 current protected hashes and 133 historical snapshots verified before/after; Python syntax/scoped scanner; report/index/status/plan/AGENTS | PASS inspected preparation scope |

## Installed identity and coverage

The readable `/usr/lib/system/libsystem_kernel.dylib` has LC_ID_DYLIB version `12377.161.14`; retained LC_BUILD_VERSION says minos 26.6, SDK 26.6.1. OS build is 25G83; kernel string is xnu-12377.161.14~5/RELEASE_ARM64_T6000. Matching a version string does not attribute kernel policy or a prospective live dyld binding.

Universal SHA256: `fb1753efbfd41622f00757d89b57172984a7e4f6957b94a222ae8fd735e970f5`.

| Slice | UUID | Public client range | Complete instructions |
|---|---|---|---|
| arm64 | 26CFE427-C180-3145-8D46-DE3129B1CD2A | 0x2f474–0x2f798 (exclusive) | 201 / 804 bytes |
| arm64e | C6A4A4CB-92E6-3BAF-AAE0-E8306259209A | 0x318c0–0x31be8 (exclusive) | 202 / 808 bytes |

Both client bodies were inspected; relevant branch/copy behavior agrees. Addresses below are preferred VM addresses in the retained slices, not live addresses. A file-level direct edge identifies the helper in this image; it does not establish that an unimplemented prospective provider binds to these bytes. The receipt pins each selected range, full thin images, SDK inputs, generation tools and source.

## Request and local ownership

arm64e `0x319b8` stores descriptor_count=1 and new_port; `0x319bc–0x319c0` stores descriptor metadata 0x130000: type 0, disposition 19 (COPY_SEND). Mask/behavior/flavor stores are `0x319d0/0x319d4`. `_mig_get_reply_port` is called at `0x319d8`. The request uses routine ID 3615, expected reply ID 3715, send size 0x3c, receive capacity 0x330 and send+receive options; actual `_mach_msg2_internal` call is `0x31a24` (arm64 `0x2f5d4`).

COPY_SEND does not mean transfer of the caller's existing endpoint contribution. Its documented semantic is distinct from MOVE_SEND; this preserves the existing move-only grant design under the applicable IPC contract. This pass did not close endpoint scope, policy eligibility or actual route mutation. The public client contains no route-write receipt. A failing receive after sending cannot be converted into a claim that the route was untouched.

## Transport and reply-error exits

| Path | arm64e sites | Public output and cleanup visibility |
|---|---|---|
| RPC returns 0x10000002/03/10 | 0x31a2c–0x31a4c → 0x31b14 | Direct return, no output copies, no message-destroy call |
| Other nonzero RPC result | 0x31a50 → 0x31a94–0x31a9c → 0x31b14 | Calls mig_dealloc_reply_port; no public array writes and no message-destroy call |
| Reply ID 0x47 | 0x31a54–0x31a5c → 0x31aa0 | MIG_SERVER_DIED (-308), then local message destruction |
| Other unexpected reply ID | 0x31a60–0x31a64 → 0x31aa8 | MIG_REPLY_MISMATCH (-301), then local message destruction |
| Simple reply | 0x31a68–0x31a90 | Size 0x24, nonzero server RetCode and zero request-port checked; returns RetCode or MIG_TYPE_ERROR (-300), then local message destruction |
| Complex reply/check failure | 0x31ab0–0x31b80 | Exactly 32 port descriptors/type 0, count≤32 and size/array shape checked; failures reach 0x31b0c/0x31b10 message destruction before public copies |

The special direct-return values are MACH_SEND_INVALID_DATA, MACH_SEND_INVALID_DEST and MACH_SEND_INVALID_HEADER, according to retained SDK message.h. They are not INVALID_NOTIFY. All other nonzero values, including BODY_ERROR with resource bits, take the general nonzero branch. These names do not establish reachability for our prospective request.

`mach_msg2_internal` at arm64e 0x13558–0x13658 makes trap calls and retries selected send/receive interruption outcomes according to option bits. No message-body destruction or public output copy exists in that complete body. Its trap at 0xc2c–0xc38 issues SVC and returns. Thus one public invocation is not necessarily one trap attempt. No application-level RPC retry is proposed.

`mig_dealloc_reply_port` at 0x3f58–0x3fd0 manages TLS reply-port state and may call mach_port_mod_refs/deallocate; it does not traverse the message body's descriptors. Its internal operation statuses are not exposed as a cleanup ledger.

`mach_msg_destroy` at 0x1bc4–0x1d08 walks header/body rights according to message fields. For inline port descriptors it calls `mach_msg_destroy_port` (0x1d08–0x1e14). The latter selects disposition-specific operations, including mod_refs/deallocate; the outer destroy loop does not check their return status. A destroy invocation therefore establishes attempted local disposal, not completed per-contribution accounting. Malformed descriptor counts/types also cannot be upgraded to a fully validated imported-right inventory by observing only the outer return code.

Apple's retained [published Mach manual](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/man/mach_msg.html) describes BODY_ERROR as permitting successful transfers alongside failed elements, with non-atomic body handling. This motivates the hidden-buffer obligation; it is historical public-contract context, not a matched installed-kernel execution proof. The pass neither establishes that partial import occurred nor that the installed kernel leaks. It establishes that this public client's failure API supplies no complete buffer/right/disposal receipt to our owner. The matching installed-kernel exceptional footprint remains UNKNOWN; no further kernel expansion was performed.

## Successful copies and capacity correction

The same function reads the reply count from sp+0x1ac, checks it ≤32, and validates total message size 0x1a8 + 12*count. It does not read the incoming `*masksCnt` to bound these copies.

| Output | arm64e | arm64 |
|---|---|---|
| masks copy, count*4 bytes | 0x31ba4 | 0x2f754 |
| returned count store | 0x31ba8 | 0x2f758 |
| old_handlers count-word copies | 0x31bb0–0x31bbc | 0x2f760–0x2f76c |
| old_behaviors copy, count*4 | 0x31bcc | 0x2f77c |
| old_flavors copy, count*4 | 0x31bdc | 0x2f78c |
| successful public status | 0x31be0 | 0x2f790 |

**There is no reachable MIG_ARRAY_TOO_LARGE return in either inspected installed body.** Generated comparison source contains redundant >32 guards after a checker already rejecting >32; this does not establish a caller-capacity mechanism. A source template's guards are not evidence for the installed code's outputs.

An eventual native adapter needs actual parallel-array storage for 32 entries, independently of the injected SavedHandlerBlock's EXC_TYPES_COUNT capacity. It must retain/account all real contributions before profile refusal; imposing a smaller logical accepted count after the call does not protect smaller physical arrays. No such adapter is implemented here.

The reply has 32 inline descriptors but exposes only the prefix selected by masksCnt. The client checks descriptor types, not that names outside that prefix are all null. A valid applicable server-output contract must justify unused descriptors and their right status; the client alone supplies no such proof. Names repeated in returned entries must remain separate contributions. Endpoint-equal names are also separate. Null/DEAD sentinels alone are not owned-right receipts.

## Generated comparison and limits

Local MacOSX27.0 SDK thread_act.defs declares masks/handlers/behaviors/flavors as output arrays with bound 32, SameCount on the latter three. The freshly generated client uses a stack request/reply union, error-before-copy handling and message destruction on checker failure. MIG version is bootstrap_cmds-138. This comparison helps explain field layout; it is **not certified source correspondence** for the installed SDK 26.6.1 image. The installed instructions govern the specific claims above.

Transport completion, route effect, public-output validity and right disposition remain independent:

- Nonzero RPC: public outputs unfilled; route effect UNKNOWN unless separately justified; imported-right accounting UNKNOWN.
- Reply failure: no public output; local destroy attempted; actual route effect and per-right disposition not established by scalar status.
- Accepted reply: count-prefix copies complete under ordinary valid storage/memmove premises; route coverage and all imported-right semantics still need an applicable server contract.

The EndpointSetupSession fake-provider tests remain valid for their injected contracts. They do not admit the installed client. No production source, old builder, historical receipt or admission switch changed.

## Evidence and final reconciliation

Retained evidence: `build-ae-hot-loader/swap-client-review-ibl3mkky/artifact-receipt.json`, complete six-function extracts for both slices, full listings, raw bytes, symbols, local SDK inputs, generated comparison sources, tool hashes, source snapshot, commands and scanner result. The final independent artifact/reconciliation check is retained in `build-ae-hot-loader/swap-client-review-ibl3mkky/final-review.json`: 12 complete ranges / 3524 raw bytes matched their listings and hashes. The earlier exploratory preparation directory remains preserved. `experiments/ordinary_discovery/review_swap_client.py` reproduces file preparation only; it does not certify the manual analysis or make a native call.

Python syntax PASS and scoped scanner PASS/no findings for this one preparation script. These are not native/API safety checks. 142 current protected artifacts and 133 historical snapshots were verified before and after preparation, and again during final review. Production C++ tests were not rerun because those sources are unchanged. Native swap/acquisition/receive/cleanup and AE remain NOT_RUN in this block; no live authorization consumed.

Plan/status/AGENTS reconcile SC01–SC06 with this checkpoint and `docs/research/swap_client_accounting.json`. The completed task is the bounded file analysis/decision, not C1 or production completion.

## Next finite step

Stop this installed-public-stub provider path under the complete-accounting requirement. The next distinct candidate is a **caller-owned, retained request/reply envelope** with no automatic hidden destruction and explicit send/receive/error/cleanup records. First specify and review its wire/ownership contract offline, including failed receives, surplus descriptors, cleanup uncertainty, internal retries and pending lifetime. Do not implement or invoke native registration merely because a reply buffer is exposed. A02 origin/subject, R3 scope, routing disposition, patch/cache and other-thread gates remain open. Do not repeat a generic registration/acquisition trial or expand the kernel survey to restate these unknowns.
