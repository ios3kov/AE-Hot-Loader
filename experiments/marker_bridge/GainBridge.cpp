// One unchanged Adobe SDK Skeleton guest. AE owns the shell and its one
// persistent Gain slider. No guest registration, sequence data, MFR or SmartFX.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "../../agent/native/MarkerImage.hpp"
#include "GainConfig.hpp"
#include "AE_EffectCBSuites.h"
#include "SPBasic.h"
#include <cmath>
#include <sys/xattr.h>

namespace {
using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
using Clock = selected::Publication::Clock;
using Path = scoped::fs::path;
enum class Phase { Empty, Connecting, Ready, Closed };
std::atomic<Phase> phase{Phase::Empty};
std::atomic<std::uint64_t> renders{0};

// Only the accepted connection is published. Its one dlopen reference lives
// until process exit, including across setdown racing an already-admitted frame.
struct Guest {
    Entry entry;
    PF_ParamDef color;
    void* handle;
};
Guest guest{};

bool SafePath(const Path& path) {
    return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
           errno == ENOATTR;
}

// No runtime path input. The builder creates a fresh, private, trusted tree
// that must remain under exclusive control of the diagnostic session.
struct Selection {
    Path root{gain_root}, bundle = root / "Skeleton.plugin", binary = bundle / "Contents/MacOS/Skeleton";
    selected::Selection held;
    struct stat file{};
    const selected::Files files{
        {"Contents/Info.plist", "5bf6314d97f6ccee1ab223dd748d2f08b3a2a0f7a7778403e6544ec9b9cf142e"},
        {"Contents/MacOS/Skeleton", "5495d92aa577a89d8e2bda543fa6756ca01ce5f544fb3949bc868a95969778b4"},
        {"Contents/PkgInfo", "e13c5afd5f73acd972f0bc6472b86b8b0adf50bb82ed19a4680978469d45675a"},
        {"Contents/Resources/Skeleton.rsrc", "c9eb945e2eafee445194b675b3781f81a903660482370ceaab82bf7143ad1c39"},
        {"Contents/_CodeSignature/CodeResources", "a5aae571382229952710feaa5ba2cb4a84cd40e0f9f408b6cdcd8f7a334966e3"}
    };
    bool Check() const {
        if (!held.Unchanged(true)) return false;
        for (const auto& [name, hash] : files)
            if (scoped::Hash(held.ReadFile(bundle / name, 128 * 1024)) != hash) return false;
        return held.Unchanged(true);
    }
    bool Capture() {
        scoped::OwnedEvidence(root);
        const std::array<Path, 6> dirs{root, bundle, bundle / "Contents", bundle / "Contents/MacOS",
                                       bundle / "Contents/Resources", bundle / "Contents/_CodeSignature"};
        std::set<Path> expected;
        for (const auto& dir : dirs) {
            scoped::NoLinks(dir);
            if (!SafePath(dir)) return false;
            held.Pin(dir, true);
            if (dir != root) expected.insert(dir);
        }
        for (const auto& item : files) {
            const auto path = bundle / item.first;
            if (!SafePath(path)) return false;
            held.Pin(path, false);
            expected.insert(path);
        }
        for (const auto& item : scoped::fs::recursive_directory_iterator(root))
            if (item.is_symlink() || !expected.erase(item.path())) return false;
        return expected.empty() && held.Identify(binary, file) && (file.st_mode & 07777) == 0500 && Check();
    }
};

// Capture the real guest's setup in isolation. It only calls add_param.
// Color is declared but unused by Skeleton's two render paths.
struct Setup {
    unsigned count = 0;
    PF_ParamDef color{};
    static PF_Err Add(PF_ProgPtr ref, PF_ParamIndex index, PF_ParamDefPtr def) {
        auto* setup = reinterpret_cast<Setup*>(ref);
        if (!setup || !def || index != -1) return PF_Err_BAD_CALLBACK_PARAM;
        if (setup->count == 0) {
            const auto& slider = def->u.fs_d;
            if (def->param_type != PF_Param_FLOAT_SLIDER || def->uu.id != 1 ||
                std::strcmp(def->PF_DEF_NAME, "Gain") || slider.valid_min != 0 || slider.valid_max != 100 ||
                slider.slider_min != 0 || slider.slider_max != 100 || slider.dephault != 10 ||
                slider.precision != PF_Precision_HUNDREDTHS) return PF_Err_BAD_CALLBACK_PARAM;
        } else if (setup->count == 1 && def->param_type == PF_Param_COLOR && def->uu.id == 2 &&
                   !std::strcmp(def->PF_DEF_NAME, "Color")) setup->color = *def;
        else return PF_Err_BAD_CALLBACK_PARAM;
        ++setup->count;
        return PF_Err_NONE;
    }

