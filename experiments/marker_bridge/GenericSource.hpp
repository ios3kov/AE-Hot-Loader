#pragma once
#include "GenericState.hpp"
#include "../../agent/native/MarkerImage.hpp"
#include "../startup_calibration/SimplestAbsence.hpp"
#include <sys/xattr.h>

namespace generic_effect {
using Path = scoped::fs::path;

// The observer selects a signed private bundle. Independently pin and
// revalidate every file. No registration export is called.
class Source {
    selected::Selection held_;
    selected::Files files_;
    struct stat identity_{};
    resident_binding::Pin pin_;
    simplest_absence::UUID uuid_{};

    static bool Safe(const Path& path) {
        scoped::NoLinks(path);
        return getxattr(path.c_str(), "com.apple.quarantine", nullptr, 0, 0, XATTR_NOFOLLOW) == -1 &&
               errno == ENOATTR;
    }
    static bool Text(const char* value, size_t limit) {
        return value && *value && strnlen(value, limit + 1) <= limit;
    }
    static bool Hex(const char* value, size_t size) {
        return Text(value, size) && strlen(value) == size && strspn(value,"0123456789abcdef") == size;
    }
    static std::string BytesHex(const unsigned char* data, size_t count) {
        std::string text;
        for (size_t i=0; i<count; ++i) {
            text += "0123456789abcdef"[data[i] >> 4];
            text += "0123456789abcdef"[data[i] & 15];
        }
        return text;
    }
public:
    Path bundle, binary;
    std::string entry;
    bool Capture(const Selection& s) {
        if (!Text(s.root, 4096) || !Text(s.bundle, 255) || !Text(s.entry, 128) ||
            !Hex(s.sha256, 64) || !Hex(s.uuid, 32) || !Text(s.version, 128) ||
            !Text(s.name, 128) || !Text(s.match, 128) || !s.files || !s.count || s.count > 256 ||
            !resident_binding::Path(s.root) || Path(s.root).filename() != "private" ||
            Path(s.bundle).filename() != s.bundle || Path(s.bundle).extension() != ".plugin" ||
            s.bundle[0] == '.') return false;
        entry = s.entry;
        if (entry.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_") != entry.npos)
            return false;
        const Path root(s.root);
        bundle = root / s.bundle;

        std::set<Path> dirs{root, bundle};
        for (unsigned i=0; i<s.count; ++i) {
            const auto& item = s.files[i];
            if (!Text(item.relative, 1024) || !Hex(item.sha256, 64) ||
                strncmp(item.relative, "Contents/", 9) || !resident_binding::Path("/"+std::string(item.relative)) ||
                !files_.emplace(item.relative, item.sha256).second) return false;
            if (Path(item.relative).parent_path() == "Contents/MacOS" && !std::strcmp(item.sha256, s.sha256)) {
                if (!binary.empty()) return false;
                binary = bundle / item.relative;
            }
            for (auto parent = (bundle / item.relative).parent_path(); parent != bundle; parent = parent.parent_path())
                dirs.insert(parent);
        }
        const auto executable = files_.find(binary.lexically_relative(bundle).string());
        if (!files_.count("Contents/Info.plist") || !files_.count("Contents/_CodeSignature/CodeResources") ||
            !files_.count("Contents/Resources/" + binary.filename().string() + ".rsrc") ||
            executable == files_.end() || executable->second != s.sha256) return false;
        auto missing = dirs;
        missing.erase(root);
        for (const auto& path : dirs) {
            scoped::OwnedEvidence(path);
            if (!Safe(path)) return false;
            held_.Pin(path, true);
        }
        for (const auto& item : files_) {
            const auto path = bundle / item.first;
            if (!Safe(path)) return false;
            held_.Pin(path, false);
            missing.insert(path);
        }
        for (const auto& item : scoped::fs::recursive_directory_iterator(root))
            if (item.is_symlink() || !missing.erase(item.path())) return false;
        if (!missing.empty() || !held_.Identify(binary, identity_) || !Check()) return false;
        const auto bytes = held_.ReadFile(binary, 256*1024*1024);
        const resident_binding::Bytes image(bytes.begin(), bytes.end());
        pin_ = {binary.string(), resident_binding::Hash(image)};
        uuid_ = resident_binding::Parse(image, {"_"+entry}).uuid;
        return BytesHex(pin_.sha256.data(), pin_.sha256.size()) == s.sha256 &&
               BytesHex(uuid_.data(), uuid_.size()) == s.uuid && Check();
    }
    bool Check() const {
        if (!held_.Unchanged(true)) return false;
        std::size_t budget = 256*1024*1024;
        for (const auto& [relative, hash] : files_) {
            const auto path = bundle / relative;
            struct stat file{};
            if (!held_.Identify(path, file) || (file.st_mode & 07777) != (path == binary ? 0500 : 0400))
                return false;
            const auto data = held_.ReadFile(path, budget);
            if (scoped::Hash(data) != hash) return false;
            budget -= data.size();
        }
        return held_.Unchanged(true);
    }
    bool Image(bool connected) const {
        const auto before = resident_binding::Snapshot();
        unsigned found = 0;
        for (const auto& item : before) {
            if (item.path == binary) ++found;
            else {
                if (Path(item.path).filename() == binary.filename()) return false;
                simplest_absence::CheckUUID(item.header, uuid_);
            }
        }
        return found == (connected ? 1u : 0u) && before == resident_binding::Snapshot();
    }
    bool Bound(void* address) const {
        if (!address || !Check() || !Image(true) ||
            !selected::BoundSymbols(binary, identity_, std::array<void*,1>{address})) return false;
        return resident_binding::Resolve(pin_, {"_"+entry}).functions.at("_"+entry) == address;
    }
};
} // namespace generic_effect
