// Compiled only into the validation Agent. The build pins the private root.
// No marker code is run. Agent startup makes one attempt before registering idle.
#include "SelectedResourceConfig.hpp"
#include <cstring>
#ifdef AEHL_SELECTED_ADMISSION
#include "../../experiments/ordinary_discovery/SelectedModule.hpp"
#include <atomic>
#endif
#ifdef AEHL_MFR_BUILD
#include "../../experiments/addressed_agent/MfrAgent.hpp"
#endif

namespace {
struct Reference {
    std::shared_ptr<const selected::Snapshot> snapshot;
    std::string receipt;
};

Reference Prepare() noexcept {
    try {
        selected::Publication store;
        const auto& config = selected_config;
        const auto deadline = selected::Publication::Clock::now() + std::chrono::seconds(2);
        const auto result = store.Publish(config, scoped::fs::path(config.root) / config.bundle,
            deadline, [&] {
                struct stat root {};
                return lstat(config.root.c_str(), &root) == 0 &&
                    static_cast<std::uint64_t>(root.st_dev) == selected_device &&
                    static_cast<std::uint64_t>(root.st_ino) == selected_inode;
            });
        if (result != "LOCAL_SNAPSHOT_READY") return {};
        const auto snapshot = store.Read();
        if (!snapshot) return {};
        const auto info = selected::Describe(*snapshot);
        return {snapshot, result + ":" + snapshot->config.build_id + ":" +
                std::to_string(info.file_count) + ":" + std::to_string(info.byte_count) + ":" +
                info.binary_sha256 + ":" + info.resource_sha256 + ":NOT_RUN"};
    } catch (...) {
        return {};
    }
}
const Reference& Retained() noexcept {
    static const Reference reference = Prepare();
    return reference;
}
}  // namespace

extern "C" __attribute__((visibility("hidden")))
int AEHotLoader_CopySelectedReference(char* output, std::size_t capacity) noexcept {
    if (!output || !capacity) return -1;
    output[0] = '\0';
    // A failed initialization is sticky too. The image owns the snapshot and
    // all open descriptors until unload. Neither a reader nor idle reopens it.
    const auto& reference = Retained();
    if (!reference.snapshot) return -3;
    if (reference.receipt.size() >= capacity) return -2;
    std::memcpy(output, reference.receipt.c_str(), reference.receipt.size() + 1);
    return 0;
}

#ifdef AEHL_MFR_BUILD
extern "C" __attribute__((visibility("hidden")))
bool AEHotLoader_RunMfr(SPBasicSuite* basic, AEGP_PluginID id, const void* context, mfr::Owns owns,
                        const char* request, std::uint64_t birth, bool resume,
                        char* output, std::size_t size) noexcept {
    // Each phase is consumed before the first operation. Only a completely
    // validated cancellation and successful cleanup can unlock the second.
    static std::atomic<unsigned> phase{0};
    unsigned expected = resume ? 2 : 0;
#ifdef AEHL_MFR_RECOVERY
    static mfr::Ticket ticket;
#else
    if (resume) return false;
#endif
    if (!pthread_main_np() || !basic || !basic->AcquireSuite || !basic->ReleaseSuite ||
        !context || !owns || !request || !birth || !output || size < 128 ||
        strnlen(request, 65) > 64 || std::strspn(request, "0123456789-") != std::strlen(request) ||
        !phase.compare_exchange_strong(expected, expected + 1)) return false;
    const char* stage = "setup";
    try {
        const auto& snapshot = Retained().snapshot;
        mfr::Need(snapshot && snapshot->bytes.size() == 4);
        std::shared_ptr<const mfr::Files> files(snapshot, &snapshot->bytes);
        bool released = true;
        std::string report;
        {
            mfr::Host host(basic, id, context, owns, released);
            const auto* anchor = reinterpret_cast<const void*>(&AEHotLoader_RunMfr);
#ifdef AEHL_MFR_RECOVERY
            if (resume) {
                const auto saved = ticket;
                ticket = {};
                stage = "copy-retry";
                char full[256]{};
                mfr::Need(!AEHotLoader_CopySelectedReference(full, sizeof(full)) &&
                          Retained().receipt == full, "receipt-changed");
                report = mfr::Resume(host, files, anchor, request, birth, stage, saved);
            } else {
                report = mfr::CancelFirst(host, files, anchor, request, birth, stage, ticket,
                                          AEHotLoader_CopySelectedReference);
            }
#else
            const auto fixture = mfr::PrepareFixture(host, anchor, stage);
            report = mfr::Run(host, files, anchor, request, birth, stage, fixture);
#endif
        }
        stage = "release";
        mfr::Need(released, "suite-release");
#ifdef AEHL_MFR_READER_LEASE
        stage = "reader-lease";
        mfr::Reader().Report(report, resume);
#endif
        mfr::Need(report.size() < size, "receipt-size");
        std::memcpy(output, report.c_str(), report.size() + 1);
#ifdef AEHL_MFR_RECOVERY
        if (!resume) phase.store(2);
#endif
        return true;
    } catch (const mfr::Refusal& refusal) {
        std::snprintf(output, size, "{\"status\":\"REFUSED\",\"stage\":\"%s\",\"reason\":\"%s\"}",
                      refusal.stage ? refusal.stage : stage, refusal.reason.c_str());
        return true;
    } catch (...) {
        std::snprintf(output, size, "{\"status\":\"REFUSED\",\"stage\":\"%s\"}", stage);
        return true;
    }
}
#endif

#ifdef AEHL_MFR_READER_LEASE
extern "C" __attribute__((visibility("hidden")))
bool AEHotLoader_AbortMfrLease() noexcept {
    return pthread_main_np() && mfr::Reader().Release();
}
#endif

#ifdef AEHL_SELECTED_ADMISSION
// There is no admission success or dispatch branch. The sole call rechecks
// the exact startup snapshot and reports the first reason to refuse.
extern "C" __attribute__((visibility("hidden")))
const char* AEHotLoader_CheckAdmission(SPBasicSuite* basic, const void* context, bool (*owns)(const void*),
                                       A_long* count) noexcept {
    static std::atomic_flag consumed = ATOMIC_FLAG_INIT;
    static char reason[64]{};
    if (!count || !context || !owns || consumed.test_and_set()) return nullptr;
    *count = -1;
    try {
        const auto deadline = selected::Publication::Clock::now() + std::chrono::seconds(2);
        const auto& reference = Retained();
        const auto result = selected::CheckAdmission(basic, reference.snapshot, deadline,
                                                      [&] { return owns(context); });
        if (result.reason.empty() || result.reason.size() >= sizeof(reason)) return nullptr;
        std::memcpy(reason, result.reason.c_str(), result.reason.size() + 1);
        *count = result.count;
        return reason;
    } catch (...) { return nullptr; }
}
#endif
