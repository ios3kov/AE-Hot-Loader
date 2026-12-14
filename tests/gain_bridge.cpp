// Run only with a verified private copy, using synthetic SDK worlds.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_EffectCBSuites.h"
#include "SPBasic.h"
#include <array>
#include <cstdint>
#include <cstring>
#include <dlfcn.h>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string_view>
#include <thread>
#include <vector>

#define CHECK(expr) do { if (!(expr)) throw std::runtime_error(#expr); } while (false)

namespace {
constexpr int Width = 64, Height = 48, RowPixels = Width + 4, ScratchRowPixels = Width + 3;
constexpr auto IdleCounter = std::numeric_limits<std::uint64_t>::max();
std::vector<PF_ParamDef> definitions;
unsigned acquires = 0, releases = 0, iterations = 0, disposals = 0;
std::array<PF_Pixel, ScratchRowPixels * Height> scratch{};
bool scratch_owned = false;
PF_Err iterate_error = PF_Err_NONE;

PF_Err AddParam(PF_ProgPtr, PF_ParamIndex index, PF_ParamDefPtr def) {
    if (index != -1 || !def) return PF_Err_BAD_CALLBACK_PARAM;
    definitions.push_back(*def);
    return PF_Err_NONE;
}

PF_Err Iterate(PF_InData*, A_long base, A_long final, PF_EffectWorld* src, const PF_Rect* area,
               void* refcon, PF_Err (*pixel)(void*, A_long, A_long, PF_Pixel*, PF_Pixel*),
               PF_EffectWorld* dst) {
    ++iterations;
    if (!src || !dst || !pixel || area || base != 0 || final != Height ||
        src->width != Width || dst->width != Width || src->height != Height || dst->height != Height ||
        src->rowbytes != RowPixels * sizeof(PF_Pixel) ||
        (dst->rowbytes != RowPixels * sizeof(PF_Pixel) && dst->rowbytes != ScratchRowPixels * sizeof(PF_Pixel)))
        return PF_Err_BAD_CALLBACK_PARAM;
    for (A_long y = 0; y < Height; ++y) {
        for (A_long x = 0; x < Width; ++x) {
            const auto dst_offset = y * (dst->rowbytes / sizeof(PF_Pixel)) + x;
            const auto err = pixel(refcon, x, y, src->data + y * RowPixels + x, dst->data + dst_offset);
            if (err) return err;
            if (iterate_error && x == 7) return iterate_error;
        }
    }
    return PF_Err_NONE;
}

const auto suite = [] {
    PF_Iterate8Suite2 value{};
    value.iterate = Iterate;
    return value;
}();

PF_Err NewWorld(PF_ProgPtr, A_long width, A_long height, PF_Boolean clear,
                PF_PixelFormat format, PF_EffectWorld* world) {
    if (!world || width != Width || height != Height || !clear ||
        format != PF_PixelFormat_ARGB32 || scratch_owned)
        return PF_Err_BAD_CALLBACK_PARAM;
    scratch.fill(PF_Pixel{});
    *world = PF_EffectWorld{};
    world->width = Width;
    world->height = Height;
    world->rowbytes = ScratchRowPixels * sizeof(PF_Pixel);
    world->data = scratch.data();
    scratch_owned = true;
    return PF_Err_NONE;
}

PF_Err DisposeWorld(PF_ProgPtr, PF_EffectWorld* world) {
    if (!world || world->data != scratch.data() || !scratch_owned) return PF_Err_BAD_CALLBACK_PARAM;
    scratch_owned = false;
    ++disposals;
    return PF_Err_NONE;
}

const auto world_suite = [] {
    PF_WorldSuite2 value{};
    value.PF_NewWorld = NewWorld;
    value.PF_DisposeWorld = DisposeWorld;
    return value;
}();

bool IterateSuite(const char* name, int32 version) {
    return std::strcmp(name, kPFIterate8Suite) == 0 && version == kPFIterate8SuiteVersion2;
}

bool WorldSuite(const char* name, int32 version) {
    return std::strcmp(name, kPFWorldSuite) == 0 && version == kPFWorldSuiteVersion2;
}

SPErr Acquire(const char* name, int32 version, const void** out) {
    if (!out) return kSPBadParameterError;
    if (IterateSuite(name, version)) *out = &suite;
    else if (WorldSuite(name, version)) *out = &world_suite;
    else return kSPBadParameterError;
    ++acquires;
    return kSPNoError;
}

SPErr Release(const char* name, int32 version) {
    if (!IterateSuite(name, version) && !WorldSuite(name, version)) return kSPBadParameterError;
    ++releases;
    return kSPNoError;
}

template<class Function>
Function Symbol(void* image, const char* name) {
    auto function = reinterpret_cast<Function>(dlsym(image, name));
    CHECK(function);
    return function;
}

using Pixels = std::array<PF_Pixel, RowPixels * Height>;
void PrintFrame(char label, const Pixels& pixels) {
    std::cout << "FRAME_" << label << '=' << std::hex << std::setfill('0');
    for (const auto& p : pixels)
        for (const auto channel : {p.alpha, p.red, p.green, p.blue})
            std::cout << std::setw(2) << static_cast<unsigned>(channel);
    std::cout << std::dec << '\n';
}
} // namespace

