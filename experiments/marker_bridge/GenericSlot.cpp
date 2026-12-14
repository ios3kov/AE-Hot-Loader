// The slot owns the AE identity and declared capabilities. No guest identity
// or guest address is compiled into the forwarding engine.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "GenericBridge.hpp"

extern "C" __attribute__((visibility("default")))
bool AEHL_GenericConnect(const generic_effect::Selection* s) noexcept {
    if (!s || s->flags != AEHL_GENERIC_FLAGS || s->flags2 != AEHL_GENERIC_FLAGS2 ||
        !s->match || !std::strcmp(AEHL_MARKER_MATCH, s->match))
        return false;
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
