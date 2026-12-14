// Verify slot routing and SDK flag forwarding without starting AE.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "../experiments/marker_bridge/GenericCapabilities.hpp"
#include "../experiments/marker_bridge/GenericDispatch.hpp"
#include "../experiments/marker_bridge/GenericState.hpp"
#include <array>
#include <cstdint>
#include <dlfcn.h>
#include <iostream>
#include <stdexcept>

namespace {
using generic_effect::Profile;
using generic_effect::SlotIndex;
using generic_effect::SlotFits;
constexpr Profile rsmb{0x06400013, 0x08b21489, 3278848};
constexpr Profile pro{0x06400013, 0x08ba1489, 3278848};
constexpr Profile twixtor{0x06400013, 0x08b01489, 3932160};
constexpr Profile glow{0x02008254, 0x08f0148f, 134912001};
constexpr Profile simplest{0x02000440, 0x08800000, 524288};
constexpr Profile vectors{0x02400010, 0x08b01489, 3278848};

static_assert(SlotIndex(rsmb.flags, rsmb.flags2) == 0);
static_assert(SlotIndex(pro.flags, pro.flags2) == 0);
static_assert(SlotIndex(twixtor.flags, twixtor.flags2) == 1);
static_assert(SlotIndex(glow.flags, glow.flags2) == 2);
static_assert(SlotIndex(simplest.flags, simplest.flags2) == -1);
static_assert(SlotIndex(vectors.flags, vectors.flags2) == -1);
static_assert(!(twixtor.flags2 & PF_OutFlag2_AUTOMATIC_WIDE_TIME_INPUT));
static_assert((rsmb.flags2 & PF_OutFlag2_AUTOMATIC_WIDE_TIME_INPUT) != 0);
static_assert((glow.flags & PF_OutFlag_I_EXPAND_BUFFER) != 0);
static_assert((glow.flags & PF_OutFlag_CUSTOM_UI) != 0);

void Check(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}

int Expected(std::uint32_t flags, std::uint32_t flags2) {
    if (flags == 0x06400013 && (flags2 == 0x08b21489 || flags2 == 0x08ba1489)) return 0;
    if (flags == 0x06400013 && flags2 == 0x08b01489) return 1;
    if (flags == 0x02008254 && flags2 == 0x08f0148f) return 2;
    return -1;
}

void RouteMatrix() {
    constexpr std::array slots{pro, twixtor, glow};
    for (const auto& p : {rsmb, pro, twixtor, glow, simplest, vectors}) {
        for (std::size_t i = 0; i < slots.size(); ++i)
            Check(SlotFits(slots[i].flags, slots[i].flags2, p.flags, p.flags2) ==
                  (Expected(p.flags, p.flags2) == static_cast<int>(i)), "cross-class slot admitted a guest");
        Check(!SlotFits(rsmb.flags, rsmb.flags2, p.flags, p.flags2),
              "slot 0 accepted noncanonical PiPL without the mask dependency");
        for (unsigned int bit = 0; bit < 32; ++bit) {
            const auto changed = std::uint32_t{1} << bit;
            Check(SlotIndex(p.flags ^ changed, p.flags2) == Expected(p.flags ^ changed, p.flags2),
                  "first-word mutation changed slot policy");
            Check(SlotIndex(p.flags, p.flags2 ^ changed) == Expected(p.flags, p.flags2 ^ changed),
                  "second-word mutation changed slot policy");
        }
    }
}

void DispatchMatrix() {
    using generic_effect::Dispatch;
    PF_InData in{};
    PF_OutData out{};
    PF_ParamDef property{};
    PF_ParamDef* params[]{&property, nullptr};
    PF_LayerDef output{};
    int cookie = 4;
    unsigned calls = 0;
    const auto invoke = [&](const auto& guest, const auto& profile, PF_Cmd selector) {
        return Dispatch(guest, profile, selector, &in, &out, params, &output, &cookie);
    };
    const auto setup = [&](const auto& reported) {
        return [&, reported](PF_Cmd cmd, PF_InData*, PF_OutData* view, PF_ParamDef*[], PF_LayerDef*, void*) {
            Check(cmd == PF_Cmd_GLOBAL_SETUP && view == &out, "setup ABI changed");
            Check(!view->out_flags && !view->out_flags2, "guest setup inherited host flags");
            view->out_flags = reported.flags;
            view->out_flags2 = reported.flags2;
            view->my_version = reported.version;
            ++calls;
            return PF_Err_NONE;
        };
    };
    for (const auto& profile : {twixtor, glow}) {
        Check(invoke(setup(profile), profile, PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE, "exact setup refused");
        Check(std::uint32_t(out.out_flags) == profile.flags && std::uint32_t(out.out_flags2) == profile.flags2 &&
              out.my_version == profile.version, "setup rewrote exact class");
        auto wrong = profile;
        ++wrong.version;
        Check(invoke(setup(wrong), profile, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK,
              "wrong runtime version accepted");
    }
    Check(invoke(setup(glow), twixtor, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK,
          "cross-class setup accepted");
    const auto before = calls;
    Check(invoke(setup(simplest), simplest, PF_Cmd_GLOBAL_SETUP) == PF_Err_INVALID_CALLBACK && calls == before,
          "legacy guest reached the SmartFX route");

    auto query = [&](Profile profile, std::uint32_t result1, std::uint32_t result2,
                     PF_Err resultCode = PF_Err_NONE) {
        out.out_flags = profile.flags;
        out.out_flags2 = profile.flags2;
        return [&, profile, result1, result2, resultCode](PF_Cmd cmd, PF_InData* input, PF_OutData* view,
                                      PF_ParamDef* args[], PF_LayerDef* world, void* data) {
            Check(cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS && input == &in && view == &out &&
                  args == params && world == &output && data == &cookie, "query ABI changed");
            Check(std::uint32_t(view->out_flags) == profile.flags && std::uint32_t(view->out_flags2) == profile.flags2,
                  "query defaults crossed classes");
            view->out_flags = result1;
            view->out_flags2 = result2;
            return resultCode;
        };
    };
    constexpr auto camera = std::uint32_t(PF_OutFlag2_I_USE_3D_CAMERA);
    constexpr auto lights = std::uint32_t(PF_OutFlag2_I_USE_3D_LIGHTS);
    constexpr auto watermark = std::uint32_t(PF_OutFlag2_OUTPUT_IS_WATERMARKED);
    constexpr auto wide = std::uint32_t(PF_OutFlag_WIDE_TIME_INPUT);
    Check(invoke(query(glow, 0, camera | lights), glow, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_NONE &&
          std::uint32_t(out.out_flags2) == (camera | lights), "glow lost declared 3D dependencies");
    Check(invoke(query(twixtor, wide, watermark), twixtor, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_NONE &&
          std::uint32_t(out.out_flags) == wide && std::uint32_t(out.out_flags2) == watermark,
          "retime query changed temporal or watermark state");
    Check(invoke(query(twixtor, 0, camera), twixtor, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_INVALID_CALLBACK,
          "retime expanded to undeclared camera dependency");
    Check(invoke(query(glow, wide, 0), glow, PF_Cmd_QUERY_DYNAMIC_FLAGS) == PF_Err_INVALID_CALLBACK,
          "glow expanded to undeclared wide time dependency");
    Check(invoke(query(glow, 0, 0, PF_Err_BAD_CALLBACK_PARAM), glow, PF_Cmd_QUERY_DYNAMIC_FLAGS) ==
          PF_Err_BAD_CALLBACK_PARAM, "guest error was converted to success");
}

void NativeSlots(char** paths) {
    using generic_effect::Connect;
    using generic_effect::ReadState;
    using generic_effect::Selection;
    using generic_effect::State;
    constexpr std::array profiles{rsmb, twixtor, glow};
    std::array<Connect, profiles.size()> connect{};
    std::array<ReadState, profiles.size()> state{};
    for (std::size_t i = 0; i < profiles.size(); ++i) {
        auto* image = dlopen(paths[i], RTLD_LOCAL | RTLD_FIRST | RTLD_NOW);
        Check(image, "compiled slot did not load");
        connect[i] = reinterpret_cast<Connect>(dlsym(image, "AEHL_GenericConnect"));
        state[i] = reinterpret_cast<ReadState>(dlsym(image, "AEHL_GenericState"));
        Check(connect[i] && state[i], "compiled slot omitted native APIs");
    }
    const auto phase = [&](std::size_t index) {
        State result{};
        Check(state[index](&result), "compiled slot omitted state");
        return result.phase;
    };
    for (std::size_t i = 0; i < profiles.size(); ++i) {
        for (std::size_t guest = 0; guest < profiles.size(); ++guest) {
            if (guest == i) continue;
            Selection candidate{};
            candidate.match = "AEHL.Mock.Foreign";
            candidate.flags = profiles[guest].flags;
            candidate.flags2 = profiles[guest].flags2;
            Check(!connect[i](&candidate) && phase(i) == 0, "wrong slot reached native admission");
        }
    }
    for (std::size_t i = 0; i < profiles.size(); ++i) {
        Selection candidate{};
        candidate.match = "AEHL.Mock.Expected";
        candidate.flags = profiles[i].flags;
        candidate.flags2 = profiles[i].flags2;
        // Null root terminates before loading guest code, even if admission regresses.
        Check(!connect[i](&candidate) && phase(i) == 3, "matching profile did not enter private-file admission");
        for (std::size_t j = 0; j < profiles.size(); ++j)
            Check(phase(j) == (j <= i ? 3u : 0u), "one slot mutated another slot's admission state");
    }
}

}

int main(int argc, char** argv) {
    try {
        Check(argc == 1 || argc == 4, "expected zero or three slot paths");
        RouteMatrix();
        DispatchMatrix();
        if (argc == 4) NativeSlots(argv+1);
        std::cout << "GENERIC_CLASS_MATRIX=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
