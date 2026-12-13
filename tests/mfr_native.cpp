#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_PluginData.h"
#include "../experiments/addressed_agent/Mfr.hpp"
#include <array>
#include <cassert>
#include <cstring>
#include <dlfcn.h>
#include <future>
#include <iomanip>
#include <iostream>

extern "C" PF_Err EffectMain(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*) noexcept;
extern "C" PF_Err PluginDataEntryFunction2(PF_PluginDataPtr, PF_PluginDataCB2, struct SPBasicSuite*,
                                           const char*, const char*) noexcept;

namespace {
constexpr int width = 64, height = 48, row_stride = width * 4 + 16;
constexpr unsigned char padding = 0x5a;
using Pixels = std::array<unsigned char, row_stride * height>;

void WriteFrame(const mfr::Files& files, int frame) {
    Pixels pixels;
    pixels.fill(padding);
    std::uint32_t seed = 0;
    assert(mfr::Texture(files, frame, pixels.data(), row_stride, seed));
    std::cout << frame << ' ' << seed << ' ' << std::hex << std::setfill('0');
    for (int y = 0; y < height; ++y) {
        const auto* row = pixels.data() + y * row_stride;
        for (int x = 0; x < width; ++x) {
            const auto* pixel = row + x * 4;
            for (int offset : {1, 2, 3, 0})
                std::cout << std::setw(2) << static_cast<unsigned>(pixel[offset]);
        }
        for (int offset = width * 4; offset < row_stride; ++offset)
            assert(row[offset] == padding);
    }
    std::cout << std::dec << '\n';
}

A_Err RecordRegistration(PF_PluginDataPtr, const A_u_char* name, const A_u_char* match,
                         const A_u_char*, const A_u_char* entry, A_long kind,
                         A_long major, A_long minor, A_long, const A_u_char*) {
    assert(reinterpret_cast<const char*>(name) == std::string("AEHL MFR ") + std::string(mfr::Build,12));
    assert(reinterpret_cast<const char*>(match) == std::string("AEHL.MFR.") + std::string(mfr::Build,22));
    assert(std::strcmp(reinterpret_cast<const char*>(entry), "EffectMain") == 0);
    assert(kind == 0x65464b54 && major == PF_AE_PLUG_IN_VERSION && minor == PF_AE_PLUG_IN_SUBVERS);
    return 0;
}

PF_Err Exchange(mfr::Exchange* message) {
    return EffectMain(PF_Cmd_COMPLETELY_GENERAL, nullptr, nullptr, nullptr, nullptr, message);
}

PF_LayerDef World(Pixels& pixels) {
    PF_LayerDef world{};
    world.data = reinterpret_cast<PF_Pixel*>(pixels.data());
    world.width = width;
    world.height = height;
    world.rowbytes = row_stride;
    return world;
}

void TestSession() {
    assert(Exchange(nullptr) == PF_Err_BAD_CALLBACK_PARAM);
    mfr::Exchange identify;
    assert(Exchange(&identify) == PF_Err_BAD_CALLBACK_PARAM);
    assert(PluginDataEntryFunction2(nullptr, RecordRegistration, nullptr, nullptr, nullptr) == PF_Err_NONE);
    auto wrong = identify;
    wrong.magic = 0;
    assert(Exchange(&wrong) == PF_Err_BAD_CALLBACK_PARAM);
    wrong = identify;
    --wrong.size;
    assert(Exchange(&wrong) == PF_Err_BAD_CALLBACK_PARAM);
    wrong = identify;
    ++wrong.version;
    assert(Exchange(&wrong) == PF_Err_BAD_CALLBACK_PARAM);
    wrong = identify;
    wrong.build[0] = 'b';
    assert(Exchange(&wrong) == PF_Err_BAD_CALLBACK_PARAM);
    assert(Exchange(&identify) == PF_Err_NONE && identify.accepted && identify.registrations == 1);
    assert(identify.registered_at > 0 && identify.registered_at <= mfr::Now());

    auto* synthetic_agent = dlopen(AEHL_MFR_AGENT, RTLD_NOW | RTLD_LOCAL);
    assert(synthetic_agent);
    auto* anchor = dlsym(synthetic_agent, "AEHLMfrAnchor");
    assert(anchor);
    auto session = std::make_shared<mfr::Session>(std::make_shared<const mfr::Files>(
        mfr::Files{{"immutable", std::string(59000, 'p')}}));
    mfr::Exchange arm;
    arm.action = mfr::Action::Arm;
    arm.session = session;
    assert(Exchange(&arm) == PF_Err_BAD_CALLBACK_PARAM);
    arm.agent_anchor = reinterpret_cast<const void*>(&EffectMain);
    assert(Exchange(&arm) == PF_Err_BAD_CALLBACK_PARAM);
    arm.agent_anchor = anchor;
    assert(Exchange(&arm) == PF_Err_NONE && arm.accepted && arm.registrations == 1);
    assert(arm.registered_at == identify.registered_at);
    assert(dlclose(synthetic_agent) == 0);
    auto* retained = dlopen(AEHL_MFR_AGENT, RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL);
    assert(retained && dlclose(retained) == 0);

    mfr::Exchange disarm;
    disarm.action = mfr::Action::Disarm;
    disarm.session = session;
    session->active = 1;
    assert(Exchange(&disarm) == PF_Err_BAD_CALLBACK_PARAM);
    session->active = 0;
    session->open = true;
    assert(Exchange(&disarm) == PF_Err_BAD_CALLBACK_PARAM);

    std::promise<void> start;
    const auto ready = start.get_future().share();
    const auto render = [&](int frame) {
        ready.wait();
        PF_InData input{};
        input.current_time = frame;
        input.time_scale = 24;
        Pixels pixels{};
        auto output = World(pixels);
        return EffectMain(PF_Cmd_RENDER, &input, nullptr, nullptr, &output, nullptr);
    };
    auto first = std::async(std::launch::async, render, 1);
    auto second = std::async(std::launch::async, render, 2);
    start.set_value();
    assert(first.get() == PF_Err_NONE && second.get() == PF_Err_NONE);
    assert(session->slots[0].done && session->slots[1].done);
    assert(session->slots[0].thread != session->slots[1].thread);
    assert(!session->fault && session->active == 0);
    assert(render(1) == PF_Err_BAD_CALLBACK_PARAM && session->fault);

    session->fault = false;
    PF_InData preview{};
    PF_ParamDef preview_param{};
    Pixels preview_input, preview_output;
    preview_input.fill(0x33);
    preview_output.fill(0x33);
    preview_param.u.ld = World(preview_input);
    auto preview_world = World(preview_output);
    PF_ParamDef* preview_params[] = {&preview_param};
    assert(EffectMain(PF_Cmd_RENDER, &preview, nullptr, preview_params, &preview_world, nullptr) == PF_Err_NONE);
    assert(session->fault && session->active == 0 && preview_input == preview_output);
    assert(!session->slots[2].claimed);

    session->open = false;
    assert(Exchange(&disarm) == PF_Err_NONE && disarm.accepted);
    assert(disarm.registered_at == identify.registered_at);
    arm.accepted = false;
    assert(Exchange(&arm) == PF_Err_BAD_CALLBACK_PARAM);
    std::weak_ptr<mfr::Session> expired = session;
    session.reset();
    assert(expired.expired());

    PF_InData input{};
    PF_ParamDef param{};
    Pixels pixels, copied;
    pixels.fill(0x33);
    copied.fill(padding);
    param.u.ld = World(pixels);
    auto output = World(copied);
    PF_ParamDef* params[] = {&param};
    assert(EffectMain(PF_Cmd_RENDER, &input, nullptr, params, &output, nullptr) == PF_Err_NONE);
    for (int y = 0; y < height; ++y) {
        const auto* row = copied.data() + y * row_stride;
        for (int x = 0; x < width * 4; ++x) assert(row[x] == 0x33);
        for (int x = width * 4; x < row_stride; ++x) assert(row[x] == padding);
    }
}
}

