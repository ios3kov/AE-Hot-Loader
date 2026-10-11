# C1 — original-parent retention and final-wait frontier — 2026-10-11

## Scope and decision

Baseline `d67ff33c0a0d534644802444d68bfdacaf0fd881`, clean
`research/ordinary-plugin-discovery`; Rules11.1.0 source
`04b606845e0f73ab28b9807bb45682eae4d6ce34` retained. User's “делай” authorizes
one bounded file/log analysis of the proposed original-parent hand-back mechanism.
Context-discipline and production-engineering workflow/native ownership review
applied. Critical prospective observer; Development/file-only delivery.

**BACKEND_STATUS_CONSUMERS_ATTRIBUTED; INSTALLED_RETENTION_CONTRACT_UNKNOWN.**
The pinned backend has a preferred kqueue callback and a fallback waitpid callback;
both include a waitpid import call. Historical owned-fixture logs identify the
reported tracer and terminal-status messages. They do not establish original-parent
retention, hand-back or final reaping. No AE/debugger/fixture run, attachment,
signal, native build, live process read or controller change occurred.

**STOP_BEFORE_INSTALLED_ORIGINAL_PARENT_RETENTION.** This is the first unclosed
transition of the proposed mechanism: the selected PT_ATTACHEXC operation must
establish a retained original-parent relationship that survives tracer status
consumption. No installed-attributed kernel slice establishes that contract here.
Do not proceed to wider detach/death/final-reap expansion from an assumed contract.
The operational decision remains `STOP_AT_CHILD_BACKEND_OWNERSHIP_TOPOLOGY`.

## Acceptance and evidence

| ID | Criterion | Result |
| --- | --- | --- |
| HB01 | Exact backend/kernel file pins and retained input identity | PASS file-only |
| HB02 | Identify backend attach caller and bounded status-consumer routes | PASS three new bodies, metadata and historical log correlation |
| HB03 | Installed original-parent retention and trustworthy final hand-back | BLOCKED at the first kernel attribution/contract gap |
| HB04 | Refuse ambiguous backend status, expected-ECHILD relabeling and authority repair | PASS unchanged controller rules; no implementation relaxation |
| HB05 | Separate critical review, reproducible byte/line checks and protected history | PASS bounded checks |

The [evidence packet](research/original_parent_handback.json) retains the three
new raw ranges, exact selected import metadata/string records, historical log
lines, file hashes and refusal boundary. Extract tools operate on file copies;
they do not execute debugserver or query a target. Raw auxiliary outputs remain
under `build-ae-hot-loader/handback-d67ff33/`.

