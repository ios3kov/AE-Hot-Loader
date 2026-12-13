// HotLoader owns these file snapshots. No plug-in code is loaded or executed.
// Full capture happens at startup. The admission profile rechecks those same retained objects.
#pragma once
#include "../../experiments/ordinary_discovery/ScopedDiscoveryGate.hpp"
#include <chrono>
#include <cstdint>
#include <functional>
#include <memory>
#include <mutex>

namespace selected {
// Hold the original objects across SDK callbacks so inode reuse cannot make
// a replacement look like the selected object. This does not lock the tree.
class Selection {
    using Path = std::filesystem::path;
    struct Handle {
        const int fd;
        struct stat initial {};
        Handle(int parent, const Path& name, bool directory)
            : fd(openat(parent, name.c_str(), O_RDONLY | O_CLOEXEC | O_NONBLOCK |
                        O_NOFOLLOW | (directory ? O_DIRECTORY : 0))) {}
        Handle(const Handle&) = delete;
        Handle& operator=(const Handle&) = delete;
        ~Handle() { if (fd >= 0) close(fd); }
    };
    std::map<Path, Handle> held_;
public:
    void Pin(const Path& path, bool directory) {
        const bool root = held_.empty();
        const int parent = root ? AT_FDCWD : held_.at(path.parent_path()).fd;
        const auto [it, added] = held_.try_emplace(path, parent, root ? path : path.filename(), directory);
        scoped::Require(added && it->second.fd >= 0 && !fstat(it->second.fd, &it->second.initial),
                        "cannot retain selected object");
    }

    bool Identify(const Path& path, struct stat& identity) const {
        return fstat(held_.at(path).fd, &identity) == 0 && S_ISREG(identity.st_mode);
    }

    // Always read through the retained file. Bytes in an open file can
    // change in place, so readers receive a private copy, never mmap or a path.
    std::string ReadFile(const Path& path, std::size_t limit) const {
        const int fd = held_.at(path).fd;
        struct stat info {};
        scoped::Require(!fstat(fd, &info) && S_ISREG(info.st_mode) && info.st_uid == getuid() &&
                        info.st_nlink == 1 && info.st_size > 0 &&
                        static_cast<std::uint64_t>(info.st_size) <= limit, "invalid selected file");
        std::string data(static_cast<std::size_t>(info.st_size), '\0');
        std::size_t offset = 0;
        while (offset < data.size()) {
            const auto n = pread(fd, data.data() + offset, data.size() - offset, offset);
            if (n < 0 && errno == EINTR) continue;
            scoped::Require(n > 0, "selected file changed during read");
            offset += static_cast<std::size_t>(n);
        }
        char extra;
        scoped::Require(pread(fd, &extra, 1, offset) == 0, "selected file grew");
        return data;
    }

