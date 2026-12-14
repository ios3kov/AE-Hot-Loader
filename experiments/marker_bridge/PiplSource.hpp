#pragma once
#include "../../agent/native/MarkerImage.hpp"
#include <sys/xattr.h>

// Compile-time fixture only. No discovery or fallback to an arbitrary legacy
// PiPL entry. The builder verifies the signed resource and pins all four files.
namespace pipl_marker {
inline bool Accept(const scoped::Config& c) {
    const auto hex = [](const std::string& text, std::size_t size) {
        return text.size() == size && text.find_first_not_of("0123456789abcdef") == text.npos;
    };
    const auto stem = "AEHLMarker" + c.build_id.substr(0, 12);
    if (!hex(c.build_id, 32) || !hex(c.commit, 40) || !c.token.empty() ||
        !c.host_executable.empty() || !c.evidence.empty() || c.files.size() != 4 ||
        c.root.find('\0') != c.root.npos || scoped::fs::path(c.root).filename() != "private" ||
        c.bundle != stem + ".plugin" || c.match != "AEHL.M." + c.build_id.substr(0, 24)) return false;
    for (const auto& key : std::array<std::string, 4>{"Contents/Info.plist", "Contents/MacOS/" + stem,
            "Contents/Resources/" + stem + ".rsrc", "Contents/_CodeSignature/CodeResources"}) {
        const auto it = c.files.find(key);
        if (it == c.files.end() || !hex(it->second, 64)) return false;
    }
    return true;
}

class Source {
    using Path = scoped::fs::path;
    const scoped::Config config_;
    selected::Selection held_;
    struct stat file_{};

    static bool Safe(const Path& path) {
        scoped::NoLinks(path);
        return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
               errno == ENOATTR;
    }
public:
    const Path bundle, binary;
    explicit Source(const scoped::Config& c)
        : config_(c), bundle(Path(c.root) / c.bundle), binary(bundle / "Contents/MacOS" / bundle.stem()) {}

    bool Capture() {
        if (!Accept(config_)) return false;
        const Path root(config_.root);
        std::set<Path> expected;
        for (const auto& dir : std::array<Path, 6>{root, bundle, bundle / "Contents",
                bundle / "Contents/MacOS", bundle / "Contents/Resources", bundle / "Contents/_CodeSignature"}) {
            scoped::OwnedEvidence(dir);
            if (!Safe(dir)) return false;
            held_.Pin(dir, true);
            if (dir != root) expected.insert(dir);
        }
        for (const auto& item : config_.files) {
            const auto path = bundle / item.first;
            if (!Safe(path)) return false;
            held_.Pin(path, false);
            expected.insert(path);
        }
        for (const auto& entry : scoped::fs::recursive_directory_iterator(root))
            if (entry.is_symlink() || !expected.erase(entry.path())) return false;
        return expected.empty() && held_.Identify(binary, file_) && Check();
    }
    bool Check() const {
        if (!held_.Unchanged(true)) return false;
        for (const auto& [name, hash] : config_.files) {
            const auto path = bundle / name;
            struct stat info{};
            if (!held_.Identify(path, info) || (info.st_mode & 07777) != (path == binary ? 0500 : 0400) ||
                scoped::Hash(held_.ReadFile(path, 1024 * 1024)) != hash) return false;
        }
        return held_.Unchanged(true);
    }
    bool Bound(const std::array<void*, 3>& symbols) const {
        return Check() && selected::BoundSymbols(binary, file_, symbols);
    }
};
} // namespace pipl_marker
