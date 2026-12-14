// Exercise the real bridge with a signed marker and synthetic SDK buffers.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "../experiments/marker_bridge/GenericSource.hpp"
#include "../experiments/startup_calibration/MarkerIdentity.hpp"
#include "../experiments/startup_calibration/MarkerStartupState.hpp"
#include <array>
#include <cstring>
#include <cstdlib>
#include <dlfcn.h>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string_view>
#include <thread>
#include <vector>

#define CHECK(condition) do { if (!(condition)) throw std::runtime_error(#condition); } while (false)

namespace {
using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
constexpr auto LoadFlags = RTLD_FIRST | RTLD_LOCAL | RTLD_NOW;

template<class Function>
Function Symbol(void* image, const char* name) {
    auto function = reinterpret_cast<Function>(dlsym(image, name));
    CHECK(function);
    return function;
}

bool Loaded(const char* path) {
    auto* image = dlopen(path, LoadFlags | RTLD_NOLOAD);
    if (!image) return false;
    CHECK(dlclose(image) == 0);
    return true;
}

void Frame(char label, const unsigned char* data, std::size_t bytes) {
    std::cout << "FRAME_" << label << '=' << std::hex << std::setfill('0');
    for (std::size_t i = 0; i < bytes; ++i) std::cout << std::setw(2) << static_cast<unsigned>(data[i]);
    std::cout << std::dec << '\n';
}
} // namespace

