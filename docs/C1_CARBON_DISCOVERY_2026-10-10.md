# C1 natural Carbon file operations — 2026-10-10

Baseline: `0c91226d4e2e282ecb789c327d5e584d5c836423`, research branch.
Rules: v11.1.0 / `04b606845e0f73ab28b9807bb45682eae4d6ce34`.
Stage: bounded owned micro-helper / Development; no Adobe execution.

## Requirements and acceptance

| ID | Requirement / acceptance | Check |
| --- | --- | --- |
| ND01 | Preserve previous FSRef counterexample and old collectors | Baseline comparison; existing focused regression |
| ND02 | Fresh own Carbon chain, two distinct byte-identical files, no producer identity calls/logging inside chain | Source review; normal native completion and independent controller fstat |
| ND03 | Observe named natural candidate entry/normal-return, registers only, bounded hardware breakpoint budget | Actual owned LLDB run; source/binary/probe identity and events |
| ND04 | Refuse out-of-order/failed/partial marker chain; preserve unexpected stops | Focused tests and result journal |
| ND05 | Remove breakpoints, detach, verify normal completion/absence; no automatic kill | Supervisor receipt |
| ND06 | Separate limited survey from instruction/dataflow provenance and source identity | Review; source selector remains BLOCKED |

## Decision and limits

The two supplied AI answers are proposals, not runtime evidence. Use a two-pass
route: candidate survey first, identity output only after a concrete natural
target, ABI and output storage have been established. Full instruction-level
coverage is NOT_RUN in this first named-candidate survey. Stack context and the
own marker's stage are candidate attribution only, not continuous Carbon call
edges or proof that the fd belongs to the selected resource.

Explicit breakpoints require hardware mode; no StepOver/StepOut, interposition,
target expressions, calls to getters, or data-memory capture. Debugserver's
internal launch behavior is not independently certified as unpatched.
No FSIORefNum-to-fd equivalence, raw FSRef IPC, path matching or content hash is
admitted as an identity selector. Exact caller-normalized return PC and entry SP
pair a bounded synchronous candidate; unknown/nested/unwound paths refuse.

Named families are a search set, not an exhaustive inventory of hidden syscall
paths. No hits means UNKNOWN within coverage, never proof of absence. Runs for
different families are independent lifetimes and cannot be joined as one trace.
No file identity buffer is read in this stage; full fd generation coverage,
read destination/count/offset lineage and AE admission remain BLOCKED/NOT_RUN.

## Primary references

- [LLVM SBTarget](https://lldb.llvm.org/python_api/lldb.SBTarget.html): symbol/address resolution and breakpoint APIs; installed Apple API help must be checked separately.
- [Apple XNU syscall stubs](https://github.com/apple-oss-distributions/xnu/blob/main/libsyscall/custom/SYS.h): source reference, not identification of the running OS code.
- [Apple stat/fstat](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fstat.2.html): later identity contract; no buffer capture admitted here.

## Results

NOT_RUN at preparation. Actual receipts and independent final review follow.
Product status unchanged: C1 PARTIAL, private append BLOCKED, C2 NOT_RUN.
