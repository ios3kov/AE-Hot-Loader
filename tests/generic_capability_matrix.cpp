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
static_assert(Accept(rsmb) && Accept(pro) && Accept(vectors) && Accept(twixtor) && Accept(glow));
static_assert(!Accept(simplest));
static_assert(!Accept({rsmb.primary & ~wideTime, rsmb.secondary}));
static_assert(!Accept({glow.primary, glow.secondary & ~smart}));
static_assert(!Accept({rsmb.primary, rsmb.secondary | PF_OutFlag2_SUPPORTS_GPU_RENDER_F32}));
static_assert(!Accept({rsmb.primary, rsmb.secondary & ~PF_OutFlag2_SUPPORTS_GET_FLATTENED_SEQUENCE_DATA}));
static_assert(!Accept({rsmb.primary | PF_OutFlag_I_WRITE_INPUT_BUFFER, rsmb.secondary}));
static_assert((generic_effect::shell_flags & wideTime) == wideTime);
static_assert((generic_effect::shell_flags2 & smart) == smart);
static_assert(!(generic_effect::shell_flags2 & automatic));

void Check(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}
}

int main() {
    try {
        using generic_effect::Dispatch;
        const generic_effect::Profile motion{rsmb.primary, rsmb.secondary, 3278848};
        const generic_effect::Profile light{glow.primary, glow.secondary, 32769};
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
        auto setup = [&](PF_Cmd cmd, PF_InData*, PF_OutData* view, PF_ParamDef*[], PF_LayerDef*, void*) {
            Check(cmd == PF_Cmd_GLOBAL_SETUP && view == &out, "setup pointer or selector changed");
            ++calls;
            view->out_flags = motion.flags;
            view->out_flags2 = motion.flags2;
            view->my_version = motion.version;
            return PF_Err_NONE;
        };
        Check(invoke(setup, legacy, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK && calls == 0,
              "legacy guest reached SmartFX shell");
        Check(invoke(setup, motion, PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE && calls == 1,
              "matched setup refused");
        Check(std::uint32_t(out.out_flags) == generic_effect::shell_flags &&
              std::uint32_t(out.out_flags2) == generic_effect::shell_flags2 && out.my_version == motion.version,
              "shell setup did not publish expected flags");
        Check(invoke(setup, light, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK && calls == 2,
              "unexpected setup flags accepted");
        auto query = [&](bool watermarked, bool fail) {
            return [&, watermarked, fail](PF_Cmd cmd, PF_InData* input, PF_OutData* view,
                                         PF_ParamDef* received[], PF_LayerDef* result, void* extra) {
                Check(cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS && input == &in && view == &out &&
                      received == params && result == &output && extra == &context, "query ABI changed");
                Check(std::uint32_t(view->out_flags) == motion.flags &&
                      std::uint32_t(view->out_flags2) == motion.flags2, "guest received shell query flags");
                view->out_flags = fail ? PF_OutFlag_DISPLAY_ERROR_MESSAGE : 0;
                view->out_flags2 = watermarked ? PF_OutFlag2_OUTPUT_IS_WATERMARKED : 0;
                return fail ? PF_Err_BAD_CALLBACK_PARAM : PF_Err_NONE;
            };
        };
        for (const bool watermark : {false, true}) {
            Check(invoke(query(watermark, false), motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_NONE,
                  "valid query refused");
            Check((out.out_flags & wideTime) && !(out.out_flags2 & automatic) &&
                  (out.out_flags2 & masks) && (out.out_flags2 & smart), "query narrowed fixed dependencies");
            Check(bool(out.out_flags2 & PF_OutFlag2_OUTPUT_IS_WATERMARKED) == watermark, "watermark changed");
        }
        Check(invoke(query(false, true), motion, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_BAD_CALLBACK_PARAM &&
              (out.out_flags & PF_OutFlag_DISPLAY_ERROR_MESSAGE) && (out.out_flags2 & PF_OutFlag2_OUTPUT_IS_WATERMARKED),
              "failed query discarded the error or published guest flags");

        auto forward = [&](PF_Cmd, PF_InData* input, PF_OutData* view,
                           PF_ParamDef* received[], PF_LayerDef* result, void* extra) {
            Check(input == &in && view == &out && received == params && result == &output &&
                  extra == &context, "callback ABI changed");
            ++calls;
            return PF_Err_BAD_CALLBACK_PARAM;
        };
        const auto before = calls;
        Check(invoke(forward, motion, PF_Cmd_EVENT) == PF_Err_NONE && calls == before,
              "motion guest received custom UI command it did not declare");
        Check(invoke(forward, light, PF_Cmd_UPDATE_PARAMS_UI) == PF_Err_NONE && calls == before,
              "glow guest received update command it did not declare");
        Check(invoke(forward, light, PF_Cmd_EVENT) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_UPDATE_PARAMS_UI) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_SMART_PRE_RENDER) == PF_Err_BAD_CALLBACK_PARAM &&
              invoke(forward, motion, PF_Cmd_SMART_RENDER) == PF_Err_BAD_CALLBACK_PARAM &&
              calls == before + 4, "declared callbacks were not forwarded");
        std::cout << "GENERIC_CAPABILITY_MATRIX=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
