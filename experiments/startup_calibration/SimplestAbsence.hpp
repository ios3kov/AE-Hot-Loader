#pragma once
#include "../ordinary_discovery/ResourcePassJournal.hpp"
#include "../ordinary_discovery/ResidentImageBinding.hpp"
#include <cstring>
#include <filesystem>
#include <mach-o/loader.h>

namespace simplest_absence {
namespace io = resource_pass::journal_detail;
using resource_pass::Need;

// LC_UUID of the reviewed arm64 Simplest (SHA-256 20daeb81...70381c8b).
// A renamed copy keeps this value. UUID is a veto, never permission to load.
constexpr std::array<unsigned char, 16> guest_uuid{
    0x46, 0xab, 0x18, 0x4e, 0x71, 0x86, 0x32, 0x0d, 0xb2, 0x25, 0x12, 0x9c, 0x79, 0xdc, 0xdc, 0x5e};

using UUID = std::array<unsigned char, 16>;
inline void RejectGuestUUID(const resident_binding::Bytes& bytes, const UUID& excluded = guest_uuid) {
    mach_header_64 header{};
    Need(bytes.size() >= sizeof(header), "absence-header");
    std::memcpy(&header, bytes.data(), sizeof(header));
    Need(header.magic == MH_MAGIC_64 && header.ncmds && header.ncmds <= 4096 &&
         header.sizeofcmds == bytes.size() - sizeof(header), "absence-commands");
    bool seen = false;
    std::size_t pos = sizeof(header);
    for (unsigned i = 0; i < header.ncmds; ++i) {
        load_command command{};
        Need(bytes.size() - pos >= sizeof(command), "absence-command");
        std::memcpy(&command, bytes.data() + pos, sizeof(command));
        Need(command.cmdsize >= sizeof(command) && command.cmdsize % 8 == 0 &&
             command.cmdsize <= bytes.size() - pos, "absence-size");
        if (command.cmd == LC_UUID) {
            Need(!seen && command.cmdsize == sizeof(uuid_command), "absence-uuid");
            seen = true;
            Need(std::memcmp(bytes.data() + pos + offsetof(uuid_command, uuid), excluded.data(),
                             excluded.size()) != 0, "absence-loaded-guest");
        }
        pos += command.cmdsize;
    }
    Need(pos == bytes.size(), "absence-trailing-commands");
}

// The caller brackets inspection with matching dyld snapshots. Copy only
// bounded Mach-O metadata from this process, never dereference a dyld pointer.
inline void CheckUUID(std::uintptr_t address, const UUID& excluded = guest_uuid) {
    mach_header_64 header{};
    Need(directory_spec::ReadSelfMemory(reinterpret_cast<const void*>(address), &header, sizeof(header)) &&
         header.magic == MH_MAGIC_64 && header.sizeofcmds <= 2 * 1024 * 1024, "absence-image");
    resident_binding::Bytes bytes(sizeof(header) + header.sizeofcmds);
    Need(address <= UINTPTR_MAX - bytes.size(), "absence-address");
    for (std::size_t offset = 0; offset < bytes.size();) {
        const auto size = std::min<std::size_t>(8192, bytes.size() - offset);
        Need(directory_spec::ReadSelfMemory(reinterpret_cast<const void*>(address + offset),
                                            bytes.data() + offset, size), "absence-read");
        offset += size;
    }
    Need(!std::memcmp(bytes.data(), &header, sizeof(header)), "absence-image-changed");
    RejectGuestUUID(bytes, excluded);
}

// Pin the empty destination across the idle samples. Never open the guest,
// follow a symlink or treat a missing/inaccessible parent as evidence.
class Target {
    const std::string path_;
    const io::Fd held_;
    const struct stat identity_;

    static std::string Path(const std::string& control, const std::string& module) {
        const std::filesystem::path folder(control);
        Need(resource_pass::Canonical(control) && folder.filename() == "control", "absence-control");
        const auto path = (folder.parent_path() / "private").string();
        Need(module == path + "/Simplest.plugin/Contents/MacOS/Simplest", "absence-module");
        return path;
    }

public:
    Target(const std::string& control, const std::string& module)
        : path_(Path(control, module)), held_(io::Directory(path_)), identity_(io::Stat(held_.get())) {
        Verify();
    }
    // Installation changes the directory size and link count, never its identity.
    void VerifyDirectory() const {
        const auto current = io::Directory(path_);
        const auto info = io::Stat(current.get());
        Need(info.st_dev == identity_.st_dev && info.st_ino == identity_.st_ino &&
             info.st_uid == geteuid() && (info.st_mode & 07777) == 0700, "destination-replaced");
    }
    struct stat Verify() const {
        Need(S_ISDIR(identity_.st_mode) && identity_.st_uid == geteuid() &&
             (identity_.st_mode & 07777) == 0700 && io::Same(identity_, io::Stat(held_.get())), "absence-owner");
        struct stat entry{};
        Need(fstatat(held_.get(), "Simplest.plugin", &entry, AT_SYMLINK_NOFOLLOW) == -1 &&
             errno == ENOENT, "absence-guest");
        const int fd = openat(held_.get(), ".", io::directory_flags);
        Need(fd >= 0, "absence-open");
        DIR* listing = fdopendir(fd);
        if (!listing) { close(fd); Need(false, "absence-list"); }
        bool empty = false;
        for (;;) {
            errno = 0;
            const auto* name = readdir(listing);
            if (!name) { empty = errno == 0; break; }
            if (std::strcmp(name->d_name, ".") && std::strcmp(name->d_name, "..")) break;
        }
        Need(closedir(listing) == 0 && empty, "absence-not-empty");
        const auto current = io::Directory(path_);
        Need(io::Same(identity_, io::Stat(current.get())), "absence-replaced");
        return identity_;
    }
};
} // namespace simplest_absence