    bool Unchanged(bool metadata = false) const {
        for (const auto& [path, handle] : held_) {
            struct stat original {}, current {};
            if (fstat(handle.fd, &original) || lstat(path.c_str(), &current) ||
                original.st_dev != current.st_dev || original.st_ino != current.st_ino) return false;
            if (metadata) {
#ifdef __APPLE__
                const auto before = handle.initial.st_ctimespec, now = current.st_ctimespec;
#else
                const auto before = handle.initial.st_ctim, now = current.st_ctim;
#endif
                if (now.tv_sec != before.tv_sec || now.tv_nsec != before.tv_nsec) return false;
            }
        }
        return true;
    }
};

// Only the exact Dynamic marker from the step 3 reference run. The generated
// Config may supply a staging path but cannot replace any of these file pins.
inline bool ReferenceMarker(const scoped::Config& c) {
    if (c.build_id != "7666fbbb5bc649d4bf87db9f53b8a738" ||
        c.commit != "29a037f123d62e91a382f337b24fe689bfb9a298" ||
        c.bundle != "AEHLMarker7666fbbb5bc6.plugin" || c.match != "AEHL.M.7666fbbb5bc649d4bf87db9f" ||
        !c.token.empty() || !c.host_executable.empty() || !c.evidence.empty()) return false;
    static const std::map<std::string, std::string> files{
        {"Contents/Info.plist", "f6393f71d9cf791ace9006a9d0b1a52b7135a9f48a021050e48091c5e3586245"},
        {"Contents/MacOS/AEHLMarker7666fbbb5bc6",
         "81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b"},
        {"Contents/Resources/AEHLMarker7666fbbb5bc6.rsrc",
         "e24ea0c61846527990b04927c07e3f01aecfb9105e980e50c2e6ab7be030ec52"},
        {"Contents/_CodeSignature/CodeResources",
         "485ea30c8b5e394ce4cc01f274ec4ee5f1f901a65f89ba966b6ed2021d957ca6"}
    };
    return c.files == files;
}

inline bool EmbeddedFixture(const scoped::Config& c) {
    const auto hex = [](const std::string& s, size_t length) {
        return s.size() == length && s.find_first_not_of("0123456789abcdef") == std::string::npos;
    };
    const auto stem = "AEHLPairEmbedded" + c.build_id;
    if (!hex(c.build_id, 12) || !hex(c.commit, 40) || c.build_id == "88019a1a01a7" ||
        c.match != "AEHL.Embedded." + c.build_id || c.bundle != stem + ".plugin" ||
        c.files.size() != 4) return false;
    for (const std::string& key : std::vector<std::string>{
             "Contents/Info.plist", "Contents/_CodeSignature/CodeResources",
             "Contents/MacOS/" + stem, "Contents/Resources/" + stem + ".rsrc"}) {
        const auto it = c.files.find(key);
        if (it == c.files.end() || !hex(it->second, 64)) return false;
    }
    return true;
}

using Files = std::map<std::string, std::string>;

inline bool Matches(const scoped::Config& c, const std::filesystem::path& path,
                    Selection* pin = nullptr, Files* capture = nullptr) {
    try {
        const bool marker = ReferenceMarker(c);
        if ((!marker && !EmbeddedFixture(c)) || c.root.find('\0') != std::string::npos ||
            path != std::filesystem::path(c.root) / c.bundle) return false;
        scoped::OwnedEvidence(c.root);
        scoped::NoLinks(path);
        // Reject the first extra entry without enumerating an unbounded tree.
        scoped::fs::directory_iterator top(c.root), end;
        if (top == end || top->path() != path || ++top != end) return false;
        const std::set<std::string> dirs{
            "Contents", "Contents/MacOS", "Contents/Resources", "Contents/_CodeSignature"};
        Selection temporary;
        auto& held = pin ? *pin : temporary;
        held.Pin(c.root, true);
        held.Pin(path, true);
        for (const auto& dir : dirs) held.Pin(path / dir, true);
        for (const auto& file : c.files) held.Pin(path / file.first, false);
        if (!held.Unchanged()) return false;
        auto missing_dirs = dirs;
        auto missing_files = c.files;
        for (const auto& entry : std::filesystem::recursive_directory_iterator(path)) {
            const auto relative = entry.path().lexically_relative(path).string();
            if (entry.is_symlink() ||
                (entry.is_directory() ? !missing_dirs.erase(relative) : !missing_files.erase(relative)))
                return false;
        }
        if (!missing_dirs.empty() || !missing_files.empty()) return false;
        // The exact marker is 58,913 bytes across all four files. Keep the
        // older per-file maximum only for the non-published Embedded fixture.
        std::size_t remaining = 64 * 1024;
        for (const auto& [name, digest] : c.files) {
            auto data = held.ReadFile(path / name, marker ? remaining : 16 * 1024 * 1024);
            if (scoped::Hash(data) != digest) return false;
            if (marker) remaining -= data.size();
            if (capture) capture->emplace(name, std::move(data));
        }
        return held.Unchanged();
    } catch (...) {
        return false;
    }
}

class Snapshot {
    friend class Publication;
    Selection held_;
    Snapshot(const scoped::Config& c, const scoped::fs::path& path) : config(c) {
        scoped::Require(Matches(config, path, &held_, &bytes), "invalid marker");
    }
    bool Current() const {
        return held_.Unchanged() && Matches(config, scoped::fs::path(config.root) / config.bundle)
            && held_.Unchanged();
    }
public:
    scoped::Config config;
    Files bytes;

