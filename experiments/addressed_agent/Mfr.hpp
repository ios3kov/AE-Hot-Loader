#pragma once
// Private to the two validation images, compiled together against the same
// libc++. PF_Cmd_COMPLETELY_GENERAL carries no executable callback.
#include "../startup_calibration/MarkerCore.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <map>
#include <memory>
#include <string>

namespace mfr {
constexpr char Build[] = AEHL_MFR_BUILD;
static_assert(sizeof(Build) == 33);
// Keep display and match names within the host's item/layer and stream
// limits. Exchange and frame hashes still require the full build identity.
template<std::size_t Digits, std::size_t N>
constexpr auto Label(const char (&prefix)[N]) {
    static_assert(Digits < sizeof(Build));
    std::array<char, N + Digits> value{};
    for (std::size_t i = 0; i < N-1; ++i) value[i] = prefix[i];
    for (std::size_t i = 0; i < Digits; ++i) value[N-1+i] = Build[i];
    return value;
}
constexpr auto Title = Label<12>("AEHL MFR ");
constexpr auto MatchBytes = Label<22>("AEHL.MFR.");
constexpr const char* Match = MatchBytes.data();
constexpr unsigned Count = 23;
using Files = std::map<std::string, std::string>;
inline std::uint64_t Now() noexcept {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
}

struct Slot {
    std::atomic<bool> claimed{false}, done{false};
    std::uint64_t thread{}, render_start{}, read_start{}, read_end{}, render_end{};
    std::uint32_t seed{};
};

struct Session {
    explicit Session(std::shared_ptr<const Files> data) : files(std::move(data)) {}
    const std::shared_ptr<const Files> files;
    std::atomic<bool> open{false}, fault{false};
    std::atomic<unsigned> active{0};
#ifdef AEHL_MFR_RECOVERY
    std::atomic<bool> reserved{false};
#endif
    std::array<Slot, Count> slots;
};

enum class Action : std::uint32_t { Identify = 1, Arm = 2, Disarm = 3, Reserve = 4, Cancel = 5 };
struct Exchange {
    std::uint32_t magic = 0x414d4652, size = sizeof(Exchange), version = 1;
    Action action = Action::Identify;
    char build[sizeof(Build)] = AEHL_MFR_BUILD;
    const void* agent_anchor = nullptr; // Identity check only. Never called.
    std::weak_ptr<Session> session;
    std::uint64_t registrations = 0, registered_at = 0;
    bool accepted = false;
#ifdef AEHL_MFR_READER_LEASE
    const void* effect_main = nullptr;
    const void* registration = nullptr;
#endif
#ifdef AEHL_MFR_RECOVERY
    bool unbound = false;
#endif
};

inline bool Hash(const Files& files, const std::uint8_t* prefix, CC_LONG length,
                 std::uint8_t* digest) noexcept {
    CC_SHA256_CTX ctx;
    if (!CC_SHA256_Init(&ctx) || !CC_SHA256_Update(&ctx, prefix, length)) return false;
    for (const auto& file : files)
        if (!CC_SHA256_Update(&ctx, file.second.data(), static_cast<CC_LONG>(file.second.size()))) return false;
    return CC_SHA256_Final(digest, &ctx) != 0;
}

// The pre-queue recovery probe computes the same first challenge as Render.
inline bool Challenge(const Files& files, int frame, std::uint8_t (&prefix)[35],
                      std::uint32_t& seed) noexcept {
    if (frame < 1 || frame > static_cast<int>(Count)) return false;
    std::size_t bytes = 0;
    for (const auto& file : files) {
        if (file.second.size() > 65536 - bytes) return false;
        bytes += file.second.size();
    }
    if (!bytes) return false;
    std::memcpy(prefix, Build, 32);
    prefix[32] = static_cast<std::uint8_t>(frame);
    std::uint8_t digest[CC_SHA256_DIGEST_LENGTH]{};
    if (!Hash(files, prefix, 33, digest)) return false;
    seed = (digest[0] << 16) | (digest[1] << 8) | digest[2];
    return true;
}

// Every output pixel is an independent challenge of all four immutable files.
// No wait, render-thread host call, file I/O, or mutable sequence data.
inline bool Texture(const Files& files, int frame, void* data, int stride, std::uint32_t& seed) noexcept {
    if (!data || stride < 256 || stride > 65536) return false;
    std::uint8_t prefix[35]{}, digest[CC_SHA256_DIGEST_LENGTH]{};
    if (!Challenge(files, frame, prefix, seed)) return false;
    if (!startup_marker::Render(data, 64, 48, stride, seed)) return false;
    for (unsigned y = 0; y != 48; ++y) {
        auto* row = static_cast<std::uint8_t*>(data) + stride * y;
        for (unsigned x = 0; x != 64; ++x) {
            prefix[33] = x;
            prefix[34] = y;
            if (!Hash(files, prefix, 35, digest)) return false;
            for (unsigned c = 0; c != 3; ++c) row[4*x+1+c] ^= digest[c];
        }
    }
    return true;
}
} // namespace mfr
