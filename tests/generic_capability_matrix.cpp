#include "AEConfig.h"
#include "AE_Effect.h"
#include "../experiments/marker_bridge/GenericCapabilities.hpp"
#include "../experiments/marker_bridge/GenericDispatch.hpp"
#include <iostream>
#include <stdexcept>

namespace {
struct Flags {
    std::uint32_t primary, secondary;
};
constexpr Flags rsmb{0x06400013, 0x08b21489}, pro{0x06400013, 0x08ba1489};
constexpr Flags vectors{0x02400010, 0x08b01489}, twixtor{0x06400013, 0x08b01489};
constexpr Flags glow{0x02008254, 0x08f0148f}, simplest{0x02000440, 0x08800000};
constexpr auto automatic = std::uint32_t(PF_OutFlag2_AUTOMATIC_WIDE_TIME_INPUT);
constexpr auto wideTime = std::uint32_t(PF_OutFlag_WIDE_TIME_INPUT);
constexpr auto smart = std::uint32_t(PF_OutFlag2_SUPPORTS_SMART_RENDER);
constexpr auto masks = std::uint32_t(PF_OutFlag2_DEPENDS_ON_UNREFERENCED_MASKS);
static_assert(rsmb.primary == pro.primary && (rsmb.secondary ^ pro.secondary) == masks);
static_assert(rsmb.primary == twixtor.primary && (rsmb.secondary ^ twixtor.secondary) == automatic);
static_assert((rsmb.primary & pro.primary & twixtor.primary & wideTime) == wideTime);
static_assert((rsmb.secondary & pro.secondary & automatic) == automatic);
static_assert(!(twixtor.secondary & automatic) && !(vectors.secondary & automatic));
static_assert(!(glow.primary & wideTime) && (glow.primary & PF_OutFlag_CUSTOM_UI) &&
              (glow.primary & PF_OutFlag_I_EXPAND_BUFFER));
static_assert(!(simplest.secondary & smart) && (glow.secondary & smart));

constexpr bool Accept(Flags flags) {
    return generic_effect::Supports(flags.primary, flags.secondary);
}
static_assert(Accept(rsmb) && Accept(pro));
static_assert(!Accept(vectors) && !Accept(twixtor) && !Accept(glow));
static_assert(!Accept(simplest));
static_assert(!Accept({rsmb.primary & ~wideTime, rsmb.secondary}));
static_assert(!Accept({glow.primary, glow.secondary & ~smart}));
static_assert(!Accept({rsmb.primary, rsmb.secondary | PF_OutFlag2_SUPPORTS_GPU_RENDER_F32}));
static_assert(!Accept({rsmb.primary, rsmb.secondary & ~PF_OutFlag2_SUPPORTS_GET_FLATTENED_SEQUENCE_DATA}));
static_assert(!Accept({rsmb.primary | PF_OutFlag_I_WRITE_INPUT_BUFFER, rsmb.secondary}));
static_assert((generic_effect::shell_flags & wideTime) == wideTime);
static_assert((generic_effect::shell_flags2 & smart) == smart);
static_assert((generic_effect::shell_flags2 & automatic) == automatic);
static_assert(generic_effect::shell_flags == pro.primary && generic_effect::shell_flags2 == pro.secondary);

void Check(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}
}

