# C1 — installed kernel exception-registration route — 2026-10-11

Baseline `0a3db488b399ef220b4edccbc11e0851b259c028`, clean
`research/ordinary-plugin-discovery`. File-only continuation of the
[sole-owner candidate](C1_MACH_SOLE_OWNER_FEASIBILITY_2026-10-11.md).
Rules11.1.0 `04b606845e0f73ab28b9807bb45682eae4d6ce34`, context-discipline
and production-engineering/native review applied. No collector implementation,
registration, target access, patch, security change or AE/debugger launch.

**INSTALLED_3615_ROUTE_ATTRIBUTED_POLICY_ELIGIBILITY_UNKNOWN.** Missing symbols
did not prevent attribution: a file-resident MIG table, its demultiplexer,
verified chained pointers and the selected stub establish a concrete route.
This closes the address-attribution gap; it does not admit registration in AE.
Finite frontier: **STOP_AT_ENDPOINT_POLICY_CALLBACKS_AND_RUNTIME_INPUTS**.

## Acceptance and identity

| Criterion | Result |
| --- | --- |
| KP01 Kernel-file identity and retained history | PASS hash/file UUID/build; running UUID not reverified |
| KP02 Non-symbol attribution of selected interface | PASS table/demux/SDK ID/stub shape join |
| KP03 Pointer representation and range integrity | PASS7 selected fixup entries; 9 ranges/1320 words |
| KP04 Concrete pre-update checks and refusal branches | PASS17 exact words; transitive eligibility UNKNOWN |
| KP05 Finite boundary and separate critical review | PASS file-only; no live eligibility/closure claim |

Current OS build `25G83`, Darwin25.6.0 and kernel build
`xnu-12377.161.14~5/RELEASE_ARM64_T6000` were refreshed.
`/System/Library/Kernels/kernel.release.t6000` SHA256:
`df5ee19fa7eb6713593549f61b337ab0852b5b9c3c224f63c95feaec11b9f301`.
Its Mach-O arm64e UUID is `12A0D395-DBB9-3050-B357-F0F9F3185660`.
The supplied running UUID matches that file UUID, but is USER_REPORTED here:
the fresh `sysctl kern.uuid` query returned Operation not permitted. Do not
claim this turn independently reverified live-kernel UUID correspondence.

[Retained packet](research/kernel_exception_policy.json) contains exact file
offsets, raw words/ranges, hashes, pointer chain membership, SDK-header hashes,
annotations and separate final-review results. Addresses below are preferred
file VM addresses, not sampled live kernel addresses.

## Positive attribution without symbols

The local SDK `mach/thread_act.h:1533` maps `thread_swap_exception_ports` to
message3615. The file contains a subsystem header at `0xfffffe0007159290`
with start3600/end3634, maximum reply5232, and 32-byte routine entries.
The selected entry at `0xfffffe0007159490` has argc10, reply descriptor count32
and maximum reply944, consistent with the selected interface's output arrays.

Its stub pointer is a member of the actual fixup chain at
`0xfffffe0007159498`, not a guessed pointer mask. The segment declares format7
(`DYLD_CHAINED_PTR_ARM64E_KERNEL`); the record is authenticated rebase, not bind.
Using the declared representation yields file target `0xfffffe00073d9ddc`.
This decoding establishes a file target; no runtime PAC authentication is claimed.

The subsystem demultiplexer at `0xfffffe00073db128` checks the range, subtracts
3600, scales the index by32 and loads the stub at header+index*32+40. This
independently joins the selected number to the selected entry. The stub checks
the complex request and descriptor shape, unpacks mask/behavior/flavor,
constructs the four bounded output arrays and calls `0xfffffe0007340fb4`
at `0xfffffe00073da06c`. Its signature/dataflow corroborate the interface join.
Nearest exported-symbol labels in disassembly are not function identities.

Apple's [KernelServer descriptor layout](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/mig.h)
and [subsystem dispatch source](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/kern/ipc_kobject.c)
guided navigation; the concrete table, demux and edges come from the installed
file. The local hashed fixup header governs decoding, with
[Apple's format definitions](https://github.com/apple-oss-distributions/dyld/blob/main/include/mach-o/fixup-chains.h)
as context. Neither source revision is claimed to match the whole installed kernel.

## Installed checks and the actual frontier

| Installed site | Observed file effect | Limit |
| --- | --- | --- |
| `7341078 → 7340144` | Selected implementation calls validation with task, mask, endpoint, behavior, flavor and hardened-flow=false | No actual invocation or inputs sampled |
| `7340144` | Mask rejection tests `0xffffc001` | Proposed breakpoint bit passes this one predicate only |
| `7340274 → 73333c4` | Valid-endpoint branch invokes an additional endpoint policy helper | Task/endpoint state and transitive helper results unresolved |
| `7340314`, `734035c` | Indirect calls use the private-set and only-one-exception-port entitlement strings | Applicable callback target/results not attributed |
| `73403b8 → 730ce18` | Installed aggregate policy-summary helper is used | Do not replace it with an unmatched source equation |
| `734108c → 7c24214` | Separate authorization dispatcher; nonzero produces return8 | Relevant policy-table targets/results unknown |
| `7c24288–7c242cc` | Same-task comparison selects `proc_self` route | Does not skip subsequent policy-hook iteration |
| `7c243e0`, `7c244f8` | Indirect calls through selected policy-table entries | Loaded policy set is not established by the kernel file alone |
| `73413b4`, `73413bc` | Selected update loop stores incoming port and flavor/behavior | Completed registration, references and restoration not proven |

These addresses abbreviate the common `0xfffffe000` prefix. The policy-summary
helper combines multiple classification inputs; the installed path cannot be
certified by substituting only absent CS_RUNTIME. The previous executable
signature observation remains file evidence, not effective task policy.

First unresolved eligibility obligations include the exact endpoint-policy
result, applicable indirect authorization/entitlement callbacks and AE's effective
task/process inputs. No public-source match or relevant loaded policy-provider
attribution was established. An ordinary self-thread request has no demonstrated
unconditional success path merely because it refers to the same task.

Stop here. Do not expand into every kernel policy, create a new collector,
probe registration, disable enforcement or change exception behavior to bypass
this boundary. A bounded next artifact, if independently available, is attribution
of these specific policy callbacks and their required inputs. Otherwise permission
remains UNKNOWN. Valid endpoint/liveness/resource success would remain separate
even after a conditional policy-eligibility result.

## Separate final review and retained limits

The review checked table/header arithmetic, selected pointer chain membership,
function-start boundaries, raw LLVM-word agreement and17 fixed words. One
post-call stub instruction at `73da0b4` is reported by this LLVM decoder as
unknown; no complete stub semantic certification or successful-reference-cleanup
proof is claimed. Raw bytes are retained. The policy frontier does not depend on
interpreting that downstream instruction.

Historical Mach and RSP reports/packets remain byte-identical. C1 PARTIAL,
C2 NOT_RUN, hot registration BLOCKED; direct D/C, ownership/generation and
startup-writer correspondence unchanged. AE/runtime remain unadmitted and the
authorized disposable episode remains unconsumed. Product tests/CI/sanitizers
NOT_RUN_NO_PRODUCT_CHANGE; all Mach operations NOT_RUN.
