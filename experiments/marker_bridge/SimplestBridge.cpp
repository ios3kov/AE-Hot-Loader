// Single pinned CPU effect. Only the shell registers with the host.
// No runtime file input, shared guest handles in PF_InData, MFR or SmartFX.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "../../agent/native/MarkerImage.hpp"
#include "SimplestConfig.hpp"
#include "AE_EffectCB.h"
#include "AE_EffectCBSuites.h"
#include "SPBasic.h"
#include <cmath>
#include <sys/xattr.h>

namespace {
using Path = scoped::fs::path;
using Clock = selected::Publication::Clock;
using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
constexpr int width = 64, height = 48, stride = width * sizeof(PF_Pixel8);

struct Source {
    Path root{simplest_root}, bundle = root / "Simplest.plugin", binary = bundle / "Contents/MacOS/Simplest";
    selected::Selection held;
    struct stat file{};
    const selected::Files files{
        {"Contents/Info.plist", "fd834570c40e049232cc083333a560c065318805878b682fba7f1da139dcf6c9"},
        {"Contents/MacOS/Simplest", "20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b"},
        {"Contents/PkgInfo", "e13c5afd5f73acd972f0bc6472b86b8b0adf50bb82ed19a4680978469d45675a"},
        {"Contents/Resources/Simplest.rsrc", "7bde50d4c31f3d5fc5612523e4b9f61b6694987ae02d434f43b347a54470ff00"},
        {"Contents/_CodeSignature/CodeResources", "e9e1927c93846a74309e0913a205760223dcf20bf1d13a2bd49e848d231f5997"},
    };

    static bool Safe(const Path& path) {
        scoped::NoLinks(path);
        return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
               errno == ENOATTR;
    }
    bool Check() const {
        if (!held.Unchanged(true)) return false;
        for (const auto& [name, hash] : files) {
            const auto path = bundle / name;
            const bool executable = path == binary;
            struct stat info{};
            if (!held.Identify(path, info) || (info.st_mode & 07777) != (executable ? 0500 : 0400) ||
                scoped::Hash(held.ReadFile(path, executable ? 491600 : 8192)) != hash) return false;
        }
        return held.Unchanged(true);
    }
    bool Capture() {
        const std::array<Path, 6> dirs{root, bundle, bundle / "Contents", bundle / "Contents/MacOS",
                                       bundle / "Contents/Resources", bundle / "Contents/_CodeSignature"};
        std::set<Path> expected;
        for (const auto& dir : dirs) {
            scoped::OwnedEvidence(dir);
            if (!Safe(dir)) return false;
            held.Pin(dir, true);
            if (dir != root) expected.insert(dir);
        }
        for (const auto& item : files) {
            const auto path = bundle / item.first;
            if (!Safe(path)) return false;
            held.Pin(path, false);
            expected.insert(path);
        }
        for (const auto& item : scoped::fs::recursive_directory_iterator(root))
            if (item.is_symlink() || !expected.erase(item.path())) return false;
        return expected.empty() && held.Identify(binary, file) && Check();
    }
};

// Simplest's Handle::into_raw forgets the Rust suite wrapper during GLOBAL_SETUP.
// Give the guest call-scoped borrows. The bridge alone owns and releases the
// actual host acquisitions, including when guest setup or iteration fails.
struct Services {
    inline static thread_local Services* active = nullptr;
    SPBasicSuite* host;
    SPBasicSuite view{};
    const PF_HandleSuite1* handles = nullptr;
    const PF_WorldSuite2* worlds = nullptr;
    bool have_handles = false, have_worlds = false;

    explicit Services(SPBasicSuite* basic) : host(basic) {}
    Services(const Services&) = delete;
    Services& operator=(const Services&) = delete;
    ~Services() { Close(); }

