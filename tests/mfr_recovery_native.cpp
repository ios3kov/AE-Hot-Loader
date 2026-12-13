#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_PluginData.h"
#include "../experiments/addressed_agent/MfrRecovery.hpp"
#include <array>
#include <cassert>
#include <cstring>
#include <dlfcn.h>

extern "C" PF_Err EffectMain(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*) noexcept;
extern "C" PF_Err PluginDataEntryFunction2(PF_PluginDataPtr, PF_PluginDataCB2, struct SPBasicSuite*,
                                           const char*, const char*) noexcept;

namespace {
A_Err Register(PF_PluginDataPtr, const A_u_char*, const A_u_char*, const A_u_char*,
               const A_u_char*, A_long, A_long, A_long, A_long, const A_u_char*) {return 0;}

bool Action(mfr::Action action, const std::shared_ptr<mfr::Session>& session, const void* anchor) {
    mfr::Exchange message;
    message.action = action;
    message.session = session;
    message.agent_anchor = anchor;
    const auto error = EffectMain(PF_Cmd_COMPLETELY_GENERAL, nullptr, nullptr, nullptr, nullptr, &message);
    assert((error == PF_Err_NONE) == message.accepted);
    assert(message.unbound == (message.accepted && action == mfr::Action::Cancel));
    return message.accepted;
}

mfr::Session* expected_session = nullptr;
int calls = 0, result_code = -2;
bool overwrite = false, terminate = true;

int Copy(char* output, std::size_t size) noexcept {
    assert(output && size == 16 && expected_session && expected_session->active == 1);
    assert(static_cast<unsigned char>(output[0]) == 0x5a);
    ++calls;
    if (terminate) output[0] = '\0';
    if (overwrite) output[size] = '\0'; // Deliberate corruption inside the physical canary array.
    return result_code;
}

void Probe(const std::shared_ptr<mfr::Session>& a) {
    expected_session = a.get();
    const auto result = mfr::ProbeFailure(a, Copy);
    assert(calls == 1 && result.code == -2 && result.active == 1 && result.seed == 2120691 &&
           result.read_start > 0 && result.failure_ns > result.read_start && result.output_cleared);
    assert(a->active == 0);
    for (int mode = 0; mode < 3; ++mode) {
        auto rejected = std::make_shared<mfr::Session>(a->files);
        rejected->reserved = true;
        expected_session = rejected.get();
        result_code = mode == 0 ? -3 : -2;
        overwrite = mode == 1;
        terminate = mode != 2;
        bool refused = false;
        try {(void)mfr::ProbeFailure(rejected, Copy);}
        catch (const mfr::Refusal&) {refused = true;}
        assert(refused && rejected->active == 0 && a->active == 0);
    }
    expected_session = nullptr;
}

void Render(const std::shared_ptr<mfr::Session>& session, bool traced) {
    PF_InData in{};
    in.current_time = 1;
    in.time_scale = 24;
    std::array<PF_Pixel,64*48> source{}, destination{};
    source[0] = {255,1,2,3};
    PF_ParamDef input{};
    input.u.ld.width = 64;
    input.u.ld.height = 48;
    input.u.ld.rowbytes = sizeof(PF_Pixel)*64;
    input.u.ld.data = source.data();
    auto output = input.u.ld;
    output.data = destination.data();
    PF_ParamDef* params[] = {&input};
    assert(EffectMain(PF_Cmd_RENDER, &in, nullptr, params, &output, nullptr) == PF_Err_NONE);
    assert(session->slots[0].claimed == traced && session->slots[0].done == traced && session->active == 0);
    if (!traced) assert(!std::memcmp(source.data(), destination.data(), sizeof(source)));
}
}

int main() {
    assert(PluginDataEntryFunction2(nullptr,Register,nullptr,nullptr,nullptr) == PF_Err_NONE);
    auto* image = dlopen(AEHL_MFR_AGENT, RTLD_NOW | RTLD_LOCAL);
    assert(image);
    auto* anchor = dlsym(image,"AEHLMfrAnchor");
    assert(anchor);
    auto files = std::make_shared<const mfr::Files>(mfr::Files{{"a","start"},{"z","end"}});
    auto a = std::make_shared<mfr::Session>(files);
    auto b = std::make_shared<mfr::Session>(files);
    bool unreserved = false;
    try {(void)mfr::ProbeFailure(b, Copy);}
    catch (const mfr::Refusal&) {unreserved = true;}
    assert(unreserved && calls == 0 && b->active == 0);
    assert(!Action(mfr::Action::Arm,b,anchor));
    assert(!Action(mfr::Action::Cancel,a,anchor));
    assert(Action(mfr::Action::Reserve,a,anchor));
    assert(!Action(mfr::Action::Reserve,b,anchor));
    assert(!Action(mfr::Action::Arm,b,anchor));
    assert(!Action(mfr::Action::Cancel,b,anchor));
    a->active = 1;
    assert(!Action(mfr::Action::Cancel,a,anchor));
    a->active = 0;
    a->open = true;
    assert(!Action(mfr::Action::Cancel,a,anchor));
    Render(a,false);
    a->open = false;
    Probe(a);
    assert(Action(mfr::Action::Cancel,a,anchor));
    assert(!Action(mfr::Action::Cancel,a,anchor));
    assert(!Action(mfr::Action::Reserve,a,anchor));
    assert(!Action(mfr::Action::Arm,a,anchor));
    std::weak_ptr<mfr::Session> expired = a;
    a.reset();
    assert(expired.expired());
    assert(Action(mfr::Action::Arm,b,anchor));
    assert(!Action(mfr::Action::Arm,b,anchor));
    b->open = true;
    Render(b,true);
    b->open = false;
    assert(Action(mfr::Action::Disarm,b,anchor));
    assert(!Action(mfr::Action::Arm,b,anchor));
    assert(!Action(mfr::Action::Reserve,b,anchor));
    assert(EffectMain(PF_Cmd_GLOBAL_SETDOWN, nullptr, nullptr, nullptr, nullptr, nullptr) == PF_Err_NONE);
    assert(dlclose(image) == 0);
}
