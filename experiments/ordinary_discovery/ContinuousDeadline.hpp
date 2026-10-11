#pragma once
#include "TaskControlSupervisor.hpp"
#include <mach/mach_time.h>
#include <limits>

namespace aehl::task_control {
// duration: nanoseconds; timebase: ns/tick = numer/denom; result: boot ticks.
// Round upward so conversion never creates an earlier-than-requested deadline.
inline bool deadline_from_ns(std::uint64_t now, std::uint64_t duration,
                             std::uint32_t numer, std::uint32_t denom,
                             std::uint64_t& output) noexcept {
    if (!duration || !numer || !denom) return false;
    const auto maximum = std::numeric_limits<std::uint64_t>::max();
    const auto whole = duration / numer;
    if (whole > maximum / denom) return false;
    const auto base = whole * denom;
    // remainder < numer <= UINT32_MAX; this product fits in uint64_t.
    const auto product = (duration % numer) * static_cast<std::uint64_t>(denom);
    const auto fractional = product / numer + (product % numer != 0);
    if (base > maximum - fractional) return false;
    const auto ticks = base + fractional;
    if (!ticks || now > maximum - ticks) return false;
    output = now + ticks;
    return true;
}
class PendingContinuousClock final : public Clock {
public:
    std::uint64_t ticks() noexcept override { return mach_continuous_time(); }
};
inline bool native_deadline(std::uint64_t duration_ns, std::uint64_t& sampled,
                            mach_timebase_info_data_t& timebase,
                            std::uint64_t& deadline) noexcept {
    mach_timebase_info_data_t candidate{};
    if (mach_timebase_info(&candidate) != 0 || !candidate.numer || !candidate.denom) return false;
    const auto now = mach_continuous_time();
    std::uint64_t result = 0;
    if (!deadline_from_ns(now, duration_ns, candidate.numer, candidate.denom, result)) return false;
    sampled = now; timebase = candidate; deadline = result;
    return true;
}
} // namespace aehl::task_control
