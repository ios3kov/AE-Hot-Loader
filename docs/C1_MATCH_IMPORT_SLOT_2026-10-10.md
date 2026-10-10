# Match import slot: exact chained-bind extract — 2026-10-10

C1 PARTIAL; actual necessary reader entry UNKNOWN; late append BLOCKED;
C2 NOT RUN; AE NOT RUN. Baseline74f85e4f01dd04f60014bb7403a6481b5aca3731,
research/ordinary-plugin-discovery. Rules11.1.0/source04b6068.
Context Discipline and Production Engineering: selective original-file review,
bounded decoder, separate source/control-flow/runtime claims, final reconciliation.
No observer/native source changed, install, launch/attach, process-memory read,
private call, Apply/render, preferences change, push or release.

## Acceptance and checked evidence

| ID | Required extract | Result |
|---|---|---|
| BS01 | Exact AEGPDriver identity, architecture/subtype and segment addresses | PASS FILE_ONLY: pinned hash/UUID, arm64 subtype0 |
| BS02 | Match call bytes and complete stub → slot calculation | PASS FILE_ONLY: independently decoded ADRP/LDR/BR and existing BL bytes |
| BS03 | Slot address, slice/whole file offsets, section flags and raw word | PASS FILE_ONLY: values below; no live pointer interpretation |
| BS04 | Chain membership and raw relevant metadata/import fields | PASS FILE_ONLY:161-node prefix from actual page start reaches exact slot |
| BS05 | Cross-check symbol/provider against indirect table and dyld_info | PASS FILE_ONLY: same symbol index9991 and library18 |
| BS06 | Separate initialization representation and runtime/later-writer claims | PASS distinction: chained bind established; runtime target/stability UNKNOWN |
| BS07 | Separate final review and evidence/current-plan preservation | PASS file bounds, formats, byte agreement, links/whitespace; no host certification |

## Bounded extract for external review

AEGPDriver SHA256:
`3d7a4a24505bb06d19509da4bacf963cf5e0b2b647a0791cbfdeccf6f496e778`.
UUID `a1e61d11-11e0-31e5-80fc-1a594c5d1f31`; CPU0x0100000c/subtype0.
Preferred __TEXT VM0; __DATA_CONST VM/fileoff0xb4000, vmsize/filesize0x10000,
init/max protection3, flags0x10 (SG_READ_ONLY). These are file declarations,
not observations of current loaded protections.
Arm64 slice starts at whole-file offset0x184000.

```text
Match call VM42620: 88 59 01 94       BL 98c40
stub VM98c40:      f0 00 00 90       ADRP x16, page b4000
stub VM98c44:      10 82 42 f9       LDR x16,[x16,#500]
stub VM98c48:      00 02 1f d6       BR x16
slot VM b4500; width8; alignment8
slice fileoff b4500; whole fileoff 238500
__DATA_CONST,__got; section flags6 (S_NON_LAZY_SYMBOL_POINTERS)
section addr b4000; size21c0; reserved1=995
on-disk word bytes: a0 00 00 00 00 00 10 80
```

LC_DYLD_CHAINED_FIXUPS dataoff0xc8000 (slice-relative), size0x18148.
There is no LC_DYLD_INFO/LC_DYLD_INFO_ONLY command in this slice. Therefore no
classic bind/weak/lazy streams from those commands were silently omitted.

```text
fixups header raw:
000000002000000070000000e0580000870500000300000000000000
version0; starts_offset20; imports_offset70; symbols_offset58e0
imports_count587(hex)=1415; imports_format3 (ADDEND64); symbols_format0
starts image seg_count4; seg_info_offsets=[0,18,38,0] (hex)
selected segment index1; segment structure payload offset38
segment raw:
1e0000000040060000400b00000000000000000004000000000000000000
size1e; page_size4000; pointer_format6 (DYLD_CHAINED_PTR_64_OFFSET)
segment_offsetb4000; max_valid_pointer0; page_count4
page0 start0; remaining page starts0
chain traversal: b4000 → b4008 → ... → b4500
161 nodes including selected slot; each observed next=2, stride4
selected bind=1; import index160(decimal)=a0(hex)
pointer addend0; reserved0; next2
format6 has no ARM64E authentication field
import entry raw: 12000000ab0f00000000000000000000
library ordinal18(decimal)=12(hex); weak_import0; reserved0
name_offsetfab(hex); import addend0
symbol __Z13FLT_InqPFInfosPK13FLT_FCSeqSpecP10FLT_PFInfo
library @executable_path/../Frameworks/FLT.dylib
indirect stub index144 → symbol index9991
indirect slot index1155 → same symbol index9991
```

The full161-node bounded prefix with each raw word is retained in extract.json.
Its chain membership, import fields and stub-derived slot agree with dyld_info's
independent fixups/chain-header output. The prefix ends at the selected member;
it is not claimed to be the entire page chain.
On-disk word0x80100000000000a0 is an encoded fixup, not a callable live address.
Chained representation and lazy/eager timing are different questions. This file
establishes a non-lazy-section chained bind for this slot, not a classic lazy
helper/bind-stream route. It does not establish the installed loader's exact
fixup timing, actual runtime target, absence of later writers or immutable binding.
Do not promote the section name or SG_READ_ONLY flag into a no-writer proof.

## Sources, review and next step

Decoder fields were checked against installed CommandLineTools SDK
`/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/mach-o/fixup-chains.h`;
its digest is retained. Apple's [fixup-chains.h](https://github.com/apple-oss-distributions/dyld/blob/main/include/mach-o/fixup-chains.h)
also documents these format fields. This is format evidence, not installed dyld
implementation correspondence. No kernel-proof expansion is needed.

Next consultation can now use concrete bytes: what selected loader path applies
this format6/import3 fixup, and which later writers are relevant? Request an
implementation-specific answer with correspondence marked UNKNOWN where needed.
Do not ask the model to infer live resolution from the encoded disk word.

Separate final review checked raw-chain bounds, pointer-format restrictions,
reserved bits, import/name/library bounds, independently decoded stub operands,
indirect-table agreement and universal-slice versus whole-file offsets. Script
re-execution preserves the same extract. AE and runtime regression NOT RUN:
only documents and private file-only analysis were changed.
Evidence: build-ae-hot-loader/match-slot-74f85e4/{extract.py,extract.json,stub.txt,
loads.txt,fixups.txt,chains.txt,chain-header.txt,opcodes.txt}; historical evidence
and installed/foreign state remain untouched.