int main() {
    PF_OutData setup{};
    assert(EffectMain(PF_Cmd_GLOBAL_SETUP, nullptr, nullptr, nullptr, nullptr, nullptr) ==
           PF_Err_BAD_CALLBACK_PARAM);
    assert(EffectMain(PF_Cmd_GLOBAL_SETUP, nullptr, &setup, nullptr, nullptr, nullptr) == PF_Err_NONE);
    assert(setup.out_flags == PF_OutFlag_NON_PARAM_VARY);
    assert(setup.out_flags2 == PF_OutFlag2_SUPPORTS_THREADED_RENDERING);
    assert(EffectMain(PF_Cmd_PARAMS_SETUP, nullptr, nullptr, nullptr, nullptr, nullptr) ==
           PF_Err_BAD_CALLBACK_PARAM);
    assert(EffectMain(PF_Cmd_PARAMS_SETUP, nullptr, &setup, nullptr, nullptr, nullptr) == PF_Err_NONE);
    assert(setup.num_params == 1);
    PF_InData input{};
    PF_LayerDef output{};
    assert(EffectMain(PF_Cmd_RENDER, nullptr, nullptr, nullptr, &output, nullptr) ==
           PF_Err_BAD_CALLBACK_PARAM);
    assert(EffectMain(PF_Cmd_RENDER, &input, nullptr, nullptr, nullptr, nullptr) ==
           PF_Err_BAD_CALLBACK_PARAM);

    mfr::Files files{{"z", "end"}, {"a", "start"}};
    Pixels untouched;
    untouched.fill(padding);
    const auto original = untouched;
    std::uint32_t seed = 0;
    assert(!mfr::Texture(files, -1, untouched.data(), row_stride, seed));
    assert(!mfr::Texture(files, 24, untouched.data(), row_stride, seed));
    assert(!mfr::Texture(files, 1, nullptr, row_stride, seed));
    assert(!mfr::Texture(files, 1, untouched.data(), width * 4 - 1, seed));
    assert(!mfr::Texture({}, 1, untouched.data(), row_stride, seed));
    mfr::Files too_large{{"payload", std::string(65537, 'x')}};
    assert(!mfr::Texture(too_large, 1, untouched.data(), row_stride, seed));
    assert(untouched == original);
    WriteFrame(files, 1);
    WriteFrame(files, 23);
    TestSession();
    assert(EffectMain(PF_Cmd_GLOBAL_SETDOWN, nullptr, nullptr, nullptr, nullptr, nullptr) == PF_Err_NONE);
}
