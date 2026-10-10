# C1 — owned two-slot retargeting control

Date: 2026-10-10. Branch: `research/ordinary-plugin-discovery`.
Rules11.1.0 / `04b606845e0f73ab28b9807bb45682eae4d6ce34` retained.
Baseline `afb2a6950276ebf4b0bf07c399c34289a568a248` was clean.
Stage: Development of the owned observer control, followed by bounded Validation.
No Adobe launch, attachment, installation, project change, private call or render.
**C1 PARTIAL; ordinary late append BLOCKED; C2 NOT RUN.**

## Result

Three fresh owned launches passed normal, one-level reentry and planned unwind.
Each observed the actual BL site, matching callee entry arguments and SP, and
the appropriate normal continuation or catch boundary. Independent ordinary
fixture journaling confirmed worker progress and cleanup order. Each fixture
and debugger exited; process absence was confirmed. This is an owned control
result, not an Adobe capture admission or a construction→writer observation.

The scheduler is a deliberately smaller variant of the supplied design:
H0 stays at one shared wrapper BL; H1 is deleted/recreated at entry, continuation
or catch. Parent and child use the same continuation address but different SP
and explicit invocation/parent/depth arguments. The second root invocation
reuses that wrapper and is distinguished by id3. Thus distinct call sites and
distinct parent/child return addresses have **NOT RUN** coverage in this fixture.

## Acceptance and evidence

| ID | Observable requirement | Actual result |
|---|---|---|
| RT01 | Pinned source, exact native runtime and fixture identity | PASS: clean runtime source `771087b77be8133b95efb9f912bb9f49faba11b6`; Xcode LLDB2103.0.34.103 bindings/bootstrap and image SHA/UUID receipts |
| RT02 | Actual call site→entry, not LR alone | PASS: original BL decoded to entry; file PC/UUID at both stops, identical x0–x3/SP, entry LR equals continuation load address |
| RT03 | At most two own logical hardware breakpoints | PASS: every SB creation hardware=true, one location, total≤2; deletion receipts and paired Z1/z1 acknowledgements |
| RT04 | Normal and sequential generations | PASS: id1 then id3, 6 selected captures; both normal continuations |
| RT05 | One nested generation and parent restoration | PASS: id1→id2→id1→id3; 9 captures; completion order2,1,3 |
| RT06 | Planned unwind does not become a normal return | PASS: 8 captures; catch retires2,1 as unwound, only3 completes normally; fixture journal confirms cleanup2 then1 |
| RT07 | Call crossing permits worker progress | PASS: no explicit suspension/selected stepping; all-thread Continue and unsuspended censuses; every entered episode has WORKER_PROGRESS |
| RT08 | Bounded refusal and cleanup | PASS for the observed failures and successful exits; 35s observer, 55s supervisor, 256 events, 4MiB packet/16MiB server limits. Real timeout/forced frozen-worker control NOT RUN |
| RT09 | Negative pairing/protocol checks | PASS: 11 local tests; nine real-journal VALIDATOR_REPLAY mutations refused. They are validator tests, not real debugserver failures |
| RT10 | Regression and separate final review | PASS: 41 relevant tests; receipt review, packet acknowledgement review, original instructions and unwind listing; static scan no findings in supported scope |
| RT11 | Per-thread and task-template physical debug state | UNKNOWN / existing admission BLOCKED; no ARM_DEBUG_STATE64 readback |
| RT12 | AE construction→writer→genuine SDK lookup and late frame | NOT RUN; existing production gates retained |

The offline reviewer was strengthened at `ff1ab1b0eee62ed1239d561d1b260d3d12f2f095`
to replay captured arguments and frame generations. This changed only offline
review, not the fixture or controller executed at771087b. That reviewer was
applied to the final receipts, not relabelled as the runtime source.

## Final runtime identities

Evidence directory: `build-ae-hot-loader/retarget-m4o9keqo/` (private, ignored).
Fixture SHA-256 `77f14976195f77ba7005b2920ee55bacc8cf7b94cc7c8bed1dac8538a4b2b6a3`;
UUID `2c5796c7-df3e-4724-b531-8871f0002300`.
Original sites: wrapper `0x100000620`, BL `0x100000628`, entry `0x100000714`,
continuation `0x10000062c`, catch `0x100000634`. BL bytes `3b000094`.

