# C1: retained startup causal ledger and owner-channel design — 2026-10-11

Baseline7627ba1, research/ordinary-plugin-discovery. Rules11.1.0 unchanged. Applied
context-discipline and production-engineering native/behavior review. Scope: existing
owned journal/source analysis, pure extractor and channel design. No AE launch/attach,
new fixture/debugger run, installation, private call, process signal, push/merge/release.

## Result and finite stopping decision

PASS ordered retained exec-entry→READY extraction, **NOT causal attribution**.
Remote lines24→354 correlate with owned initial StopID1 and consumed READY StopID13
through source/result receipts. No same-log API/resume/event causal IDs join each
individual packet to its origin. There are12 installation episodes at6 distinct
addresses,7 c packets and5 vCont;s packets before READY. Selected fixture site100d884f4
is installed363, after READY; release365 and post-capture377 belong to separate phases.
Earlier whole-log13 Z0/9 c totals are not startup counts or controller API counts.

**STOP_RETAINED_LEDGER_ATTRIBUTION:** retained evidence lacks logical site owners,
API/PrivateResume/thread-plan IDs and per-stop public delivery/restart joins. Do not
re-read the same journals or run another generic fixture to manufacture causality.
Exact missing fields are recorded in the machine ledger. Current useful outcomes are
interval separation and a targeted diagnostic requirement, not a new AE D/C sample.

## Installation episodes

All requests below have adjacent remote OK and ordered identical debugserver request
text; backend line references retained in JSON. These joins establish logged operation
order, not client logical owner. A repeated address starts a new installation episode.
Hits are only PC/address equality. Raw write/protection/cache footprint and image
identity remain unjoined. Two requests remain textually installed at READY; that alone
is not a leak or proof of actual continuing hardware/software state.

| Episode | Address | Z0 line | z0 line | Logical role |
|---|---|---|---|---|
| 1 | `100de52cc` | 221 | 239 | UNKNOWN |
| 2 | `100de52cc` | 243 | 253 | UNKNOWN |
| 3 | `100de52cc` | 257 | 265 | UNKNOWN |
| 4 | `18f6e92cc` | 271 | 281 | UNKNOWN |
| 5 | `18f6e92cc` | 291 | 293 | UNKNOWN |
| 6 | `18f6e92cc` | 303 | 309 | UNKNOWN |
| 7 | `18f6e92cc` | 313 | 341 | UNKNOWN |
| 8 | `18fa96c08` | 325 | 347 | UNKNOWN |
| 9 | `18fa97d9c` | 327 | 349 | UNKNOWN |
| 10 | `18fa9bbd0` | 329 | 351 | UNKNOWN |
| 11 | `2954e09f0` | 331 | not seen before READY | UNKNOWN |
| 12 | `18f6e92cc` | 345 | not seen before READY | UNKNOWN |

Image-list replies at214,238,252,284,320 fail JSON parsing as retained text in both
packet journals. No repairs/fragment inference promoted to valid mapping receipts.
Containing image/offset/role therefore stay UNKNOWN in this bounded ledger.

## Execution requests

Preceding/ensuing stop means ordered journal replies, not a proven plan-parent link.
No subtraction of API counts or timestamp causality. Individual public disposition
is UNKNOWN; result.json contains only three launch phase events, not per-packet joins.

| Request line | Packet | Preceding reply / PC | Ensuing reply / PC | Cause |
|---|---|---|---|---|
| 227 | `c` | 24 / `100db09c0` | 228 / `100de52cc` | UNKNOWN |
| 241 | `vCont;s:ce5da6` | 228 / `100de52cc` | 242 / `100de74ac` | UNKNOWN |
| 245 | `c` | 242 / `100de74ac` | 246 / `100de52cc` | UNKNOWN |
| 255 | `vCont;s:ce5da6` | 246 / `100de52cc` | 256 / `100de74ac` | UNKNOWN |
| 259 | `c` | 256 / `100de74ac` | 260 / `100de52cc` | UNKNOWN |
| 273 | `c` | 260 / `100de52cc` | 274 / `18f6e92cc` | UNKNOWN |
| 295 | `vCont;s:ce5da6` | 274 / `18f6e92cc` | 296 / `100dea98c` | UNKNOWN |
| 305 | `c` | 296 / `100dea98c` | 306 / `18f6e92cc` | UNKNOWN |
| 311 | `vCont;s:ce5da6` | 306 / `18f6e92cc` | 312 / `18f6eb4ac` | UNKNOWN |
| 315 | `c` | 312 / `18f6eb4ac` | 316 / `18f6e92cc` | UNKNOWN |
| 343 | `vCont;s:ce5da6` | 316 / `18f6e92cc` | 344 / `18f6eb4ac` | UNKNOWN |
| 353 | `c` | 344 / `18f6eb4ac` | 354 / `18fa605e8` | UNKNOWN |

## Minimum source and diagnostics boundary

