#include "NativeTaskControl.hpp"
#include <cstdio>
#include <cstring>

// Preparation executable: deliberately no PID/path/live-operation argument.
// The dormant Mach adapter is compiled, but this entry point never calls it.
int main(int argc, char** argv) {
    const bool describe = argc == 2 && std::strcmp(argv[1], "--describe") == 0;
    if (!describe) {
        std::fputs("{\"status\":\"BLOCKED_BEFORE_LAUNCH\",\"reason\":\"runtime_routes_unavailable\","
                   "\"AE_allowed\":false,\"runtime_allowed\":false}\n", stderr);
        return 64;
    }
    aehl::task_control::NativeMachOperations native;
    if (native.admitted()) return 70;
    aehl::task_control::NativeContinuousClock clock;
    aehl::task_control::Supervisor supervisor(native, clock, {}, 0);
    // Compile the core into the preparation executable and check its admission
    // guard. This returns before clock or task API calls; no child exists here.
    if (supervisor.acquire() != aehl::task_control::Result::NotAdmitted ||
        supervisor.receipt_count() != 0) return 70;
    std::puts("{\"schema\":1,\"status\":\"NATIVE_PREPARATION_ONLY\","
              "\"AE_allowed\":false,\"runtime_allowed\":false,\"approval_consumed\":false,"
              "\"acquisition\":\"NOT_RUN\",\"child_lifecycle\":\"NOT_IMPLEMENTED\","
              "\"final_reap\":\"NOT_PROVED\",\"task_api_adapter\":\"COMPILED_UNADMITTED\"}");
    return 0;
}
