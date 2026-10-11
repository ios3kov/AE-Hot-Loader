#include "NativeTaskControl.hpp"
#include <Security/SecTask.h>
#include <CoreFoundation/CoreFoundation.h>
#include <cstdio>
#include <cstring>
#include <unistd.h>

namespace {
// Own only Copy/Create results. No borrowed reference is released.
template <typename T> class CFResource final {
public:
    explicit CFResource(T value) noexcept : value_(value) {}
    ~CFResource() { if (value_) CFRelease(value_); }
    CFResource(const CFResource&) = delete;
    CFResource& operator=(const CFResource&) = delete;
    T get() const noexcept { return value_; }
private:
    T value_;
};

int self_entitlement() {
    CFResource<SecTaskRef> task(SecTaskCreateFromSelf(nullptr));
    if (!task.get()) {
        std::puts("{\"status\":\"SELF_TASK_UNAVAILABLE\",\"AE_allowed\":false}");
        return 70;
    }
    CFErrorRef raw_error = nullptr;
    CFResource<CFTypeRef> value(SecTaskCopyValueForEntitlement(
        task.get(), CFSTR("com.apple.security.cs.debugger"), &raw_error));
    CFResource<CFErrorRef> error(raw_error);
    const bool is_boolean = value.get() && CFGetTypeID(value.get()) == CFBooleanGetTypeID();
    const bool enabled = is_boolean &&
        CFBooleanGetValue(static_cast<CFBooleanRef>(value.get()));
    const char* state = error.get() ? "QUERY_ERROR" :
        !value.get() ? "ABSENT" : !is_boolean ? "WRONG_TYPE" :
        enabled ? "BOOLEAN_TRUE" : "BOOLEAN_FALSE";
    std::printf("{\"schema\":1,\"status\":\"SELF_ENTITLEMENT_ONLY\",\"pid\":%d,"
                "\"debugger_entitlement\":\"%s\",\"error_code\":%ld,"
                "\"AE_allowed\":false,\"runtime_allowed\":false,"
                "\"acquisition\":\"NOT_RUN\",\"eligibility\":\"UNKNOWN\","
                "\"authorization\":\"NOT_RUN\"}\n",
                static_cast<int>(getpid()), state,
                error.get() ? static_cast<long>(CFErrorGetCode(error.get())) : 0L);
    if (error.get()) return 70;
    return enabled ? 0 : 2;
}
} // namespace

int main(int argc, char** argv) {
    if (argc == 2 && std::strcmp(argv[1], "--self-entitlement") == 0)
        return self_entitlement();
    if (argc != 2 || std::strcmp(argv[1], "--describe") != 0) {
        std::fputs("{\"status\":\"BLOCKED_BEFORE_LAUNCH\","
                   "\"reason\":\"runtime_routes_unavailable\",\"AE_allowed\":false}\n", stderr);
        return 64;
    }
    aehl::task_control::NativeMachOperations operations;
    aehl::task_control::NativeContinuousClock clock;
    aehl::task_control::Supervisor supervisor(operations, clock, {}, 0);
    // The unchanged native adapter's immutable gate returns before any task API.
    if (operations.admitted() ||
        supervisor.acquire() != aehl::task_control::Result::NotAdmitted ||
        supervisor.receipt_count() != 0) return 70;
    std::puts("{\"schema\":1,\"status\":\"SIGNED_CALLER_PREPARATION_ONLY\","
              "\"AE_allowed\":false,\"runtime_allowed\":false,\"approval_consumed\":false,"
              "\"acquisition\":\"NOT_RUN\",\"authorization\":\"NOT_RUN\","
              "\"eligibility\":\"UNKNOWN\"}");
    return 0;
}
