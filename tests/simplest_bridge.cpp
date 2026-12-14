// The pinned Simplest guest supplies the pixel callback. This host only models SDK services and composition.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_EffectCB.h"
#include "AE_EffectCBSuites.h"
#include "SPBasic.h"
#include "../experiments/marker_bridge/SimplestRenderDiagnostic.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <limits>
#include <new>
#include <stdexcept>
#include <string_view>
#include <thread>
#include <type_traits>

#define CHECK(expr) do { if (!(expr)) throw std::runtime_error(#expr); } while (false)

namespace {
constexpr A_long Width = 64, Height = 48, RowPixels = Width + 4, ScratchRowPixels = Width + 3;
constexpr A_long AfterEffects = 0x46585443; // FXTC
constexpr auto Disconnected = std::numeric_limits<std::uint64_t>::max();
constexpr PF_Pixel Padding{19, 29, 39, 49};
constexpr PF_Rect Extent{0, 0, Width, Height};
static_assert(PF_Err_BAD_CALLBACK_PARAM == 516);
using Pixels = std::array<PF_Pixel, RowPixels * Height>;

struct Host {
    PF_ParamDef opacity{};
    unsigned parameters = 0;
    std::array<PF_Pixel, ScratchRowPixels * Height> scratch{};
    bool scratch_owned = false;
    unsigned worlds = 0, disposed_worlds = 0, iterations = 0, fail_after = 0, failed_writes = 0;
    unsigned acquires = 0, releases = 0, world_refs = 0, handle_refs = 0;
    unsigned created_handles = 0, disposed_handles = 0, invalid_callbacks = 0;
    bool refuse_setup_release = false;
    unsigned refused_releases = 0;
    A_long expected_render_params = 0;
    PF_PixelFormat pixel_format = PF_PixelFormat_ARGB32;
    bool reserved_worlds = false, source_format_checked = false, scratch_format_checked = false;
    PF_Handle handle = nullptr;
    const SPBasicSuite* basic = nullptr;
    const PF_InData* input_context = nullptr;
    const PF_EffectWorld* source_world = nullptr;
    const PF_EffectWorld* output_world = nullptr;
    const PF_EffectWorld* original_scratch = nullptr;
};
Host host;

bool SamePixel(const PF_Pixel& left, const PF_Pixel& right) {
    return left.alpha == right.alpha && left.red == right.red && left.green == right.green && left.blue == right.blue;
}

bool PaddingIntact(const PF_Pixel* pixels, A_long stride) {
    for (A_long y = 0; y < Height; ++y)
        for (A_long x = Width; x < stride; ++x)
            if (!SamePixel(pixels[y * stride + x], Padding)) return false;
    return true;
}

PF_Err AddParam(PF_ProgPtr, PF_ParamIndex index, PF_ParamDefPtr def) {
    if (index != -1 || !def || host.parameters) return PF_Err_BAD_CALLBACK_PARAM;
    host.opacity = *def;
    ++host.parameters;
    return PF_Err_NONE;
}

PF_Err Iterate(PF_InData* in, A_long base, A_long final, PF_EffectWorld* src, const PF_Rect* area,
               void* context, PF_IteratePixel8Func pixel, PF_EffectWorld* dst) {
    if (!in || in != host.input_context || in->num_params != host.expected_render_params ||
        !host.handle || in->global_data || in->pica_basicP != host.basic ||
        !src || src != host.source_world || !src->data || !dst || dst != host.original_scratch ||
        !pixel || !area || !host.scratch_owned ||
        dst->data != host.scratch.data() || base != 0 || final != Height ||
        area->left != 0 || area->top != 0 || area->right != Width || area->bottom != Height ||
        in->extent_hint.left != 0 || in->extent_hint.top != 0 ||
        (in->extent_hint.right != Width && in->extent_hint.right != 48) ||
        in->extent_hint.bottom != Height || dst->extent_hint.left != 0 || dst->extent_hint.top != 0 ||
        dst->extent_hint.right != Width || dst->extent_hint.bottom != Height ||
        src->width != Width || dst->width != Width || src->height != Height || dst->height != Height ||
        src->rowbytes != RowPixels * sizeof(PF_Pixel) || dst->rowbytes != ScratchRowPixels * sizeof(PF_Pixel))
        return PF_Err_BAD_CALLBACK_PARAM;
    if (host.reserved_worlds && (!host.source_format_checked || !host.scratch_format_checked ||
        src->world_flags != PF_WorldFlag_RESERVED1 ||
        dst->world_flags != (PF_WorldFlag_WRITEABLE | PF_WorldFlag_RESERVED1)))
        return PF_Err_BAD_CALLBACK_PARAM;
    host.source_format_checked = host.scratch_format_checked = false;
    ++host.iterations;
    unsigned calls = 0;
    for (A_long y = 0; y < Height; ++y) {
        for (A_long x = 0; x < Width; ++x) {
            auto* output = dst->data + y * ScratchRowPixels + x;
            const auto before = *output;
            const auto error = pixel(context, x, y, src->data + y * RowPixels + x, output);
            if (error) return error;
            ++calls;
            if (host.fail_after && !SamePixel(before, *output)) ++host.failed_writes;
            if (calls == host.fail_after) return PF_Err_BAD_CALLBACK_PARAM;
        }
    }
    return PF_Err_NONE;
}

PF_Err NewWorld(PF_ProgPtr, A_long width, A_long height, PF_Boolean clear, PF_PixelFormat format,
                PF_EffectWorld* world) {
    if (!world || width != Width || height != Height || !clear ||
        format != PF_PixelFormat_ARGB32 || host.scratch_owned)
        return PF_Err_BAD_CALLBACK_PARAM;
    host.scratch.fill(Padding);
    for (A_long y = 0; y < Height; ++y)
        std::fill_n(host.scratch.begin() + y * ScratchRowPixels, Width, PF_Pixel{});
    *world = PF_EffectWorld{};
    world->width = Width;
    world->height = Height;
    world->rowbytes = ScratchRowPixels * sizeof(PF_Pixel);
    world->data = host.scratch.data();
    world->world_flags = PF_WorldFlag_WRITEABLE | (host.reserved_worlds ? PF_WorldFlag_RESERVED1 : 0);
    world->extent_hint = Extent;
    host.scratch_owned = true;
    host.original_scratch = world;
    ++host.worlds;
    return PF_Err_NONE;
}

PF_Err DisposeWorld(PF_ProgPtr, PF_EffectWorld* world) {
    if (!world || world != host.original_scratch || !host.scratch_owned || world->data != host.scratch.data() ||
        !PaddingIntact(host.scratch.data(), ScratchRowPixels)) {
        ++host.invalid_callbacks;
        return PF_Err_BAD_CALLBACK_PARAM;
    }
    host.scratch_owned = false;
    host.original_scratch = nullptr;
    ++host.disposed_worlds;
    return PF_Err_NONE;
}

PF_Err PixelFormat(const PF_EffectWorld* world, PF_PixelFormat* format) {
    if (!world || !world->data || !format || (world->world_flags & PF_WorldFlag_DEEP))
        return PF_Err_BAD_CALLBACK_PARAM;
    if (world != host.source_world && world != host.output_world && world != host.original_scratch)
        return PF_Err_BAD_CALLBACK_PARAM;
    if (host.reserved_worlds && world == host.source_world) {
        if (world->world_flags != PF_WorldFlag_RESERVED1) return PF_Err_BAD_CALLBACK_PARAM;
        host.source_format_checked = true;
    }
    if (host.reserved_worlds && world == host.original_scratch) {
        if (world->world_flags != (PF_WorldFlag_WRITEABLE | PF_WorldFlag_RESERVED1))
            return PF_Err_BAD_CALLBACK_PARAM;
        host.scratch_format_checked = true;
    }
    *format = host.pixel_format;
    return PF_Err_NONE;
}

PF_Handle NewHandle(A_HandleSize size) {
    if (!size || size > 4096 || host.handle) {
        ++host.invalid_callbacks;
        return nullptr;
    }
    auto* data = std::calloc(1, static_cast<std::size_t>(size));
    if (!data) return nullptr;
    using DataPointer = std::remove_pointer_t<PF_Handle>;
    auto* handle = new (std::nothrow) DataPointer(static_cast<DataPointer>(data));
    if (!handle) {
        std::free(data);
        return nullptr;
    }
    host.handle = handle;
    ++host.created_handles;
    return handle;
}

void DisposeHandle(PF_Handle handle) {
    if (!handle || handle != host.handle) {
        ++host.invalid_callbacks;
        return;
    }
    std::free(*handle);
    delete handle;
    host.handle = nullptr;
    ++host.disposed_handles;
}

const PF_WorldSuite2 WorldSuite{NewWorld, DisposeWorld, PixelFormat};
const auto HandleSuite = [] {
    PF_HandleSuite1 suite{};
    suite.host_new_handle = NewHandle;
    suite.host_dispose_handle = DisposeHandle;
    return suite;
}();

bool IsSuite(const char* actual, int32 version, const char* expected, int32 expected_version) {
    return actual && version == expected_version && std::strcmp(actual, expected) == 0;
}

SPErr Acquire(const char* name, int32 version, const void** out) {
    if (!out) return kSPBadParameterError;
    *out = nullptr;
    if (IsSuite(name, version, kPFHandleSuite, kPFHandleSuiteVersion1)) {
        *out = &HandleSuite;
        ++host.handle_refs;
    } else if (IsSuite(name, version, kPFWorldSuite, kPFWorldSuiteVersion2)) {
        *out = &WorldSuite;
        ++host.world_refs;
    } else {
        ++host.invalid_callbacks;
        return kSPBadParameterError;
    }
    ++host.acquires;
    return kSPNoError;
}

SPErr Release(const char* name, int32 version) {
    if (IsSuite(name, version, kPFHandleSuite, kPFHandleSuiteVersion1) && host.handle_refs) {
        --host.handle_refs;
        ++host.releases;
        // The acquired reference is returned, but the host reports failure after guest setup.
        if (host.refuse_setup_release && host.handle && !host.refused_releases) {
            ++host.refused_releases;
            return kSPBadParameterError;
        }
        return kSPNoError;
    } else if (IsSuite(name, version, kPFWorldSuite, kPFWorldSuiteVersion2) && host.world_refs) {
        --host.world_refs;
    } else {
        ++host.invalid_callbacks;
        return kSPBadParameterError;
    }
    ++host.releases;
    return kSPNoError;
}

bool Quiescent() {
    return !host.scratch_owned && host.worlds == host.disposed_worlds && !host.handle_refs && !host.world_refs &&
           host.acquires == host.releases && !host.invalid_callbacks;
}

template<class Function>
Function Symbol(void* image, const char* name) {
    auto function = reinterpret_cast<Function>(dlsym(image, name));
    CHECK(function);
    return function;
}

bool AlreadyLoaded(const char* path) {
    void* handle = dlopen(path, RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW);
    if (!handle) return false;
    CHECK(dlclose(handle) == 0);
    return true;
}

void PrintFrame(const char* label, const Pixels& input, A_long shift) {
    std::cout << "FRAME_" << label << '=' << std::hex << std::setfill('0');
    for (A_long y = 0; y < Height; ++y) {
        for (A_long x = 0; x < Width; ++x) {
            // The composition applies the layer transform after running the effect.
            const PF_Pixel pixel = x < shift ? PF_Pixel{} : input[y * RowPixels + x - shift];
            for (const auto channel : {pixel.alpha, pixel.red, pixel.green, pixel.blue})
                std::cout << std::setw(2) << static_cast<unsigned>(channel);
        }
    }
    std::cout << std::dec << '\n';
}
} // namespace

