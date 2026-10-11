# C1: opt-in guarded Idle integration — 2026-10-11

Baseline25ae27d, branch research/ordinary-plugin-discovery. Adopted rules11.1.0
04b606845e0f73ab28b9807bb45682eae4d6ce34 remain unchanged. Context-discipline and
production-engineering native/behavior guidance applied. Scope: opt-in implementation,
owned offline verification and fresh file-only ancestry. No AE launch/install,
no private host call, no push/merge/release.

## Acceptance and evidence

| ID | Observable requirement | Result |
|---|---|---|
| GI01 | Guarded profile is opt-in, requires terminal/snapshot/lease | PASS builder; default remains macro-disabled; candidate UNCONFIGURED_INERT |
| GI02 | Select actual one-shot CaptureSelected invocation and bind call/episode | PASS source/dataflow review; call1 and selected capture_episode; AE NOT_RUN |
| GI03 | Guard persists through body, exceptions, resource cleanup and journals | PASS source review and pure protocol/native controls under synchronous producer-only premises |
| GI04 | Rejected nested entry cannot clear outer token | PASS actual callback control; failure sticky |
| GI05 | Later witness and consumed branch do not poll or call Match | PASS actual callback controls with Adobe_calls=0; host witness NOT_RUN |
| GI06 | Final guard clear has no subsequent calls/destructors before wrapper return | PASS fresh file-only code review; no asynchronous reentry is a premise |
| GI07 | Fresh ancestry and refusal of historical manifest | PASS12 records/264 collector bytes; two PollNames continuations; pure validator controls |
| GI08 | Fixed phase deadlines, no stop renewal | PASS source review40s selection scope/10s return-cleanup/10s natural-next-Idle |
| GI09 | Exact source-bound build/native checks | PASS clean source a22da12; manifest/binary hashes below |
| GI10 | Separate final defect review and scoped scanner/tests | PASS bounded review; scanner finding triaged; native/live scope kept separate |

## Exact final candidate

Source a22da12a41067a14c23caf22f2f2aa31fa5dc513. Build directory:
`build-ae-hot-loader/startup-calibration-783f0ae3c709428d986643cce56d299f`.
Manifest SHA25660bed5a78670bb41328805eb94ecfdc47fa3ea7ddfb653677cb3d1c723d33efd.
Observer SHA256e7fa97d4ae1f4638e0875e7b2c75d0b77adbf245fa25fb6a0b2b35994db0208a,
UUID8808bec8-d788-41e3-8da7-71a7deeb7704, arm64. Candidate remains inert/unconfigured.
All builder offline_tests completed, including ASan/UBSan native Idle protocol and
actual callback own controls, fake SDK acquisition/backend/frame/request checks,
independent pixel oracle, leased provider and snapshot checks. No actual Adobe calls.

The external source advice was used as a bounded capability design, not host proof.
Idle wrapper delegates body/cleanup to GuardedIdleDispatch and IdleBody. SelectCurrent
runs after unique marker selection immediately before the one-shot Match. Paired
status return and cleanup must precede ready. Cleanup failure or any reentry poisons
the witness. The later natural entry writes only one receipt; subsequent entries
never resume polling. Thread receipts consistently use the kernel thread ID.

The producer state is not cross-thread synchronized. Worker callback returns before
state access. Protocol initialization performs allocation before Enter; absence of
initialization reentry is an explicit premise, not an established AE contract. Ordinary
synchronous return/no signal or Mach-handler reentry across final-clear epilogue remain
premises. No public previous-Idle-return guarantee is inferred from SDK registration.

## Fresh machine-code review

EntryPoint aa4/aa8 constructs x1=Idle1728; a98 loads the acquired RegisterIdleHook
slot and ab0 calls it. This is file-level argument dataflow, not live registration.
Idle177c calls FinalLeave51ac. Its active-field clear5240 is followed only by scalar
loads/stores/arithmetic and one local branch through RET526c. Wrapper1780→1790
contains local branch, scalar result load, FP/LR restore, SP restore and RET: no helper,
logging, destructor or fallible cleanup. Raw words and pin are retained in
[ancestry manifest](research/guarded_idle_ancestry.json).

Final candidate changed IdleBody/Dispatch stack frames compared with the intermediate
7759212 candidate. Final saved FP positions relative to reader SP:
20,a0,120,1e0,330,360,3c0,870,f40,1520,1c00,2090; last parent20e0 is Idle FP.
The12 saved records occupy192 requested bytes; owned anchor72 gives264 bytes.
These are disjoint bounded reads, not a264-byte contiguous stack dump. The prior
8-record/200-byte profile is inapplicable. Both real IdleBody→PollNames call sites
are retained. No guessed host-return frame was added.

File-only arithmetic PASS is not live frame lifetime, access permission, executed
ancestry or an observer receipt. Collector264 bytes do not bound debugger service
traffic. Exact loaded code/binding applicability and backend operations need separate
admission. Hardware-only route remains STOP_CURRENT_HW_OBSERVER_ROUTE.

## Final review, corrections and checks

Separate review examined ownership/token discipline, error/catch order, cleanup and
journal side effects, thread identity, deadline units, native final tail, alternate
caller sites and64-bit overflow. Corrected generated-header test include, incorrect
pending-frame test variable and final frame positions; respective checks rerun.
Separate deadlines replaced the overly broad single return/Idle budget. All logging
and resource destruction remain before FinalLeave. Tested witness journal failure
cannot produce an accepted completion. No strong-owner or startup-generation claim.

29 Python methods PASS: guarded_reader_frames,terminal_controller,continuing_observer,
sw_terminal_receipt with PYTHONPATH=tests. Validator refuses each changed FP/LR word,
wrong anchor, overflow, old count and old byte budget, and accepts both reviewed
PollNames continuations. All builder native/snapshot checks PASS for exact candidate.
Scanner: ordinary_discovery exit1,76 supported files/63 unsupported, one existing
vibe.no_ratelimit_auth at run_terminal_integration.py21. Reviewed as false positive:
local fixture source journal preparation, no HTTP/authentication endpoint. Calibration
scan exit0 over8 supported Python files/15 unsupported; it does not inspect native
C++/headers. Native review/sanitizers are separate evidence. Release readiness unassessed.
[Source-bound separate review](research/guarded_idle_review.json).

Intermediate incomplete build directories preserved: 0bc91b8f… missing generated
snapshot include;157e9655… wrong test variable. Short expected-commit preflight refused
before build. Successful7759212 build8b1e6c… and its ancestry remain preserved in its
build directory, superseded only as current candidate. Initial test invocation used
an incorrect import path/module list; corrected29 methods passed. Nothing launched AE.

## Finite next block

1. Admit the new exact264-byte collector scope, frozen anchor lifetime and frame
   validity separately from debugger image/service traffic.
2. Produce a finite service-operation envelope for pinned LLDB/debugserver:
   attach/stop/registers/specified reads/one patch+restore/cache/protection/one original-PC
   Continue/normal-exit/closure. Deny unexpected stops, targets or missing receipts.
3. Specify current callback receipt consumption and identified clean blank-project
   normal quit while attached, with fixed deadlines and failure disposition. No Kill,
   live detach, PC edit or implicit continuation is introduced.
4. Only after those gates: configure fresh exact plugin/marker identity and run one
   admitted AE episode. The generic startup runner continues to refuse terminal profiles.

C1 PARTIAL; C2 NOT_RUN; late registration BLOCKED. Actual D/C load, C→D management,
strong acquisition, live indexed bounds, generation continuity and startup-writer
correspondence UNKNOWN. This block closes offline integration/fresh ancestry only.
