# C1 — Preboot policy providers — 2026-10-11

Baseline `e19537b29b5a045fa4fd325c5726fe450b23c8b3`, clean
`research/ordinary-plugin-discovery`. Bounded file-only continuation of
[policy-table publication roots](C1_POLICY_TABLE_ROOTS_2026-10-11.md).
Rules11.1.0 `04b606845e0f73ab28b9807bb45682eae4d6ce34`, context-discipline and
production-engineering/native review applied. No product implementation or runtime.

**PREBOOT_PROVIDER_REGISTRATION_AND_SLOT_TARGETS_ATTRIBUTED**, at file level
under the explicit cache-base interpretation below. An arm64e Preboot collection
supplies the concrete AMFI/sandbox registration callers missing from the previous
block. Its embedded kernel UUID matches the selected standalone kernel.
This does not establish the running boot's provider set or AE eligibility.
Stop at **STOP_AT_REGISTERED_SET_AND_CALLBACK_INPUT_RESULTS**.

## Acceptance and evidence

| Criterion | Result |
| --- | --- |
| PP01 Identify bounded local candidate, decode and architecture/UUID | PASS exact original/decoded hashes, declared expanded length, arm64e and embedded UUID |
| PP02 Attribute concrete registration callers and table arguments | PASS three direct BL edges, local argument dataflow and selected nlist records |
| PP03 Connect selected slots to file targets | PASS three format8 chain memberships; targets conditional on stated cache-base convention |
| PP04 Revalidate dispatch schema and bound callback analysis | PASS three kernel context windows, AMFI callback and sandbox trampoline/body; transitive decisions UNKNOWN |
| PP05 Separate final review, preserve history and runtime boundary | PASS independent raw/metadata checks; four historical artifacts unchanged; runtime NOT RUN |

[Retained packet](research/preboot_policy_providers.json) contains original and
decoded identities, three member headers, nine exact symbol records, ten raw
ranges/2952 bytes/738 instruction words, decoded disassembly, four slot words,
three selected fixup-chain memberships, reproduction sources and final review.
Seven ranges are bounded function/trampoline bodies; three are local dispatch
context windows, not full control-flow proofs. Synthetic disassembly projections
were never executed and are not provider binaries. The full collection stays in
ignored local analysis storage; it is not added to the repository.

## Concrete local artifact

The regular file `boot/active` names the hash directory containing the inspected
Preboot kernelcache. Its exact path and 96-byte contents are retained in the
packet. This is local filesystem selection evidence, not running-boot evidence.
The original IMG4 file has size 31535196 and SHA256:

`c4120de83a5f5ba5a569bf6ac148e5e069a008f46fb9245313c1eaa098821acd`.

Bounded DER parsing selects its IM4P `krnl` payload at file offset 70,
length 31527971. `compression_decode_buffer(COMPRESSION_LZFSE)` produces
118226944 bytes, below the 128MiB capacity. The IM4P compression-info integers
are `[1,118226944]`; the declared expanded size matches the result. No signature
or boot-policy verification is claimed.

Decoded SHA256:
`4878c4e744b009098aba791e9b79d22f5f99f88156845b1520db0e85433082e3`.
The MH_FILESET header declares arm64e, UUID
`6394B470-1FD0-BA0C-2EA1-10D8061DC341`, 349 members. Only these three members
were selected for this provider slice:

| Member | UUID |
| --- | --- |
| com.apple.kernel | 12A0D395-DBB9-3050-B357-F0F9F3185660 |
| com.apple.driver.AppleMobileFileIntegrity | DA71449D-BB1F-35C2-8809-313CAD833325 |
| com.apple.security.sandbox | D4780E99-68D4-3902-8072-5151727ABD4C |

The embedded kernel UUID matches the selected standalone file. The earlier
supplied running UUID remains USER_REPORTED_NOT_REVERIFIED. UUID equality is
not a whole-image byte comparison or proof that this collection booted.
The previously checked x86_64 Boot/System collections remain rejected; their
historical findings are unchanged. A sibling AuxKC was found but not analyzed;
neither it nor the remaining members are certified as part of a complete set.

## Registration arguments and selected slots

Addresses below abbreviate preferred file VM prefix `0xfffffe000`.
The collection has its own segment mappings; no universal offset/slide from
the standalone kernel is assumed.

### AMFI interface

Exact symbol `_initializeCoreEntitlementsSupport`, `97442cc–97443ac`:

```text
9744310/9744314  x0 = 8119d20 (_AMFI)
9744378         BL beb9cc0 (_amfi_interface_register)
```

The intervening instructions update table fields/other registers, without a
call or x0 replacement. The selected registration body stores incoming x0 at
`7e2a2e0` on its zero-root branch. Collection validation contexts
`b7502fc–b75031c` and `b750344–b750364` independently revalidate that root
and `table+0x1c0`; their authenticated call modifier is `e4fe`.

