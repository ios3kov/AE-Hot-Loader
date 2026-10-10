# Bounded Match snapshot preparation

Stage C1; opt-in source integration available via --leased-match --snapshot-match.
Actual AE copies/cleanup have not been established. See
[integration](../../docs/C1_MATCH_SNAPSHOT_INTEGRATION_2026-10-10.md).

`prepare.py` reads exact pinned AEGPDriver/FLT files, validates the regular FLT
export and prepares finite code/slot/LSDA/compact-unwind ranges. It records the
on-disk dyld identity separately. It never loads Adobe code or launches/attaches.
The manifest's slot word is encoded disk data, never an expected runtime pointer.
The current manifest has37 rows/3340 bytes, including the shared personality
GOT slot FLT+0xcd578. Its file import is __gxx_personality_v0/from libc++;
actual live personality binding remains uncaptured. Prior36-row manifests remain
historical. See the exact [review packet](../../docs/C1_MATCH_MANIFEST_REVIEW_2026-10-10.md).

`ReadSelf.hpp` implements a bounded `mach_vm_read_overwrite` copy into owned
storage, current readable mapping checks and exact-copy checks, for this process
only. The caller must independently validate the envelope, images, leases,
manifest and invocation. Region equality is sampled evidence, not continuous
mapping or byte stability. Every successful read remains
`UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE`; this utility supplies no writer lock.

Owned control `tests/match_snapshot_self.cpp` tests real self-copies and changed
bytes, rejects eight invalid/unreadable/unmapped spans, and keeps copied storage
valid after the source changes. These results do not prove an Adobe admission.

Before adding this to the observer:

1. Validate both image leases, public identities and native arm64 subtype0.
2. Bind each range to its own image base and checked manifest segment/extent.
3. Capture only manifested ranges with a32768-byte per-snapshot limit and the
   existing single main-thread typed-Match invocation identity.
4. Keep leases/suite acquisition alive across PRE, paired call and POST. Avoid
   instrumentation locks over the SDK call. Refuse reentry/ambiguous completion.
5. Decode only the manifested eight-byte slot representation; require its target
   to be the validated FLT entry (or a separately admitted thunk).
6. Refuse failed/short reads, changed expected bytes, unsupported representation,
   unexpected/unresolved target, changed PRE/POST, or unknown necessary CFG edge.
7. A derived-execution claim still needs explicit continuous code/binding and
   ordinary-control-flow premises. Do not promote equal samples into stability.

Admission, runtime code/binding, reader execution, retain completion, descriptor
identity, writer membership and safe late registration remain separate checks.
