#pragma once
#include <cstdint>

namespace generic_effect {
inline constexpr std::uint32_t shell_flags = 0x06408257;
inline constexpr std::uint32_t shell_flags2 = 0x08b8148f;
struct Profile { std::uint32_t flags, flags2, version; };

constexpr bool Supports(std::uint32_t flags, std::uint32_t flags2) {
    // Sequence ownership, deep/float worlds, Smart Render, grouping, GUID
    // caching, threaded render, query and flattened sequence interfaces must
    // agree. No legacy render, audio, GPU, mutable sequence or unknown bits.
    constexpr std::uint32_t required = 0x02000010, required2 = 0x08a01409;
    constexpr std::uint32_t automatic = 1u << 17, wide = 1u << 1;
    constexpr std::uint32_t unused_threadsafe = 1u << 22;
    return (flags & required) == required && (flags2 & required2) == required2 &&
           !(flags & ~shell_flags) && !(flags2 & ~(shell_flags2 | automatic | unused_threadsafe)) &&
           (!(flags2 & automatic) || (flags & wide));
}
} // namespace generic_effect