    static SPErr Acquire(const char* name, int32 version, const void** ptr) {
        if (!active || !name || !ptr) return kSPBadParameterError;
        if (version == kPFHandleSuiteVersion1 && !std::strcmp(name, kPFHandleSuite))
            *ptr = active->handles;
        else if (version == kPFWorldSuiteVersion2 && !std::strcmp(name, kPFWorldSuite))
            *ptr = active->worlds;
        else return kSPBadParameterError;
        return *ptr ? kSPNoError : kSPBadParameterError;
    }
    static SPErr Release(const char* name, int32 version) {
        const void* borrowed = nullptr;
        return Acquire(name, version, &borrowed);
    }
    bool Open(bool rendering) {
        if (active || !host || !host->AcquireSuite || !host->ReleaseSuite) return false;
        const void* ptr = nullptr;
        if (host->AcquireSuite(kPFHandleSuite, kPFHandleSuiteVersion1, &ptr) != kSPNoError) return false;
        have_handles = true;
        handles = static_cast<const PF_HandleSuite1*>(ptr);
        if (!handles || !handles->host_new_handle || !handles->host_dispose_handle) return false;
        if (rendering) {
            ptr = nullptr;
            if (host->AcquireSuite(kPFWorldSuite, kPFWorldSuiteVersion2, &ptr) != kSPNoError) return false;
            have_worlds = true;
            worlds = static_cast<const PF_WorldSuite2*>(ptr);
            if (!worlds || !worlds->PF_NewWorld || !worlds->PF_DisposeWorld || !worlds->PF_GetPixelFormat)
                return false;
        }
        view.AcquireSuite = Acquire;
        view.ReleaseSuite = Release;
        active = this;
        return true;
    }
    bool Close() {
        if (active == this) active = nullptr;
        bool ok = true;
        if (have_worlds) {
            have_worlds = false;
            if (host->ReleaseSuite(kPFWorldSuite, kPFWorldSuiteVersion2) != kSPNoError) ok = false;
        }
        if (have_handles) {
            have_handles = false;
            if (host->ReleaseSuite(kPFHandleSuite, kPFHandleSuiteVersion1) != kSPNoError) ok = false;
        }
        return ok;
    }
};

struct Guest {
    Entry entry = nullptr;
    PF_Handle global = nullptr;
    PF_ParamDef opacity{};
    unsigned count = 0;

    static PF_Err Add(PF_ProgPtr ref, PF_ParamIndex index, PF_ParamDefPtr def) {
        auto* self = reinterpret_cast<Guest*>(ref);
        if (!self || index != -1 || !def || self->count || def->param_type != PF_Param_FLOAT_SLIDER ||
            !def->uu.id || std::memcmp(def->PF_DEF_NAME, "Opacity", sizeof("Opacity")))
            return PF_Err_BAD_CALLBACK_PARAM;
        const auto& slider = def->u.fs_d;
        if (slider.valid_min != 0 || slider.valid_max != 100 || slider.slider_min != 0 ||
            slider.slider_max != 100 || slider.dephault != 0 || slider.precision != PF_Precision_INTEGER)
            return PF_Err_BAD_CALLBACK_PARAM;
        self->opacity = *def;
        ++self->count;
        return PF_Err_NONE;
    }