Thus the concrete file candidate for the selected slot is `8119ee0`.
Its chain record resolves under the stated convention to `9745f3c`, exact
symbol `__Z38OSEntitlementsBridge_matchBoolWithProcP4procPKc`.
The local body calls `9743ef8`, `9745d00` and tail-branches to `9745eec`.
Those helper decisions and actual process/entitlement inputs are not closed.
The parent's call at `974adcc` identifies a file-level route to this initializer,
not proof of boot execution or actual root publication.

### MAC candidates

The AMFI initializer at `974aae0–974b270` builds an operations table with
x8=`811a240`. It sets descriptor x0=`811acb8`, stores x8 at descriptor+0x20
at `974b1c0`, then calls `_mac_policy_register` at `974b1e4 → c0068b8`.
The selected ops+0x170 word at `811a3b0` is zero on disk and is not a member
of the selected fixup chain. **This is not a live-null callback finding**:
initialization contains runtime stores, and all possible writers are not closed.

Sandbox `_kmod_start`, `b1b9c6c–b1b9cec`, on its selected successful prior-call
route sets x0=`88847d8` (`_policy_conf`) at `b1b9c9c/b1b9ca0`, then calls
`c0068b8` at `b1b9cb0`. Descriptor+0x20 (`88847f8`) resolves to ops=`8883d60`;
ops+0x170 (`8883ed0`) resolves to `b1cc000`.
Collection context `c0343a4–c0343e4` revalidates the MAC descriptor+0x20 /
ops+0x170 loads and authenticated call modifier `78ff`. This is local dispatch
schema evidence; it does not establish selected live membership or execution.

## Fixup interpretation, not a live binding

The outer LC_DYLD_CHAINED_FIXUPS starts declare pointer_format 8
(`DYLD_CHAINED_PTR_64_KERNEL_CACHE`). Selected records have cacheLevel0.
The local SDK's `dyld_chained_ptr_64_kernel_cache_rebase` defines target30,
cacheLevel2, diversity16, addrDiv1, key2, next12 and isAuth1. Selected page
chains were walked with the format's four-byte stride and bounds checked.

| Word address | Encoded word | Conditional file target | Auth/diversity |
| --- | --- | --- | --- |
| 8119ee0 | 8010e4fe02741f3c | 9745f3c | 1/e4fe |
| 88847f8 | 002000000187fd60 | 8883d60 | 0/0 |
| 8883ed0 | 80c078ff041c8000 | b1cc000 | 1/78ff |

The interpretation uses basePointers[0]=this primary collection header's
preferred VM `7004000`, then adds target30. Apple's published
[arm64 collection initialization](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/arm/arm_init.c#L229-L240)
supplies this convention; its
[kernel fixup decoder](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/osfmk/mach/dyld_kernel_fixups.h)
adds the selected base, signs when required, and advances the chain.
This source revision is **not matched to the installed kernel implementation**.
The file targets therefore have an explicit representation premise. No runtime
slide, PAC authentication, actual callback word or immutability is certified.

## Sandbox callback frontier

Exact symbol `_hook_proc_check_set_thread_exception_port` at `b1cc000`
is a two-instruction trampoline: `hint#22; B b1cc008`. Its destination body
is retained through `b1cc190`; it is not an unconditional allow stub.

The body rejects `(w3 & 0x1fff0000)!=0` or `w2>>16 !=0` with return value 45.
Otherwise it calls `b1cf6e8` at `b1cc0c4`; a nonzero result follows the
return route. Further processing reaches `b1cfbb0` at `b1cc184` with
x1=`0x67` and a prepared stack context. These are concrete next boundaries,
not certified helper semantics or policy decisions for AE. Raw scalar register
predicates do not establish the intended request's ABI field values.

## Final reconciliation and finite next step

Independent final review reparsed collection/member commands and symbols,
checked original/decoded/active/standalone-kernel hashes, ten raw-range mappings, three direct
call targets, four argument ADRP/ADD pairs, descriptor/root stores, three chain
members plus the zero nonmember, dispatch offsets and expanded length. Four
earlier reports/packets remain byte-identical. Packet consistency and new local
document links pass; diff whitespace checks pass. No equivalent fixture is needed
to establish these file findings.

Concrete provider arguments and conditional file targets are now attributed.
The next useful artifact must address **one selected callback's actual inputs
and decision**, together with evidence that this provider is applicable to the
running registered set. Do not turn these targets into PERMITTED or DENIED,
enumerate every policy automatically, or use a registration trial to replace
the missing proof. Observer reply/restoration/closure remains independently open.

C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED. No direct AE D/C load,
C→D ownership, descriptor-generation continuity or startup-writer bridge added.
AE_allowed=false; runtime_allowed=false. No AE/debugger launch, Mach operation,
kernel-memory access, security change, installation or product implementation.
Disposable approval unconsumed. Product builds/tests, CI and host checks NOT RUN.
