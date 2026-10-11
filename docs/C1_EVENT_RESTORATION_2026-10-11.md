# C1: consumed stop event and immediate restoration — 2026-10-11

Baseline `c14fd4b`, research/ordinary-plugin-discovery. Adopted rules11.1.0 remain
pinned at04b6068; context-discipline/production-engineering behavior workflow applied.
One corrected run was authorized on the retained disposable owned fixture. AE NOT RUN.

## Observable acceptance and actual result

| ID | Requirement | Result |
|---|---|---|
| ER01 | Exact installed2103 setting/API availability | PASS local declarations and isolated no-target setting query |
| ER02 | One primary listener; consume matching non-restarted stopped event | PASS genuine READY stop13 and selected stop14, UniqueID1 |
| ER03 | Selected thread, reason and breakpoint/location, unchanged stop during capture | PASS thread13443197, breakpoint/location1/1; before/after StopID14 |
| ER04 | Disable delayed updates before installation and retain effective readback | PASS target-local false setting before launch and readback before selected install |
| ER05 | Full executed q0 and fixture-specific attribution | PASS exact16-byte oracle, frozen72-byte anchor, one16-byte saved frame and operands |
| ER06 | Actual restoration while stopped before terminal teardown | PASS online raw receipt and independent full-journal ordering; no flush trick |
| ER07 | Exact target/backend closure, no collector continuation after hit | PASS PID75074 and server75075 absence; worker returned0 |
| ER08 | Negative regression and separate source-bound final review | PASS30 terminal methods +6 raw-journal methods; syntax/diff checks |

## Changes and scope

`terminal_stop_events.py` is the common primary-public-listener event boundary for
initial launch, READY and capture. It requires the state-change bit and the exact
process UniqueID, rejects restarted/stale/inconsistent stops and unexpected process
identity, and does not require a running event. Non-state process events are bounded
and recorded. No unexpected genuine stopped event is silently skipped. Event/episode
limits remain fixed; no competing execution owner or auto-continue callback is added.

`terminal_sb_adapter.py` records every relevant thread ID/reason/data before refusing,
checks both breakpoint and location IDs, obtains fresh thread/frame objects after the
consumed stop, and requires unchanged stopped state/StopID after register/frame reads.
No read is accepted merely because a remote T05 exists. Fake controls cover restarted
stops, foreign events, changing StopID, wrong location and settings readback.

`terminal_breakpoint_policy.py` changes only this standalone debugger target's
`target.process.use-delayed-breakpoints`, then checks exact false readback. It is set
before launch and checked again while stopped before selected creation. No user/global
configuration file is changed. A fresh episode is used; this does not claim to flush an
already queued deletion. No dummy point, direct protocol z0 injection, Continue/step,
async-mode switch or detach is used as a removal trick.

## One genuine corrected episode

Retained executable is unchanged: SHA ebac4a4a… and UUID a150c0dd… from the earlier
owned control. All source/runtime hashes were checked before launch and independently
rechecked afterwards. Private evidence directory:
`build-ae-hot-loader/terminal-integration-e67886d1`.
[Runtime and raw-journal receipt](research/terminal_event_restore_receipt.json).

Exact target75074 arm64 / debugserver75075 arm64e; server SHA6e8ab0f0….
Initial stop1 → genuine READY stop13 → selected consumed stop14. Setting false is
retained both before launch and at installation. One selected Z0 at0x102bd44f4;
one controller RELEASE; selected reason3 with data[1,1]. Captured q0:
`887766554433221100ffeeddccbbaa99`.
These are fixture constants1122334455667788/99aabbccddeeff00, not AE descriptors.
The one-frame relation, actual x0/x1, immutable anchor and Invoke continuation are
verified from the independent retained instruction/fixture contract. AE's eight-frame
manifest and actual D/C were not inspected.

Selected deletion now appears as its own z0/OK before terminal teardown. The online
controller obtained trap→original raw reads, exact four-byte write/cache success and
RW→RX restoration before invoking closure. Separate replay confirms installation,
RELEASE, hit, removal and Kill ordering; no collector execution request occurs after
selected hit. Actual process/backend absence is confirmed. Standard backend Kill has
its own internal suspend/resume/signal behavior; zero backend transitions are not claimed.

The installation profile permits the known VM_PROT_COPY fallback: initial prot3
fails, prot19 succeeds and final prot5 succeeds. This is the already explicit owned
software profile, not a silent relaxation or AE protection guarantee.

Previous `terminal-integration-o1wq2enw` refusal remains unchanged. Because event handling
and deletion policy changed together, this success does not isolate the earlier root
cause. It establishes that this corrected integrated mechanism worked in one episode.

## Separate final review and checks

30 terminal test methods and6 raw-receipt methods PASS; Python syntax and diff checks
PASS. Scoped scanner inspected70 files; raw exit1 retains the same reviewed false
positive (`vibe.no_ratelimit_auth`, runner21). This local artifact/profile construction
is not a network/auth route; no rate-limit repair or scanner suppression is justified.
No release-readiness assessment is claimed.

[Final review](research/terminal_event_restore_review.json) binds current source hashes,
actual run-profile/results and check scope. Review preserves the separate fixture/AE
frame contracts, phase gates, explicit terminal authority and fail-closed cleanup.
Installation was reviewed only through its completion, then restoration separately;
passing a complete lifecycle journal to the installation-only validator correctly
refuses later mutation and is not grounds to weaken that validator.

## Next finite boundary

The genuine owned controller/event/removal integration is now closed for this episode.
Do not run another generic fixture to repeat this result. Hardware-only route remains
STOP_CURRENT_HW_OBSERVER_ROUTE. AE stays PREPARED_NOT_ADMITTED: configured host artifact,
actual same-run mapping/binding evidence,200-byte access/ancestry policy, debugger
service scope and safe host disposition still need their own admission.
Fixture Kill authority does not authorize force termination of AE; user-owned projects
and existing sessions remain protected. Resolve the host disposition before launch.
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN. No startup-writer identity,
C→D ownership, strong retain, generation continuity or live vector membership follows.

Suggested targeted question:

> Our exact Apple LLDB2103 owned integration now passes: consumed non-restarted stop,
> full q0/ancestry, immediate software removal with raw restoration before closure.
> Next is one own-marker AE lookup at FLT+0x4c00 with a frozen anchor and eight-frame
> manifest. Fixture Kill authority does not extend to AE; only normal quit of an
> identified owned diagnostic session is authorized. What is the smallest safe
> host disposition/admission plan? Distinguish terminal capture from a separately
> admitted restore-and-continue profile; do not assume quit is serviced while AE's
> main thread is debugger-stopped. Keep writer identity and generation UNKNOWN.
