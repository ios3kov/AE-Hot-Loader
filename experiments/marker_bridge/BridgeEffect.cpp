// Opt-in 7666 diagnostic. Only this shell has a host registration.
// No scanner, external request path, dynamic guest metadata entry or GPU/MFR.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "SelectedReferenceConfig.hpp"
#include "../../agent/native/MarkerImage.hpp"
#include <sys/xattr.h>

namespace {
using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*) noexcept;
using Clock = selected::Publication::Clock;
enum class Phase { Empty, Connecting, Ready, Closed };
std::atomic<Phase> phase{Phase::Empty};

// Written once before release-publication. A concurrent setdown closes admission
// but cannot invalidate a reader. One successful dlopen is retained until exit.
struct Guest {
    Entry entry;
    startup_marker::ReadStartupState state;
    void* handle;
};
Guest guest{};

bool Unquarantined(const scoped::fs::path& path) {
    return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
           errno == ENOATTR;
}

bool Prepare(Clock::time_point deadline) {
    const auto& config = selected_config;
    const auto bundle = scoped::fs::path(config.root) / config.bundle;
    selected::Publication selection;
    if (selection.Publish(config, bundle, deadline, [] { return true; }) != "LOCAL_SNAPSHOT_READY")
        return false;
    const auto snapshot = selection.Read();
    struct stat file {};
    if (!snapshot || !snapshot->BinaryIdentity(file) || (file.st_mode & 07777) != 0500 ||
        !Unquarantined(bundle)) return false;
    for (const auto& item : config.files)
        if (!Unquarantined(bundle / item.first)) return false;

    const auto path = snapshot->Binary();
    using Handle = std::unique_ptr<void, decltype(&dlclose)>;
    Handle existing(dlopen(path.c_str(), RTLD_NOLOAD | RTLD_FIRST | RTLD_LOCAL | RTLD_LAZY), dlclose);
    if (existing || !snapshot->RecheckHeld() || Clock::now() >= deadline) return false;
    // Trusted, private per-run copy only. No candidate path or code from AE.
    Handle initial(dlopen(path.c_str(), RTLD_NOW | RTLD_FIRST | RTLD_LOCAL), dlclose);
    if (!initial) return false;
    selected::MarkerImage image(snapshot);
    if (!image.Verify() || Clock::now() >= deadline) return false;
    const auto entry = reinterpret_cast<Entry>(image.symbols[2]);
    const auto state = reinterpret_cast<startup_marker::ReadStartupState>(image.symbols[1]);
    // This exact guest never consumes host pointers, handles or suites during
    // setup. Never expose its flags or private output directly to the host.
    PF_OutData setup{}, params{};
    startup_marker::Identity identity;
    startup_marker::StartupState startup;
    if (entry(PF_Cmd_GLOBAL_SETUP, nullptr, &setup, nullptr, nullptr, nullptr) ||
        setup.my_version != 0x8001 || setup.out_flags != PF_OutFlag_NON_PARAM_VARY || setup.out_flags2 ||
        entry(PF_Cmd_PARAMS_SETUP, nullptr, &params, nullptr, nullptr, nullptr) || params.num_params != 1 ||
        entry(PF_Cmd_COMPLETELY_GENERAL, nullptr, nullptr, nullptr, nullptr, &identity) ||
        config.commit + ":" + config.build_id != identity.build || identity.effect_version != 0x8001 ||
        identity.seed != 0x7666fb || identity.render_calls ||
        !state(&startup) || startup.registration_started || startup.registration_completed ||
        startup.context_ready || startup.callback_address || startup.global_setup_calls != 1 ||
        startup.parameter_setup_calls != 1 || !image.Bound() || Clock::now() >= deadline) return false;

    guest = {entry, state, initial.get()};
    auto expected = Phase::Connecting;
    if (!phase.compare_exchange_strong(expected, Phase::Ready)) return false;
    initial.release();
    return true;
}
} // namespace

extern "C" __attribute__((visibility("default")))
bool AEHL_BridgeConnect() noexcept {
    auto expected = Phase::Empty;
    if (!pthread_main_np() || !phase.compare_exchange_strong(expected, Phase::Connecting)) return false;
    try {
        if (Prepare(Clock::now() + std::chrono::seconds(5))) return true;
    } catch (...) {}
    phase.store(Phase::Closed);
    return false; // One attempt. No retry after failure or timeout.
}

extern "C" __attribute__((visibility("default")))
bool AEHL_BridgeState(startup_marker::StartupState* out) noexcept {
    return phase.load() == Phase::Ready && guest.state(out);
}

extern "C" __attribute__((visibility("default")))
PF_Err EffectMain(PF_Cmd cmd, PF_InData* in, PF_OutData* out,
                  PF_ParamDef*[], PF_LayerDef* output, void* extra) noexcept {
    switch (cmd) {
    case PF_Cmd_GLOBAL_SETUP:
        if (!out) return PF_Err_BAD_CALLBACK_PARAM;
        ++global_setup_calls;
        out->my_version = 0x8001;
        out->out_flags = PF_OutFlag_NON_PARAM_VARY;
        out->out_flags2 = 0;
        return PF_Err_NONE;
    case PF_Cmd_PARAMS_SETUP:
        if (!out) return PF_Err_BAD_CALLBACK_PARAM;
        ++parameter_setup_calls;
        out->num_params = 1;
        return PF_Err_NONE;
    case PF_Cmd_SEQUENCE_SETUP:
    case PF_Cmd_SEQUENCE_RESETUP:
        return phase.load() == Phase::Ready ? PF_Err_NONE : PF_Err_INVALID_CALLBACK;
    case PF_Cmd_GLOBAL_SETDOWN:
        phase.store(Phase::Closed);
        return PF_Err_NONE;
    case PF_Cmd_RENDER: {
        if (phase.load() != Phase::Ready || !in || !in->time_scale || !output ||
            output->width != 64 || output->height != 48 || (output->world_flags & PF_WorldFlag_DEEP))
            return PF_Err_BAD_CALLBACK_PARAM;
        // Guest sees only timing and the borrowed ARGB8 output for this call.
        PF_InData timing{};
        timing.current_time = in->current_time;
        timing.time_scale = in->time_scale;
        return guest.entry(cmd, &timing, nullptr, nullptr, output, nullptr);
    }
    case PF_Cmd_COMPLETELY_GENERAL:
        if (phase.load() != Phase::Ready) return PF_Err_INVALID_CALLBACK;
        return guest.entry(cmd, nullptr, nullptr, nullptr, nullptr, extra);
    case PF_Cmd_SMART_RENDER:
    case PF_Cmd_SMART_PRE_RENDER:
        return PF_Err_INVALID_CALLBACK;
    default:
        return PF_Err_NONE;
    }
}
