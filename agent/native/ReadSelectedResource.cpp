// Standalone reader. Only the separate --executable build may load our exact
// private copy. Neither build invokes registration, EffectMain or an AE API.
#include "SelectedResourceConfig.hpp"
#include <iostream>
#ifdef AEHL_CHECK_EXECUTABLE
#include "SelectedExecutable.hpp"
#include <thread>

static bool CheckExecutable(const std::shared_ptr<const selected::Snapshot>& snapshot,
                            selected::Publication::Clock::time_point deadline) {
    if (snapshot->config.root != selected_config.root || !snapshot->RecheckHeld() ||
        selected::Publication::Clock::now() >= deadline) return false;
    std::unique_ptr<void, decltype(&dlclose)> initial(
        dlopen(snapshot->Binary().c_str(), RTLD_NOW | RTLD_LOCAL | RTLD_FIRST), &dlclose);
    if (!initial) return false;
    selected::Executable owner;
    if (!owner.Acquire(snapshot, deadline) || dlclose(initial.release()) != 0) return false;
    auto first = owner.Read(), second = owner.Read();
    if (!first || !second || !owner.Cancel() || owner.Read() || owner.Close()) return false;
    bool other = false;
    std::thread worker([&] { other = second->Verify(); });
    const bool local = first->Verify();
    worker.join();
    second.reset();
    if (owner.Close()) return false;
    first.reset();
    return owner.Close() && local && other && selected::Publication::Clock::now() < deadline;
}
#endif

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    try {
        auto config = selected_config;
        config.root = argv[1];
        selected::Publication store;
        const auto deadline = selected::Publication::Clock::now() + std::chrono::seconds(5);
        const auto result = store.Publish(config, scoped::fs::path(config.root) / config.bundle,
            deadline, [&] {
                return scoped::Hash(scoped::Read(argv[2], 1024 * 1024)) == argv[3];
            });
        if (result != "LOCAL_SNAPSHOT_READY") {
            std::cerr << result << '\n';
            return 1;
        }
        const auto snapshot = store.Read();
        if (!snapshot) return 1;
        const auto info = selected::Describe(*snapshot);
#ifdef AEHL_CHECK_EXECUTABLE
        if (!CheckExecutable(snapshot, deadline)) return 1;
        std::cout << R"({"status":"LOCAL_EXECUTABLE_RELEASED","readers":2,)";
#else
        std::cout << R"({"status":"LOCAL_SNAPSHOT_READY",)";
#endif
        std::cout << R"("registration":"NOT_RUN","file_count":)"
                  << info.file_count << R"(,"byte_count":)" << info.byte_count
                  << R"(,"binary_sha256":")" << info.binary_sha256
                  << R"(","resource_sha256":")" << info.resource_sha256 << "\"}\n";
        return std::cout ? 0 : 1;
    } catch (...) {
        return 1;
    }
}
