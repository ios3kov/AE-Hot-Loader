# C1 — callback ABI and target-validation frontier — 2026-10-11

Baseline `872f2a21890ed7fbd6377445e345bcc0e29973b1`, clean
`research/ordinary-plugin-discovery`. Bounded file-only reconciliation of the
supplied consultation with [Preboot provider evidence](C1_PREBOOT_POLICY_PROVIDERS_2026-10-11.md).
Rules11.1.0 `04b606845e0f73ab28b9807bb45682eae4d6ce34`, context-discipline and
production-engineering/native review applied. No new collector or runtime operation.

**CONDITIONAL_CALLBACK_ABI_AND_SCALAR_PASS**. The selected installed dispatcher
passes an individual exception index, not the exception mask, into the hook.
Both proposed default-behavior forms pass its scalar predicates. A fresh callback
context then reaches the validated target-identity lookup. Its actual AE result
is unavailable: **STOP_AT_ACTUAL_TARGET_IDENTITY_LOOKUP**.

This frontier is conditional on the selected provider/callback path being
applicable and reached. Earlier endpoint classification, running-provider
applicability and registered-set completeness remain open; this is not the first
missing premise of the entire registration operation.

## Acceptance and evidence

| Criterion | Result |
| --- | --- |
| CA01 Preserve exact decoded collection and previous findings | PASS hash and four historical report/packet comparisons |
| CA02 Attribute callback arguments from selected dispatcher | PASS bounded register/stack/loop dataflow; actual invocation NOT RUN |
| CA03 Evaluate intended scalar cases from code and SDK constants | PASS for exception 6 and behavior 1/0x80000001 only |
| CA04 Close the fresh-context route to target lookup | PASS local `_derive_target` slice; lookup success/ownership UNKNOWN |
| CA05 Separate final review and preserve finite stopping boundary | PASS scoped independent byte/branch checks; runtime NOT RUN |

[Retained packet](research/callback_abi_target_frontier.json): six ranges,
1596 bytes/399 words, of which four ranges/299 words are new and two ranges/100
words reuse the prior callback. The lookup entry window is only 96 bytes, not
its complete body or contract. Three defined-symbol nlist records, five direct
call edges and 27 selected dataflow words are retained. Undefined import records
are excluded from definition attribution. Disassembly uses owned copied-byte
projections, never executed. The pinned collection SHA256 remains
`4878c4e744b009098aba791e9b79d22f5f99f88156845b1520db0e85433082e3`.

## Installed argument-producing caller

Preferred file VM addresses below abbreviate `0xfffffe000`. The selected
dispatcher body `c034214–c034598` stores incoming x3 in x19 and incoming x2
in x20. It gets x21 through helper `b7cf75c` plus load `[x0,+0x10]`.
Exact symbol `_current_cached_proc_cred` at `bc9c22c` corroborates that same
helper/load route; its helper's complete semantics are not expanded.

Call `c034318 → bcddf1c` returns a pair in x0/x1, stored at `[sp]` by
`c03431c`. That 16-byte stack object remains opaque here. At both selected
callback sites (`c0343e0`, `c0344f8`):

```text
x0 = x21       cached credential route
x1 = sp        address of the dispatcher-produced identity object
w2 = w22       selected exception index
w3 = w19       saved registration behavior
```

The loop initializes index 1, increments it, and tests bit 0 of `mask >> index`
before dispatch. Therefore the selected bit 6 yields callback w2=6, conditional
on reaching the hook. This revalidates the register schema at both sites;
it does not establish either runtime call target, invocation or active policy set.

