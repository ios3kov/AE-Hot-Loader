// Fixed, pointer-free ABI for the last completed shell render callback.
#pragma once
#include <cstdint>

enum class SimplestStage : std::int32_t {
    NotCalled, Busy, Disconnected, OutData, InData, Iterate, AppId, ParamCount,
    Params, Output, InputType, SliderType, Origin, Extent, Opacity,
    InputWorld, OutputWorld, Overlap, Services, InputFormat, OutputFormat,
    NewWorld, ScratchWorld, ScratchOverlap, ScratchFormat, Guest, Dispose,
    Release, Exception, Published
};

struct SimplestRenderDiagnostic {
    std::uint32_t magic = 0x53494d50, version = 1, size = sizeof(SimplestRenderDiagnostic);
    SimplestStage stage = SimplestStage::NotCalled;
    std::int32_t error = 0, detail = 0, calls = 0, completed = 0;
    std::int32_t params = 0, input_type = 0, slider_type = 0;
    std::int32_t input_flags = 0, output_flags = 0, scratch_flags = 0;
    std::int32_t left = 0, top = 0, right = 0, bottom = 0;
};
static_assert(sizeof(SimplestRenderDiagnostic) == 72);