    bool Setup(Services& services) {
        PF_InData input{};
        input.appl_id = kAppID_AfterEffects;
        input.pica_basicP = &services.view;
        input.effect_ref = reinterpret_cast<PF_ProgPtr>(this);
        input.inter.add_param = Add;
        PF_OutData setup{}, params{};
        const auto error = entry(PF_Cmd_GLOBAL_SETUP, &input, &setup, nullptr, nullptr, nullptr);
        global = setup.global_data;
        if (error || !global || !*global || setup.my_version != 524288 ||
            setup.out_flags != (PF_OutFlag_PIX_INDEPENDENT | PF_OutFlag_USE_OUTPUT_EXTENT | PF_OutFlag_DEEP_COLOR_AWARE) ||
            setup.out_flags2 != (PF_OutFlag2_SUPPORTS_THREADED_RENDERING | PF_OutFlag2_SUPPORTS_GET_FLATTENED_SEQUENCE_DATA))
            return false;
        input.global_data = global;
        return !entry(PF_Cmd_PARAMS_SETUP, &input, &params, nullptr, nullptr, nullptr) &&
               count == 1 && params.num_params == 2;
    }
    PF_Err Stop(Services& services) {
        PF_InData input{};
        input.appl_id = kAppID_AfterEffects;
        input.pica_basicP = &services.view;
        input.global_data = global;
        global = nullptr; // The guest owns disposal. Never pass the same handle twice.
        PF_OutData out{};
        return entry(PF_Cmd_GLOBAL_SETDOWN, &input, &out, nullptr, nullptr, nullptr);
    }
};

// A reentrant or overlapping call fails rather than blocking a host callback.
// Admission covers the complete guest call, scratch disposal and publication.
struct Admission {
    inline static std::atomic_flag busy = ATOMIC_FLAG_INIT;
    const bool accepted = !busy.test_and_set();
    ~Admission() { if (accepted) busy.clear(); }
};
enum class Phase { Empty, Ready, Closed };
std::atomic<Phase> phase{Phase::Empty};
std::atomic<std::uint64_t> renders{0};
Guest guest;

bool Prepare(SPBasicSuite* host, Clock::time_point deadline) {
    Source source;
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
    Services services(host);
    if (!services.Open(false)) return false;
    guest.entry = reinterpret_cast<Entry>(symbols[0]);
    bool good = false;
    try { good = guest.Setup(services) && source.Check() && Clock::now() < deadline; }
    catch (...) { good = false; }
    if (!good) {
        if (guest.global) guest.Stop(services);
        return false;
    }
    // Keep code resident through every possible teardown, including a retry
    // if the host is unable to supply handle services during rollback.
    handle.release();
    if (services.Close()) return true;
    Services rollback(host);
    if (rollback.Open(false)) guest.Stop(rollback);
    return false;
}

bool World(const PF_EffectWorld& w) {
    // SDK 25.6 reserves bits 24..31 for AE. PF_GetPixelFormat below is
    // authoritative for ARGB32. Refuse deep pixels and unknown public flags.
    constexpr std::uint32_t allowed = 0xff000000u | PF_WorldFlag_WRITEABLE;
    return w.data && w.width == width && w.height == height && w.rowbytes >= stride &&
           w.rowbytes <= 65536 && !(w.rowbytes % sizeof(PF_Pixel8)) &&
           !(w.world_flags & ~allowed) &&
           reinterpret_cast<std::uintptr_t>(w.data) <= UINTPTR_MAX - height * w.rowbytes;
}

bool Separate(const PF_EffectWorld& a, const PF_EffectWorld& b) {
    const auto x = reinterpret_cast<std::uintptr_t>(a.data);
    const auto y = reinterpret_cast<std::uintptr_t>(b.data);
    return x + height * a.rowbytes <= y || y + height * b.rowbytes <= x;
}

bool Argb8(const PF_WorldSuite2* suite, const PF_EffectWorld& world) {
    PF_PixelFormat format{};
    return !suite->PF_GetPixelFormat(&world, &format) && format == PF_PixelFormat_ARGB32;
}

PF_Err Render(PF_InData* in, PF_ParamDef* params[], PF_LayerDef* output) {
    if (!in || !in->utils || !in->utils->iterate || in->appl_id != kAppID_AfterEffects ||
        in->num_params != 2 || !params || !params[0] || !params[1] || !output ||
        params[0]->param_type != PF_Param_LAYER || params[1]->param_type != PF_Param_FLOAT_SLIDER ||
        in->output_origin_x || in->output_origin_y) return PF_Err_BAD_CALLBACK_PARAM;
    const auto& hint = in->extent_hint;
    if (hint.left < 0 || hint.top < 0 || hint.left >= hint.right || hint.top >= hint.bottom ||
        hint.right > width || hint.bottom > height) return PF_Err_BAD_CALLBACK_PARAM;
    const auto value = params[1]->u.fs_d.value;
    const auto& src = params[0]->u.ld;
    if (!std::isfinite(value) || value < 0 || value > 100 || !World(src) || !World(*output) ||
        !Separate(src, *output)) return PF_Err_BAD_CALLBACK_PARAM;

    Services services(in->pica_basicP);
    if (!services.Open(true)) return PF_Err_INVALID_CALLBACK;
    const auto* suite = services.worlds;
    if (!Argb8(suite, src) || !Argb8(suite, *output)) return PF_Err_BAD_CALLBACK_PARAM;
    PF_EffectWorld scratch{};
    if (const auto error = suite->PF_NewWorld(in->effect_ref, width, height, TRUE, PF_PixelFormat_ARGB32, &scratch))
        return error;

    // The host keeps its own state and output even if the guest aborts halfway.
    std::array<unsigned char, height * stride> pixels;
    PF_Err error = PF_Err_BAD_CALLBACK_PARAM;
    try {
        if (World(scratch) && Separate(src, scratch) && Separate(*output, scratch) && Argb8(suite, scratch)) {
            // The shell does not advertise USE_OUTPUT_EXTENT. A translated
            // layer can have a smaller visible area, but we always render the
            // complete validated layer locally. AE applies the translation.
            PF_InData local = *in;
            local.extent_hint = PF_Rect{0, 0, width, height};
            scratch.extent_hint = local.extent_hint;
            local.global_data = guest.global;
            local.sequence_data = local.frame_data = nullptr;
            local.pica_basicP = &services.view;
            PF_OutData result{};
            PF_ParamDef input = *params[0], opacity = guest.opacity;
            opacity.u.fs_d.value = value;
            PF_ParamDef* args[]{&input, &opacity};
            error = guest.entry(PF_Cmd_RENDER, &local, &result, args, &scratch, nullptr);
            if (!error) {
                const auto* data = reinterpret_cast<const unsigned char*>(scratch.data);
                for (int y = 0; y < height; ++y)
                    std::memcpy(pixels.data() + y * stride, data + y * scratch.rowbytes, stride);
            }
        }
    } catch (...) { error = PF_Err_INTERNAL_STRUCT_DAMAGED; }
    const auto cleanup = suite->PF_DisposeWorld(in->effect_ref, &scratch);
    if (!services.Close() && !error) error = PF_Err_INVALID_CALLBACK;
    if (error || cleanup) return error ? error : cleanup;
    auto* data = reinterpret_cast<unsigned char*>(output->data);
    for (int y = 0; y < height; ++y)
        std::memcpy(data + y * output->rowbytes, pixels.data() + y * stride, stride);
    ++renders;
    return PF_Err_NONE;
}
} // namespace

