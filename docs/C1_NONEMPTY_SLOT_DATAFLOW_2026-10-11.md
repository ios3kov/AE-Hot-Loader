# Selected Match: bounded nonempty-slot dataflow — 2026-10-11

Baseline721e34b1b4b4fa451a1fb4883921b159a1102982, research/ordinary-plugin-discovery.
Rules11.1.0/source04b6068; Context Discipline and Production Engineering/native
review applied. Development, documentation/file-only analysis; no native product
change, new AE launch, debugger, descriptor-memory read, install or private call.
C1 PARTIAL; late registration BLOCKED; C2 NOT RUN.

## Acceptance and evidence

| ID | Criterion | Result |
|---|---|---|
| SL01 | Reuse exact selected-run evidence without replacing historical journals | PASS: all16 prior receipt sizes/hashes unchanged; strict decoders rerun |
| SL02 | Revalidate instructions and captured code/metadata coverage | PASS: pinned image hashes/UUIDs;34 immutable rows/3316 bytes;705 retained objdump words match current original files |
| SL03 | Identify load, bounds and separate D/C predicates | PASS FILE_ONLY: exact operations below; no inferred runtime bounds or C predicate |
| SL04 | Follow no-load/null and all conservatively admitted catch outcomes | PASS bounded manual analysis under explicitly strengthened premises below |
| SL05 | Distinguish output provenance, slot load, retention and writer identity | PASS separation; no D/C address/generation or writer witness claimed |
| SL06 | Review actual claim and checks separately | PASS scoped review;8 Match and6 snapshot decoder tests PASS; diagnostic Python scanner no findings |
| SL07 | Preserve current plan and finite next step | PASS: status/plan updated; no new general runtime experiment |

Evidence: build-ae-hot-loader/nonempty-slot-721e34b/verify.py and verification.json;
retained match-cfg-9afd533 disassembly/analysis.json; original selected run
startup-calibration-d6bad373a2044a7c821f78013b5f1517 and
selected-match-887dc38/final-review.json. Same original image hashes/UUIDs and
37-row/3340-byte PRE/POST as the [selected-marker report](C1_SELECTED_MARKER_MATCH_2026-10-10.md).
The three runtime slots are decoded as live samples, not compared with disk fixups.
Verification reuses retained independent disassembly, not a newly launched disassembler.
Manual dataflow is not a formal solver or direct execution observation.

## Exact reader dataflow

The observed SDK key796 becomes signed short94 in the pinned Match route.
Reader's selected zero-based candidate is93, not94. No runtime slot address
or valid membership is inferred from that arithmetic.

