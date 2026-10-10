# Reader observer activation decision — 2026-10-11

Baseline0527be67fd385f9c4693cdda6b6f62705ebf752f, research/ordinary-plugin-discovery;
adopted rules11.1.0/source04b6068. Context-discipline/production-engineering reused:
finite evidence review, observable acceptance, no repeat fixture/host runs, separate
spec/quality closeout. No AE run, attachment, installation, memory read of a target,
software patch, rights bypass, security change or push/release.

## Acceptance and decision

| ID | Task / actual check | Disposition |
|---|---|---|
| OA01 | Reidentify installed debugger stack against historical actual server | PASS file hashes/version/UUIDs; prior running slice NOT CAPTURED |
| OA02 | Supported installation and resume coverage evidence | BLOCKED under current profile; no sufficient supported route established |
| OA03 | Audit actual historical backend traffic without printing payloads | PASS offline raw-log inventory; prospective one-site lifecycle NOT CAPTURED |
| OA04 | Define exact activation record and conservative RELEASE decision | PASS specification; release_allowed=false, not executable observer |
| OA05 | Choose a finite alternative to repeating controls | PASS analysis direction selected below; alternative observer NOT ADMITTED |
| OA06 | Separate review, preservation and status reconciliation | PASS bounded investigation; missing runtime evidence remains explicit |

**ACTIVATION_BLOCKED_CURRENT_PROFILE.** READY/RELEASE gate success is not an ACK.
Do not integrate it into AE or run the proposed reader collector on this basis.
Machine-readable boundary: [reader_load_activation_contract.json](research/reader_load_activation_contract.json).
Private evidence: build-ae-hot-loader/activation-decision-0527be6/inventory.json,
thread-resume-arm64.txt, hardware-enable-arm64.txt. Original eager raw logs and
four rights-refusal receipts remain unchanged. Existing standalone_review.py was
rerun offline against scalar-step-6bgtywue:20 accepted stops,1 launch,15 steps,
5 continues, complete exit/cleanup PASS; physical restoration stays UNKNOWN.

## Exact file identity and coverage limits

Apple LLDB executable reports2103.0.34.103. Current debugger files:
- lldb: `ae3f84177101eaf68de5746fbdb68ba50223d1199520b1c306fe6fd0e68ddbab`
- server: `6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`
- framework: `59a092a94971b6282269ee2c7763e58e31c8a2819a51cce17c8813e64c934086`

Debugserver arm64 UUID9EF5F50E-5872-37CE-8C8C-5BB9B83B7724;
arm64e UUID D187FC8C-FC25-3DED-A691-4040FEFD4201.
Framework arm64 UUID C840FFD9-8CC3-3490-AD4D-5927861EDF86.
Actual historical server hash matches the current universal file. This does not
retroactively identify which slice executed. No matching Apple2103 source revision
was established in the bounded published-source search. Apple tags-page retrieval
failed; do not claim that a source tag cannot exist. LLVM main is explanatory,
not installed-source correspondence.

## Actual historical traffic

Raw eager remote log excludes `history[...]` replay lines from this inventory:

-10 Z1 installation requests,8 z1 removals;
-24 Z0 installation requests,22 z0 removals;
-5 binary x requests: one zero-length probe, four512-byte requests;
-2 MultiMemRead requests: ten ranges,48 requested bytes total;
-21 jThreadsInfo requests and149 parsed expedited-memory records/2384 returned bytes;
-20 vCont;s packets and11 c packets in this log scope.

Explicit x/MultiMemRead request extent sums2096 bytes. That plus expedited receipts
is not the debugger's total target-memory footprint: hidden server operations,
failed/partial reads, repeated ranges and software-patch accesses are different
categories. This is a previous two-site instruction-step run, not a measured
prospective one-site lifecycle budget. No claim that all these operations are
necessary for the future collector. No displayed target-memory payloads.
Server launch/monitor summaries retain6/8 EnableHardwareBreakpoint calls and6/8
zero SetDBGState results; their hashes were independently checked. Anonymous logger
prefixes do not establish target-thread identity. Distinct service Z0 sites do not
prove selected-site Z1 fallback, but defeat a claim of no additional software patching.

