// Isolated visibility measurement only. No project, effect or registry operations.
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "ProbeConfig.hpp"
#include "Protocol.hpp"
#include "../ordinary_discovery/ResourcePassJournal.hpp"
#include <chrono>
#include <climits>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <filesystem>
#include <libproc.h>
#include <mach-o/dyld.h>
#include <pthread.h>
#include <type_traits>
// Reuse public suite/handle ownership and exclusive control-file helpers.
// We do not call this legacy header's unrelated project snapshot functions.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wunused-function"
#include "../ordinary_discovery/PicaProbeHost.hpp"
#pragma clang diagnostic pop

namespace {
using Clock = std::chrono::steady_clock;
Clock::time_point deadline;
binding_probe::Probe probe;
std::string owner, challenge;

std::string RandomHex() {
    unsigned char bytes[16];
    arc4random_buf(bytes, sizeof(bytes));
    std::string result;
    const char* alphabet = "0123456789abcdef";
    for (auto b : bytes) { result += alphabet[b >> 4]; result += alphabet[b & 15]; }
    return result;
}

std::string Process() {
    proc_bsdinfo info{};
    Require(proc_pidinfo(getpid(), PROC_PIDTBSDINFO, 0, &info, sizeof(info)) == sizeof(info)
            && info.pbi_start_tvsec > 0 && info.pbi_start_tvusec < 1000000, "birth");
    return std::to_string(getpid()) + ":" +
        std::to_string(info.pbi_start_tvsec * 1000000ULL + info.pbi_start_tvusec);
}

// JSX files inherit the host umask. Read only a fixed-size, owned regular file
// in the private directory. Its bytes are never interpolated into a script.
bool Ready() {
    namespace io = resource_pass::journal_detail;
    if (!ExistsControl(control, "ready.txt")) return false;
    auto dir = io::Directory(control);
    io::Fd file(openat(dir.get(), "ready.txt", O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC));
    auto st = io::Stat(file.get());
    char bytes[33];
    Require(S_ISREG(st.st_mode) && st.st_uid == geteuid() && st.st_nlink == 1 &&
            st.st_size == sizeof(bytes) && read(file.get(), bytes, sizeof(bytes)) == sizeof(bytes) &&
            std::string(bytes, sizeof(bytes)) == std::string(build) + "\n", "ready");
    return true;
}

bool Conflict(bool claimed = true) {
    return ExistsControl(control, "conflict.txt") || ExistsControl(control, "panel.revoked") ||
           (claimed && (ExistsControl(control, "panel.ticket") ||
                        ReadControl(control, "panel.claim", 256) != challenge)) ||
           ReadControl(control, "owner.txt", 256) != owner ||
           owner.find(std::string(build) + ":" + Process() + ":") != 0;
}

std::string Text(const AEGP_MemorySuite1* m, AEGP_MemHandle handle) {
    AEGP_MemSize size = 0;
    Require(!m->AEGP_GetMemHandleSize(handle, &size) && size && size <= 256, "size");
    void* ptr = nullptr;
    Require(!m->AEGP_LockMemHandle(handle, &ptr), "lock");
    char result[256]{};
    if (ptr) std::memcpy(result, ptr, size);
    Require(!m->AEGP_UnlockMemHandle(handle) && ptr && strnlen(result, size) < size,
            "invalid result");
    return result;
}

std::string Execute(const std::string& script) {
    Suite<AEGP_UtilitySuite6> utility(basic, kAEGPUtilitySuite, kAEGPUtilitySuiteVersion6);
    Suite<AEGP_MemorySuite1> memory(basic, kAEGPMemorySuite, kAEGPMemorySuiteVersion1);
    const auto* m = memory.value;
    A_Boolean available = FALSE;
    Require(m->AEGP_FreeMemHandle && m->AEGP_GetMemHandleSize && m->AEGP_LockMemHandle &&
            m->AEGP_UnlockMemHandle && utility.value->AEGP_IsScriptingAvailable &&
            utility.value->AEGP_ExecuteScript &&
            !utility.value->AEGP_IsScriptingAvailable(&available) && available &&
            Clock::now() < deadline && !Conflict(), "scripting unavailable");
    Handles handles{m};
    Require(!utility.value->AEGP_ExecuteScript(plugin_id, script.c_str(), FALSE,
            &handles.result, &handles.error) && handles.result, "script");
    const auto result = Text(m, handles.result);
    Require(!handles.error || Text(m, handles.error).empty(), "script error");
    handles.release_checked();
    memory.release_checked();
    utility.release_checked();
    return result;
}

A_Err Idle(AEGP_GlobalRefcon, AEGP_IdleRefcon, A_long*) {
    if (!pthread_main_np() || consumed) return 0;
    try {
        const bool expired = Clock::now() >= deadline;
        const bool ready = !expired && Ready();
        if (!expired && !ready) return 0;
        const bool matched = probe.run(ready, Conflict(), expired, challenge, reply, Execute);
        consumed = true;
        const bool visible = matched && Clock::now() < deadline && !Conflict();
        SaveControl(control, "terminal.txt", std::string(visible ? "VISIBLE\n" : "REFUSED\n") +
                    challenge + "\n");
    } catch (...) {
        consumed = true;
        try { SaveControl(control, "terminal.txt", "REFUSED\n"); } catch (...) {}
    }
    return 0;
}
static_assert(std::is_same_v<decltype(&Idle), AEGP_IdleHook>);
}

extern "C" __attribute__((visibility("default")))
A_Err EntryPointFunc(SPBasicSuite* suites, A_long, A_long, AEGP_PluginID id, AEGP_GlobalRefcon*) {
    const char* token = std::getenv("AEHL_BINDING_PROBE");
    if (!token || std::strcmp(token, build) || !pthread_main_np() || !suites) return 0;
    try {
        if (CanonicalExecutable() != host) return 0;
        PrivateDirectory(control);
        const auto candidate = std::string(build) + ":" + Process() + ":" + RandomHex();
        try {
            SaveControl(control, "owner.txt", candidate);
        } catch (...) {
            SaveControl(control, "conflict.txt", "REFUSED\n");
            return 0;
        }
        owner = candidate;
        challenge = owner + ":" + RandomHex();
        Require(!Conflict(false) && !ExistsControl(control, "panel.claim") &&
                !ExistsControl(control, "ready.tmp") && !ExistsControl(control, "ready.txt") &&
                !ExistsControl(control, "terminal.txt"), "stale run");
        basic = suites;
        plugin_id = id;
        deadline = Clock::now() + std::chrono::seconds(120);
        Suite<AEGP_RegisterSuite5> registration(basic, kAEGPRegisterSuite, kAEGPRegisterSuiteVersion5);
        Require(registration.value->AEGP_RegisterIdleHook &&
                !registration.value->AEGP_RegisterIdleHook(id, Idle, nullptr), "idle");
        registration.release_checked();
        SaveControl(control, "panel.ticket", challenge);
    } catch (...) { consumed = true; }
    return 0;
}
