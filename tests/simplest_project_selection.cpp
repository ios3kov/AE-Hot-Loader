#include "../experiments/startup_calibration/SimplestProjectSelection.hpp"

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
        auto pattern = (fs::canonical(fs::temp_directory_path()) / "aehl-project-XXXXXX").string();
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

    std::string Ticket(const std::string& action, const std::string& hash = std::string(64, '0')) const {
        struct stat file{};
        Check(::lstat(module.c_str(), &file) == 0, "cannot stat test module");
        std::string request = Request;
        request.replace(request.find("OWNED-SIMPLEST-HOT"), std::string("OWNED-SIMPLEST-HOT").size(), action);
        request.pop_back();
        return request + " " + std::to_string(file.st_dev) + " " + std::to_string(file.st_ino) + " " + GuestHash + " " + hash + "\n";
    }
};

std::string Changed(std::string line, const std::string& oldValue, const std::string& newValue) {
    const auto offset = line.find(oldValue);
    Check(offset != std::string::npos, "missing ticket field");
    return line.replace(offset, oldValue.size(), newValue);
}
} // namespace

int main(int argc, char** argv) {
    try {
        Check(argc == 2, "expected the canonical path to the reviewed offline bundle");
        const fs::path source = argv[1];
        Check(source.is_absolute() && fs::canonical(source) == source && source.filename() == "Simplest.plugin",
              "invalid bundle fixture");
        const Workspace work;
        work.Copy(source);
        const auto request = work.Ticket("OWNED-SIMPLEST-PROJECT");
        const auto confirm = work.Ticket("OWNED-SIMPLEST-CONNECT");
        {
            simplest_project::Selection selection(request, work.module.string(), GuestHash);
            Check(!selection.Restart(), "initial request became restart");
            Check(selection.Bundle() == work.destination.string(), "incorrect selected bundle");
            selection.Verify();
            selection.Confirm(confirm);
            Refuses([&] { selection.Confirm(confirm); }, "accepted a repeated connect request");
        }
        for (const auto& mismatched : {
                Changed(confirm, " 123 ", " 124 "),
                Changed(confirm, " 456000789 ", " 456000790 "),
                Changed(confirm, " 4000000000 ", " 4000000001 "),
                Changed(confirm, std::string(64, 'a'), std::string(64, 'b')),
                Changed(confirm, GuestHash, std::string(64, 'b')),
                Changed(confirm, std::string(64, '0'), std::string(64, 'b'))}) {
            simplest_project::Selection selection(request, work.module.string(), GuestHash);
            Refuses([&] { selection.Confirm(mismatched); }, "accepted a mismatched connect request");
            Refuses([&] { selection.Confirm(confirm); }, "accepted a retry after a mismatched connect request");
        }
        {
            const auto hash = std::string(64, 'e');
            const auto restart = work.Ticket("OWNED-SIMPLEST-RESTART", hash);
            simplest_project::Selection selection(restart, work.module.string(), GuestHash);
            Check(selection.Restart(), "restart request became initial");
            selection.Verify();
            selection.Confirm(work.Ticket("OWNED-SIMPLEST-CONNECT", hash));
        }
        for (const auto& invalid : {
                work.Ticket("OWNED-SIMPLEST-RESTART"),
                work.Ticket("OWNED-SIMPLEST-PROJECT", std::string(64, 'e'))}) {
            Refuses([&] { simplest_project::Selection selection(invalid, work.module.string(), GuestHash); },
                    "accepted a wrong saved-project digest for the request mode");
        }
        Refuses([&] {
            simplest_project::Selection selection(request, work.module.string(), std::string(64, 'b'));
        }, "accepted a different configured guest version");
        Refuses([&] {
            simplest_project::Selection selection(request, (work.root / "missing.plugin").string(), GuestHash);
        }, "accepted a missing guest");
        {
            const auto staleRequest = request;
            fs::rename(work.destination, work.root / "old-installation.plugin");
            work.Copy(source);
            Refuses([&] {
                simplest_project::Selection selection(staleRequest, work.module.string(), GuestHash);
            }, "accepted stale request with a new executable inode");
            fs::rename(work.destination, work.root / "new-installation.plugin");
            fs::rename(work.root / "old-installation.plugin", work.destination);
        }
        {
            simplest_project::Selection selection(request, work.module.string(), GuestHash);
            fs::rename(work.destination, work.root / "original.plugin");
            work.Copy(source);
            Refuses([&] { selection.Verify(); }, "accepted a same-byte replacement");
            Refuses([&] { selection.Confirm(work.Ticket("OWNED-SIMPLEST-CONNECT")); },
                    "accepted replacement identity at confirmation");
        }
        std::cout << "PROJECT_SELECTION=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
