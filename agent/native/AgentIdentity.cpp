#include <cstddef>
#include <cstring>
#include <dlfcn.h>

// Address lookup uses this hidden function, so it cannot resolve a different
// Agent's interposed export. No AE/private API or filesystem operation occurs.
extern "C" __attribute__((visibility("hidden")))
int AEHotLoader_CopyAgentImagePath(char* output, std::size_t capacity) noexcept {
    if (!output || capacity == 0) return -1;
    output[0] = '\0';
    Dl_info info{};
    if (dladdr(reinterpret_cast<const void*>(&AEHotLoader_CopyAgentImagePath), &info) == 0 ||
        !info.dli_fname) return -3;
    const auto length = std::strlen(info.dli_fname);
    if (length >= capacity) return -2;
    std::memcpy(output, info.dli_fname, length + 1);
    return 0;
}

#include <cstdint>
#include <libproc.h>
#include <pthread.h>
#include <unistd.h>

// The birth timestamp is read exclusively from this process. A PID alone is reusable.
extern "C" __attribute__((visibility("hidden")))
std::uint64_t AEHotLoader_ProcessBirth() noexcept {
    proc_bsdinfo info{};
    if (!pthread_main_np() ||
        proc_pidinfo(getpid(), PROC_PIDTBSDINFO, 0, &info, sizeof(info)) != sizeof(info) ||
        !info.pbi_start_tvsec || info.pbi_start_tvusec >= 1000000) return 0;
    return info.pbi_start_tvsec * 1000000ULL + info.pbi_start_tvusec;
}
