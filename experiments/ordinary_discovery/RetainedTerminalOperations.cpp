#include "RetainedTerminalOperations.hpp"
#include <mach/mach.h>
#include <type_traits>

namespace aehl::task_control {
namespace {
static_assert(std::is_same_v<mach_port_t, std::uint32_t>);
static_assert(std::is_same_v<kern_return_t, int>);
static_assert(KERN_SUCCESS == 0 && MACH_PORT_NULL == 0 && MACH_PORT_DEAD == UINT32_MAX);
static_assert(std::is_same_v<decltype(&task_for_pid), kern_return_t (*)(mach_port_name_t, int, mach_port_name_t*)>);
static_assert(std::is_same_v<decltype(&pid_for_task), kern_return_t (*)(mach_port_name_t, int*)>);
static_assert(std::is_same_v<decltype(&task_terminate), kern_return_t (*)(task_t)>);
static_assert(std::is_same_v<decltype(&mach_port_deallocate), kern_return_t (*)(ipc_space_t, mach_port_name_t)>);
class PreparedTerminalCalls final : public TerminalNativeCalls {
public:
    bool acquisition_admitted() const noexcept override { return false; }
    bool termination_admitted() const noexcept override { return false; }
    int acquire(int pid, std::uint32_t* output) override {
        if (!acquisition_admitted()) return KERN_FAILURE;
        return task_for_pid(mach_task_self(), pid, output);
    }
    int pid(std::uint32_t name, int* output) override {
        if (!acquisition_admitted()) return KERN_FAILURE;
        return pid_for_task(name, output);
    }
    int terminate(std::uint32_t name) override {
        if (!termination_admitted()) return KERN_FAILURE;
        return task_terminate(name);
    }
    int deallocate(std::uint32_t name) override {
        // Only the ownership-checked veneer can call this private provider.
        return mach_port_deallocate(mach_task_self(), name);
    }
};
}
std::unique_ptr<TerminalApi> make_prepared_retained_terminal_api(OriginalChildIdentity child) {
    return std::make_unique<RetainedTerminalOperations>(std::make_unique<PreparedTerminalCalls>(), child);
}
} // namespace aehl::task_control
