# C1 — Historical suite-pointer attribution reuse, 2026-10-10

## Outcome and scope

**PARTIAL_CONDITIONAL_ATTRIBUTION.** Reused the existing genuine SDK startup
observation; no new enumeration, debugger operation or AE launch. Next/Match
acquisition-time slot values equal the original same-run dladdr receipts and
conditionally map to the pinned AEGPDriver entries. Full loaded-image identity
at invocation time and downstream indexed-reader execution remain UNKNOWN.

Baseline `3129e5b`, clean `research/ordinary-plugin-discovery`. Adopted Rules11.1.0
source `04b606845e0f73ab28b9807bb45682eae4d6ce34` entrypoint/Process1,10,11
restored from the correct local rules checkout; latest main was not adopted.
Context-discipline and production-engineering applied to bounded artifact reuse,
source fidelity, scanner and separate final review. C1 PARTIAL; ordinary late
append BLOCKED; C2 NOT RUN. No production source change, install, push or release.

## Acceptance and actual checks

| ID | Acceptance | Result and limitation |
| --- | --- | --- |
| SA01 | Bind selected receipts to one process/run | PASS: build734c0a1 / run511e21933ab544898709a3bf89c149e9, PID95985, birth1791606205118105; launch/provider/observation agree |
| SA02 | Reuse genuine acquired-suite values | PASS: Effect Suite5 recorded Next/Match equal their original provider receipts |
| SA03 | Verify arithmetic and pinned executable entries | PASS conditional on dladdr base identifying mapped header and pinned file correspondence; values below |
| SA04 | Separate file UUID from runtime UUID | PASS review; runtime UUID missing in these raw receipts, full same-run identity UNKNOWN |
| SA05 | Inspect exact historical caller | PASS: Git source digest equals original build manifest; source reloads the slot at invocation |
| SA06 | Establish logged pointer equals called pointer | UNKNOWN: acquisition-time value alone does not witness the later reload; no per-call pointer receipt |
| SA07 | Establish actual FLT-reader execution | UNKNOWN: no paired executed-edge receipt; original-file route remains static |
| SA08 | Preserve evidence and review final claims | PASS bounded verifier and scanner exit0; no promotion of attribution into lifetime/member identity |

## Primary receipts, not the derived map alone

Original directory:
`build-ae-hot-loader/startup-calibration-511e21933ab544898709a3bf89c149e9`.
Read `manifest.json`, `live/launch.json`, `control/suite`, original
`control/provider-next`, `control/provider-match`, and `control/names-0..2`.
The bridge-route packet's `actual-observation.json` and `actual-provider-map.json`
are reconciled against those originals, not treated as independent observations.

| Slot | Runtime pointer | Recorded dladdr base | Pinned preferred TEXT VM | Conditional unslid entry |
| --- | --- | --- | --- | --- |
| Next |0x30cb5620c|0x30cb14000|0|0x4220c|
| Match |0x30cb56554|0x30cb14000|0|0x42554|

For this file `__TEXT.fileoff=0`, executable protection is present and the
preferred TEXT VM is zero. Under the mapped-header interpretation,
slide=recorded base−preferred TEXT VM and unslid P=P−slide. Both results are exact
function starts in the pinned executable segment. No guessed PAC mask was used.
This establishes arithmetic consistency, not a newly observed runtime UUID.

AEGPDriver disk SHA256
`3d7a4a24505bb06d19509da4bacf963cf5e0b2b647a0791cbfdeccf6f496e778`,
arm64 file UUID `a1e61d11-11e0-31e5-80fc-1a594c5d1f31`, freshly verified against
the prior pins. These are **file** facts. Original provider records contain only
build/PID/birth/status/address/base/offset/path/ownership; they do not contain
loaded UUID, architecture subtype, segment ranges or load generation.
`ownership=NOT_ACQUIRED` concerns provider metadata; it does not deny the
separate successful Effect Suite lease established by the caller design.