int main(int argc, char** argv) {
    try {
        CHECK(argc == 3 || (argc == 4 && std::string_view(argv[3]) == "--fail-setup-release"));
        for (int i : {1, 2}) {
            const std::filesystem::path path(argv[i]);
            CHECK(path.is_absolute() && std::filesystem::canonical(path) == path);
        }
        CHECK(!AlreadyLoaded(argv[2]));
        auto* bridge = dlopen(argv[1], RTLD_LOCAL | RTLD_FIRST | RTLD_NOW);
        if (!bridge) throw std::runtime_error(dlerror());
        using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
        const auto entry = Symbol<Entry>(bridge, "EffectMain");
        const auto connect = Symbol<bool (*)(SPBasicSuite*) noexcept>(bridge, "AEHL_SimplestConnect");
        const auto counter = Symbol<std::uint64_t (*)() noexcept>(bridge, "AEHL_BridgeCounter");
        const auto identity = Symbol<const char* (*)() noexcept>(bridge, "AEHL_MarkerBuildIdentity");
        const auto* build = identity();
        CHECK(build && std::string_view(build) == AEHL_BUILD_ID);
        const auto diagnose = Symbol<bool (*)(SimplestRenderDiagnostic*) noexcept>(bridge,
                                                                                  "AEHL_SimplestRenderDiagnostic");
        const auto snapshot = [&] {
            SimplestRenderDiagnostic result;
            CHECK(diagnose(&result));
            return result;
        };
        CHECK(snapshot().stage == SimplestStage::NotCalled && snapshot().calls == 0);

        PF_InData in{};
        PF_OutData out{};
        SPBasicSuite basic{};
        PF_UtilCallbacks utils{};
        basic.AcquireSuite = Acquire;
        basic.ReleaseSuite = Release;
        utils.iterate = Iterate;
        in.pica_basicP = &basic;
        host.basic = &basic;
        host.input_context = &in;
        in.utils = &utils;
        in.inter.add_param = AddParam;
        in.appl_id = AfterEffects;
        in.width = Width;
        in.height = Height;
        in.extent_hint = Extent;
        in.time_scale = 24;
        in.time_step = in.local_time_step = 1;
        in.current_time = 1;
        in.num_params = 2;
        const auto call = [&](PF_Cmd cmd) { return entry(cmd, &in, &out, nullptr, nullptr, nullptr); };
        CHECK(call(PF_Cmd_GLOBAL_SETUP) == PF_Err_NONE && !out.global_data);
        CHECK(call(PF_Cmd_PARAMS_SETUP) == PF_Err_NONE && out.num_params == 2 && host.parameters == 1);
        const auto& opacity = host.opacity.u.fs_d;
        CHECK(host.opacity.param_type == PF_Param_FLOAT_SLIDER && host.opacity.uu.id == 1 &&
              std::strcmp(host.opacity.PF_DEF_NAME, "Opacity") == 0 && opacity.slider_min == 0 &&
              opacity.slider_max == 100 && opacity.valid_min == 0 && opacity.valid_max == 100 &&
              opacity.dephault == 0 && opacity.precision == 0);

        if (argc == 4) {
            host.refuse_setup_release = true;
            CHECK(counter() == Disconnected && !connect(&basic));
            CHECK(host.refused_releases == 1 && host.created_handles == 1 && host.disposed_handles == 1 &&
                  !host.handle && !host.iterations && Quiescent());
            CHECK(counter() == Disconnected && !connect(&basic) && call(PF_Cmd_SEQUENCE_SETUP) != PF_Err_NONE);
            CHECK(call(PF_Cmd_GLOBAL_SETDOWN) == PF_Err_NONE && host.disposed_handles == 1 && Quiescent());
            CHECK(dlclose(bridge) == 0);
            std::cout << "SETUP_RELEASE_REFUSED=PASS CLEANUP=PASS\n";
            return 0;
        }

        Pixels input{}, output{};
        input.fill(Padding);
        output.fill(Padding);
        for (A_long y = 0; y < Height; ++y)
            std::fill_n(input.begin() + y * RowPixels, Width, PF_Pixel{255, 0, 0, 0});
        const auto input_before = input;
        PF_ParamDef source{}, slider = host.opacity;
        PF_ParamDef* params[] = {&source, &slider};
        auto* render_params = params;
        source.param_type = PF_Param_LAYER;
        source.u.ld.width = Width;
        source.u.ld.height = Height;
        source.u.ld.rowbytes = RowPixels * sizeof(PF_Pixel);
        source.u.ld.extent_hint = Extent;
        source.u.ld.data = input.data();
        host.source_world = &source.u.ld;
        auto destination = source.u.ld;
        destination.world_flags = PF_WorldFlag_WRITEABLE;
        destination.data = output.data();
        host.output_world = &destination;
        const auto render = [&] { return entry(PF_Cmd_RENDER, &in, &out, render_params, &destination, nullptr); };

        slider.u.fs_d.value = 20;
        CHECK(counter() == Disconnected && render() != PF_Err_NONE && !host.iterations && Quiescent());
        bool worker_connected = true;
        std::thread worker([&] { worker_connected = connect(&basic); });
        worker.join();
        CHECK(!worker_connected && !AlreadyLoaded(argv[2]) && !host.created_handles);
        CHECK(connect(&basic) && AlreadyLoaded(argv[2]) && counter() == 0 && Quiescent());
        CHECK(host.handle && host.created_handles == 1 && host.disposed_handles == 0);
        CHECK(call(PF_Cmd_SEQUENCE_SETUP) == PF_Err_NONE && !out.sequence_data);
        in.num_params = 0; // AE reported zero in a real legacy render callback.
        CHECK(render() == PF_Err_NONE && counter() == 1 && host.iterations == 1 && Quiescent());
        const auto published_a = snapshot();
        CHECK(published_a.stage == SimplestStage::Published && published_a.completed == 1 &&
              published_a.params == 0 && in.num_params == 0);
        const auto frame_a = output;

        in.current_time = 2;
        slider.u.fs_d.value = 60;
        CHECK(!connect(&basic) && counter() == 1 && host.created_handles == 1);
        const auto reject_b = [&](SimplestStage stage) {
            const auto before = snapshot();
            CHECK(render() == PF_Err_BAD_CALLBACK_PARAM && counter() == 1 && host.iterations == 1 &&
                  host.worlds == 1 && Quiescent());
            const auto after = snapshot();
            CHECK(after.stage == stage && after.error == 516 && after.calls == before.calls + 1 && after.completed == 1);
            CHECK(std::memcmp(output.data(), frame_a.data(), sizeof(output)) == 0);
            return after;
        };
        in.appl_id = 0;
        CHECK(reject_b(SimplestStage::AppId).params == 0);
        in.appl_id = AfterEffects;
        render_params = nullptr;
        for (const auto count : {-1, 1, 3}) {
            in.num_params = count;
            CHECK(reject_b(SimplestStage::ParamCount).params == count);
        }
        in.num_params = 0;
        CHECK(reject_b(SimplestStage::Params).params == 0);
        PF_ParamDef* empty_params[] = {nullptr};
        render_params = empty_params;
        CHECK(reject_b(SimplestStage::Params).params == 0);
        PF_ParamDef* input_only[] = {&source, nullptr};
        render_params = input_only;
        CHECK(reject_b(SimplestStage::Params).params == 0);
        render_params = params;
        source.param_type = PF_Param_FLOAT_SLIDER;
        const auto wrong_input = reject_b(SimplestStage::InputType);
        CHECK(wrong_input.params == 0 && wrong_input.input_type == PF_Param_FLOAT_SLIDER);
        source.param_type = PF_Param_LAYER;
        slider.param_type = PF_Param_LAYER;
        const auto wrong_slider = reject_b(SimplestStage::SliderType);
        CHECK(wrong_slider.params == 0 && wrong_slider.slider_type == PF_Param_LAYER);
        slider.param_type = PF_Param_FLOAT_SLIDER;
        in.num_params = host.expected_render_params = 2;
        destination.data = input.data();
        reject_b(SimplestStage::Overlap);
        CHECK(std::memcmp(input.data(), input_before.data(), sizeof(input)) == 0);
        destination.data = output.data();
        in.extent_hint.right = 65;
        CHECK(reject_b(SimplestStage::Extent).right == 65);
        in.extent_hint.right = 0;
        CHECK(reject_b(SimplestStage::Extent).right == 0);
        in.extent_hint.right = 48; // The 16-pixel translation can clip the visible extent in AE.
        in.output_origin_x = 1;
        reject_b(SimplestStage::Origin);
        in.output_origin_x = 0;
        host.pixel_format = PF_PixelFormat_ARGB64;
        CHECK(reject_b(SimplestStage::InputFormat).detail == PF_PixelFormat_ARGB64);
        host.pixel_format = PF_PixelFormat_ARGB32;
        host.reserved_worlds = true;
        source.u.ld.world_flags = PF_WorldFlag_RESERVED1;
        host.fail_after = 8;
        CHECK(render() == PF_Err_BAD_CALLBACK_PARAM && counter() == 1 && host.iterations == 2 && Quiescent());
        const auto partial = snapshot();
        CHECK(partial.stage == SimplestStage::Iterate && partial.error == 516 && partial.detail == 516 &&
              partial.completed == 1 && partial.right == 48);
        CHECK(host.failed_writes == 8 && std::memcmp(output.data(), frame_a.data(), sizeof(output)) == 0);
        CHECK(std::memcmp(input.data(), input_before.data(), sizeof(input)) == 0);
        host.fail_after = 0;
        CHECK(render() == PF_Err_NONE && counter() == 2 && host.iterations == 3 && Quiescent());
        const auto retry = snapshot();
        CHECK(retry.stage == SimplestStage::Published && retry.error == 0 && retry.completed == 2 && retry.params == 2 &&
              retry.calls == partial.calls + 1 && retry.right == 48 && retry.input_flags == PF_WorldFlag_RESERVED1 &&
              retry.scratch_flags == (PF_WorldFlag_WRITEABLE | PF_WorldFlag_RESERVED1));
        const auto frame_b = output;
        CHECK(in.extent_hint.right == 48 && !in.global_data && !out.global_data);
        CHECK(PaddingIntact(frame_a.data(), RowPixels) && PaddingIntact(frame_b.data(), RowPixels));
        CHECK(std::memcmp(input.data(), input_before.data(), sizeof(input)) == 0);
        const auto global = host.handle;
        CHECK(call(PF_Cmd_SEQUENCE_SETDOWN) == PF_Err_NONE && call(PF_Cmd_SEQUENCE_RESETUP) == PF_Err_NONE);
        CHECK(global && host.handle == global && host.created_handles == 1 && !host.disposed_handles &&
              counter() == 2 && !out.sequence_data && Quiescent());
        // An effect disabled in AE is bypassed by the host, including its opacity parameter.
        const auto off = input;
        CHECK(counter() == 2 && host.worlds == 3 && host.disposed_worlds == 3 && host.handle);

        CHECK(call(PF_Cmd_GLOBAL_SETDOWN) == PF_Err_NONE);
        CHECK(counter() == Disconnected && host.disposed_handles == 1 && !host.handle && Quiescent());
        CHECK(!connect(&basic) && render() != PF_Err_NONE && host.iterations == 3 && Quiescent());
        CHECK(dlclose(bridge) == 0);

        std::cout << "AEHL-SIMPLEST-OFFLINE-1\nBUILD=" << AEHL_BUILD_ID << '\n';
        PrintFrame("A", frame_a, 0);
        PrintFrame("B", frame_b, 16);
        PrintFrame("OFF", off, 16);
        std::cout << "PARTIAL_REFUSED=8 PREVIOUS_PRESERVED=1 RETRY=PASS CLEANUP=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
