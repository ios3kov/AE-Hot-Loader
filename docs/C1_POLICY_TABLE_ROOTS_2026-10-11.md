# C1 — policy-table publication roots — 2026-10-11

Baseline `9b82f04`, clean `research/ordinary-plugin-discovery`.
Bounded continuation of the [installed policy route](C1_INSTALLED_EXCEPTION_POLICY_2026-10-11.md),
following the supplied consultation's two-root method. Rules11.1.0
`04b606845e0f73ab28b9807bb45682eae4d6ce34`, context-discipline and
production-engineering/native review applied. File analysis only.

**REGISTRATION_ROOT_WRITERS_ATTRIBUTED_PROVIDERS_UNKNOWN.** Both publication
mechanisms are now attributed to instructions in the pinned kernel file.
Their concrete provider-table inputs are not attributed. Stop at
**STOP_AT_REGISTRATION_ARGUMENTS_AND_PROVIDER_ARCHITECTURE**.

## Acceptance and retained evidence

| Criterion | Result |
| --- | --- |
| PR01 Reuse exact kernel identity; preserve earlier reports | PASS file hash/UUID; three earlier artifacts unchanged |
| PR02 Identify AMFI root store and incoming-value source | PASS local `x0 → root` path; concrete provider UNKNOWN |
| PR03 Identify MAC array/member publication | PASS selected stores and descriptor field correspondence; registered set UNKNOWN |
| PR04 Bound caller search and reject mismatched provider artifacts | PASS scoped B/BL census and collection header review |
| PR05 Separate final review; retain runtime boundary | PASS scoped raw-byte/metadata review; AE/Mach/debugger NOT RUN |

[Retained packet](research/kernel_policy_roots.json) records three new complete
function ranges /781 instruction words, 28 selected words, symbol-table records,
section placement, the direct-caller census and collection-header identities.
Kernel file `/System/Library/Kernels/kernel.release.t6000` SHA256 remains
`df5ee19fa7eb6713593549f61b337ab0852b5b9c3c224f63c95feaec11b9f301`,
arm64e UUID `12A0D395-DBB9-3050-B357-F0F9F3185660`.
The supplied running UUID remains USER_REPORTED_NOT_REVERIFIED; no live kernel
mapping or policy memory was accessed. Addresses below abbreviate the preferred
file VM prefix `0xfffffe000`.

## AMFI: the missing store is identified

The exact exported nlist symbol `_amfi_interface_register` is at `7aa9cc0`.
This is symbol-table attribution, not a nearest-symbol label. Its selected path:

```text
7aa9cc0  ADRP x8, page 726e000
7aa9cc4  LDR  x9, [x8, #0x2e0]
7aa9cc8  CBNZ x9, 7aa9cd4
7aa9ccc  STR  x0, [x8, #0x2e0]
7aa9cd0  RET
```

Thus the local zero-root branch stores the incoming `x0` directly into
`726e2e0` before returning. No intervening call modifies that input on this
branch. The nonzero branch reaches the exported `_panic` edge at `7aa9cfc`;
this is not evidence of global uniqueness, boot execution or root immutability.

The previously retained validation loads that same root, then table slot
`+0x1c0`, at `7340300/7340304` and `7340348/734034c`. This joins the
publication cell to the selected dispatch schema. It does not identify the
table supplied by a concrete caller or either live callback value.

`_amfi_core_entitlements_register` at `7aa9d00` instead stores to `7221a40`
at `7aa9d0c`. It is a different root; its similar name cannot substitute for
the selected provider argument.

## MAC: input descriptor, array root and selected member

The exact exported `_mac_policy_register` starts at `7bf68b8`.
Selected local dataflow establishes:

- `7bf68e4` saves incoming descriptor `x0` in `x19`; `7bf6918` reads its
  operations pointer at `+0x20`.
- On the array-growth route, `x23 = 7d5c414`. `7bf6a4c` clears and
  `7bf6a64` stores the new `x22` value at `[x23,+0x14] = 7d5c428`.
  This is array-root publication; the upstream allocation/free helpers are
  not transitively certified by this block.
- `7bf7214` forms `7d5c418`; `7bf7218` loads the array pointer at
  `+0x10 = 7d5c428`. The selected index/address calculation ends in
  `7bf7234`, storing `x19` into the selected member.
  Linking this stored value back across intervening calls assumes their ordinary
  arm64 ABI preservation of the callee-saved register; no runtime transfer is claimed.
- Related bound stores occur at `7bf7204` (`7d5c41c`) and
  `7bf7248` (`7d5c418`). This does not establish atomic publication or a
  complete lifecycle/synchronization contract.

The retained dispatcher subsequently loads `record+0x20`, then `ops+0x170`.
This is consistent with the actual descriptor field used by registration.
No concrete incoming descriptor/table or registered policy set is established.
Post-publication callbacks, full registration completion and reentrant mutation
are outside this local-store claim.

Apple's [MAC registration source](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/security/mac_base.c)
was a navigation aid. Installed instructions establish the addresses and offsets;
the cited revision is not asserted to match the installed kernel or to name
the selected `+0x170` field.

## Finite provider boundary

An aligned direct `B`/`BL` census over this kernel file's five declared
instruction sections found no direct caller of either exact registration
entry. This excludes neither indirect callers nor callers in another image.
It does not prove provider absence or make the root writer unique.

The bounded installed-file inventory found no standalone AMFI executable in
`/System/Library/Extensions/AppleMobileFileIntegrity.kext`. The two checked
collections, `BootKernelExtensions.kc` and `SystemKernelExtensions.kc`, both
declare CPU type `0x01000007` (x86_64). BootKC's embedded kernel UUID is
`39CC2C26-3F72-3565-89C4-94DFE36DFDF2`, differing from the selected kernel.
Its AMFI and sandbox members are also x86_64. Reject those members for this
arm64e attribution. Collection metadata hashes identify only the inspected
headers, not complete collection files or boot provenance.

Stop at the registration arguments. A future bounded artifact must supply
an applicable arm64e provider/collection member, its concrete registration
caller and table argument, and the actual slot/fixup representation. Do not
infer a callback from an entitlement string, guess a PAC mask, scan every
policy, or probe registration to replace that missing artifact.

## Final reconciliation

The root-writer gap is closed; concrete callbacks, loaded policy completeness,
effective AE inputs and registration eligibility remain UNKNOWN. C1 PARTIAL,
C2 NOT_RUN, hot registration BLOCKED; D/C ownership, generation continuity
and startup-writer correspondence unchanged.

No product implementation, collector, installation, AE/debugger launch, Mach
operation, kernel-memory access or security change. Disposable authorization
remains unconsumed. Product builds/tests, CI and host checks NOT RUN for this
file-only block. Separate final review verifies retained bytes, the local-store
annotations, collection architecture rejection, history and document links;
it does not certify full function semantics or runtime safety.