extern "C" __attribute__((visibility("default")))
bool AEHL_SimplestConnect(SPBasicSuite* host) noexcept {
    if (!pthread_main_np() || !host) return false;
    Admission guard;
    if (!guard.accepted || phase.load() != Phase::Empty) return false;
    phase.store(Phase::Closed);
    try {
        if (!Prepare(host, Clock::now() + std::chrono::seconds(5))) return false;
        phase.store(Phase::Ready);
        return true;
    } catch (...) { return false; }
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
            std::memcpy(def.PF_DEF_NAME, "Opacity", sizeof("Opacity"));
            auto& slider = def.u.fs_d;
            slider.valid_max = slider.slider_max = 100;
            slider.precision = PF_Precision_INTEGER;
            if (const auto error = PF_ADD_PARAM(in, -1, &def)) return error;
            ++parameter_setup_calls;
            out->num_params = 2;
            return PF_Err_NONE;
        }
        case PF_Cmd_SEQUENCE_SETUP:
        case PF_Cmd_SEQUENCE_RESETUP:
            return phase.load() == Phase::Ready ? PF_Err_NONE : PF_Err_INVALID_CALLBACK;
        case PF_Cmd_GLOBAL_SETDOWN: {
            if (!pthread_main_np()) return PF_Err_INVALID_CALLBACK;
            Admission guard;
            if (!guard.accepted) return PF_Err_INVALID_CALLBACK;
            phase.store(Phase::Closed);
            if (!guest.global) return PF_Err_NONE;
            Services services(in ? in->pica_basicP : nullptr);
            if (!services.Open(false)) return PF_Err_INVALID_CALLBACK;
            const auto error = guest.Stop(services);
            if (!services.Close() && !error) return PF_Err_INVALID_CALLBACK;
            return error;
        }
        case PF_Cmd_RENDER: {
            Admission guard;
            if (!guard.accepted || phase.load() != Phase::Ready) return PF_Err_INVALID_CALLBACK;
            if (!out) return PF_Err_BAD_CALLBACK_PARAM;
            return Render(in, params, output);
        }
        case PF_Cmd_SMART_RENDER:
        case PF_Cmd_SMART_PRE_RENDER:
        case PF_Cmd_COMPLETELY_GENERAL:
            return PF_Err_INVALID_CALLBACK;
        default:
            return PF_Err_NONE;
        }
    } catch (...) { return PF_Err_INTERNAL_STRUCT_DAMAGED; }
}
