#include "NativeTaskControl.hpp"

namespace aehl::task_control {
static_assert(sizeof(mach_port_t) == sizeof(std::uint32_t));
static_assert(KERN_SUCCESS == 0);
static_assert(MACH_PORT_DEAD == UINT32_MAX);

OperationResult NativeMachOperations::acquire(int pid) {
    if (!admitted()) return {};
    mach_port_t right = MACH_PORT_NULL;
    const auto result = task_for_pid(mach_task_self(), pid, &right);
    return {Completion::Returned, result, right, 0};
}
OperationResult NativeMachOperations::corroborate(std::uint32_t name) {
    if (!admitted()) return {};
    int pid = 0;
    const auto result = pid_for_task(name, &pid);
    return {Completion::Returned, result, 0, pid};
}
OperationResult NativeMachOperations::terminate(std::uint32_t name) {
    if (!admitted()) return {};
    return {Completion::Returned, task_terminate(name), 0, 0};
}
OperationResult NativeMachOperations::dispose(std::uint32_t name) {
    if (!admitted()) return {};
    return {Completion::Returned, mach_port_deallocate(mach_task_self(), name), 0, 0};
}
} // namespace aehl::task_control
