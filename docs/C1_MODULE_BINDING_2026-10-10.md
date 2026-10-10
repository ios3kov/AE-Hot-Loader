# C1 module/provider binding — 2026-10-10

## Scope and acceptance

User requested the largest useful bounded investigation and a question for another
AI. Priority is now routine/provider provenance to the ordinary writer; Carbon fd
origin remains a fallback, with its prior evidence preserved. Goal remains an
ordinary effect absent at launch, genuine installed key, ApplyEffect and marked
frame after launch in the same process. This block does not meet that goal.
Rules11.1.0/source04b606845e0f73ab28b9807bb45682eae4d6ce34; research branch only.

| Task | Acceptance | Result / evidence |
| --- | --- | --- |
| MB01 restore | Exact clean baseline, retained gates | c72120636756564ccc025617992a9f5b00c04d67; C1 PARTIAL, append BLOCKED, C2 NOT_RUN |
| MB02 SDK | Distinguish metadata entry and render entry | SDK25.6_61 SDK_Noise: PluginDataEntryFunction2 passes string EffectMain to EXT2; PiPL separately names EffectMain |
| MB03 module files | Exact pins and complete bounded bodies | dfe42211c486521b4c2e667653775aa71b9a93a9:10 bodies/1722 instructions PASS_FILE_ONLY |
| MB04 handoff files | Refresh provider→routine→FCSpec setup | b1aaf84:17 bodies/4707 instructions PASS_FILE_ONLY; exact unchanged inputs |
| MB05 transport repair | Real input text and closed stdin | Fixed subprocess input+stdin conflict;80 ABI tests PASS including real input transport and owned offline LLDB |
| MB06 admission | Dirty source/pin mismatch before tools | 3 module packet tests PASS; native/live profile unchanged |
| MB07 review | Source fidelity, diagnostics, selected scanner | False rejection of runtime_error:: corrected; final4-file scanner0 findings/0 omissions; no release assessment |
| MB08 live bridge | Own provider→R→D→writer→SDK key in one process | NOT_RUN: own early selector/lifetime/transfer profile not admitted |

## Findings: original files, not observed AE execution

The ten fixed windows are reproducible with
`python3 experiments/ordinary_discovery/collect_module_binding_files.py` on a clean
source tree. No process launch/attach, dependent image loading, target expression,
private call or live data read. Inputs use existing native/file-only SHA pins.
The collector verifies before/after image hashes, source identity and every decoded
instruction. Its address windows are not a live ABI admission.

1. **Provider can be retained before an entry point exists.** In PLUG provider
   constructor cd78–d030, cdC4 stores a zero second word at R+8. ce74–cec4 transfers
   the incoming plugin interface, obtains its ML::PluginImpl interface and retains
   the owner pair into R+48/+50/+58. IPiPL and its owner are retained separately
   at +30/+38/+40. Constructor also calls private path/flags/interface methods;
   their entire transitive behavior is not inferred from those names/slots.
2. **Entry resolution is a separate path.** PLUG GetEntryPoint10b98–10dac reads
   R+8 and returns the cached value when present. When absent it calls the retained
   provider via virtual slot68 and stores the return into R+8. LoadPlatRoutine
   1087c–10b98 calls this method at108e8 and stores the returned address at108f0.
   Actual live virtual target and earliest call time are still UNKNOWN.
3. **Selected PluginImpl has two entry branches.** GetEntryPoint4c568–4c71c first
   requests its module via a virtual method. Regular branch4c6a0–4c6b8 converts the
   entry name and calls ASL::Module::GetProcAddress. Flag+138 instead scans a named
   entry table and can return a host-provided routine. Therefore matching an entry
   address does not automatically identify a unique ordinary file/provider.
4. **The concrete normal ASL lookup uses CFBundle.** GetProcAddress24594–24aa4
   reads its bundle at+8 and calls CFBundleGetFunctionPointerForName at24674.
   Module::Load23b18–23e4c creates a CFBundle then Module::Create; Create241d0–24310
   retains the bundle into an allocated owner. Creating the owner is distinct from
   resolving a function. PluginImpl::Load4c440–4c55c reuses its stored module when
   present, or calls ASL::Module::Load; its special flag uses the application module.
