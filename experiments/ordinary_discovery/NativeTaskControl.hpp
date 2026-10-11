#pragma once

#include "TaskControlSupervisor.hpp"
#include <mach/mach.h>
#include <mach/mach_time.h>

namespace aehl::task_control {

class NativeContinuousClock final : public Clock {
public:
    std::uint64_t ticks() noexcept override { return mach_continuous_time(); }
};

// Prepared API adapter, permanently unadmitted in this candidate. There is no
// CLI/env/config switch or public mutator for admission. Enabling a later build
// requires a reviewed native lifecycle and acquisition service envelope.
class NativeMachOperations final : public Operations {
public:
    bool admitted() const noexcept override { return runtime_admitted_; }
    OperationResult acquire(int pid) override;
    OperationResult corroborate(std::uint32_t name) override;
    OperationResult terminate(std::uint32_t name) override;
    OperationResult dispose(std::uint32_t name) override;
private:
    const bool runtime_admitted_ = false;
};
} // namespace aehl::task_control
