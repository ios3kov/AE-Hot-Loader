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

#ifdef AEHL_CLASS_CATALOG
// Admission describes an image effect's public SDK contract. It does not
// imply that a PiPL has been installed for this contract or a render worked.
constexpr const char* ClassFailure(std::uint32_t flags, std::uint32_t flags2) {
#define AEHL_CLASS_RULE(reason, m1, v1, m2, v2) \
    if ((flags & (m1)) != (v1) || (flags2 & (m2)) != (v2)) return #reason;
#define AEHL_CLASS_DENY(reason, m1, v1, m2, v2) \
    if ((flags & (m1)) == (v1) && (flags2 & (m2)) == (v2)) return #reason;
#include "GenericClassRules.def"
#undef AEHL_CLASS_RULE
#undef AEHL_CLASS_DENY
    return nullptr;
}
#ifndef AEHL_CATALOG_ENGINE
struct RegisteredProfile { int index; std::uint32_t flags, flags2; };
inline constexpr RegisteredProfile profiles[] = {
#define AEHL_PROFILE(index, first, second) {index, first, second},
#include "GenericProfiles.inc"
#undef AEHL_PROFILE
};
inline constexpr auto profile_count = sizeof(profiles) / sizeof(profiles[0]);
static_assert(profile_count >= 3 && profile_count <= 8192);
constexpr auto ClassKey(std::uint32_t first, std::uint32_t second) {
    return (std::uint64_t{first} << 32) | second;
}
constexpr bool ValidProfileOrder() {
    for (unsigned i = 0; i < profile_count; ++i) {
        if (profiles[i].index != static_cast<int>(i) || ClassFailure(profiles[i].flags, profiles[i].flags2))
            return false;
        if (i && Supports(profiles[i].flags, profiles[i].flags2)) return false;
        if (i >= 3) {
            const auto key = ClassKey(profiles[i].flags, profiles[i].flags2);
            if (key == ClassKey(profiles[1].flags, profiles[1].flags2) ||
                key == ClassKey(profiles[2].flags, profiles[2].flags2)) return false;
            if (i > 3 && key <= ClassKey(profiles[i-1].flags, profiles[i-1].flags2)) return false;
        }
    }
    return profiles[0].flags == shell_flags && profiles[0].flags2 == shell_flags2 &&
           profiles[1].flags == 0x06400013 && profiles[1].flags2 == 0x08b01489 &&
           profiles[2].flags == 0x02008254 && profiles[2].flags2 == 0x08f0148f;
}
static_assert(ValidProfileOrder());
#endif
#endif

#if !defined(AEHL_CLASS_CATALOG) || !defined(AEHL_CATALOG_ENGINE)
// Exact classes keep their own AE declarations. Only class zero has a
// conservative mask dependency that can be refined at QUERY time.
constexpr int SlotIndex(std::uint32_t flags, std::uint32_t flags2) {
    if (Supports(flags, flags2)) return 0;
#ifdef AEHL_CLASS_CATALOG
    const auto key = ClassKey(flags, flags2);
    for (unsigned i = 1; i < 3; ++i)
        if (ClassKey(profiles[i].flags, profiles[i].flags2) == key) return static_cast<int>(i);
    // The first three entries retain their original indices. Additional
    // exact profiles are ordered lexicographically by unsigned flag pair.
    auto low = decltype(profile_count){3}, high = profile_count;
    while (low < high) {
        const auto mid = low + (high-low)/2;
        const auto probe = ClassKey(profiles[mid].flags, profiles[mid].flags2);
        if (probe == key) return static_cast<int>(mid);
        if (probe < key) low = mid+1;
        else high = mid;
    }
    return -1;
#else
    if (flags == 0x06400013 && flags2 == 0x08b01489) return 1;
    if (flags == 0x02008254 && flags2 == 0x08f0148f) return 2;
    return -1;
#endif
}
constexpr bool SlotFits(std::uint32_t flags, std::uint32_t flags2,
                        std::uint32_t guest, std::uint32_t guest2) {
    const int index = SlotIndex(flags, flags2);
    return index >= 0 && (index != 0 || flags2 == shell_flags2) &&
           SlotIndex(guest, guest2) == index;
}
#endif
constexpr bool SupportedGuest(std::uint32_t flags, std::uint32_t flags2) {
#ifdef AEHL_CLASS_CATALOG
    // Engine has no catalog data. GenericSlot checks its own exact PiPL
    // before Attach, and the observer independently checks it before dlopen.
    return !ClassFailure(flags, flags2);
#elif defined(AEHL_GENERIC_SLOTSET)
    return SlotIndex(flags, flags2) >= 0;
#else
    return Supports(flags, flags2);
#endif
}
} // namespace generic_effect
