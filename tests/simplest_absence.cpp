#include "../experiments/startup_calibration/SimplestAbsence.hpp"

#include <cstring>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <mach-o/loader.h>
#include <stdexcept>
#include <sys/stat.h>

namespace {
namespace fs = std::filesystem;
using simplest_absence::Target;

struct Workspace {
    fs::path path;

    Workspace() {
        auto pattern = (fs::canonical(fs::temp_directory_path()) / "aehl-absence-XXXXXX").string();
        const char* created = ::mkdtemp(pattern.data());
        if (!created) throw std::runtime_error("mkdtemp failed");
        path = created;
    }

    ~Workspace() {
        std::error_code ignored;
        fs::remove_all(path, ignored);
    }
};

void Check(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

template<class Operation>
void Refuses(Operation operation, const char* message) {
    try {
        operation();
    } catch (const std::exception&) {
        return;
    }
    throw std::runtime_error(message);
}

void PrivateDirectory(const fs::path& path) {
    Check(::mkdir(path.c_str(), 0700) == 0, "cannot create private directory");
}

template<class Record>
void Append(resident_binding::Bytes& bytes, const Record& record) {
    const auto offset = bytes.size();
    bytes.resize(offset + sizeof(record));
    std::memcpy(bytes.data() + offset, &record, sizeof(record));
}

void CheckImageUUID() {
    constexpr unsigned char guest_uuid[] = {0x46, 0xab, 0x18, 0x4e, 0x71, 0x86, 0x32, 0x0d,
                                            0xb2, 0x25, 0x12, 0x9c, 0x79, 0xdc, 0xdc, 0x5e};
    mach_header_64 header{};
    header.magic = MH_MAGIC_64;
    header.cputype = CPU_TYPE_ARM64;
    header.filetype = MH_BUNDLE;
    header.ncmds = 2;
    header.sizeofcmds = sizeof(note_command) + sizeof(uuid_command);
    const note_command preceding{LC_NOTE, sizeof(note_command), {}, 0, 0};
    uuid_command uuid{LC_UUID, sizeof(uuid_command), {}};
    std::memcpy(uuid.uuid, guest_uuid, sizeof(guest_uuid));

    const auto image = [&] {
        resident_binding::Bytes bytes;
        Append(bytes, header);
        Append(bytes, preceding);
        Append(bytes, uuid);
        return bytes;
    };
    Refuses([&] { simplest_absence::RejectGuestUUID(image()); }, "accepted the exact guest UUID");
    uuid.uuid[sizeof(guest_uuid) - 1] ^= 1;
    simplest_absence::RejectGuestUUID(image());
    auto truncated = image();
    truncated.pop_back();
    Refuses([&] { simplest_absence::RejectGuestUUID(truncated); }, "accepted truncated load commands");
    header.ncmds = 3;
    Refuses([&] { simplest_absence::RejectGuestUUID(image()); }, "accepted incorrect load-command count");
    header.ncmds = 2;
    uuid.cmdsize = sizeof(load_command);
    Refuses([&] { simplest_absence::RejectGuestUUID(image()); }, "accepted a short UUID command");

    header.ncmds = 1;
    header.sizeofcmds = sizeof(preceding);
    resident_binding::Bytes without_uuid;
    Append(without_uuid, header);
    Append(without_uuid, preceding);
    simplest_absence::RejectGuestUUID(without_uuid);
}
} // namespace

int main() {
    try {
        CheckImageUUID();
        Workspace workspace;
        const auto control = workspace.path / "control";
        const auto directory = workspace.path / "private";
        const auto module = directory / "Simplest.plugin/Contents/MacOS/Simplest";
        PrivateDirectory(control);
        Refuses([&] { Target absent(control.string(), module.string()); }, "accepted missing directory");
        PrivateDirectory(directory);

        const auto make_target = [&] { return Target(control.string(), module.string()); };
        const auto target = make_target();
        struct stat expected{};
        Check(::stat(directory.c_str(), &expected) == 0, "cannot stat private directory");
        const auto verified = target.Verify();
        Check(verified.st_dev == expected.st_dev && verified.st_ino == expected.st_ino,
              "reported a different directory identity");
        Refuses([&] { Target wrong(control.string(), (module.parent_path() / "Other").string()); },
                "accepted a different module");
        Refuses([&] { Target wrong(control.string(), "private/Simplest.plugin/Contents/MacOS/Simplest"); },
                "accepted a relative module path");

        const auto unrelated = directory / "unrelated";
        {
            std::ofstream stream(unrelated);
            stream << "keep this file";
            Check(bool(stream), "write failed");
        }
        Refuses([&] { make_target(); }, "accepted a nonempty directory");
        Refuses([&] { target.Verify(); }, "missed a file created since admission");
        Check(fs::file_size(unrelated) == 14, "changed the existing file");
        fs::remove(unrelated);

        const auto bundle = directory / "Simplest.plugin";
        fs::create_symlink(workspace.path / "missing", bundle);
        Refuses([&] { target.Verify(); }, "accepted a dangling bundle link");
        Check(fs::is_symlink(bundle), "removed the existing link");
        fs::remove(bundle);
        fs::create_directories(module.parent_path());
        std::ofstream(module) << "opaque fixture";
        Refuses([&] { target.Verify(); }, "accepted a present guest module");
        Check(fs::file_size(module) == 14, "changed the guest module");
        fs::remove_all(bundle);

        Check(::chmod(directory.c_str(), 0750) == 0, "chmod failed");
        Refuses([&] { target.Verify(); }, "accepted widened directory permissions");
        Check(::chmod(directory.c_str(), 0700) == 0, "chmod failed");
        Check(target.Verify().st_ino == expected.st_ino, "failed to recheck the original empty directory");

        const auto saved = workspace.path / "saved";
        fs::rename(directory, saved);
        fs::create_directory_symlink(saved, directory);
        Refuses([&] { make_target(); }, "followed a symlink to an empty directory");
        fs::remove(directory);
        PrivateDirectory(directory);
        Refuses([&] { target.Verify(); }, "accepted a replacement directory at the same path");
        Check(make_target().Verify().st_ino != expected.st_ino, "fresh verifier missed replacement identity");
        std::cout << "ABSENCE=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