| Instruction | Operation and consequence |
|---|---|
|4bb4|x20 takes the hidden output address x8 (checker's sp+10)|
|4bcc|Lock helper; may throw, not excluded by ordinary ABI compliance|
|4bd0|zero both output words after Lock returns|
|4bd4–4be8|absolute signed input, subtract1, reject bit15, sxth then mask16|
|4bec–4bf8|load Q+30/Q+38; compare candidate with arithmetic (end-begin)>>4; **B.HI**, not B.HS|
|4bfc|LDR q0,[begin,candidate,LSL4]: actual16-byte slot-pair load|
|4c00–4c04|extract upper word C and test C==0; **no D test in reader**|
|4c08–4c10|if C!=0, atomic increment at C+8|
|4c14|store loaded pair to hidden output|
|4c18–4c2c|Unlock then normal return|

The equality boundary is not rejected by B.HI. This proof does not repair that
check or certify allocation bounds, vector size, membership or ownership.
A loaded pair with D=0/C!=0 is separate from D!=0/C=0. Nothing here establishes C.

## Result transfer and mandatory ordinary descriptor use

Wrapper f68c zeroes its owning-result pair at wrapper sp+18 before the checker.
Checker97f14 zeroes that output again; old-owner callbacks are excluded by the
selected zero incoming C premise. Reader writes a separate checker temporary
sp+10. On normal return, checker97f8c loads that pair,97f90 clears the temporary,
97f98 transfers it into the wrapper output. No ordinary fallback D assignment
appears on this selected route. Checker98038 sets status0 even for a zero pair:
**no-load does not itself imply checker error**.

Wrapper f6dc sends nonzero checker status directly to cleanup/return; Match42624
propagates nonzero status without copying the match output. If checker status is
zero, wrapper f6e0/f6e8/f6ec necessarily takes f7b0:

```text
f7b0 LDR x0,[wrapper sp+18]   # descriptor result D
f7b4 LDR x8,[x0]             # first mandatory receiver dereference
f7b8 LDR x8,[x8+28]
f7bc BLR x8
```

Thus the zero-result routes reach a null receiver dereference, not a validated
normal Match success. Later f7d4/f7e0 also dispatch through D (method+30); its
returned bytes are scanned/copied and converted before f944/f954 sets PFInfo
name type2. Match4262c selects PFInfo+50 and4263c copies to SDK output.
The seq/display-name alternative f72c/f75c is excluded by the captured seq=null
and positive index route. The own caller initializes output to0xff, not a marker.
No preinitialized marker or wrapper fallback is identified in these bodies.
Actual method targets, their byte-source semantics and D generation are **not**
independently captured. The necessary-load argument uses the earlier mandatory
receiver dereference, not a claim to have reconstructed every marker byte.

## Post-entry exceptional routes

Reader LSDA maps4bbc–4bd0 (Lock included) to4c34/action0. Cleanup invokes Unlock
then Unwind_Resume; it does not return the temporary as a substituted descriptor.
Checker's reader-call range97f7c–97f8c maps to98300/action7. Conservatively allow
all shown handler outcomes without relying on unresolved type matching:

- selector3: begin catch, load numeric status at98314;
- selector2: begin catch, translator, copy returned status at98330;
- either reaches98334/end catch; zero status goes directly to98280/return;
- nonzero status either remains nonzero or diagnostic handling returns2;
- other selectors, translator failure and resumption routes propagate/terminate.

These handler bodies do not install a replacement D in the wrapper output.
If Lock throws before slot loading, checker never executes97f8c/97f98, so its
wrapper output remains the previously zero pair under the locality premise.
The same applies to an ordinary pre-load unwind without output transfer.
A zero-status catch consequently reaches wrapper f7b4 with D=0. A nonzero-status
catch cannot yield the recorded Match0 under ordinary status propagation.
Reader Unlock exceptions after pair storage are downstream of the load; they
cannot disprove necessary loading. Wrapper cleanup paths resume unwind rather
than normalize exceptions into a paired normal Match return.

## Explicit conditional result and additional premises

The preceding entry-only premises are retained: applicable code/bindings remain
stable; ordinary ABI/call/status behavior; valid ordinary storage and globals;
ordinary personality/unwinder; no fabricated completion, nonlocal recovery,
context editing or asynchronous exception conversion. PRE/POST equality does
not establish that stability interval.

**Two locality/validity premises must be explicit for the stronger inference:**

1. Bound helpers, callbacks, catches and other concurrent/asynchronous execution
   do not inject a descriptor into the relevant invocation-local owner/result
   storage or manufacture the marker/result. ABI compliance alone does not prove
   their memory-write footprint. The relevant zero pair survives paths that do
   not execute the identified transfer. No implementation-backed helper footprint
   or universal no-writer proof was added here.
2. A zero descriptor receiver cannot successfully execute LDR[x0] and ordinary
   descriptor dispatch; there is no usable null-page object or recovery that
   supplies a result. This is an explicit ordinary valid-object/no-recovery
   premise, **not an observed VM-zero mapping receipt**.

Under those premises, the recorded normal Match0 with accepted own-marker output
requires that this reader executed4bfc and loaded a pair whose D word was nonzero.
Label: **CONDITIONAL_NECESSARY_NONEMPTY_SLOT_LOAD**; directly observed load/value:NO.
Without these strengthened premises, necessary nonempty-slot loading remains
UNKNOWN. Do not silently present the entry-only assumption set as sufficient.

No action/type decoding is needed for this conditional claim: even conservatively
admitting zero-valued normalization cannot bypass the mandatory receiver use.
No additional range is needed for this particular code-level implication; a
stronger runtime validity/locality proof may require separately admitted evidence.

C nonzero, strong acquisition, C→D binding, allocation bounds, stable vector
membership, writer/publication identity, continuous lifetime and safe hot-add
remain UNKNOWN. Successful output is not proof of those properties.

## Separate final review and finite next step

Reviewed the exact B.HI equality behavior, reader C-only predicate, checker
zero-status empty return, caught Lock failure before output initialization,
zero-result transfer/non-transfer paths and mandatory f7b4 receiver access.
Rejected the tempting but false shortcut "checker success implies nonempty".
Added explicit null-receiver/locality premises instead of hiding them behind ABI.
All16 original receipts and pinned immutable ranges reverified;14 decoder tests
PASS. Scanner scope is the new diagnostic script, not native implementation or
host readiness. No native source changed; build/live AE/retention NOT RUN.

Next: review this one narrow implication once, then decide whether an admitted
runtime load/value witness is required or proceed with the explicitly conditional
result toward the positive writer/member identity bridge. Do not expand all
registry mutators, allocator history or kernel footprints to prove a universal
negative. Publication identity is the remaining core C1 objective.

Question for Astra:

> Given the pinned paths above, can a paired Match0 bypass4bfc or load D=0 while
> satisfying explicit invocation-locality, invalid-null-receiver and no-recovery
> premises? Lock exceptions may normalize to0 but leave the wrapper owner zero;
> f7b4 necessarily dereferences that owner. Identify one concrete bypass or
> confirm only CONDITIONAL_NECESSARY_NONEMPTY_SLOT_LOAD. Do not infer C!=0,
> retention, vector membership or startup-writer identity.