int main(int argc, char** argv) {
    try {
        CHECK(argc >= 18);
        const std::string_view mode = argv[15], scenario = argv[16];
        CHECK(mode == "dynamic" || mode == "pipl");
        const bool pipl = mode == "pipl";
        const bool early = scenario == "early-global" || scenario == "early-params";
        CHECK(scenario == "success" || early || scenario == "denied" || scenario == "preloaded" ||
              scenario == "inspect");
        std::vector<generic_effect::File> files;
        for (int i = 17; i < argc; ++i) {
            char* equals = std::strchr(argv[i], '=');
            CHECK(equals && equals != argv[i]);
            *equals = '\0';
            files.push_back({argv[i], equals + 1});
        }
        const auto number = [&](int index) { return static_cast<std::uint32_t>(std::stoul(argv[index])); };
        const generic_effect::Selection selection{argv[3], argv[4], argv[5], argv[6], argv[7], argv[8],
            argv[9], argv[10], number(11), number(12), number(13), files.data(),
            static_cast<std::uint32_t>(files.size())};
        CHECK(!Loaded(argv[2]));
        auto* bridge = dlopen(argv[1], LoadFlags);
        CHECK(bridge && !Loaded(argv[2]));
        const auto entry = Symbol<Entry>(bridge, "EffectMain");
        const auto admit = Symbol<generic_effect::Connect>(bridge, "AEHL_GenericConnect");
        const auto state = Symbol<generic_effect::ReadState>(bridge, "AEHL_GenericState");
        const auto connect = [&] { return admit(&selection); };
        const auto bridgeState = [&] {
            generic_effect::State value{};
            CHECK(state(&value));
            return value;
        };
        if (scenario == "inspect") {
            generic_effect::Source source;
            CHECK(source.Capture(selection) && source.binary == argv[2] && source.Check());
            CHECK(source.Image(false) && !Loaded(argv[2]));
            CHECK(bridgeState().phase == 0);
            auto incompatible = selection;
#ifdef AEHL_GENERIC_UNIVERSAL
            incompatible.flags2 &= ~PF_OutFlag2_SUPPORTS_SMART_RENDER;
#else
            incompatible.flags ^= 1u;
#endif
            // A gate regression must still be unable to load the third-party image.
            incompatible.root = nullptr;
            CHECK(!admit(&incompatible) && bridgeState().phase == 0);
            CHECK(!Loaded(argv[2]));
            std::cout << "GENERIC_CAPTURE=PASS\n";
            return 0;
        }
        PF_InData in{};
        PF_OutData out{};
        auto command = [&](PF_Cmd selector, PF_LayerDef* world = nullptr, void* extra = nullptr) {
            return entry(selector, &in, &out, nullptr, world, extra);
        };
        bool workerConnected = true;
        std::thread worker([&] { workerConnected = connect(); });
        worker.join();
        CHECK(!workerConnected && !Loaded(argv[2]));

        if (early) {
            CHECK(command(scenario == "early-global" ? PF_Cmd_GLOBAL_SETUP : PF_Cmd_PARAMS_SETUP) != PF_Err_NONE);
            CHECK(!connect() && !connect() && !Loaded(argv[2]));
            return 0;
        }
        if (scenario == "preloaded") {
            auto* guest = dlopen(argv[2], LoadFlags);
            CHECK(guest);
            const auto read = Symbol<startup_marker::ReadStartupState>(guest, "AEHL_MarkerStartupState");
            startup_marker::StartupState witness{};
            CHECK(read(&witness) && !witness.global_setup_calls && !witness.parameter_setup_calls);
            CHECK(!connect() && !connect());
            CHECK(read(&witness) && !witness.global_setup_calls && !witness.parameter_setup_calls &&
                  !witness.registration_started && !witness.registration_completed);
            CHECK(dlclose(guest) == 0);
            return 0;
        }
        if (scenario == "denied") {
            CHECK(!connect() && !connect() && !Loaded(argv[2]));
            return 0;
        }
        CHECK(connect() && !connect() && Loaded(argv[2]));
        CHECK(bridgeState().phase == 2 && !bridgeState().global && !bridgeState().parameters);
        auto* guest = dlopen(argv[2], LoadFlags | RTLD_NOLOAD);
        CHECK(guest);
        const auto read = Symbol<startup_marker::ReadStartupState>(guest, "AEHL_MarkerStartupState");
        CHECK((dlsym(guest, "PluginDataEntryFunction2") == nullptr) == pipl);
        startup_marker::StartupState witness{};
        CHECK(read(&witness) && !witness.global_setup_calls && !witness.parameter_setup_calls);
        const auto configuredSlotVersion = std::getenv("GENERIC_TEST_SLOT_VERSION");
        const auto slotVersion = configuredSlotVersion ? std::stoul(configuredSlotVersion) : 0x8001u;
        CHECK(command(PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE && out.my_version == slotVersion);
        CHECK(bridgeState().effect_version == selection.effect_version);
        CHECK(command(PF_Cmd_PARAMS_SETUP) == PF_Err_NONE && out.num_params == 1);
        CHECK(command(PF_Cmd_SEQUENCE_SETUP) == PF_Err_NONE);
        CHECK(read(&witness) && witness.global_setup_calls == 1 && witness.parameter_setup_calls == 1);
        CHECK(!witness.registration_started && !witness.registration_completed && !witness.callback_address);
        CHECK(witness.metadata_entry_present == (pipl ? 0u : 1u));
        if (pipl) CHECK(startup_marker::ResourceOnlyWitness(witness));

        constexpr int width = 64, height = 48, stride = 272;
        alignas(PF_Pixel) std::array<unsigned char, stride * height> pixels{};
        PF_LayerDef world{};
        world.data = reinterpret_cast<PF_PixelPtr>(pixels.data());
        world.width = width;
        world.height = height;
        world.rowbytes = stride;
        in.time_scale = 24;
        in.time_step = in.local_time_step = 1;
        startup_marker::Identity identity{};
        CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &identity) == PF_Err_NONE);
        CHECK(std::strcmp(identity.build, argv[14]) == 0 && identity.render_calls == 0);
        in.current_time = 1;
        CHECK(command(PF_Cmd_RENDER, &world) == PF_Err_NONE);
        Frame('A', pixels.data(), pixels.size());
        in.current_time = 2;
        CHECK(command(PF_Cmd_RENDER, &world) == PF_Err_NONE);
        Frame('B', pixels.data(), pixels.size());
        CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &identity) == PF_Err_NONE);
        CHECK(identity.render_calls == 2 && bridgeState().renders == 2);
        std::cout << "SEED=" << identity.seed << '\n';
        const auto correct = pixels;
        const auto beforeErrors = bridgeState();
        CHECK(command(PF_Cmd_SMART_PRE_RENDER) == PF_Err_INVALID_CALLBACK);
        CHECK(command(PF_Cmd_SMART_RENDER) == PF_Err_INVALID_CALLBACK);
        const auto afterErrors = bridgeState();
        CHECK(afterErrors.failures == beforeErrors.failures + 2 &&
              afterErrors.error == PF_Err_INVALID_CALLBACK && afterErrors.command == PF_Cmd_SMART_RENDER);
        CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &identity) == PF_Err_NONE);
        CHECK(identity.render_calls == 2 && pixels == correct);
        CHECK(command(PF_Cmd_SEQUENCE_SETDOWN) == PF_Err_NONE);
        CHECK(command(PF_Cmd_GLOBAL_SETDOWN) == PF_Err_NONE);
        CHECK(!connect());
        CHECK(dlclose(guest) == 0);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