5. **Existing publication ordering remains important.** Refreshed provider setup
   passes R through SetRoutineDescH, then post-setup and AddEffect. Provider branch
   has calls8e610 →8e66c →8e68c and optional readiness8e70c/lazy globals8e73c.
   SetRoutineDescH retains the routine owner pair at FCSpec+c0/+c8. AddEffect writes
   through the separately reviewed registry writer. This is a file call/data-flow
   candidate, not a live chain attributable to our ordinary effect.

Apple documents that CFBundleGetFunctionPointerForName loads executable code if
necessary. This supports the possibility of a bundle/module owner existing before
function resolution; it does not establish when AE traverses the path.
[Apple function contract](https://developer.apple.com/documentation/corefoundation/cfbundlegetfunctionpointerforname%28_%3A_%3A%29).
LLVM documents offline target creation with no dependents:
[LLVM symbolication](https://llvm.googlesource.com/llvm-project/+/refs/tags/llvmorg-20.1.3/lldb/docs/use/symbolication.rst).

**Do not strengthen this into “all entry points resolve after publication”.**
Constructor zero initialization and optional readiness after AddEffect do not prove
that transitive post-setup, metadata, cache or earlier loader branches never resolve
code first. The actual selected first-resolution order is UNKNOWN. Conversely,
loaded EffectMain must not be a mandatory precondition for observing a resource-only
record: the prior live startup record had GLOBAL_SETUP0/PARAM_SETUP0.

## Hypotheses and the next experiment

| Candidate | Discriminator | Status |
| --- | --- | --- |
| Early executable→E→R | First natural resolution precedes writer; exact image containing E | UNKNOWN; not a universal seed |
| Early provider→R→D | Independently identify provider before retaining it; executed interface/owner transfers to constructor and FCSpec | Prioritized; live admission BLOCKED |
| Late E with retrospective scalar graph | Record only admitted scalar transfers/generations before identity; later natural E selects the already recorded chain backwards | New hypothesis, not implemented/admitted |
| Shared table/dispatcher | PluginImpl+138/table branch; many providers may share an E | Must reject address-only attribution |
| Cache bypass | Module SetupFilter returns through cache without the callback | Retained competing branch; missing callback does not refute ordinary publication |
| File/fd origin | Full natural file identity/open/read lineage | Retained fallback; separate Carbon surveys are not a bridge |

Next block: admit **one** continuous startup trace. Observe natural provider
constructor, routine ownership transfer, SetRoutineDescH, AddEffect/writer and the
actual acquired Effect Suite lookup. Track PID/birth, invocation/thread, allocation
and owner generations, executed register transfers and normal returns/unwinds.
No match-name read to select an unowned descriptor; no pointer/size/nonce equality
as provenance. Borrowed fields require their own proven extent and lifetime.

If natural E appears only later, test whether a metadata-only retrospective graph
can join it to the earlier provider/R/D without any unselected object reads.
Choose a fresh owned effect and a twin with distinct module identity; reject shared
entrypoints, missing edges, address reuse, cache bypass, failure/unwind and incomplete
coverage. Only after selection may the already reviewed bounded own metadata be
checked and joined to the real SDK key. Main-thread AEGP only. No private late call.

A successful startup graph still does not admit append. Legal late load-context,
actual render read-set/lifetime, reentrancy and partial-failure commit/rollback
remain required. C1 PARTIAL / private append BLOCKED / C2 NOT_RUN.

## Receipts and preservation

Implementation sources b1aaf84 and dfe4221; final code tests80+3 PASS. Old startup,
FSRef and resource transport collectors were not modified. New clean file packet:
`build-ae-hot-loader/module-binding-files-xxqy98xr/manifest.json`.
Handoff ZIP SHA256:
`effaae56066796e6f32ac4208422ba9231c1acd87d3372049e01057fd2a228a0`.
The preliminary input-transport failure and false diagnostic rejection are retained
as development failures; neither is an AE failure. No AE launch, project change,
apply/render, private append, install, push, CI, main merge or release in this block.
Private archive receipt is recorded after packaging; raw Adobe disassembly stays
in the owned private Evidence, not committed to the repository.

Private Evidence archive: `/Users/os3kov/Documents/Codex/2026-10-01/new-chat-2/private-evidence-2026-10-10/AEHL-module-binding-dfe4221.zip`

SHA256 `902caae3dcd1d4a2f2c978137860850c5b78238e80433492acb60e180e75b983`; 206724 bytes, 97 members; CRC and every indexed member digest PASS.
