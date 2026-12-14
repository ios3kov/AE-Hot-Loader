// Actual bridge and preserved guest executable, with synthetic SDK worlds.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "../experiments/startup_calibration/MarkerIdentity.hpp"
#include "../experiments/startup_calibration/MarkerStartupState.hpp"
#ifdef AEHL_PIPL_BRIDGE
#include "../experiments/marker_bridge/PiplSource.hpp"
#include "SelectedReferenceConfig.hpp"
#endif
#include <array>
#include <atomic>
#include <cstring>
#include <dlfcn.h>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <thread>

#define CHECK(expr) do { if (!(expr)) throw std::runtime_error(#expr); } while (false)

template<class Function>
Function Symbol(void* image, const char* name) {
    auto function = reinterpret_cast<Function>(dlsym(image, name));
    CHECK(function);
    return function;
}

#ifdef AEHL_PIPL_BRIDGE
void CheckPiplAdmission(const char* path, const char* expected_build) {
    auto config = selected_config;
    CHECK(pipl_marker::Accept(config));
    CHECK(config.commit + ":" + config.build_id == expected_build);
    {
        pipl_marker::Source source(config);
        CHECK(source.binary == path && source.Capture() && source.Check());
    }
    const auto refuses = [](const auto& malformed) {
        CHECK(!pipl_marker::Accept(malformed));
        CHECK(!pipl_marker::Source(malformed).Capture());
    };
    auto malformed = config;
    malformed.root += "/elsewhere";
    refuses(malformed);
    malformed = config;
    malformed.match += ".other";
    refuses(malformed);
    malformed = config;
    malformed.bundle = "../" + config.bundle;
    refuses(malformed);
    malformed = config;
    malformed.files.begin()->second = std::string(64, 'Z');
    refuses(malformed);
    malformed = config;
    malformed.files.erase(malformed.files.begin());
    refuses(malformed);
    malformed = config;
    malformed.files.emplace("Contents/Resources/extra.rsrc", std::string(64, '1'));
    refuses(malformed);
}
#endif