| Mode | PID / birth | Selected stops incl. launch | Completed / unwound |
|---|---|---:|---|
| normal |57121 /1791657323.245558|7|1,3 / none|
| reentry |57128 /1791657326.156671|10|2,1,3 / none|
| unwind |57136 /1791657327.141762|9|3 /2,1|

The compiled wrapper has one unwind region spanning the BL and continuation.
Early preflight aliases incorrectly introduced zero-unwind regions; removing
the global internal aliases fixed the real uncaught exception. Sites now use
verified prologue offsets and decoded BL, rather than linker function aliases.
Normal/refused preflights and their logs are retained separately.

## Refused attempts and final review

`retarget-stm9zwwi` and `retarget-yu15ypvu`: default-sandbox launches never
captured an admitted call; packet/server logs retain attach failure and exited
state. Launch arguments were corrected to include executable argv0 and checked
through SB metadata. These runs are REFUSED_OR_INCOMPLETE, not scheduling FAIL
or hardware PASS. All processes were absent before further launches.

`retarget-f90j9m4z`: with scoped debugger execution, initial stop was refused
because the collector mistakenly used Linux signal19. It now uses native
`signal.SIGSTOP` (Darwin17) and records the stop metadata. Detach succeeded;
fixture ran to completion and process absence was confirmed.

`retarget-q08z1ezd`: first successful matrix. Final controller changes closed
terminal pending requests, checked stop epoch after capture, and capped the
server log; final matrix `retarget-m4o9keqo` passed on the committed changes.

Final review rejected nine modified copies of the real reentry receipt: third
logical slot, own software fallback, failed deletion, altered call argument,
stale stop, suspended thread, missing worker, unsafe cleanup and wrong return SP.
Fixture oracle comparison is ordinary code after completion; it does not replace
the observed call/entry metadata. No collector target-data-memory read is used.
Static scanner covers supported Python/text scope; native correctness was
checked through compilation with warnings-as-errors, listing and real executions.

## Important observer limit

| Mode | Z1 / z1 | Internal Z0 / z0 | x / MultiMemRead / M |
|---|---:|---:|---:|
| normal |16 /14|24 /22|7 /2 /2|
| reentry |21 /19|30 /28|8 /2 /2|
| unwind |18 /16|24 /22|6 /2 /2|

Every reviewed Z1/z1 operation has an OK response. Counts include LLDB's
restoration/step-over operations, not just our logical retarget requests.
The packet log also contains LLDB internal software breakpoint, memory and
selected-thread step-over operations. The controller itself uses no expressions,
ReadMemory, register mutation, selected Step, Finish or run-to-address, and does
not choose a software fallback. These facts **do not** make the whole debugger
hardware-only, zero-memory, or observationally harmless. Internal packet purpose
and target-range admission are not certified here. ACKs are not physical state.

## Next bounded work

Extend the owned control to distinct parent/child call and return sites and an
unplanned unwind/refusal schedule. Map the candidate construction windows to
an explicit two-slot schedule, marking reentry and unresolved targets as refusals.
Keep physical state and debugger internal-operation admission separate; no
automatic AE transfer follows from RT01–RT10. The missing product evidence is
still one actual construction→writer→genuine SDK acquisition episode with a
continuous owning lifetime, followed separately by safe late-add/render tests.

## Private evidence preservation

Archive: `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-retarget-a2958c69.zip`.
Report/source snapshot `a2958c69` and runtime771087b are distinguished in its
manifest. It contains258 original files plus the manifest, including all five
attempt directories, own fixture bytes, packet/server/control logs, reviews,
regression output and supported-scope scanner receipt. No Adobe binary is included.
Archive size1388987 bytes; SHA-256
`2d3685b399ec6337d5cc51808528d8d385192b79aaaa44c2ed0c23028d134d38`.
ZIP CRC and every manifest file size/SHA-256 were independently verified.
This subsequent archive-receipt paragraph is outside the archived snapshot.
