#include "../experiments/startup_calibration/SimplestProjectBridge.hpp"

#include <cerrno>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <spawn.h>
#include <stdexcept>
#include <sys/wait.h>

extern char** environ;

namespace {
namespace fs = std::filesystem;
using simplest_project::Bridge;
using resident_binding::Pin;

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
    fs::path root;
    Workspace() {
        auto pattern = (fs::canonical(fs::temp_directory_path()) / "aehl-project-bridge-XXXXXX").string();
        const auto* created = ::mkdtemp(pattern.data());
        Check(created != nullptr, "mkdtemp failed");
        root = created;
    }
    ~Workspace() {
        std::error_code ignored;
        fs::remove_all(root, ignored);
    }
};

resident_binding::Digest Digest(std::string text) {
    Check(text.size() == 64 && text.find_first_not_of("0123456789abcdef") == text.npos, "invalid digest");
    resident_binding::Digest digest{};
    for (std::size_t i = 0; i < digest.size(); ++i)
        digest[i] = static_cast<unsigned char>(std::stoul(text.substr(i * 2, 2), nullptr, 16));
    return digest;
}

bool Resident(const Pin& pin) {
    const auto images = resident_binding::Snapshot();
    return std::any_of(images.begin(), images.end(), [&](const auto& image) { return image.path == pin.path; });
}

void Load(const Pin& pin, const std::string& build) {
    unsigned checks = 0;
    Bridge bridge(pin, true);
    Check(bridge.Absent() && !Resident(pin), "constructor loaded bridge before confirmation");
    Check(bridge.Admit([&] {
        Check(!Resident(pin), "bridge loaded before authorization callback");
        ++checks;
    }), "restart did not load exact bridge");
    Check(checks == 1 && !bridge.Absent() && Resident(pin), "admission did not produce the expected image");
    bridge.Verify();
    auto resolved = resident_binding::Resolve(pin, {"_AEHL_MarkerBuildIdentity"});
    const auto identity = reinterpret_cast<const char* (*)() noexcept>(
        const_cast<void*>(resolved.functions.at("_AEHL_MarkerBuildIdentity")));
    Check(identity() && build == identity(), "loaded candidate reports a different build");
    Refuses([&] { bridge.Admit([&] { ++checks; }); }, "duplicate admission accepted");
    Check(checks == 1, "duplicate admission reached authorization");
    Bridge resident(pin, false);
    Check(!resident.Absent() && !resident.Admit([&] { ++checks; }) && checks == 1,
          "already resident bridge was loaded again");
}

void SecondProcess(char** argv) {
    std::string executable = fs::canonical(argv[0]).string();
    char mode[] = "--second";
    char* child_args[] = {executable.data(), argv[1], argv[2], argv[3], mode, nullptr};
    pid_t child = 0;
    Check(posix_spawn(&child, executable.c_str(), nullptr, nullptr, child_args, environ) == 0, "second spawn failed");
    int status = 0;
    pid_t waited;
    do { waited = waitpid(child, &status, 0); } while (waited < 0 && errno == EINTR);
    Check(waited == child && WIFEXITED(status) && WEXITSTATUS(status) == 0,
          "second process admitted an invalid bridge");
}
} // namespace

int main(int argc, char** argv) {
    try {
        Check(argc == 4 || (argc == 5 && std::string(argv[4]) == "--second"), "expected module, build, digest");
        const Pin source{fs::canonical(argv[1]).string(), Digest(argv[3])};
        if (argc == 5) {
            Load(source, argv[2]);
            return 0;
        }
        const Workspace work;
        const auto path = work.root / fs::path(source.path).filename();
        const Pin copied{path.string(), source.sha256};
        Refuses([&] { Bridge bridge(copied, true); }, "accepted missing bridge file");
        { std::ofstream output(path); output << "wrong bytes"; }
        Refuses([&] { Bridge bridge(copied, true); }, "accepted altered bridge file");
        fs::remove(path);
        fs::copy_file(source.path, path);
        Refuses([&] { Bridge bridge(copied, false); }, "first launch accepted an absent bridge image");
        {
            Bridge bridge(copied, true);
            bool checked = false;
            Refuses([&] { bridge.Admit([&] { checked = true; throw std::runtime_error("wrong process"); }); },
                    "authorization refusal reached load");
            Check(checked && !Resident(copied), "authorization refusal loaded the bridge");
            Refuses([&] { bridge.Admit([] {}); }, "retry after refusal reached load");
        }
        {
            Bridge bridge(copied, true);
            const auto retained = work.root / "original";
            fs::rename(path, retained);
            fs::copy_file(source.path, path);
            bool checked = false;
            Refuses([&] { bridge.Admit([&] { checked = true; }); }, "accepted byte-identical replacement");
            Check(!checked && !Resident(copied), "replacement reached authorization or load");
        }
        {
            Bridge bridge(copied, true);
            bool checked = false;
            Refuses([&] {
                bridge.Admit([&] {
                    fs::remove(path);
                    checked = true;
                });
            }, "accepted a file removed during authorization");
            Check(checked && !Resident(copied), "file removal reached load");
        }
        Load(source, argv[2]);
        SecondProcess(argv);
        Check(Resident(source), "second process changed first process residence");
        const auto alias = work.root / "renamed";
        fs::copy_file(source.path, alias);
        Refuses([&] { Bridge bridge({alias.string(), source.sha256}, true); },
                "accepted renamed candidate while the same image was already resident");
        std::cout << "PROJECT_BRIDGE=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
