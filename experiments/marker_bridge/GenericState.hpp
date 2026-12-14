#pragma once
#include <cstdint>

namespace generic_effect {
// Borrowed only during one synchronous call by the authenticated observer.
// The shell never retains pointers to the selection or the observer's data.
struct File {
    const char* relative;
    const char* sha256;
};
struct Selection {
    const char* root;       // Absolute private directory
    const char* bundle;     // Single .plugin component
    const char* entry;      // PiPL ma64 without Mach-O underscore
    const char* sha256;     // Signed executable
    const char* uuid;       // arm64 UUID, 32 lowercase hex digits
    const char* version;
    const char* match;
    const char* name;
    std::uint32_t flags, flags2, effect_version;
    const File* files;
    std::uint32_t count;
};
struct State {
#ifdef AEHL_GENERIC_UNIVERSAL
    std::uint32_t magic = 0x47454e31, version = 2;
    std::uint64_t query_enter = 0, query_exit = 0, pre_enter = 0, pre_exit = 0;
    std::int32_t query_error = 0, pre_error = 0, dispatch_error = 0;
    enum Stage : std::uint32_t { None, QueryEnter, QueryExit, PreEnter, PreExit } stage = None;
#else
    std::uint32_t magic = 0x47454e31, version = 1;
#endif
    std::uint32_t phase = 0; // 0 unused, 1 connecting, 2 ready, 3 closed/refused
    std::uint32_t flags = 0, flags2 = 0, effect_version = 0, params = 0;
    std::uint64_t global = 0, parameters = 0, sequences = 0, renders = 0;
    std::uint64_t pre_renders = 0, smart_renders = 0, failures = 0;
    std::int32_t error = 0, command = 0;
};
using Connect = bool (*)(const Selection*) noexcept;
using ReadState = bool (*)(State*) noexcept;
} // namespace generic_effect