int main(int argc, char** argv) {
    try {
        CHECK(argc == 4);
        const std::string_view mode = argv[2];
        CHECK(mode == "native" || mode == "bridge");
        const bool bridge = mode == "bridge";
        CHECK(!dlopen(argv[3], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW));
        auto* module = dlopen(argv[1], RTLD_LOCAL | RTLD_FIRST | RTLD_NOW);
        CHECK(module);
        using Entry = PF_Err (*)(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*);
        const auto run = Symbol<Entry>(module, "EffectMain");
        PF_InData in{};
        PF_OutData out{};
        SPBasicSuite basic{};
        basic.AcquireSuite = Acquire;
        basic.ReleaseSuite = Release;
        in.pica_basicP = &basic;
        in.inter.add_param = AddParam;
        in.time_scale = 24;
        in.time_step = in.local_time_step = 1;
        in.current_time = 1;
        CHECK(run(PF_Cmd_GLOBAL_SETUP, &in, &out, nullptr, nullptr, nullptr) == PF_Err_NONE);
        if (!bridge) {
            CHECK(out.my_version == PF_VERSION(1, 1, 0, PF_Stage_DEVELOP, 1));
            CHECK(out.out_flags == PF_OutFlag_DEEP_COLOR_AWARE && out.out_flags2 == 0);
        }
        CHECK(run(PF_Cmd_PARAMS_SETUP, &in, &out, nullptr, nullptr, nullptr) == PF_Err_NONE);
        CHECK(definitions.size() == (bridge ? 1u : 2u));
        CHECK(out.num_params == (bridge ? 2 : 3));
        const auto& declared = definitions[0];
        CHECK(declared.param_type == PF_Param_FLOAT_SLIDER && declared.uu.id == 1);
        CHECK(std::strcmp(declared.PF_DEF_NAME, "Gain") == 0 && declared.u.fs_d.valid_min == 0 &&
              declared.u.fs_d.valid_max == 100 && declared.u.fs_d.slider_min == 0 &&
              declared.u.fs_d.slider_max == 100 && declared.u.fs_d.dephault == 10 &&
              declared.u.fs_d.precision == PF_Precision_HUNDREDTHS);
        if (!bridge)
            CHECK(definitions[1].param_type == PF_Param_COLOR && definitions[1].uu.id == 2 &&
                  std::strcmp(definitions[1].PF_DEF_NAME, "Color") == 0);

        Pixels input{}, output{};
        input.fill(PF_Pixel{255, 0, 0, 0});
        PF_ParamDef source{}, gain = definitions[0], color{};
        PF_ParamDef* parameters[] = {&source, &gain, &color};
        PF_LayerDef world{};
        world.width = Width;
        world.height = Height;
        world.rowbytes = RowPixels * sizeof(PF_Pixel);
        world.extent_hint.right = Width;
        world.extent_hint.bottom = Height;
        source.param_type = PF_Param_LAYER;
        source.u.ld = world;
        source.u.ld.data = input.data();
        world.data = output.data();
        const auto render = [&] { return run(PF_Cmd_RENDER, &in, &out, parameters, &world, nullptr); };
        gain.u.fs_d.value = 20;
        bool (*connect)() noexcept = nullptr;
        std::uint64_t (*counter)() noexcept = nullptr;
        if (bridge) {
            connect = Symbol<decltype(connect)>(module, "AEHL_BridgeConnect");
            counter = Symbol<decltype(counter)>(module, "AEHL_BridgeCounter");
            CHECK(counter() == IdleCounter && render() != PF_Err_NONE && !iterations);
            bool connected_on_worker = true;
            std::thread worker([&] { connected_on_worker = connect(); });
            worker.join();
            CHECK(!connected_on_worker && !dlopen(argv[3], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW));
            CHECK(connect() && counter() == 0);
        }
        auto* guest = dlopen(argv[3], RTLD_NOLOAD | RTLD_LOCAL | RTLD_NOW);
        CHECK(guest && dlclose(guest) == 0);
        CHECK(render() == PF_Err_NONE && acquires == releases && iterations == 1);
        PrintFrame('A', output);

        gain.u.fs_d.value = 60;
        in.current_time = 2;
        if (bridge) {
            CHECK(counter() == 1 && !connect() && counter() == 1);
            const auto prior_output = output;
            iterate_error = PF_Err_BAD_CALLBACK_PARAM;
            CHECK(render() == iterate_error && counter() == 1 && acquires == releases);
            iterate_error = PF_Err_NONE;
            CHECK(std::memcmp(output.data(), prior_output.data(), sizeof(output)) == 0);
        }
        CHECK(render() == PF_Err_NONE && acquires == releases && iterations == (bridge ? 3u : 2u));
        PrintFrame('B', output);
        if (bridge) {
            CHECK(counter() == 2 && disposals == 3 && !scratch_owned);
            CHECK(run(PF_Cmd_GLOBAL_SETDOWN, &in, &out, nullptr, nullptr, nullptr) == PF_Err_NONE);
            CHECK(counter() == IdleCounter && !connect() && render() != PF_Err_NONE);
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
