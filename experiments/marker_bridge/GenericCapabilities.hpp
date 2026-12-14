#pragma once
#include <cstdint>

namespace generic_effect {
// One fixed PiPL. The only permitted difference is a dependency AE explicitly
// allows a plug-in to refine in PF_Cmd_QUERY_DYNAMIC_FLAGS.
inline constexpr std::uint32_t shell_flags = 0x06400013;
inline constexpr std::uint32_t shell_flags2 = 0x08ba1489;
inline constexpr std::uint32_t mask_dependency = 1u << 19;
struct Profile { std::uint32_t flags, flags2, version; };

constexpr bool Supports(std::uint32_t flags, std::uint32_t flags2) {
    return flags == shell_flags &&
           (flags2 == shell_flags2 || flags2 == (shell_flags2 & ~mask_dependency));
}
} // namespace generic_effect