int main() {
    try {
        using generic_effect::Dispatch;
        const generic_effect::Profile motion{rsmb.primary, rsmb.secondary, 3278848};
        const generic_effect::Profile motionPro{pro.primary, pro.secondary, 3278848};
        const generic_effect::Profile legacy{simplest.primary, simplest.secondary, 524288};
        PF_InData in{};
        PF_OutData out{};
        PF_ParamDef param{};
        PF_ParamDef* params[]{&param, nullptr};
        PF_LayerDef output{};
        int context = 9;
        unsigned calls = 0;
        auto invoke = [&](const auto& guest, const auto& profile, PF_Cmd command) {
            return Dispatch(guest, profile, command, &in, &out, params, &output, &context);
        };
        auto setup = [&](const generic_effect::Profile& response, bool wrongVersion = false) {
            return [&, response, wrongVersion](PF_Cmd cmd, PF_InData*, PF_OutData* view,
                                              PF_ParamDef*[], PF_LayerDef*, void*) {
                Check(cmd == PF_Cmd_GLOBAL_SETUP && view == &out, "setup pointer or selector changed");
                Check(!view->out_flags && !view->out_flags2, "guest setup inherited shell flags");
                ++calls;
                view->out_flags = response.flags;
                view->out_flags2 = response.flags2;
                view->my_version = response.version + unsigned(wrongVersion);
                return PF_Err_NONE;
            };
        };
        Check(invoke(setup(motion), legacy, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK && calls == 0,
              "legacy guest reached SmartFX shell");
        for (const auto& profile : {motion, motionPro}) {
            Check(invoke(setup(profile), profile, PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE,
                  "matched setup refused");
            Check(std::uint32_t(out.out_flags) == generic_effect::shell_flags &&
                  std::uint32_t(out.out_flags2) == generic_effect::shell_flags2 &&
                  out.my_version == profile.version, "shell did not publish expected setup flags");
        }
        Check(invoke(setup(motion), motionPro, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK,
              "mismatched setup flags accepted");
        Check(invoke(setup(motion, true), motion, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK,
              "mismatched setup version accepted");

        constexpr auto watermark = std::uint32_t(PF_OutFlag2_OUTPUT_IS_WATERMARKED);
        constexpr auto reveals = std::uint32_t(PF_OutFlag2_REVEALS_ZERO_ALPHA);
        auto query = [&](const generic_effect::Profile& profile, std::uint32_t result1,
                         std::uint32_t result2, PF_Err error = PF_Err_NONE) {
            out.out_flags = generic_effect::shell_flags;
            out.out_flags2 = generic_effect::shell_flags2;
            return [&, profile, result1, result2, error](PF_Cmd cmd, PF_InData* input, PF_OutData* view,
                    PF_ParamDef* received[], PF_LayerDef* result, void* extra) {
                Check(cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS && input == &in && view == &out &&
                      received == params && result == &output && extra == &context, "query ABI changed");
                Check(std::uint32_t(view->out_flags) == generic_effect::shell_flags &&
                      std::uint32_t(view->out_flags2) == (generic_effect::shell_flags2 & ~masks) +
                          (profile.flags2 & masks), "guest received the wrong mask default");
                view->out_flags = result1;
                view->out_flags2 = result2;
                return error;
            };
        };
        for (const auto& profile : {motion, motionPro}) {
            for (const auto result : {0u, watermark, reveals, watermark | reveals}) {
                Check(invoke(query(profile, 0, result), profile, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_NONE,
                      "valid query refused");
                Check(!out.out_flags && std::uint32_t(out.out_flags2) == result,
                      "dynamic flags were rewritten");
            }
        }
        Check(invoke(query(motionPro, wideTime, masks), motionPro, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_NONE &&
              std::uint32_t(out.out_flags) == wideTime && std::uint32_t(out.out_flags2) == masks,
              "declared temporal/mask dependencies altered");
        Check(invoke(query(motion, 0, masks), motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_INVALID_CALLBACK,
              "undeclared mask dependency was accepted");
        for (const auto flags : {PF_OutFlag_I_USE_SHUTTER_ANGLE, PF_OutFlag_NON_PARAM_VARY,
                                 PF_OutFlag_PIX_INDEPENDENT})
            Check(invoke(query(motion, flags, 0), motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) ==
                  PF_Err_INVALID_CALLBACK, "undeclared primary dynamic flag accepted");
        for (const auto flags : {PF_OutFlag2_I_USE_3D_CAMERA, PF_OutFlag2_I_USE_3D_LIGHTS,
                                 PF_OutFlag2_DOESNT_NEED_EMPTY_PIXELS})
            Check(invoke(query(motion, 0, flags), motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) ==
                  PF_Err_INVALID_CALLBACK, "undeclared secondary dynamic flag accepted");
        Check(invoke(query(motion, PF_OutFlag_DISPLAY_ERROR_MESSAGE, 0, PF_Err_BAD_CALLBACK_PARAM),
                     motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_BAD_CALLBACK_PARAM &&
                     (out.out_flags & PF_OutFlag_DISPLAY_ERROR_MESSAGE), "failed query discarded the error");

        auto forward = [&](PF_Cmd, PF_InData* input, PF_OutData* view,
                           PF_ParamDef* received[], PF_LayerDef* result, void* extra) {
            Check(input == &in && view == &out && received == params && result == &output &&
                  extra == &context, "callback ABI changed");
            ++calls;
            return PF_Err_BAD_CALLBACK_PARAM;
        };
        const auto before = calls;
        Check(invoke(forward, motionPro, PF_Cmd_EVENT) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_UPDATE_PARAMS_UI) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_SMART_PRE_RENDER) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_SMART_RENDER) == PF_Err_BAD_CALLBACK_PARAM &&
              calls == before + 4, "callbacks were not forwarded");
        std::cout << "GENERIC_CAPABILITY_MATRIX=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
