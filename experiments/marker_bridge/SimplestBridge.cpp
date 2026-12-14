// Single pinned CPU effect. Only the shell registers with the host.
// No runtime file input, shared guest handles in PF_InData, MFR or SmartFX.
#include "../startup_calibration/MarkerRegistration.hpp"
#include "../../agent/native/MarkerImage.hpp"
#include "SimplestConfig.hpp"
#include "SimplestRenderDiagnostic.hpp"
#include "AE_EffectCB.h"
#include "AE_EffectCBSuites.h"
#include "SPBasic.h"
#include <algorithm>
#include <cmath>
#include <mutex>
#include <sys/xattr.h>

namespace {
using Path = scoped::fs::path;
using Clock = selected::Publication::Clock;
using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
constexpr int width = 64, height = 48, stride = width * sizeof(PF_Pixel8);
constexpr A_long param_count = 2; // Implicit input layer and Opacity.
using Stage = SimplestStage;
using Diagnostic = SimplestRenderDiagnostic;
std::mutex diagnostic_lock;
Diagnostic last_render{};

PF_Err Fail(Diagnostic& record, Stage stage, PF_Err error = PF_Err_BAD_CALLBACK_PARAM, A_long detail = 0) {
    record.stage = stage;
    record.detail = detail;
    return error;
}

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
    PF_WorldSuite2 world_view{};
    bool have_handles = false, have_worlds = false;
    PF_InData *original = nullptr, *local = nullptr;
    PF_EffectWorld *source = nullptr, *input = nullptr, *scratch = nullptr, *target = nullptr;
    bool iterated = false;
    PF_Err iteration_error = PF_Err_NONE;

    explicit Services(SPBasicSuite* basic) : host(basic) {}
    Services(const Services&) = delete;
    Services& operator=(const Services&) = delete;
    ~Services() { Close(); }