Only follow a role after it is positively identified by the ledger. Required slice:
worker Continue→SB/process resume; internal site creation/callback; step-over plan;
public/private stop auto-resume decision; gdb-remote resume builder; matching server
handler. Upstream LLVM pinned d05425e5e694f5bfc5cae94fe4f9c4cbfc80500a Process.cpp
ProcessEventData::DoOnRemoval calls PrivateResume on an applicable should-stop result.
This was independently checked in the prior source consultation, but corresponding
Apple2103 implementation is UNKNOWN. Generic “probably dyld” is not attribution.

Minimum next diagnostic fields: explicit API ID/transition begin/end; resume ID and
parent API/plan/event; logical breakpoint/location owner and loaded image generation;
thread-plan ID/step predicate; should-stop/public delivery/restarted join; complete
service request/member extent/result; concrete preserved-boundary pending plan/action.
These are diagnostic requirements, not authorization for a new target run or whole
LLDB audit. Role-based bounded repetitions are required for prospective AE; fixture
addresses and counts are not an AE allowlist.

## Preserved-owner channel design

[Channel design](research/ae_preserved_owner_channel.json): one persistent collector
owns all SB objects; pre-established private inherited Unix stream socketpair connects
a supervisor. Proposed framing u32 length +JSON<=4096,session nonce and monotonic sequence,
no replay; peer process/birth/executable and inherited-FD provenance must be established.
Supervisor responsibility ACK precedes target creation. No SB object transfer or second
owner; status/evidence/ACK messages never authorize SB execution/control operations.

On ordinary refusal, retain debugger,target,process,listener and backend state. Send
one HANDOFF_OFFER bound to exact identities/state freshness,trap state,accepted sample,
failed episode,pending operation and original deadlines. ACK binds exact offer/hash;
EOF/timeout does not destroy,detach,Kill,resume or restart owner. A status file alone
is not a command channel. Socket/channel and supervisor are **design only**, not yet
implemented or tested against SB/AE.

Holding references cannot guarantee target remains stopped. Default unresolved label
is OWNER_RETAINED_EXECUTION_UNSECURED, not safely frozen. PRESERVED_STOPPED needs proof
that no in-flight execution request,callback/private action/thread plan autonomously
resumes at that particular boundary. Neither blanket event draining nor simply ceasing
event consumption establishes it. Collector crash/external termination survival remains
outside this normal-failure policy; QSetDetachOnError:0 is not universal crash safety.

## Acceptance and separate final review

| ID | Requirement | Result |
|---|---|---|
| CL01 | Finite existing exec-entry→READY interval, separate later phases | PASS ordered journal/source/result correlation; individual causal join UNKNOWN |
| CL02 | One row per installation episode; responses/backend refs | PASS12 rows,6 sites, no leak inference |
| CL03 | Every actual execution packet in interval | PASS12 rows; responsible API/plan/public disposition UNKNOWN |
| CL04 | Read/mapping purpose limits and malformed text preserved | PASS inventory; mapping/service footprint NOT_CERTIFIED |
| CL05 | Smallest missing fields and stop-at-gap decision | PASS explicit requirements; STOP_RETAINED_LEDGER_ATTRIBUTION |
| CL06 | Supervisory channel and no-autonomous-resume distinction | PASS design only; implementation/Apple-state invariant BLOCKED |
| CL07 | Extractor behavior and independent expectations | PASS6 pure tests; real journal rows manually cross-checked |
| CL08 | Final review/pins/status/clean handoff | PASS scoped checks; no runtime readiness claim |

Final review checked bounded16MiB Latin1 journal decode,2048 packet inventory,
installation generations, duplicate/history echoes, outside-interval exclusion,
response ambiguity and nonpromotion of chronological correlation.6 tests cover
normal/remove/reinstall,echo suppression,active duplicate refusal,batch decode refusal,
wrong/missing boundary and unknown response. Batch parser intentionally refuses rather
than ignoring members. No actual batch installation found in retained profile.
O(n²) searches bounded by2048 requests; helper is offline only, not an AE log firewall.
Unmatched removal/pairing and absence of image decoding cannot prove physical site
state. Source/packet digests retained; full raw evidence unchanged. New source has no
debugger/process/network execution. Native source unchanged; no native tests rerun.

[Ordered ledger](research/startup_READY_ledger.json). Scanner exit1: existing run_terminal_integration.py21 no_ratelimit_auth reviewed false
positive (local journal launcher, no HTTP/auth endpoint). New helper included.
[Separate source-bound review](research/startup_READY_review.json). Scanner results
cannot certify causal IDs, host reads or stopped state.
C1 PARTIAL; C2 NOT_RUN; late registration BLOCKED. No new direct D/C observation,
owner/retain/live membership/generation/startup-writer bridge. Next finite block:
implement/test pure channel supervision independently; identify availability of the
missing diagnostics in the exact Apple runtime before proposing any new execution.