    bool Inspect(Entry entry) {
        PF_InData input{};
        PF_OutData global{}, params{};
        input.effect_ref = reinterpret_cast<PF_ProgPtr>(this);
        input.inter.add_param = Add;
        return !entry(PF_Cmd_GLOBAL_SETUP, &input, &global, nullptr, nullptr, nullptr) &&
               global.my_version == 557057 && global.out_flags == PF_OutFlag_DEEP_COLOR_AWARE &&
               !global.out_flags2 && !global.global_data &&
               !entry(PF_Cmd_PARAMS_SETUP, &input, &params, nullptr, nullptr, nullptr) &&
               params.num_params == 3 && count == 2;
    }
};

bool Prepare(Clock::time_point deadline) {
    Selection source;
    if (!source.Capture()) return false;
    using Handle = std::unique_ptr<void, decltype(&dlclose)>;
    Handle existing(dlopen(source.binary.c_str(), RTLD_NOLOAD | RTLD_FIRST | RTLD_LOCAL | RTLD_LAZY), dlclose);
    if (existing || !source.Check() || Clock::now() >= deadline) return false;
    Handle handle(dlopen(source.binary.c_str(), RTLD_NOW | RTLD_FIRST | RTLD_LOCAL), dlclose);
    if (!handle) return false;
    const std::array<void*, 2> symbols{dlsym(handle.get(), "EffectMain"),
                                       dlsym(handle.get(), "PluginDataEntryFunction2")};
    if (!symbols[0] || !symbols[1] || !selected::BoundSymbols(source.binary, source.file, symbols) ||
        !source.Check() || Clock::now() >= deadline) return false;
    const auto entry = reinterpret_cast<Entry>(symbols[0]);
    Setup setup;
    if (!setup.Inspect(entry) || !source.Check() || Clock::now() >= deadline) return false;
    guest = {entry, setup.color, handle.get()};
    auto expected = Phase::Connecting;
    if (!phase.compare_exchange_strong(expected, Phase::Ready)) return false;
    handle.release();
    return true;
}

bool World(const PF_LayerDef& layer) {
    return layer.data && layer.width == 64 && layer.height == 48 && layer.rowbytes >= 64 * 4 &&
           layer.rowbytes <= 65536 && !(layer.world_flags & PF_WorldFlag_DEEP);
}

PF_Err Render(PF_InData* in, PF_ParamDef* params[], PF_LayerDef* output) {
    if (phase.load() != Phase::Ready || !in || !in->pica_basicP || !params || !params[0] || !params[1] ||
        !output || !World(*output) || !World(params[0]->u.ld) ||
        params[1]->param_type != PF_Param_FLOAT_SLIDER) return PF_Err_BAD_CALLBACK_PARAM;
    const auto gain = params[1]->u.fs_d.value;
    if (!std::isfinite(gain) || gain < 0 || gain > 100) return PF_Err_BAD_CALLBACK_PARAM;
    // Let the SDK allocate a real world for guest iteration. No guest writes
    // reach AE's output until the complete frame and both releases succeed.
    const auto* basic = in->pica_basicP;
    const void* opaque = nullptr;
    if (!basic->AcquireSuite || !basic->ReleaseSuite ||
        basic->AcquireSuite(kPFWorldSuite, kPFWorldSuiteVersion2, &opaque) != kSPNoError)
        return PF_Err_INVALID_CALLBACK;
    const auto* suite = static_cast<const PF_WorldSuite2*>(opaque);
    PF_EffectWorld temporary{};
    PF_Err error = PF_Err_INVALID_CALLBACK;
    constexpr std::size_t stride = 64 * sizeof(PF_Pixel8);
    std::array<unsigned char, 48 * stride> pixels;
    if (suite && suite->PF_NewWorld && suite->PF_DisposeWorld) {
        error = suite->PF_NewWorld(in->effect_ref, 64, 48, TRUE, PF_PixelFormat_ARGB32, &temporary);
        if (!error) {
            if (!World(temporary)) error = PF_Err_BAD_CALLBACK_PARAM;
            else {
                temporary.extent_hint = output->extent_hint;
                PF_ParamDef color = guest.color;
                PF_ParamDef* args[]{params[0], params[1], &color};
                PF_OutData local{};
                try { error = guest.entry(PF_Cmd_RENDER, in, &local, args, &temporary, nullptr); }
                catch (...) { error = PF_Err_INTERNAL_STRUCT_DAMAGED; }
                if (!error) {
                    const auto* data = reinterpret_cast<const unsigned char*>(temporary.data);
                    for (int y = 0; y < 48; ++y)
                        std::memcpy(pixels.data() + y * stride, data + y * temporary.rowbytes, stride);
                }
            }
            const auto cleanup = suite->PF_DisposeWorld(in->effect_ref, &temporary);
            if (!error) error = cleanup;
        }
    }
    if (basic->ReleaseSuite(kPFWorldSuite, kPFWorldSuiteVersion2) != kSPNoError && !error)
        error = PF_Err_INVALID_CALLBACK;
    if (error) return error;
    auto* data = reinterpret_cast<unsigned char*>(output->data);
    for (int y = 0; y < 48; ++y)
        std::memcpy(data + y * output->rowbytes, pixels.data() + y * stride, stride);
    ++renders;
    return PF_Err_NONE;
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
    return false;
}

extern "C" __attribute__((visibility("default")))
std::uint64_t AEHL_BridgeCounter() noexcept {
    return phase.load() == Phase::Ready ? renders.load() : UINT64_MAX;
}

extern "C" __attribute__((visibility("default")))
PF_Err EffectMain(PF_Cmd cmd, PF_InData* in, PF_OutData* out,
                  PF_ParamDef* params[], PF_LayerDef* output, void*) noexcept {
    try {
        switch (cmd) {
        case PF_Cmd_GLOBAL_SETUP:
            if (!out) return PF_Err_BAD_CALLBACK_PARAM;
            ++global_setup_calls;
            out->my_version = 0x8001;
            out->out_flags = PF_OutFlag_NON_PARAM_VARY;
            out->out_flags2 = 0;
            return PF_Err_NONE;
        case PF_Cmd_PARAMS_SETUP: {
            if (!in || !in->inter.add_param || !out) return PF_Err_BAD_CALLBACK_PARAM;
            PF_ParamDef def{};
            def.param_type = PF_Param_FLOAT_SLIDER;
            def.uu.id = 1;
            std::memcpy(def.PF_DEF_NAME, "Gain", sizeof("Gain"));
            auto& slider = def.u.fs_d;
            slider.valid_max = slider.slider_max = 100;
            slider.value = slider.dephault = 10;
            slider.precision = PF_Precision_HUNDREDTHS;
            if (const auto error = PF_ADD_PARAM(in, -1, &def)) return error;
            ++parameter_setup_calls;
            out->num_params = 2;
            return PF_Err_NONE;
        }
        case PF_Cmd_SEQUENCE_SETUP:
        case PF_Cmd_SEQUENCE_RESETUP:
            return phase.load() == Phase::Ready ? PF_Err_NONE : PF_Err_INVALID_CALLBACK;
        case PF_Cmd_GLOBAL_SETDOWN:
            phase.store(Phase::Closed);
            return PF_Err_NONE;
        case PF_Cmd_RENDER:
            return Render(in, params, output);
        case PF_Cmd_SMART_RENDER:
        case PF_Cmd_SMART_PRE_RENDER:
        case PF_Cmd_COMPLETELY_GENERAL:
            return PF_Err_INVALID_CALLBACK;
        default:
            return PF_Err_NONE;
        }
    } catch (...) { return PF_Err_INTERNAL_STRUCT_DAMAGED; }
}
