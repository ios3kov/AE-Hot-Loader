// Compiled only into the validation Agent. The build pins the private root.
// No marker code is run. Agent startup makes one attempt before registering idle.
#include "SelectedResourceConfig.hpp"
#include <cstring>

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
}  // namespace

extern "C" __attribute__((visibility("hidden")))
int AEHotLoader_CopySelectedReference(char* output, std::size_t capacity) noexcept {
    if (!output || !capacity) return -1;
    output[0] = '\0';
    // A failed initialization is sticky too. The image owns the snapshot and
    // all open descriptors until unload. Neither a reader nor idle reopens it.
    static const Reference reference = Prepare();
    if (!reference.snapshot) return -3;
    if (reference.receipt.size() >= capacity) return -2;
    std::memcpy(output, reference.receipt.c_str(), reference.receipt.size() + 1);
    return 0;
}