int main(int argc, char** argv) {
    try {
        const bool pipl = argc >= 6 && std::strcmp(argv[4], "pipl") == 0;
        const int deny_index = pipl ? 6 : 4;
        const bool denied = argc == deny_index + 1 && std::strcmp(argv[deny_index], "deny") == 0;
        const bool preloaded = pipl && argc == deny_index + 1 &&
                               std::strcmp(argv[deny_index], "preloaded") == 0;
        CHECK(argc == deny_index || denied || preloaded);
        constexpr auto dynamic_guest_id =
            "29a037f123d62e91a382f337b24fe689bfb9a298:7666fbbb5bc649d4bf87db9f53b8a738";
        const auto guest_id = pipl ? argv[5] : dynamic_guest_id;
#ifdef AEHL_PIPL_BRIDGE
        CHECK(pipl);
        if (!denied) CheckPiplAdmission(argv[2], guest_id);
#else
        CHECK(!pipl);
#endif
        auto* bridge = dlopen(argv[1], RTLD_LOCAL | RTLD_NOW);
        CHECK(bridge);
        using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[],
                                PF_LayerDef*, void*) noexcept;
        const auto effect = Symbol<Entry>(bridge, "EffectMain");
        const auto connect = Symbol<bool (*)() noexcept>(bridge, "AEHL_BridgeConnect");
        const auto state = Symbol<startup_marker::ReadStartupState>(bridge, "AEHL_BridgeState");
        CHECK(!dlopen(argv[2], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW));
        PF_InData in{};
        PF_OutData out{};
        auto command = [&](PF_Cmd selector, PF_LayerDef* world = nullptr, void* extra = nullptr) {
            return effect(selector, &in, &out, nullptr, world, extra);
        };
        constexpr int width = 64, height = 48, stride = width * 4 + 16;
        std::array<unsigned char, stride * height> pixels{};
        PF_LayerDef output{};
        output.data = reinterpret_cast<PF_PixelPtr>(pixels.data());
        output.width = width;
        output.height = height;
        output.rowbytes = stride;
        in.time_scale = 24;
        in.time_step = 1;
        in.local_time_step = 1;
        in.current_time = 1;
        CHECK(command(PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE);
        CHECK(command(PF_Cmd_PARAMS_SETUP) == PF_Err_NONE);
        CHECK(out.num_params == 1);
        CHECK(command(PF_Cmd_SEQUENCE_SETUP) != PF_Err_NONE);
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        startup_marker::Identity disconnected{};
        CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &disconnected) != PF_Err_NONE);
        startup_marker::StartupState startup{};
        CHECK(!state(&startup));
        bool worker_connected = true;
        std::thread worker([&] { worker_connected = connect(); });
        worker.join();
        CHECK(!worker_connected);
        CHECK(!dlopen(argv[2], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW));
        if (preloaded) {
            auto* loaded = dlopen(argv[2], RTLD_FIRST | RTLD_LOCAL | RTLD_NOW);
            CHECK(loaded);
            const auto read_guest = Symbol<startup_marker::ReadStartupState>(loaded, "AEHL_MarkerStartupState");
            CHECK(read_guest(&startup) && startup_marker::ResourceOnlyWitness(startup));
            CHECK(!startup.global_setup_calls && !startup.parameter_setup_calls);
            CHECK(!connect() && !connect() && !state(&startup));
            CHECK(read_guest(&startup) && startup_marker::ResourceOnlyWitness(startup));
            CHECK(!startup.global_setup_calls && !startup.parameter_setup_calls);
            CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
            CHECK(dlclose(loaded) == 0);
            return 0;
        }
        if (denied) {
            CHECK(!connect() && !connect());
            CHECK(!state(&startup));
            CHECK(!dlopen(argv[2], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW));
            CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
            return 0;
        }
        CHECK(connect());
        CHECK(!connect());
        auto* image = dlopen(argv[2], RTLD_NOLOAD | RTLD_FIRST | RTLD_LOCAL | RTLD_NOW);
        CHECK(image);
        CHECK((dlsym(image, "PluginDataEntryFunction2") == nullptr) == pipl);
        const auto guest_build = Symbol<const char* (*)() noexcept>(image, "AEHL_MarkerBuildIdentity");
        CHECK(guest_build() && std::strcmp(guest_build(), guest_id) == 0);
        CHECK(dlclose(image) == 0);
        CHECK(command(PF_Cmd_SEQUENCE_SETUP) == PF_Err_NONE);

        const auto check_registration = [&] {
            CHECK(state(&startup));
            CHECK(startup.registration_started == 0 && startup.registration_completed == 0);
            CHECK(startup.callback_address == 0 && startup.context_ready == 0);
            CHECK(startup.metadata_entry_present == (pipl ? 0u : 1u));
            if (pipl) CHECK(startup_marker::ResourceOnlyWitness(startup));
            CHECK(startup.global_setup_calls == 1 && startup.parameter_setup_calls == 1);
        };
        check_registration();
        const auto get_identity = [&] {
            startup_marker::Identity identity{};
            CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &identity) == PF_Err_NONE);
            return identity;
        };
        const auto before = get_identity();
        CHECK(std::strcmp(before.build, guest_id) == 0);
        CHECK(std::strcmp(before.build, argv[3]) != 0);
        CHECK(before.effect_version == 0x8001 && before.render_calls == 0);

        CHECK(command(PF_Cmd_RENDER, &output) == PF_Err_NONE);
        CHECK(get_identity().render_calls == 1);
        const auto print = [&](char frame) {
            std::cout << "FRAME_" << frame << "=" << std::hex << std::setfill('0');
            for (auto byte : pixels)
                std::cout << std::setw(2) << static_cast<unsigned>(byte);
            std::cout << std::dec << '\n';
        };
        print('A');
        in.current_time = 2;
        CHECK(command(PF_Cmd_RENDER, &output) == PF_Err_NONE);
        CHECK(get_identity().render_calls == 2);
        print('B');
        std::cout << "SEED=" << before.seed << '\n';

        const auto correct = pixels;
        output.width--;
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        output.width++;
        in.time_scale = 0;
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        CHECK(pixels == correct && get_identity().render_calls == 2);
        output.world_flags = PF_WorldFlag_DEEP;
        in.time_scale = 24;
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        output.world_flags = 0;
        output.rowbytes = width * 4 - 1;
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        output.rowbytes = stride;
        CHECK(pixels == correct && get_identity().render_calls == 2);
        check_registration();
        CHECK(command(PF_Cmd_SEQUENCE_SETDOWN) == PF_Err_NONE);
        std::atomic<bool> sampled{false};
        std::atomic<bool> stop{false};
        bool valid_snapshots = true;
        std::thread reader([&] {
            do {
                startup_marker::StartupState sample{};
                if (state(&sample))
                    valid_snapshots &= sample.registration_started == 0 &&
                                       sample.registration_completed == 0 &&
                                       sample.metadata_entry_present == (pipl ? 0u : 1u);
                sampled.store(true);
            } while (!stop.load());
        });
        while (!sampled.load()) std::this_thread::yield();
        const auto setdown = command(PF_Cmd_GLOBAL_SETDOWN);
        stop.store(true);
        reader.join();
        CHECK(setdown == PF_Err_NONE && valid_snapshots);
        in.time_scale = 24;
        CHECK(!connect() && !state(&startup));
        CHECK(command(PF_Cmd_RENDER, &output) != PF_Err_NONE);
        CHECK(command(PF_Cmd_COMPLETELY_GENERAL, nullptr, &disconnected) != PF_Err_NONE);
        image = dlopen(argv[2], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW);
        CHECK(image);
        CHECK(dlclose(image) == 0);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
