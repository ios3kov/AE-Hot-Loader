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

// Exact classes keep their own AE declarations. Only class zero has a
// conservative mask dependency that can be refined at QUERY time.
constexpr int SlotIndex(std::uint32_t flags, std::uint32_t flags2) {
    if (Supports(flags, flags2)) return 0;
    if (flags == 0x06400013 && flags2 == 0x08b01489) return 1;
    if (flags == 0x02008254 && flags2 == 0x08f0148f) return 2;
    return -1;
}
constexpr bool SlotFits(std::uint32_t flags, std::uint32_t flags2,
                        std::uint32_t guest, std::uint32_t guest2) {
    const int index = SlotIndex(flags, flags2);
    return index >= 0 && (index != 0 || flags2 == shell_flags2) &&
           SlotIndex(guest, guest2) == index;
}
constexpr bool SupportedGuest(std::uint32_t flags, std::uint32_t flags2) {
#ifdef AEHL_GENERIC_SLOTSET
    return SlotIndex(flags, flags2) >= 0;
#else
    return Supports(flags, flags2);
#endif
}
} // namespace generic_effect