Apple's published [hook declaration](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/security/mac_policy.h#L2317-L2322)
names credential, process identity, exception number and behavior;
its [dispatcher](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/security/mac_mach.c#L244-L275)
likewise iterates selected mask bits. These names are interpretation context;
that source revision is not asserted to match the installed implementation.

## Scalar checks: passage is established conditionally

Local SDK headers define EXC_BREAKPOINT=6, EXC_MASK_BREAKPOINT=`1<<6`,
EXCEPTION_DEFAULT=1 and MACH_EXCEPTION_CODES=`0x80000000`. Both inputs are
kept distinct; testing the second does not approve a profile change.

| Mask | Callback exception | Behavior | `behavior & 0x1fff0000` | `exception >> 16` |
| --- | --- | --- | --- | --- |
| 0x40 | 6 | 0x00000001 | 0 | 0 |
| 0x40 | 6 | 0x80000001 | 0 | 0 |

Thus neither takes the local return-45 branch. The logical-immediate mask was
independently decoded from the instruction word. Local errno.h identifies 45 as
ENOTSUP; this is callback errno interpretation, not the Mach API return code.
Only low 16 behavior bits are stored at context+0xd4. Nothing here establishes
that high behavior flags are irrelevant to other registration checks.

## Fresh-context route and the unavailable value

For C=`callback sp+0x40`, the retained body zeroes C+0x00 through C+0x18f,
sets C+0x00=7 and stores the identity pointer at C+0x68. The relevant target
field C+0x70 and flag byte C+0x05 remain zero before `_derive_target`.
The identity pointer is the valid, non-null dispatcher stack-object address,
under the explicit ordinary execution/local-storage premises.

Exact `_derive_target`, `b1cf6e8–b1cf770`, establishes these local normal routes:

- Existing C+0x70 target: return0.
- Tested flag bit in C+0x05: return3.
- Null identity pointer: return0 without validated lookup.
- Otherwise: `b1cf724 → bcde378` (`_proc_find_ident_validated`), with x0=identity
  and x1=`&C[0x70]`. Nonzero result is mapped to3; zero result sets flag0x400
  and returns0.

The first three alternatives do not bypass lookup on the selected fresh,
non-null context. In particular, the helper's null-identity return0 is **not a
positive acceptance witness for this request**. The callback returns nonzero
derivation results directly. Normal validated-lookup failure therefore gives
helper3 → callback3, without reaching sandbox evaluation.

The installed lookup entry loads identity+0x08 and arithmetic-shifts it by4
before calling another process helper. The [published identity structure](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/bsd/sys/proc.h#L235-L247)
does not justify importing an encoding into this build. Identity remains opaque;
the full installed producer/consumer layout, success/error conditions and
reference-lifetime contract are not certified by this entry window.

**The actual validated lookup result for the dispatcher-produced AE identity is
the first unavailable decision value on this selected callback route.** No
identity or result was sampled. Intended subject=target does not by itself prove
validated resolution, remove the helper, or establish the output owner's lifetime.

## Final review and finite disposition

Separate review mapped raw ranges using the outer collection segments, checked
three defined symbol records, five direct calls, 27 dataflow words, zero-store
coverage and the local helper alternatives, and independently decoded/evaluated
the scalar mask. New document links and packet consistency were checked.
Four earlier report/packet files remain byte-identical.

This block adds a bounded conditional ABI/scalar result and an exact next
unknown. It does not decide AE permission. Stop actual-AE decision-making at
validated resolution; no automatic evaluator expansion, all-policy inventory or
registration trial. Any later continuation must explicitly justify either a
bounded target-identity success/lifetime premise or a separately conditional
downstream claim, without presenting it as an actual AE result.

C1 PARTIAL, C2 NOT_RUN, hot registration BLOCKED. Provider applicability,
registered-set completeness, later sandbox evaluation and whole-operation
permission UNKNOWN. Observer delivery/reply/restoration/closure remain open.
D/C load, C→D ownership, generation continuity and startup-writer identity
unchanged. AE_allowed=false, runtime_allowed=false; disposable approval unconsumed.
No AE/debugger/Mach operation, kernel-memory access, installation or security
change. Product builds/tests, CI and host checks NOT RUN for this file-only block.
