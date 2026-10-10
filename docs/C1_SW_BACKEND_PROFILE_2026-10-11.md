# Software observer backend review and candidate profile — 2026-10-11

**PREPARED_NOT_ADMITTED**. Hardware route remains stopped. This block reviews the
exact installed SW backend and records a separate owned-terminal profile; it does
not admit a live observer or modify AE. Conditional terminal test NOT RUN because
raw-readback, stop/register/attribution and prospective lifecycle prerequisites
remain unprepared. No permission question is substituted for these technical gaps.

## Scope and acceptance

Baseline d535905a882374951267242501bbc8df352827d2, clean agreed research branch.
Read the user's Astra consultation attachment996e9023, adopted rules11.1.0 entry
and Native profile, current status/plan and native review guidance. Acceptance:
trace exact-file installation, lower read versus substituted read, VM/cache write,
restoration and register extraction; preserve prior HW stop; prepare independent
SW contract; test only if prerequisites close; separately review claims/evidence.
No changing signatures/security policy, AE launch, code patch or shared install.

## SW01 — Exact on-file opcode and installation: PASS bounded file evidence

Pinned universal server SHA256:
`6e8ab0f0a30c30834d61ab8dd21ea54e48731903d4bca1a789d09d52dadc58e9`.
Extracted16 selected functions per slice,32 total; every excerpt SHA verified.
SoftwareBreakpointOpcode arm64 VM100079bc4 returns pointer100092fb0;
arm64e VM1000849a8 returns10009e760. Independently mapped segment/file offsets:
arm64 universal618416; arm64e1648480. Both exact words are `00 00 20 d4`.
These are on-file data and routes, not a live opcode/binding receipt.

The already reviewed arm64 EnableBreakpoint software route uses original-byte
ReadMemory10006e28c, WriteMemory10006e2a8, lower verification ReadMemory10006e2c4,
memcmp10006e2dc and success10006e374. A fresh SW profile intentionally selects
that route instead of inferring it from a hardware request. Actual live selection
and applicable architecture must be recorded in a prospective experiment.

## SW02 — A raw-read candidate exists; receipt adapter NOT VERIFIED

Exact MachProcess::ReadMemory1000688b4 calls MachTask::ReadMemory1000688d4 and then
RemoveTrapsFromBuffer1000688f0. Ordinary debugger memory output can consequently
show original instructions while an actual trap remains installed.

MachTask::ReadMemory100072f84 calls MachVMMemory::Read100072fb8; this selected
lower route contains no call to RemoveTrapsFromBuffer. Installation and removal
use this lower route. MachTask's optional data dump is guarded by log0x80, or
log0x40 with requested extent<=8, at100072fe0–100073030. A candidate4-byte output
receipt can therefore be taken below substitution, subject to proving its actual
format, completeness, address/operation pairing and logging effects.

This removes the assumption that raw evidence requires another public read API.
It does not make the ordinary SB read raw or certify the prospective journal
adapter. No raw selected-site value receipt was acquired in this block.

## SW03 — Cache and protection are separate obligations

MachVMMemory::Write100078a60 obtains a region, changes protections via
SetProtections100078af4, calls WriteRegion100078b10 and invokes the region
destructor100078b70. The existing protection-restoration routine100078e24 performs
mach_vm_protect and has its own failure result; byte equality does not certify
that restoration. Destructor propagation/actual live restoration remain unclosed.

WriteRegion100078b94 calls mach_vm_write100078c54 and vm_machine_attribute100078ccc,
with attr1 and value6. Installed SDK27.0 mach/vm_attributes.h defines these as
MATTR_CACHE and MATTR_VAL_CACHE_FLUSH. Local header hashes are retained; headers
are definitions, not installed-kernel behavior evidence.

Important result-flow limit: mach_vm_write result is stored at100078c58; cache
result overwrites the same error storage at100078cd0. With logging disabled,
write failure is not a distinct branch before the cache call. The byte counter
advances under the later error check. Do not accept a reported write count alone:
require the separate actual write/cache statuses plus lower readback. No actual
write failure or backend defect was reproduced here; this is a bounded file-level
counterexample to treating its count as sufficient evidence.

