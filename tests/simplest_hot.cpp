#include "../experiments/startup_calibration/SimplestHot.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <sys/stat.h>

namespace {
namespace fs = std::filesystem;
constexpr auto GuestHash = "20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b";
constexpr auto Request = "AEHL-CAL-REQUEST-2 0123456789abcdef0123456789abcdef 123 456000789 4000000000 "
                         "OWNED-SIMPLEST-HOT aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n";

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

struct Workspace {
    fs::path root, destination, module;

    Workspace() {
        auto pattern = (fs::canonical(fs::temp_directory_path()) / "aehl-hot-XXXXXX").string();
        const char* created = ::mkdtemp(pattern.data());
        Check(created != nullptr, "mkdtemp failed");
        root = created;
        Check(::mkdir((root / "private").c_str(), 0700) == 0, "mkdir failed");
        destination = root / "private/Simplest.plugin";
        module = destination / "Contents/MacOS/Simplest";
    }

    ~Workspace() {
        std::error_code ignored;
        fs::remove_all(root, ignored);
    }

    void Copy(const fs::path& source) const {
        fs::copy(source, destination, fs::copy_options::recursive);
    }

    std::string Ticket(const std::string& action, const std::string& hash = GuestHash) const {
        struct stat file{};
        Check(::lstat(module.c_str(), &file) == 0, "cannot stat test module");
        std::string request = Request;
        request.replace(request.find("OWNED-SIMPLEST-HOT"), std::string("OWNED-SIMPLEST-HOT").size(), action);
        request.pop_back();
        return request + " " + std::to_string(file.st_dev) + " " + std::to_string(file.st_ino) + " " + hash + "\n";
    }
};

void ChangeBytes(const fs::path& path, mode_t mode) {
    Check(::chmod(path.c_str(), mode | S_IWUSR) == 0, "cannot edit test copy");
    {
        std::ofstream stream(path, std::ios::app | std::ios::binary);
        stream.put('\0');
        Check(bool(stream), "cannot write test copy");
    }
    Check(::chmod(path.c_str(), mode) == 0, "cannot restore test file mode");
}
} // namespace

int main(int argc, char** argv) {
    try {
        Check(argc == 2, "expected the canonical path to the reviewed offline bundle");
        const fs::path source = argv[1];
        Check(source.is_absolute() && fs::canonical(source) == source && source.filename() == "Simplest.plugin",
              "invalid bundle fixture");

        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            const auto install = work.Ticket("OWNED-SIMPLEST-INSTALLED");
            const auto connect = work.Ticket("OWNED-SIMPLEST-CONNECT");
            selected.Install(install);
            selected.Verify();
            selected.Confirm(connect);
            Refuses([&] { selected.Confirm(connect); }, "accepted a repeated connect request");
            Refuses([&] { selected.Install(install); }, "accepted a repeated install request");
        }
        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            selected.Install(work.Ticket("OWNED-SIMPLEST-INSTALLED"));
            const auto valid = work.Ticket("OWNED-SIMPLEST-CONNECT");
            auto stale = valid;
            stale.replace(stale.find(" 456000789 "), 11, " 456000790 ");
            Refuses([&] { selected.Confirm(stale); }, "accepted a different process birth");
            Refuses([&] { selected.Confirm(valid); }, "reopened selection after a refused connect");
        }
        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            selected.Install(work.Ticket("OWNED-SIMPLEST-INSTALLED"));
            const auto wrong = work.Ticket("OWNED-SIMPLEST-CONNECT", std::string(64, 'b'));
            Refuses([&] { selected.Confirm(wrong); }, "accepted a different digest in connect request");
        }
        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            selected.Install(work.Ticket("OWNED-SIMPLEST-INSTALLED"));
            const auto old = work.root / "old.plugin";
            fs::rename(work.destination, old);
            work.Copy(source);
            Refuses([&] { selected.Verify(); }, "accepted a same-byte bundle replacement");
            Refuses([&] { selected.Confirm(work.Ticket("OWNED-SIMPLEST-CONNECT")); },
                    "accepted a new inode after install approval");
            Check(fs::exists(old) && fs::exists(work.module), "changed either bundle during refusal");
            fs::rename(work.destination, work.root / "replacement.plugin");
            fs::rename(old, work.destination);
            Refuses([&] { selected.Confirm(work.Ticket("OWNED-SIMPLEST-CONNECT")); },
                    "reopened selection after the original bundle returned");
        }
        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            ChangeBytes(work.module, 0500);
            Refuses([&] { selected.Install(work.Ticket("OWNED-SIMPLEST-INSTALLED")); },
                    "accepted an incompatible module");
        }
        {
            const Workspace work;
            simplest_hot::Selection selected(Request, work.module.string(), GuestHash);
            work.Copy(source);
            selected.Install(work.Ticket("OWNED-SIMPLEST-INSTALLED"));
            ChangeBytes(work.destination / "Contents/Info.plist", 0400);
            Refuses([&] { selected.Verify(); }, "accepted altered bundle metadata");
            Refuses([&] { selected.Confirm(work.Ticket("OWNED-SIMPLEST-CONNECT")); },
                    "accepted a changed bundle at connect");
        }
        std::cout << "HOT=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
