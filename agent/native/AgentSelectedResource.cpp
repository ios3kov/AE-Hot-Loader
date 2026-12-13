// Compiled only into the validation Agent. The build pins the private root.
// No marker code is run. Agent startup makes one attempt before registering idle.
#include "SelectedResourceConfig.hpp"
#include <cstring>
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
                        const char* request, std::uint64_t birth, char* output, std::size_t size) noexcept {
    static std::atomic_flag consumed = ATOMIC_FLAG_INIT;
    if (!pthread_main_np() || !basic || !basic->AcquireSuite || !basic->ReleaseSuite ||
        !context || !owns || !request || !birth || !output || size < 128 ||
        strnlen(request, 65) > 64 || std::strspn(request, "0123456789-") != std::strlen(request) ||
        consumed.test_and_set()) return false;
    const char* stage = "setup";
    try {
        const auto& snapshot = Retained().snapshot;
        mfr::Need(snapshot && snapshot->bytes.size() == 4);
        std::shared_ptr<const mfr::Files> files(snapshot, &snapshot->bytes);
        bool released = true;
        std::string report;
        {
            mfr::Host host(basic, id, context, owns, released);
            report = mfr::Run(host, files, reinterpret_cast<const void*>(&AEHotLoader_RunMfr),
                              request, birth, stage);
        }
        stage = "release";
        mfr::Need(released && report.size() < size);
        std::memcpy(output, report.c_str(), report.size() + 1);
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
