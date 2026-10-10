# C1 — Selected SDK callback scope: stop decision, 2026-10-10

## Outcome

**SELECTED_CALLBACK_HAS_NO_ESTABLISHED_OWNER_HANDOFF.** The chosen current own
callback genuinely calls the acquired SDK suite by design, but its incoming data
and retained own state do not supply a descriptor/control-block pin across startup
publication. The one inspected natural candidate, FindFilterIndex's FindFilterPtr
result, releases its local contribution before returning a scalar index. No join
between that candidate and the callback is established.

**Stop this selected callback/local-handoff search.** Do not expand it into all
registry mutators or add an artificial retain/private lookup. Map contribution
survival remains UNKNOWN; this result does not prove no other natural owner exists.
C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

Baseline `c76c8359939b9e5123103fadd6d5b62174cee6e4`, clean branch
`research/ordinary-plugin-discovery`; Rules11.1.0 pinned
`04b606845e0f73ab28b9807bb45682eae4d6ce34`. Context-discipline and
production-engineering/native review applied. File/source-only; AE NOT RUN,
no process memory, private invocation, injected pin, install, push, merge or release.

## Checks against the six-step requested plan

| Step | Actual scoped result |
|---|---|
| Select one real SDK-calling own callback | PASS: CalibrationObserver::Idle → PollNames → startup_names::Observe → Backend::Next/Match |
| Inspect its inputs and retained objects | PASS source inspection; no D/C owner-bearing input identified |
| Inspect one existing candidate handoff | PASS original40-instruction FindFilterIndex body; actual callback connection NOT_ESTABLISHED |
| Establish publication/lookup overlap | NOT_ESTABLISHED; selected current path does not provide it |
| Establish usable-state/member correspondence | UNKNOWN; lifetime gap unclosed, no live state/member witness |
| Preserve evidence and decide stop/change | PASS: stop the selected owner search; do not infer full C1 acceptance |

## Actual owned callback and lifetime

Current source links:
- `experiments/startup_calibration/CalibrationObserver.cpp`: Suite acquisition/
  release214–236; Backend fields251–269; public Count/Next/Match377–399;
  PendingNames739–748; PollNames785–845; Idle848–915; registration919–941.
- `experiments/startup_calibration/NameProjection.hpp`: Entry/Snapshot values;
  Observe45–82 calls Count, enumerates from0 through Next and passes the returned
  cursor to Match and Name. Numeric keys are not constructed from FLT indices.
- `experiments/startup_calibration/CalibrationCore.hpp`: separate subsequent
  calibration/action path; it is not used to invent a pre-enumeration D owner.

Idle's refcon parameters are unnamed/unused. RegisterIdleHook passes null idle
refcon. EntryPoint saves SPBasicSuite and plugin ID, registers Idle and publishes
ready; it does not pass a selected D/C pair into the callback. Idle constructs
PendingNames/Backend after validating the request; later PollNames calls Observe.
PendingNames may retain Backend across scheduled idle samples, but Backend owns
suite leases, project/control state and later optional applied-effect handles,
not a selected registry map owner's demonstrated contribution.

Suite<EffectSuite5> calls successful AcquireSuite and later ReleaseSuite. This
owns the suite lease, not the installed descriptor. Backend Next and Match call
that table and copy the public name output into own strings. Snapshot entries
store keys and copied strings. Neither strings nor repeated equal keys pin D.
Backend reference_ starts null; Apply and get-layer-effect paths are separate
from the selected read-only registry-observation flow. Existing layer effect refs
are not retroactively credited to startup publication.

idle_active/consumed guard our callback's own reentry and request consumption.
It does not establish host map stability, Q lifetime, descriptor state or absence
of host reentrant mutation. Main-thread execution does not supply that contract.
Host dispatch's enclosing phase remains UNKNOWN; source inspection does not prove
our Idle runs inside a surviving FiltSetup/AddEffect owner scope.

Historical read-only startup evidence (source734c0a1..., run
511e21933ab544898709a3bf89c149e9, recorded in bridge-route-2026-10-10-5df2cfa)
shows key796/count787 across three samples. Its explicit limits exclude internal
owner/writer/late-add proof. It is not a new run or verification of current source
binary, and supplies no missing startup→callback owner handoff.

## One bounded natural private candidate

Original FLT hash/UUID remain those pinned in prior reports. Complete selected
FindFilterIndex4f74–5014 was checked against original file bytes (40 words).
At4f84 it supplies own stack output via x8;4f88 calls FindFilterPtr4c4c. On hit,
it reads D+218 at4f94 and computes scalar index at4f98. Local C is loaded from
SP+8; if nonnull,4fbc decrements its contribution before the function returns
signed16 scalar index at4ffc/500c. Last-count disposal4fd4 and weak cleanup4ff8
are separate relevant callback effects, not guaranteed harmless.

Thus this inspected result's local scope does not carry a demonstrated owner out
to the later public callback. It is **not established as part of the actual chosen
SDK Match path**: prior original-provider analysis sends Match through indexed
lookup, not a required FindFilterIndex→map pin. Do not splice these independent
paths together or privately invoke FindFilterPtr to manufacture the overlap.
Unknown transitive callbacks/other callers are not an exhaustive absence proof.

## Decision and next boundary

All three proposed conclusions remain separate:
1. D storage lifetime: no verified spanning C→D owner chain.
2. D usable state: no setdown/state interval closure.
3. Published member→SDK-selected slot: no executed generation/ordinal correspondence.

The promised bounded owner search is finished with a negative suitability result
for the selected inputs/local handoff, and UNKNOWN for global map survival.
Next work should reassess the smallest **admissible observation capability** for
separate natural writer/publication and genuine SDK-reader receipts. Such partial
receipts can establish individual executed transfers; they must not be called a
continuous same-generation bridge until the actual gap is closed. Preserve current
physical-state/backend-operation gates and do not launch AE with an unadmitted
profile. Another generic fixture, allocator/kernel detour or all-mutator inventory
is not the next task.

## Verification and separate final review

Private `build-ae-hot-loader/callback-scope-c76c835` contains source-digest manifest,
selected original words, bounded helper and verification. Three current source
files are pinned;40 original instructions match FLT bytes. Scoped helper scanner
exit0. Separate review checks: suite ownership ≠ descriptor ownership; copied
strings/keys ≠ pin; our reentry guard ≠ host stability; historical enumeration ≠
current live proof; unconnected FindFilterPtr result ≠ callback input. Product
source unchanged; build/fixture/AE regressions NOT RUN for this source-only block.

Private archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-callback-scope-c76c835.zip`; SHA256 `1a2295e10750f53eca3033251633491d6c65f009e056d86c4682e1f5034e8184`.
Ten files plus digest manifest; CRC and every member digest verified PASS.