No matching FLT load record or load/unload interval is established in the selected
packet. This is a bounded packet finding, not a claim that none exists anywhere
in the entire historical evidence collection. A file hash cannot establish
unchanged mapped executable bytes.

## Actual called-pointer provenance

Historical CalibrationObserver.cpp was recovered from source commit734c0a1 and
checked against its build manifest digest. Suite<T> obtains a successful suite
and retains its lease. Backend records `e->AEGP_GetNextInstalledEffect` and
`e->AEGP_GetEffectMatchName` during construction; Next/Match subsequently invoke
`effect_.value->...`, reloading the table slot. There is no per-call slot-value
receipt in this trace_identity=false run. Const client access does not prove
host table immutability. Thus the same-table/source connection is established,
but exact acquisition-value→executed-target continuity is not independently
observed. Three complete snapshots establish successful enumeration/results;
they are not a monotonic call-ID/in-flight journal of every operation.

The three existing snapshots retain key796/count787 and their original scope.
Selection by match name does not prove independent ordinary module/descriptor
identity. No fabricated private index or fresh invocation was used.

## Static bridge and execution boundary

The existing pinned bridge is preserved in
[Effect Suite reader bridge](C1_EFFECT_SUITE_READER_BRIDGE_2026-10-04.md):
AEGPDriver Match42554 → FLT import → FLT_InqPFInfof674 → checked lookup97ecc →
GetInstance458c/GetFilterFromIndex4b9c. Import metadata identifies the static
library/symbol, not this run's dynamic resolved target. This block adds no
executed downstream edge or retention at4c14, and supplies no complete static
inevitability argument for captured inputs/bindings/alternative return paths.

Accordingly:

```text
acquisition slot ↔ same-run dladdr value: PASS
arithmetic ↔ pinned function entry: PASS_CONDITIONAL
same-run loaded UUID and mapping-validity interval: UNKNOWN
acquisition value ↔ actual invoked slot value: UNKNOWN
actual FLT indexed-reader execution: UNKNOWN
continuous descriptor lifetime / usable state / publication identity: UNKNOWN
AE execution in this block: NOT RUN
```

## Next finite task

Do not repeat enumeration alone. First prepare the missing metadata/call receipt
contract in the owned AEGP: same process/birth/run, successful suite acquisition,
one captured local function value used by the actual public invocation, bounded
entry/return/output records, and admitted loaded-image identity/segment/generation
records. Loaded metadata must use a reviewed supported API; no private-object
dereference or guessed pointer transformation. Treat image replacement, absent
UUID/segment provenance, malformed output, reentry or pairing loss as refusal.
The source-level local-function capture changes must receive their own checks;
historical PASS cannot verify new bytes.

A later debugger-free run would address public call/provider attribution only.
Downstream FLT execution still needs separately admitted observation or a closed
input-specific static inevitability proof. Existing physical debug-state and
LLDB internal-operation gates remain open; no private-window admission is implied.

## Evidence and separate final review

Private `build-ae-hot-loader/suite-attribution-3129e5b/verify.py` and
`verification.json` preserve source hashes, receipt hashes, exact arithmetic and
explicit unknowns. `historical-caller.cpp` is a recovered evidence copy, not an
implementation change. Scanner `suite-attribution-scanner-3129e5b.json`: exit0,
no findings or inventory omissions in its selected text scope; not runtime proof.
Separate review requires raw-vs-derived distinction, file-vs-loaded identity,
reload-vs-called pointer distinction, address-vs-execution distinction and no
lifetime/member promotion. Product build and AE runtime checks NOT RUN because
this block changes only documentation and an offline evidence helper.

Private archive `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-suite-attribution-3129e5b.zip`; SHA256 `8986e76c585b9f5970cf0480f6a791af3013f93276877187a6ac04934a434ea6`.
Five preserved files plus digest manifest; CRC and all member digests PASS.
