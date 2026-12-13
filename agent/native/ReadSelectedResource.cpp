// Standalone reader built by selected_module.py --reference-marker --snapshot.
// This executable has no AE entry point and no code-loading or SDK calls.
#include "SelectedResourceConfig.hpp"
#include <iostream>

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
        std::size_t size = 0;
        for (const auto& file : snapshot->bytes) size += file.second.size();
        const auto stem = scoped::fs::path(snapshot->config.bundle).stem().string();
        const auto binary = scoped::Hash(snapshot->bytes.at("Contents/MacOS/" + stem));
        const auto resource = scoped::Hash(snapshot->bytes.at("Contents/Resources/" + stem + ".rsrc"));
        std::cout << R"({"status":"LOCAL_SNAPSHOT_READY","registration":"NOT_RUN","file_count":)"
                  << snapshot->bytes.size() << R"(,"byte_count":)" << size
                  << R"(,"binary_sha256":")" << binary << R"(","resource_sha256":")" << resource << "\"}\n";
        return std::cout ? 0 : 1;
    } catch (...) {
        return 1;
    }
}
