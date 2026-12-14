#pragma once
#include "GenericBridge.hpp"
#include "GenericCapabilities.hpp"

namespace generic_effect {
static_assert(shell_flags == (PF_OutFlag_KEEP_RESOURCE_OPEN | PF_OutFlag_WIDE_TIME_INPUT |
    PF_OutFlag_SEQUENCE_DATA_NEEDS_FLATTENING | PF_OutFlag_FORCE_RERENDER |
    PF_OutFlag_DEEP_COLOR_AWARE | PF_OutFlag_SEND_UPDATE_PARAMS_UI));
static_assert(shell_flags2 == (PF_OutFlag2_SUPPORTS_QUERY_DYNAMIC_FLAGS |
    PF_OutFlag2_PARAM_GROUP_START_COLLAPSED_FLAG | PF_OutFlag2_REVEALS_ZERO_ALPHA |
    PF_OutFlag2_SUPPORTS_SMART_RENDER | PF_OutFlag2_FLOAT_COLOR_AWARE |
    PF_OutFlag2_AUTOMATIC_WIDE_TIME_INPUT | PF_OutFlag2_DEPENDS_ON_UNREFERENCED_MASKS |
    PF_OutFlag2_OUTPUT_IS_WATERMARKED | PF_OutFlag2_I_MIX_GUID_DEPENDENCIES |
    PF_OutFlag2_SUPPORTS_GET_FLATTENED_SEQUENCE_DATA | PF_OutFlag2_SUPPORTS_THREADED_RENDERING));
static_assert(mask_dependency == PF_OutFlag2_DEPENDS_ON_UNREFERENCED_MASKS);

template<class Entry>
PF_Err Dispatch(Entry entry, const Profile& profile, PF_Cmd cmd, PF_InData* in,
                PF_OutData* out, PF_ParamDef* params[], PF_LayerDef* output, void* extra) {
    if (!SupportedGuest(profile.flags, profile.flags2)) return PF_Err_INVALID_CALLBACK;
#ifdef AEHL_CLASS_CATALOG
    if (cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS && !(profile.flags2 & PF_OutFlag2_SUPPORTS_QUERY_DYNAMIC_FLAGS))
        return PF_Err_INVALID_CALLBACK;
    if ((cmd == PF_Cmd_SMART_PRE_RENDER || cmd == PF_Cmd_SMART_RENDER) &&
        !(profile.flags2 & PF_OutFlag2_SUPPORTS_SMART_RENDER)) return PF_Err_INVALID_CALLBACK;
    if ((cmd == PF_Cmd_SMART_RENDER_GPU || cmd == PF_Cmd_GPU_DEVICE_SETUP || cmd == PF_Cmd_GPU_DEVICE_SETDOWN) &&
        !(profile.flags2 & PF_OutFlag2_SUPPORTS_GPU_RENDER_F32)) return PF_Err_INVALID_CALLBACK;
#endif
    if (cmd != PF_Cmd_GLOBAL_SETUP && cmd != PF_Cmd_QUERY_DYNAMIC_FLAGS)
        return entry(cmd, in, out, params, output, extra);
    if (!out) return PF_Err_BAD_CALLBACK_PARAM;
    const auto host_flags = out->out_flags;
    const auto host_flags2 = out->out_flags2;
    if (cmd == PF_Cmd_GLOBAL_SETUP) {
        // A guest may OR its declarations into these outputs. Do not count
        // prefilled shell bits as declarations made by the guest.
        out->out_flags = 0;
        out->out_flags2 = 0;
    } else if (Supports(profile.flags, profile.flags2) && !(profile.flags2 & mask_dependency)) {
        // The host can seed QUERY with the fixed PiPL. Remove only the
        // extra mask dependency. Retain actual time, alpha and license state.
        out->out_flags2 &= ~mask_dependency;
    }
    const auto result = entry(cmd, in, out, params, output, extra);
    const auto actual = static_cast<std::uint32_t>(out->out_flags);
    const auto actual2 = static_cast<std::uint32_t>(out->out_flags2);
    const bool mismatch = cmd == PF_Cmd_GLOBAL_SETUP
        ? actual != profile.flags || actual2 != profile.flags2 ||
          static_cast<std::uint32_t>(out->my_version) != profile.version
        : (actual & ~profile.flags & (PF_OutFlag_WIDE_TIME_INPUT | PF_OutFlag_I_USE_SHUTTER_ANGLE | PF_OutFlag_NON_PARAM_VARY | PF_OutFlag_PIX_INDEPENDENT)) ||
          (actual2 & ~profile.flags2 & (PF_OutFlag2_I_USE_3D_CAMERA | PF_OutFlag2_I_USE_3D_LIGHTS | PF_OutFlag2_DOESNT_NEED_EMPTY_PIXELS)) ||
#ifdef AEHL_CLASS_CATALOG
          // QUERY can clear zero-alpha dependencies. A changed license
          // can alter watermark state in either direction (AE_Effect.h).
          (actual2 & ~profile.flags2 & PF_OutFlag2_REVEALS_ZERO_ALPHA) ||
#endif
          ((actual2 & mask_dependency) && !(profile.flags2 & mask_dependency));
    if (result || mismatch) {
        out->out_flags = host_flags | (actual & PF_OutFlag_DISPLAY_ERROR_MESSAGE);
        out->out_flags2 = host_flags2;
        return result ? result : PF_Err_INVALID_CALLBACK;
    }
    // Only GLOBAL_SETUP advertises the shell's conservative mask dependency.
    // Forward QUERY answers unchanged, including dynamic watermark changes.
    if (cmd == PF_Cmd_GLOBAL_SETUP && Supports(profile.flags, profile.flags2))
        out->out_flags2 |= mask_dependency;
    return PF_Err_NONE;
}
} // namespace generic_effect