    static SPErr Acquire(const char* name, int32 version, const void** ptr) {
        if (!active || !name || !ptr) return kSPBadParameterError;
        if (version == kPFHandleSuiteVersion1 && !std::strcmp(name, kPFHandleSuite))
            *ptr = active->handles;
        else if (version == kPFWorldSuiteVersion2 && !std::strcmp(name, kPFWorldSuite))
            *ptr = active->worlds ? &active->world_view : nullptr;
        else return kSPBadParameterError;
        return *ptr ? kSPNoError : kSPBadParameterError;
    }
    static SPErr Release(const char* name, int32 version) {
        const void* borrowed = nullptr;
        return Acquire(name, version, &borrowed);
    }
    // Only expose the format already verified by AE on these two original
    // worlds for this callback. Never submit a copied descriptor to the SDK.
    static PF_Err PixelFormat(const PF_EffectWorld* world, PF_PixelFormat* format) {
        auto* self = active;
        if (!self || !self->original || !world || !format ||
            (world != self->input && world != self->target)) return PF_Err_BAD_CALLBACK_PARAM;
        *format = PF_PixelFormat_ARGB32;
        return PF_Err_NONE;
    }
    // The guest needs its own global_data and suites. The host's iterate
    // callback needs the original PF_InData and input world (AE_EffectCB.h).
    // Only this synchronous entry uses TLS. The host may dispatch pixel
    // callbacks on other threads, without consulting this view.
    static PF_Err Iterate(PF_InData* in, A_long base, A_long final, PF_EffectWorld* src,
                          const PF_Rect* area, void* context, PF_IteratePixel8Func pixel,
                          PF_EffectWorld* dst) {
        auto* self = active;
        if (!self) return PF_Err_BAD_CALLBACK_PARAM;
        if (!self->original || self->iterated || in != self->local || src != self->input ||
            dst != self->target || !pixel || !area || area->left || area->top ||
            area->right != width || area->bottom != height || base != 0 || final != height) {
            self->iteration_error = PF_Err_BAD_CALLBACK_PARAM;
            return self->iteration_error;
        }
        self->iterated = true;
        self->iteration_error = self->original->utils->iterate(
            self->original, base, final, self->source, area, context, pixel, self->scratch);
        return self->iteration_error;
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
            world_view = *worlds;
            world_view.PF_GetPixelFormat = PixelFormat;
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
               count == 1 && params.num_params == param_count;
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

PF_Err Format(const PF_WorldSuite2* suite, const PF_EffectWorld& world, Diagnostic& record, Stage stage) {
    PF_PixelFormat format{};
    const auto error = suite->PF_GetPixelFormat(&world, &format);
    if (error || format != PF_PixelFormat_ARGB32)
        return Fail(record, stage, PF_Err_BAD_CALLBACK_PARAM, error ? error : format);
    return PF_Err_NONE;
}

PF_Err Render(PF_InData* in, PF_ParamDef* params[], PF_LayerDef* output, Diagnostic& record) {
    if (!in) return Fail(record, Stage::InData);
    record.params = in->num_params;
    const auto& hint = in->extent_hint;
    record.left = hint.left;
    record.top = hint.top;
    record.right = hint.right;
    record.bottom = hint.bottom;
    if (!in->utils || !in->utils->iterate) return Fail(record, Stage::Iterate);
    if (in->appl_id != kAppID_AfterEffects)
        return Fail(record, Stage::AppId, PF_Err_BAD_CALLBACK_PARAM, in->appl_id);
    // AE 25.6x101 can report zero here after successful PARAMS_SETUP.
    // AE_Effect.h defines the legacy RENDER list as null-terminated, with
    // the implicit layer and registered slider ready. Check each slot in
    // order and never probe past the two slots declared by this effect.
    if (in->num_params != param_count && (in->num_params != 0 || !parameter_setup_calls.load()))
        return Fail(record, Stage::ParamCount);
    if (!params || !params[0] || !params[1]) return Fail(record, Stage::Params);
    if (!output) return Fail(record, Stage::Output);
    record.input_type = params[0]->param_type;
    record.slider_type = params[1]->param_type;
    record.output_flags = output->world_flags;
    if (record.input_type != PF_Param_LAYER) return Fail(record, Stage::InputType);
    if (record.slider_type != PF_Param_FLOAT_SLIDER) return Fail(record, Stage::SliderType);
    auto& src = params[0]->u.ld;
    record.input_flags = src.world_flags;
    if (in->output_origin_x || in->output_origin_y)
        return Fail(record, Stage::Origin, PF_Err_BAD_CALLBACK_PARAM,
                    in->output_origin_x ? in->output_origin_x : in->output_origin_y);
    if (hint.left < 0 || hint.top < 0 || hint.left >= hint.right || hint.top >= hint.bottom ||
        hint.right > width || hint.bottom > height) return Fail(record, Stage::Extent);
    const auto value = params[1]->u.fs_d.value;
    if (!std::isfinite(value) || value < 0 || value > 100) return Fail(record, Stage::Opacity);
    if (!World(src)) return Fail(record, Stage::InputWorld, PF_Err_BAD_CALLBACK_PARAM, src.rowbytes);
    if (!World(*output)) return Fail(record, Stage::OutputWorld, PF_Err_BAD_CALLBACK_PARAM, output->rowbytes);
    if (!Separate(src, *output)) return Fail(record, Stage::Overlap);

    Services services(in->pica_basicP);
    if (!services.Open(true)) return Fail(record, Stage::Services, PF_Err_INVALID_CALLBACK);
    const auto* suite = services.worlds;
    if (const auto error = Format(suite, src, record, Stage::InputFormat)) return error;
    if (const auto error = Format(suite, *output, record, Stage::OutputFormat)) return error;
    PF_EffectWorld scratch{};
    if (const auto error = suite->PF_NewWorld(in->effect_ref, width, height, TRUE, PF_PixelFormat_ARGB32, &scratch))
        return Fail(record, Stage::NewWorld, error, error);

    // The host keeps its own state and output even if the guest aborts halfway.
    std::array<unsigned char, height * stride> pixels;
    record.scratch_flags = scratch.world_flags;
    PF_Err error = PF_Err_NONE;
    try {
        if (!World(scratch)) error = Fail(record, Stage::ScratchWorld, PF_Err_BAD_CALLBACK_PARAM, scratch.rowbytes);
        else if (!Separate(src, scratch) || !Separate(*output, scratch)) error = Fail(record, Stage::ScratchOverlap);
        else error = Format(suite, scratch, record, Stage::ScratchFormat);
        if (!error) {
            // The shell does not advertise USE_OUTPUT_EXTENT. A translated
            // layer can have a smaller visible area, but we always render the
            // complete validated layer locally. AE applies the translation.
            PF_InData local = *in;
            local.num_params = param_count;
            local.extent_hint = PF_Rect{0, 0, width, height};
            scratch.extent_hint = local.extent_hint;
            local.global_data = guest.global;
            local.sequence_data = local.frame_data = nullptr;
            local.pica_basicP = &services.view;
            PF_UtilCallbacks utils{};
            utils.iterate = Services::Iterate;
            local.utils = &utils;
            PF_OutData result{};
            // AE_Effect.h permits variable-size PF_ParamDef objects. Read only
            // the active layer member, never the entire parameter union.
            PF_ParamDef input{}, opacity = guest.opacity;
            input.param_type = PF_Param_LAYER;
            input.u.ld = src;
            // The pinned Rust Layer::bit_depth treats RESERVED1 as float
            // before asking the SDK. Strip AE-private flags from guest copies
            // only after all three SDK format checks have confirmed ARGB32.
            PF_EffectWorld target = scratch;
            input.u.ld.world_flags &= PF_WorldFlag_WRITEABLE;
            target.world_flags &= PF_WorldFlag_WRITEABLE;
            opacity.u.fs_d.value = value;
            PF_ParamDef* args[]{&input, &opacity, nullptr};
            services.original = in;
            services.local = &local;
            services.source = &src;
            services.input = &input.u.ld;
            services.scratch = &scratch;
            services.target = &target;
            error = guest.entry(PF_Cmd_RENDER, &local, &result, args, &target, nullptr);
            if (services.iteration_error)
                error = Fail(record, Stage::Iterate, error ? error : services.iteration_error, services.iteration_error);
            else if (error) error = Fail(record, Stage::Guest, error, error);
            else if (!services.iterated) error = Fail(record, Stage::Iterate, PF_Err_INVALID_CALLBACK);
            else {
                const auto* data = reinterpret_cast<const unsigned char*>(scratch.data);
                for (int y = 0; y < height; ++y)
                    std::memcpy(pixels.data() + y * stride, data + y * scratch.rowbytes, stride);
            }
        }
    } catch (...) { error = Fail(record, Stage::Exception, PF_Err_INTERNAL_STRUCT_DAMAGED); }
    const auto cleanup = suite->PF_DisposeWorld(in->effect_ref, &scratch);
    const bool released = services.Close();
    if (error) return error;
    if (cleanup) return Fail(record, Stage::Dispose, cleanup, cleanup);
    if (!released) return Fail(record, Stage::Release, PF_Err_INVALID_CALLBACK);
    auto* data = reinterpret_cast<unsigned char*>(output->data);
    for (int y = 0; y < height; ++y)
        std::memcpy(data + y * output->rowbytes, pixels.data() + y * stride, stride);
    ++renders;
    record.stage = Stage::Published;
    return PF_Err_NONE;
}

PF_Err ObserveRender(PF_InData* in, PF_OutData* out, PF_ParamDef* params[], PF_LayerDef* output) {
    Diagnostic record{};
    Admission guard;
    try {
        if (!guard.accepted) record.error = Fail(record, Stage::Busy, PF_Err_INVALID_CALLBACK);
        else if (phase.load() != Phase::Ready) record.error = Fail(record, Stage::Disconnected, PF_Err_INVALID_CALLBACK);
        else if (!out) record.error = Fail(record, Stage::OutData);
        else record.error = Render(in, params, output, record);
    } catch (...) { record.error = Fail(record, Stage::Exception, PF_Err_INTERNAL_STRUCT_DAMAGED); }
    // Never hold this lock across rendering, suite operations or host calls.
    std::lock_guard<std::mutex> lock(diagnostic_lock);
    record.calls = last_render.calls < INT32_MAX ? last_render.calls + 1 : INT32_MAX;
    record.completed = static_cast<std::int32_t>(std::min<std::uint64_t>(renders.load(), INT32_MAX));
    last_render = record;
    return record.error;
}
} // namespace

extern "C" __attribute__((visibility("default")))
bool AEHL_SimplestRenderDiagnostic(SimplestRenderDiagnostic* record) noexcept {
    if (!record || record->magic != 0x53494d50 || record->version != 1 || record->size != sizeof(*record))
        return false;
    try {
        std::lock_guard<std::mutex> lock(diagnostic_lock);
        *record = last_render;
        return true;
    } catch (...) { return false; }
}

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
            out->num_params = param_count;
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
        case PF_Cmd_RENDER:
            return ObserveRender(in, out, params, output);
        case PF_Cmd_SMART_RENDER:
        case PF_Cmd_SMART_PRE_RENDER:
        case PF_Cmd_COMPLETELY_GENERAL:
            return PF_Err_INVALID_CALLBACK;
        default:
            return PF_Err_NONE;
        }
    } catch (...) { return PF_Err_INTERNAL_STRUCT_DAMAGED; }
}