Current debugserver fat-file SHA256 remains
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`.
The selected arm64e slice UUID is `D187FC8C-FC25-3DED-A691-4040FEFD4201`.
Kernel file `/System/Library/Kernels/kernel.release.t6000` remains SHA256
`df5ee19fa7eb6713593549f61b337ab0852b5b9c3c224f63c95feaec11b9f301`, UUID
`12A0D395-DBB9-3050-B357-F0F9F3185660`. These are current file checks, not fresh
running-kernel/provider correspondence. Previously reported kernel build is
`xnu-12377.161.14~5/RELEASE_ARM64_T6000`; no new live identity query was made.

## Backend roles and status consumption

Reuse the hashed [attach extract](C1_DEBUGSERVER_PRESERVATION_2026-10-11.md):
`DNBProcessAttach` calls `AttachForDebug` at file VM `0x10003cc28`; the selected
body supplies request14 and the target PID to the ptrace import at `0x10007a294`.
After its nonzero success result, `0x10003cc4c` passes the returned PID to
`spawn_waitpid_thread` at `0x10003c4b4`.

The new complete bodies total **three ranges /1256 bytes /314 words**:

| Body | File VM range, end exclusive | Observed bounded behavior |
| --- | --- | --- |
| spawn_waitpid_thread | `10003c4b4–10003c5c4` | Attempts kqueue creation and kevent registration, then pthread_create with kqueue_thread. Failure branches select pthread_create with waitpid_thread. Thread creation itself can fail. |
| kqueue_thread | `10003bd5c–10003bfdc` | Waits through kevent at `3bdf0`; selected ordinary event route passes its ident to waitpid at `3be14`, options0. Processes returned status and calls the exit-status setter at `3bfbc`. |
| waitpid_thread | `100041ad4–100041c2c` | Passes saved target PID/status storage/options0 to waitpid at `41b64`; retries the selected errno4 route. Non-interrupted error route calls the exit-status setter with `-1` at `41c08`. |

The spawner's name alone would incorrectly hide its preferred kqueue route.
Both callbacks are threads of debugserver, rather than separate tracer processes.
File indirect-symbol records map stub `0x10008c9ac` to `_waitpid`,
`0x10008c01c` to `_kevent`, `0x10008c03c` to `_kqueue`,
`0x10008c3fc` to `_pthread_create` and `0x10008c4fc` to `_ptrace`.
This establishes file import identities, not a freshly observed dynamic binding.
Nearest `_write+...` labels produced by generic disassembly were not used as
callee identities; the explicit indirect-symbol table governs the annotation.

Retained `continue-integration-v8drnar8` identities identify debugserver PID81615
and owned fixture PID81614. Its hash-verified debugserver log reports:

- lines34–35: PID81615 performs PT_ATTACHEXC against81614 and reports return0;
- lines7121–7122: backend reports waitpid EXITED/status0 and setting exit status0.

The latter messages match the selected kqueue callback's retained format strings
at `0x1000917f2` and `0x1000918f2`. This is **historical log/code correlation**,
not direct observation of callback instructions or proof of a new AE topology.
Fallback format strings are distinct. Historical independent ESRCH checks establish
reported absence in that episode, not the original parent's final wait contract.
No selected original-parent terminal wait receipt is present in this bounded packet.

The fallback's `-1` setter argument demonstrates why a backend exit-status field
must not be substituted for an actual successful terminal wait result. This finding
does not claim that the fallback error path executed in the retained episode.

## Public candidate and first installed gap

In the inspected [published Apple XNU function](https://raw.githubusercontent.com/apple-oss-distributions/xnu/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/bsd/kern/kern_exit.c),
`reap_child_locked` has an original-parent branch that reparents/notifies and returns
before its final-reap section. This supports a candidate intermediate tracer-wait
contract. It is not a matched implementation proof for the installed kernel.

The installed kernel file is accessible and its identity matches the retained file
pin. Targeted symbol inspection exposes no selected `_ptrace`, `_wait4`,
`_wait4_nocancel`, `_reap_child_locked`, `_proc_reparentlocked` or `_sysent` anchor.
That is a lookup result, not evidence that these operations are absent or impossible
to recover. No verified non-symbol dispatch-to-body attribution for this path has
been established within the bounded retained evidence. A diagnostic/string match
or unrelated MIG exception-registration route cannot supply it.

Therefore the first missing artifact remains an installed-address/byte-attributed
PT_ATTACHEXC transition establishing the original-parent relationship and the
process-retention invariant needed by the selected tracer-wait route. Subsequent
hand-back, final status delivery, detach failure and tracer-death coverage remain
UNKNOWN and were not expanded. Existing controller ECHILD refusal remains correct.

## Final review and disposition

Separately reviewed the actual spawner branches, both complete callbacks, selected
register arguments, file import records and distinguishing log strings. Corrected
the initial assumption that spawn_waitpid_thread always creates a waitpid callback.
Preserved backend status versus terminal wait versus final reaping distinctions.
Checked new raw range lengths/offsets/hashes/opcodes, historical whole-log hashes
and selected lines; protected controller, tests, preflight and approval/profile
files match baseline. New document links, JSON and final diff checks PASS.

Behavior tests/scanner/native build/CI and AE/debugger/Mach/fixture execution:
NOT_RUN for this file-only block; no behavior source was edited. Prior controller
test results remain baseline evidence. Profile v2 remains unadopted, approved
disposable episode unconsumed, both runtime admission flags false.

No live adapter, relaxed ECHILD handling or model authority transition was added.
Reopen option2 only with the concrete missing installed contract; do not repeat this
symbol search or a generic attach fixture as proof. C1 PARTIAL/C2 NOT_RUN; direct
D/C, C→D ownership, member/generation continuity and startup-writer correspondence
remain unchanged/UNKNOWN; safe late registration remains BLOCKED.
