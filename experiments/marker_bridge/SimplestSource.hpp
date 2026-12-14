// Shared by the isolated bridge and the read-only panel admission check.
#pragma once
#include "../../agent/native/SelectedResource.hpp"
#include <array>
#include <sys/xattr.h>

namespace simplest {
struct Source {
    using Path = scoped::fs::path;
    explicit Source(const Path& directory) : root(directory) {}
    Path root, bundle = root / "Simplest.plugin", binary = bundle / "Contents/MacOS/Simplest";
    selected::Selection held;
    struct stat file{};
    const selected::Files files{
        {"Contents/Info.plist", "fd834570c40e049232cc083333a560c065318805878b682fba7f1da139dcf6c9"},
        {"Contents/MacOS/Simplest", "20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b"},
        {"Contents/PkgInfo", "e13c5afd5f73acd972f0bc6472b86b8b0adf50bb82ed19a4680978469d45675a"},
        {"Contents/Resources/Simplest.rsrc", "7bde50d4c31f3d5fc5612523e4b9f61b6694987ae02d434f43b347a54470ff00"},
        {"Contents/_CodeSignature/CodeResources", "e9e1927c93846a74309e0913a205760223dcf20bf1d13a2bd49e848d231f5997"},
    };

    static bool Safe(const Path& path) {
        scoped::NoLinks(path);
        return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
               errno == ENOATTR;
    }
    bool Check() const {
        if (!held.Unchanged(true)) return false;
        for (const auto& [name, hash] : files) {
            const auto path = bundle / name;
            const bool executable = path == binary;
            struct stat info{};
            if (!held.Identify(path, info) || (info.st_mode & 07777) != (executable ? 0500 : 0400) ||
                scoped::Hash(held.ReadFile(path, executable ? 491600 : 8192)) != hash) return false;
        }
        return held.Unchanged(true);
    }
    bool Capture() {
        const std::array<Path, 6> dirs{root, bundle, bundle / "Contents", bundle / "Contents/MacOS",
                                       bundle / "Contents/Resources", bundle / "Contents/_CodeSignature"};
        std::set<Path> expected;
        for (const auto& dir : dirs) {
            scoped::OwnedEvidence(dir);
            if (!Safe(dir)) return false;
            held.Pin(dir, true);
            if (dir != root) expected.insert(dir);
        }
        for (const auto& item : files) {
            const auto path = bundle / item.first;
            if (!Safe(path)) return false;
            held.Pin(path, false);
            expected.insert(path);
        }
        for (const auto& item : scoped::fs::recursive_directory_iterator(root))
            if (item.is_symlink() || !expected.erase(item.path())) return false;
        return expected.empty() && held.Identify(binary, file) && Check();
    }
};
} // namespace simplest