The reviewed public LLVM [MachVMMemory source](https://github.com/llvm/llvm-project/blob/1a54676b01047a16c355770b20e2f97d0945c764/lldb/tools/debugserver/source/MacOSX/MachVMMemory.cpp)
is explanatory comparison only. Exact correspondence to Apple2103 is UNKNOWN.

## SW04 — Restoration is more than a debugger read

DisableBreakpoint10006e568 tests the stored hardware index; index-1 takes SW.
It reads actual bytes10006e714 and compares with trap10006e77c. Matching trap
writes saved original10006e848, then lower rereads10006e7e0 and compares against
saved bytes10006e7f8. Equality clears state/removes member before success.

A changed-opcode path may also reach the later comparison and succeed if actual
bytes already equal original, without the selected restoring write. Therefore a
success reply does not prove that restoration-write/cache operations happened.
A prospective lifecycle must distinguish actual restored-write from an already
original result and verify applicable protection/cache status. Neither ordinary
SB memory equality nor software-breakpoint deletion alone is accepted.

## SW05 — q0 and stop semantics: partial preparation only

GetRegisterValue10007c580 selects set2/register<=31 at10007c720–734 and copies one
full q register into its result through LDR q0/STR q0 at10007c72c/730. This supports
a raw128-bit route at the file level, not an implemented or tested SBData adapter.
The preceding virtual GetState target and prospective live register metadata still
need attribution. No guessed register ordinal may replace the named raw-q0 check.

NotifyException10007ab68 includes exception6 handling and a breakpoint-list lookup
at10007adbc. A distinct unregistered trap path may adjust PC by4 at10007ae04.
This is another reason to require actual selected-breakpoint stop semantics rather
than accepting any exception at a nearby address. No general PC guarantee or full
exception-path proof is claimed from this partial slice.

## SW06 — Historical evidence reuse, not a new terminal experiment

Reexamined monitor log of scalar-step-6bgtywue. Twelve bounded service-Z0
installation sequences have logged4-byte lower reads, separate successful
mach_vm_write and cache operations, and success replies. This confirms useful
existing journal fields. Those sequences are not our proposed selected SW site,
not new q0 captures and not raw output-value receipts.

Historical banner says "for arm64"; it does not resolve Mach-O subtype by itself.
The retained identity's slice remains NOT_SELECTED. Earlier HW stop unchanged.
A private arm64 thinning preparation was also made to investigate exact slice
selection; codesign --verify --strict returned CSSMERR_TP_NOT_TRUSTED. It was not
executed, re-signed or installed. This is not a finding that the original server
cannot run; the unused artifact cannot substitute for an admitted backend.

## SW07 — Concrete candidate and finite decision

[Owned terminal SW contract](research/terminal_sw_observer_contract.json) separates
intentional4-byte trap from original-code checks. Before RELEASE require exact
identity/site, lower raw trap receipt, separate VM/cache statuses, declared backend
operations and own attribution. Capture requires complete raw q0, distinct low/high
oracle, the executed load edge and fresh Invoke/frame data. Stay stopped, restore,
verify raw original/protection/cache and terminate only the disposable owned test.
No PC+4 shortcut, implicit rearm or paired-normal-return claim.

Current decision: **PREPARED_NOT_ADMITTED**, runtime_allowed=false, AE_allowed=false.
A lower raw receipt candidate was found, so declaring installed-backend transparency
impossible or immediately abandoning SW would exceed this evidence. The smallest
remaining preparation is the one owned-terminal collector's raw-read/q0/identity
adapters and fresh frame manifest. If these cannot provide activation/cleanup
receipts, refuse that test and choose another backend; no repetition of HW controls.
No AE integration is authorized by this candidate document.

## Evidence and separate final review

Private build-ae-hot-loader/sw-observer-d535905 contains extract.py,32 function
excerpts, manifest.json, opcode.json, headers.json, historical-sw-log.json and
final-review.json. Private evidence is retained; original logs unchanged.

Spec review: all requested backend areas addressed; terminal launch is conditional
and prerequisites remain open, so NOT RUN. Quality review: checked exact opcode
file mapping,32 hashes, read/substitution, restore comparisons and separate error
flows. Counted12 service installations without claiming they are selected-site or
restoration receipts. No production source changed or fixture loop repeated.
C1 PARTIAL; direct reader D/C NOT_CAPTURED; ownership/generation/startup-writer
identity UNKNOWN; late registration BLOCKED; C2 NOT RUN.
