#pragma once
#include "GenericBridge.hpp"
#include "GenericCapabilities.hpp"

namespace generic_effect {
// Extent changes can invalidate more frames. Expansion permission never
// substitutes for actual SmartPreRender rects. AE owns all geometry.
static_assert(shell_flags == (PF_OutFlag_KEEP_RESOURCE_OPEN | PF_OutFlag_WIDE_TIME_INPUT |
    PF_OutFlag_NON_PARAM_VARY | PF_OutFlag_SEQUENCE_DATA_NEEDS_FLATTENING |
    PF_OutFlag_USE_OUTPUT_EXTENT | PF_OutFlag_I_EXPAND_BUFFER | PF_OutFlag_CUSTOM_UI |
    PF_OutFlag_FORCE_RERENDER | PF_OutFlag_DEEP_COLOR_AWARE | PF_OutFlag_SEND_UPDATE_PARAMS_UI));
static_assert(shell_flags2 == (PF_OutFlag2_SUPPORTS_QUERY_DYNAMIC_FLAGS | PF_OutFlag2_I_USE_3D_CAMERA |
    PF_OutFlag2_I_USE_3D_LIGHTS | PF_OutFlag2_PARAM_GROUP_START_COLLAPSED_FLAG |
    PF_OutFlag2_REVEALS_ZERO_ALPHA | PF_OutFlag2_SUPPORTS_SMART_RENDER |
    PF_OutFlag2_FLOAT_COLOR_AWARE | PF_OutFlag2_DEPENDS_ON_UNREFERENCED_MASKS |
    PF_OutFlag2_OUTPUT_IS_WATERMARKED | PF_OutFlag2_I_MIX_GUID_DEPENDENCIES |
    PF_OutFlag2_SUPPORTS_GET_FLATTENED_SEQUENCE_DATA | PF_OutFlag2_SUPPORTS_THREADED_RENDERING));

// AE_Effect.h documents legacy WIDE_TIME_INPUT as the conservative alternative
// to AUTOMATIC_WIDE_TIME_INPUT. Never enable automatic tracking for a guest
// that might cache without validating time spans. Keep camera, light, mask
// and time dependencies even if a query offers to narrow them.
template<class Entry>
PF_Err Dispatch(Entry entry, const Profile& profile, PF_Cmd cmd, PF_InData* in,
                PF_OutData* out, PF_ParamDef* params[], PF_LayerDef* output, void* extra) {
    if (!Supports(profile.flags, profile.flags2)) return PF_Err_INVALID_CALLBACK;
    if ((cmd == PF_Cmd_EVENT && !(profile.flags & PF_OutFlag_CUSTOM_UI)) ||
        (cmd == PF_Cmd_UPDATE_PARAMS_UI && !(profile.flags & PF_OutFlag_SEND_UPDATE_PARAMS_UI)))
        return PF_Err_NONE;
    if (cmd != PF_Cmd_GLOBAL_SETUP && cmd != PF_Cmd_QUERY_DYNAMIC_FLAGS)
        return entry(cmd, in, out, params, output, extra);
    if (!out) return PF_Err_BAD_CALLBACK_PARAM;
    const auto host_flags = out->out_flags;
    const auto host_flags2 = out->out_flags2;
    // The guest sees its own query defaults. A failed call cannot publish
    // the guest profile in place of the fixed shell.
    if (cmd == PF_Cmd_GLOBAL_SETUP) {
        // A guest may OR its declarations into these outputs. Don't let
        // prefilled shell bits pass as declarations made by the guest.
        out->out_flags = 0;
        out->out_flags2 = 0;
    } else {
        out->out_flags = profile.flags;
        out->out_flags2 = profile.flags2;
    }
    const auto result = entry(cmd, in, out, params, output, extra);
    const auto actual = static_cast<std::uint32_t>(out->out_flags);
    const auto actual2 = static_cast<std::uint32_t>(out->out_flags2);
    // A shutter-angle dependency cannot be dropped when the guest
    // discovers it dynamically. The fixed PiPL does not advertise it.
    const bool unsupported = cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS &&
                             (actual & PF_OutFlag_I_USE_SHUTTER_ANGLE);
    if (result || unsupported || (cmd == PF_Cmd_GLOBAL_SETUP &&
        (actual != profile.flags || actual2 != profile.flags2 ||
         static_cast<std::uint32_t>(out->my_version) != profile.version))) {
        out->out_flags = host_flags | (actual & PF_OutFlag_DISPLAY_ERROR_MESSAGE);
        out->out_flags2 = host_flags2;
        return result ? result : PF_Err_INVALID_CALLBACK;
    }
    out->out_flags = shell_flags;
    out->out_flags2 = shell_flags2;
    if (cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS) {
        // Preserve current licensing state exactly, including any transition
        // to a watermarked frame.
        out->out_flags2 = (shell_flags2 & ~PF_OutFlag2_OUTPUT_IS_WATERMARKED) |
                          (actual2 & PF_OutFlag2_OUTPUT_IS_WATERMARKED);
        out->out_flags |= actual & PF_OutFlag_DISPLAY_ERROR_MESSAGE;
    }
    return PF_Err_NONE;
}
} // namespace generic_effect
