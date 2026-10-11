#include "PendingNativeOperations.hpp"
#include <mach/mach.h>
#include <type_traits>

namespace aehl::task_control {
namespace {
static_assert(std::is_same_v<mach_port_t, std::uint32_t>);
static_assert(KERN_SUCCESS == 0 && MACH_PORT_NULL == 0 && MACH_PORT_DEAD == UINT32_MAX);
class PreparedSystemApi final : public AcquisitionApi {
public:
    bool acquisition_admitted() const noexcept override { return false; }
    int acquire(int pid, std::uint32_t* output) override {
        if (!acquisition_admitted()) return KERN_FAILURE;
        return task_for_pid(mach_task_self(), pid, output);
    }
    int pid(std::uint32_t name, int* output) override {
        if (!acquisition_admitted()) return KERN_FAILURE;
        return pid_for_task(name, output);
    }
    int deallocate(std::uint32_t name) override {
        // Provider is inaccessible outside this translation unit; only the
        // ownership-checked veneer above can dispatch cleanup of a recorded right.
        return mach_port_deallocate(mach_task_self(), name);
    }
};
}
std::unique_ptr<Operations> make_prepared_native_operations(ChildBinding binding) {
    return std::make_unique<PendingNativeOperations>(std::make_unique<PreparedSystemApi>(), binding);
}
} // namespace aehl::task_control
