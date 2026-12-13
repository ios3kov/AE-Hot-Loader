#pragma once
#include <cstdint>
namespace startup_marker {
// Private to our control effect, transported by the documented generic selector.
struct Identity {
    std::uint32_t magic = 0x4145484d;
#ifdef AEHL_REFERENCE_QUEUE
    std::uint32_t version = 3;
    std::uint32_t effect_version = 0;
#else
    std::uint32_t version = 2;
#endif
    char build[96]{};
    std::uint32_t seed = 0;
    std::uint64_t render_calls = 0;
};
} // namespace startup_marker
