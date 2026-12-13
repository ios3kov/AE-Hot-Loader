#pragma once
// The validation profile follows the 7666 host string contract. V2 retains
// its independent, stricter bridge parser. No script data enters diagnostics.
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include <array>
#include <string>

namespace mfr {
struct Refusal {
    std::string reason;
    const char* stage = nullptr;
};
inline void Need(bool ok, const char* reason = "sdk-call") { if (!ok) throw Refusal{reason}; }

using ScriptBuffer = std::array<char, 4096>;

inline const char* ReadHandle(const AEGP_MemorySuite1& memory, AEGP_MemHandle handle,
                              ScriptBuffer& buffer) noexcept {
    AEGP_MemSize size = 0;
    if (memory.AEGP_GetMemHandleSize(handle, &size)) return "size-read";
    if (size < 1 || size > buffer.size()) return "size";
    void* data = nullptr;
    if (memory.AEGP_LockMemHandle(handle, &data)) return "lock";
    const char* failure = "data";
    if (data) {
        // Allocation capacity is not string length. Read only the C string,
        // including its terminator, while the SDK handle is locked.
        const auto* source = static_cast<const volatile char*>(data);
        failure = "unterminated";
        for (std::size_t i = 0; i < size; ++i) {
            buffer[i] = source[i];
            if (!buffer[i]) { failure = nullptr; break; }
        }
    }
    return memory.AEGP_UnlockMemHandle(handle) ? "unlock" : failure;
}

inline std::string ExecuteScript(SPBasicSuite* basic, AEGP_PluginID id, const std::string& program) {
    Need(basic && basic->AcquireSuite && basic->ReleaseSuite && !program.empty() &&
         program.size() <= 32768 && program.find('\0') == std::string::npos, "script-api");
    const AEGP_UtilitySuite6* utility = nullptr;
    const AEGP_MemorySuite1* memory = nullptr;
    Need(!basic->AcquireSuite(kAEGPUtilitySuite, kAEGPUtilitySuiteVersion6,
                              reinterpret_cast<const void**>(&utility)), "utility-acquire");
    // Until both suites and both handles are released, avoid allocation and
    // exceptions. Keep the first failure and still try every owed cleanup.
    const bool acquired = !basic->AcquireSuite(kAEGPMemorySuite, kAEGPMemorySuiteVersion1,
                                               reinterpret_cast<const void**>(&memory));
    ScriptBuffer answer{}, diagnostic{};
    AEGP_MemHandle result = nullptr, error = nullptr;
    A_Boolean available = FALSE;
    const char* failure = nullptr;
    const char* field = "";
    if (!acquired) failure = "memory-acquire";
    else if (!utility || !memory || !utility->AEGP_IsScriptingAvailable || !utility->AEGP_ExecuteScript ||
             !memory->AEGP_FreeMemHandle || !memory->AEGP_GetMemHandleSize ||
             !memory->AEGP_LockMemHandle || !memory->AEGP_UnlockMemHandle) failure = "script-api";
    else if (utility->AEGP_IsScriptingAvailable(&available)) failure = "scripting-query";
    else if (!available) failure = "scripting-disabled";
    else if (utility->AEGP_ExecuteScript(id, program.c_str(), FALSE, &result, &error)) failure = "execute-failed";
    else if (result && result == error) failure = "alias-handles";
    else if (error && (failure = ReadHandle(*memory, error, diagnostic))) field = "error-";
    else if (error && diagnostic[0]) failure = "script-error";
    else if (!result) failure = "missing-result";
    else if ((failure = ReadHandle(*memory, result, answer))) field = "result-";
    if (result && memory->AEGP_FreeMemHandle(result) && !failure) failure = "result-free";
    if (error && error != result && memory->AEGP_FreeMemHandle(error) && !failure) failure = "error-free";
    if (acquired && basic->ReleaseSuite(kAEGPMemorySuite, kAEGPMemorySuiteVersion1) && !failure)
        failure = "memory-release";
    if (basic->ReleaseSuite(kAEGPUtilitySuite, kAEGPUtilitySuiteVersion6) && !failure)
        failure = "utility-release";
    if (failure) throw Refusal{std::string(field) + failure};
    return answer.data();
}
} // namespace mfr