    scoped::fs::path Binary() const {
        return scoped::fs::path(config.root) / config.bundle / "Contents/MacOS" /
               scoped::fs::path(config.bundle).stem();
    }
    bool BinaryIdentity(struct stat& identity) const { return held_.Identify(Binary(), identity); }

    // Compare the already-open descriptors with their startup bytes. No
    // directory traversal or reopening of a possibly replaced pathname.
    bool RecheckHeld() const noexcept {
        try {
            if (!ReferenceMarker(config) || bytes.size() != 4 || !held_.Unchanged(true)) return false;
            const auto bundle = scoped::fs::path(config.root) / config.bundle;
            for (const auto& [name, digest] : config.files) {
                const auto& pinned = bytes.at(name);
                if (scoped::Hash(pinned) != digest || held_.ReadFile(bundle / name, pinned.size()) != pinned)
                    return false;
            }
            return held_.Unchanged(true);
        } catch (...) { return false; }
    }
};

struct Summary {
    std::size_t file_count, byte_count;
    std::string binary_sha256, resource_sha256;
};

inline Summary Describe(const Snapshot& snapshot) {
    std::size_t size = 0;
    for (const auto& file : snapshot.bytes) size += file.second.size();
    const auto stem = scoped::fs::path(snapshot.config.bundle).stem().string();
    return {snapshot.bytes.size(), size,
            scoped::Hash(snapshot.bytes.at("Contents/MacOS/" + stem)),
            scoped::Hash(snapshot.bytes.at("Contents/Resources/" + stem + ".rsrc"))};
}

// One owner per inspection session. Hold the returned shared_ptr for the whole
// read. A detached or replaced snapshot closes its files only at its last reader.
class Publication {
    using Lease = std::shared_ptr<const Snapshot>;
    mutable std::mutex mutex_;
    Lease current_;
    inline static thread_local bool publishing_ = false;
public:
    using Clock = std::chrono::steady_clock;

    Lease Read() const {
        std::lock_guard<std::mutex> guard(mutex_);
        return current_;
    }

    std::string Publish(const scoped::Config& c, const scoped::fs::path& path,
                        Clock::time_point deadline, const std::function<bool()>& validate) {
        if (publishing_) return "REENTRANT";
        publishing_ = true;
        struct Reset { ~Reset() { publishing_ = false; } } reset;
        if (Clock::now() >= deadline) return "TIMED_OUT";
        try {
            if (!ReferenceMarker(c)) return "INVALID_SELECTION";
            // Retaining this generation also prevents an ABA address reuse.
            const auto prior = Read();
            Lease candidate(new Snapshot(c, path));
            if (Clock::now() >= deadline) return "TIMED_OUT";
            bool accepted = false;
            try { accepted = validate(); } catch (...) { return "REFUSED"; }
            if (Clock::now() >= deadline) return "TIMED_OUT";
            if (!candidate->Current()) return "INVALID_SELECTION";
            if (!accepted) return "REFUSED";

            std::string result = "LOCAL_SNAPSHOT_READY";
            {
                std::lock_guard<std::mutex> guard(mutex_);
                if (current_ != prior) return "STALE_WRITER";
                if (Clock::now() >= deadline) return "TIMED_OUT";
                current_.swap(candidate);
            }
            // No fallible work after the swap. Release old files outside the lock.
            return result;
        } catch (...) {
            return "INVALID_SELECTION";
        }
    }
};
}  // namespace selected
