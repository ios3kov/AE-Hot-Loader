// The slot owns the AE identity and declared capabilities. No guest identity
// or guest address is compiled into the forwarding engine.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "GenericBridge.hpp"
#ifdef AEHL_GENERIC_UNIVERSAL
#include "GenericCapabilities.hpp"
#ifdef AEHL_GENERIC_SLOTSET
static_assert(generic_effect::SlotFits(AEHL_GENERIC_FLAGS, AEHL_GENERIC_FLAGS2,
                                       AEHL_GENERIC_FLAGS, AEHL_GENERIC_FLAGS2));
#else
static_assert(AEHL_GENERIC_FLAGS == generic_effect::shell_flags &&
              AEHL_GENERIC_FLAGS2 == generic_effect::shell_flags2);
#endif
#endif

extern "C" __attribute__((visibility("default")))
bool AEHL_GenericConnect(const generic_effect::Selection* s) noexcept {
    if (!s || !s->match || !std::strcmp(AEHL_MARKER_MATCH, s->match)) return false;
#ifdef AEHL_GENERIC_SLOTSET
    if (!generic_effect::SlotFits(AEHL_GENERIC_FLAGS, AEHL_GENERIC_FLAGS2, s->flags, s->flags2)) return false;
#elif defined(AEHL_GENERIC_UNIVERSAL)
    if (!generic_effect::Supports(s->flags, s->flags2)) return false;
#else
    if (s->flags != AEHL_GENERIC_FLAGS || s->flags2 != AEHL_GENERIC_FLAGS2) return false;
#endif
    return generic_effect::Attach(s);
}

extern "C" __attribute__((visibility("default")))
PF_Err EffectMain(PF_Cmd command, PF_InData* in, PF_OutData* out,
                  PF_ParamDef* params[], PF_LayerDef* output, void* extra) noexcept {
    if (command == PF_Cmd_GLOBAL_SETUP) ++global_setup_calls;
    if (command == PF_Cmd_PARAMS_SETUP) ++parameter_setup_calls;
    const auto result = generic_effect::Forward(command, in, out, params, output, extra);
    // AE compares versions of the registered shell. The guest has its own
    // PiPL version, recorded separately by Forward before this substitution.
    if (!result && command == PF_Cmd_GLOBAL_SETUP && out) out->my_version = AEHL_GENERIC_VERSION;
    return result;
}
