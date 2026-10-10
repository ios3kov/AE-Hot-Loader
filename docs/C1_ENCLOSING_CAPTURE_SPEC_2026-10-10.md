# C1 — Enclosing construction capture preparation, 2026-10-10

Baseline: `4ceb309884e03595170dd82d904a83574e69ebdf`, branch
`research/ordinary-plugin-discovery`. Rules 11.1.0 remain pinned by AGENTS.md.
Scope: file-only mapping of the successful owned pinned-outer scheduling pattern
onto one candidate FiltSetup construction→writer episode. No AE execution,
private invocation, observer admission, installation or render this block.

## Acceptance and result

- EC01 PASS: revalidate original FLT SHA/arm64 UUID and direct call targets.
- EC02 PASS: choose exactly one enclosing caller and distinguish its continuation
  from descriptor/control-block constructor continuations.
- EC03 PASS: record decoded frame changes and normal epilogue; runtime pairing UNKNOWN.
- EC04 PASS: preserve numeric local windows and explicit earliest refusal boundary.
- EC05 PASS: separate preparation from an executable capture schedule. `launch_ready=false`.
- EC06 NOT RUN: same-run construction→writer witness, physical debug-state coverage,
  genuine acquired Effect Suite lookup and late-add/render acceptance.

C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.

## Source pin and caller selection

Original file: `/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Frameworks/FLT.dylib`.
SHA256 `227f0688d4272b1c0be2b2066d53b702e2363fca6002f873ea0acdc6a4d01256`;
arm64 UUID `c8786a71-e313-3b20-9494-359fb56d705a`.
All PCs below are unslid FLT virtual addresses, not live process addresses.

Selected resource caller: `8d084`, word `94000073`, directly calls `8d250`.
The continuation is `8d088` (word `39c11fe8`). The seven-instruction local
argument window `8d06c–8d084` sets x3/x4/x5 to zero. Therefore this selected
call supplies no D/C owner and selects the fresh branch if executed as decoded.
It does not independently identify our ordinary effect or prove execution.

Alternative setup caller: `8f1ac`, word `97fff829`, also directly calls `8d250`;
continuation `8f1b0` (word `b4000175`). Its six-instruction local argument window
`8f198–8f1ac` sets x4/x5 to zero. This caller is revalidated but is not combined
with the selected resource episode.

**H0 must pin `8d088` throughout the selected episode.** Descriptor constructor
return `8d2d0` and control-block constructor return `8d2dc` are child boundaries,
not this enclosing RA. RA is normal enclosing completion, not registration success.

## Frame and conditional H1 windows

The 18-instruction FiltSetup prefix `8d250–8d294` subtracts `60` then `2d0`
from SP. For entry SP S, body SP is S−330, FP S−10, and saved LR S−8.
The eight-instruction normal epilogue `8de54–8de70` restores the frame and returns.
This is decoded frame arithmetic; it does not prove the saved LR or owner survives
all intervening calls, or supply a live invocation discriminator.

Use the [18 existing numeric windows](C1_NUMERIC_CAPTURE_WINDOWS_2026-10-10.md),
now with enclosing H0 fixed at `8d088`. H1 would observe fresh selection, allocation,
descriptor construction, C construction, completed pair, selected resource AddEffect
arguments `8e3e8–8e404`, AddEffect entry `8b2d4`, writer arguments `8bd84–8bd8c`,
writer entry `5014` and fast-path pair consumption `5064–5070`.

At `8d2d8`, the call is to owning-wrapper constructor `92ab8`, not the D constructor.
D constructor call is `8d2cc→5cc60`, with the previously resolved thunk to `5cae4`.
Provider `8e68c` and version-11 `8e05c` AddEffect calls remain distinct alternatives.
Actual resource selection, miss/admission branches and uninterrupted D/C provenance
through AddEffect remain UNKNOWN. No closed CFG/live path is claimed.

Endpoint is stop at `5074`, after selected fast-path D/C slot stores and before
retain/end publication. This endpoint concerns consumption of the selected owner,
not owning append completion, full registration, SDK lookup or rendering.

## First refusal and coverage limit

The first unclosed interval is allocation call `8d2c4→a7158`, expected normal
continuation `8d2c8`. Before skipping it, establish actual binding, generation-bound
return pairing, allocation provenance/lifetime and relevant reentry/unwind effects.
The first unresolved indirect PiPL call `8d300` is later; it is not the first gap.

Seven previously open intervals remain: D allocation, nested D mutex constructor,
C allocation, setup→resource lane, postsetup, AddEffect→writer and writer lock.
No whole-episode instruction count or execution deadline has been established.
Local counts exclude skipped callee bodies and are not a configured execution budget.

Thread/SP/caller/arguments need a demonstrated generation-bound pairing rule in AE;
fixture invocation IDs cannot be inherited. If a skipped callback can reenter an
unarmed required site, two slots do not establish complete coverage. H0 at RA alone
cannot detect that entry. Reject ambiguous reentry or unexpected unwind; RA with a
pending child means discontinuity UNKNOWN. An escaping outer exception may skip RA.
Do not borrow cooperative fixture cleanup receipts to classify Adobe unwinding.

Physical debug-state coverage UNKNOWN; LLDB internal Z0/memory-operation admission
OPEN; AE execution admission NOT_ESTABLISHED. This is preparation, not a runnable
observer profile. The earliest contract gap is now explicitly ordered.

## Verification and final review

Private evidence: `build-ae-hot-loader/enclosing-4ceb309/verify.py`, `manifest.json`
and `verification.json`, using preserved pinned numeric/input-owner evidence.
Direct BL immediate decoding revalidated nine edges from original bytes. Original
bytes match 39 new window instructions and 160 previously listed instructions.
Source SHA and UUID match. Counts: selected arguments 7, alternative arguments 6,
enclosing prefix 18, epilogue 8. This adds bounded frame/caller evidence; prior
construction/ownership windows are revalidation, not newly discovered behavior.

Separate review checked RA roles, SP arithmetic, selected/alternative separation,
endpoint before retain, and explicit refusal at the earlier allocator rather than
later PiPL call. No passing file check is used as runtime or hardware acceptance.

Both continuation words were separately revalidated. The evidence archive
`private-evidence-2026-10-10/AEHL-enclosing-4ceb309.zip` (outside the repository)
contains eight evidence/dependency files plus a digest manifest; CRC and every
listed file digest passed verification. Archive SHA256:
`486bb8df759701f1b1e643a09a5cf2de0322c3063205196fac2ee8affb31345d`.
No push, merge or release performed.