[LLVM protocol](https://lldb.llvm.org/resources/lldbgdbremote.html#multimemread)
defines MultiMemRead ranges; [jThreadsInfo](https://lldb.llvm.org/resources/lldbgdbremote.html#jthreadsinfo)
can include expedited memory. Neither is an import-free/all-memory-access budget.
Current APIs must be reviewed against the actual lifecycle, not just collector calls.

## One concrete installed-binary finding

The arm64 file retains symbols:
`DNBArchMachARM64::EnableHardwareBreakpoint` VM10007b040,
`DNBArchMachARM64::ThreadWillResume` VM10007a8b4.
Bounded447 instruction excerpts are retained (304 and143 words), not a complete
transitive proof. On-disk annotated import stubs are not live-binding receipts.
The selected hardware-enable excerpt contains:

-10007b0e4: thread_get_state with flavor15/count130;
-10007b19c: thread_set_state; result moved into w22;
-10007b1c0: conditional task_set_state; failure leads to a separate logging branch;
-10007b1f4: logged SetDBGState value comes from w22, the thread_set_state result.

**Thus, in this file slice, the logged zero thread result does not by itself certify
success of the conditional task-state operation.** This explains a concrete limit
of existing zero-result receipts. It does not prove that task_set_state failed in
the actual run. Branch selection and live bindings remain unobserved.
Resume excerpt includes thread_get_state at10007a918/10007aa78 behind state-dependent
branches. Full branch summaries, actual selected slice and preservation interval
are not closed. Physical coverage remains UNKNOWN.
The Mach-O disassembler ignored start/stop options and emitted entire slice text;
those initial outputs were preserved as `*-range-options-ignored.txt`. Corrected
excerpts select and validate exact address ranges from that output. No full-image
result is represented as bounded memory access to a running target.

## Supported routes examined and their stopping boundary

1. SB breakpoint creation/hardware labels and Z1/OK: installation request/results,
   not physical preservation acknowledgment.
2. Eager configuration: four restore-before-marker sequences already established;
   no physical/thread-template readback. Repeating it adds no missing capability.
3. Advertised register route: prior actual survey exposes GPR/FP/exception sets,
   not hardware debug bank. No guessed register IDs or debugger expressions.
4. External Mach readback: all four actual task_for_pid calls returned5; no reads
   followed. Prior self/read-right transport and immovable-right findings preserved.
5. SBThread ID: installed binding documentation identifies a macOS system-wide ID;
   [LLVM SBThread](https://lldb.llvm.org/python_api/lldb.SBThread.html) describes
   system-specific identification. Actual anchor→selected-thread pairing is still
   a separate same-run obligation, not pointer/pthread_self equivalence.
6. Raw128-bit register adapter and bounded frame access: specified, not validated
   on a selected live reader hit. Debugger-internal traffic admission remains open.

This is a scoped capability failure, not proof that LLDB can never work or that
physical readback is universally required for ordinary debugging. It is required
by the current research observer profile and has not been supplied.

## Selected alternative and finite next work

Change the investigation from public-API ACK searching to **file-only analysis of
the exact installed debugserver**, using retained symbols and packets. First bind
the prior/current applicable slice; then close only selected hardware-enable,
thread resume/stepover and their relevant direct helpers. Determine whether this
supports an explicitly conditional implementation-backed preservation claim, or
whether it still requires unavailable readback. Stop at that boundary. Do not
expand into all kernel paths, invent a complete source match or repeat fixtures.

This is an alternative evidence route, not an already permitted executed observer.
No alternative mechanism supplying the executed reader D/C receipt is established.
A software breakpoint would require a different explicitly admitted code-write
profile; a custom Mach observer still needs a demonstrated rights/lifecycle route.
Neither is silently substituted. If exact-binary review cannot satisfy this profile,
retain the conditional static reader result and require a deliberate profile or
mechanism change before more AE work.

## Separate final review

Spec: all six finite tasks reconciled; blocked ACK is an allowed investigation
outcome, not overall C1 success. No gate controls or AE runs repeated.
Quality: independently checked log hashes, request formats/counts and all four
rights errors. Binary slice ambiguity, partial excerpts, protocol-versus-physical
and requested-versus-returned memory sizes remain explicit. Corrected disassembler
range handling before using excerpts. Preserve all historical/unmatched evidence;
no shared resources/processes created, so no termination/cleanup required.
C1 PARTIAL; direct reader-load NOT CAPTURED; D/C ownership, generation and
startup-writer bridge UNKNOWN; late registration BLOCKED; C2 NOT RUN.
