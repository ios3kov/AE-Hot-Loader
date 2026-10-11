# C1 — independent RELEASE implementation — 2026-10-11

Baseline4031bc7, rules11.1.0, research branch. Direct user “разрешаю” accepts the
one-session disposable failure disposition in the linked proposal. Authorization
is recorded, unconsumed: zero AE episodes launched. This is not technical admission.

## Implemented scope

TerminalReaderGate no longer invokes Match solely on stop return. It freezes the
anchor/deadline, consumes independent RELEASE, then rechecks thread/SP/FP, active
context/state, unchanged deadline and allowed predicate. A callback cannot renew
the deadline or fabricate Released state. Clock uses mach_continuous_time on Apple;
installed SDK mach/mach_time.h says it advances during sleep. Actual lid-close testing
NOT_RUN. Conversion uses widened arithmetic with fail-closed max time on failure.

IndependentRelease serializes producer-owned nonce/PID/birth, fixed deadline, all9
anchor words and SHA256 of a canonical decimal anchor representation. Exact byte
comparison avoids accepting incoming fields as producer authority. A read-only FIFO
fd is duplicated CLOEXEC/nonblocking. At most the expected frame (<=1024 bytes) is
accepted; EOF is mandatory. Duplicate, extra/truncated bytes, wrong tuple, empty EOF,
missing EOF and timeout refuse. Poll intervals never renew the deadline. An attempted
consume is one-shot even on failure. Parent must own the inherited writer and close
it after one message. FIFO type alone does not prove private launcher provenance.

Opt-in plugin reads the declared inherited fd; missing/invalid fd refuses before
stop/call. READY adds the frozen deadline and anchor digest. A dedicated Refusal
catch marks consumed/failed, cleans owned resources under the guard, journals refusal
if possible and returns through the existing outer wrapper. It never invokes the
generic failure branch's ObserveMarkerStartup. Unexpected gate exceptions also reach
this dedicated refusal. No successful callback or zero-call claim is made for an
exception after the actual Match began.

## Acceptance/evidence

| ID | Criterion | Result |
|---|---|---|
| IR01 | stop return without RELEASE cannot call Match | PASS owned gate controls |
| IR02 | exact RELEASE once; wrong/replayed/expired/absent refusal | PASS 19 pipe paths; 12 gate modes |
| IR03 | deadline/context/exception refusal | PASS native and ASan/UBSan |
| IR04 | actual inherited pipe, separate producer process | PASS 4 fresh owned episodes: valid=1 call; wrong nonce/duplicate/absent=0 |
| IR05 | normal runner cannot silently launch this profile | PASS existing refusal regression |
| IR06 | fresh plugin/ancestry | PENDING build after clean source commit |
| IR07 | actual AE transport/service/observer admission | BLOCKED; implementation does not supply this evidence |

[Separate review and evidence pins](research/independent_release_review.json).
Owned native records: build-ae-hot-loader/independent-release-validation-v2-4031bc7.
Earlier controls/evidence preserved. Six snapshot decoder regressions PASS.
Scoped text scanner exit0; native headers are unsupported by that scanner and have
separate manual review/native controls. Not a native safety or release certification.

## Remaining boundaries

No AE, debugger, install, Apply/render/private call or hardware experiment performed.
No launcher implements the inherited channel for AE yet. Parent-controlled pipe
provenance and backend service envelope are still technical gates. Existing preserved
profile remains STOP; an approved disposable profile is not silently substituted in
old runner contracts. Build/ancestry receipts must match a new configured binary.
C1 PARTIAL; C2 NOT_RUN; direct D/C and startup-writer identity unchanged.

Next: clean-source offline candidate build and fresh file-only ancestry; then evaluate
what still blocks the one approved host episode. No second approval for the already
accepted disposition is needed within that one episode's scope.
