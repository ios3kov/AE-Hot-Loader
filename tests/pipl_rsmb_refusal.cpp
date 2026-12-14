#include "../experiments/marker_bridge/PiplSource.hpp"
#include "CalibrationConfig.hpp"

#include <dlfcn.h>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
void Check(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

bool Loaded(const std::string& path) {
    auto* handle = dlopen(path.c_str(), RTLD_NOLOAD | RTLD_FIRST | RTLD_LOCAL | RTLD_LAZY);
    if (!handle) return false;
    dlclose(handle);
    return true;
}
} // namespace

int main(int argc, char** argv) {
    try {
        Check(argc == 2, "expected the offline RSMB executable");
        const auto executable = scoped::fs::canonical(argv[1]);
        const auto bundle = executable.parent_path().parent_path().parent_path();
        Check(bundle.extension() == ".plugin" && executable.parent_path().filename() == "MacOS",
              "unexpected RSMB package");
        Check(!Loaded(executable.string()), "RSMB already loaded");
        const auto bytes = scoped::Read(executable, 256 * 1024 * 1024);
        Check(scoped::Hash(bytes) == calibration_guest_sha256, "RSMB executable does not match configured digest");
        Check(calibration_guest_version[0] != '\0' && calibration_guest_match[0] != '\0',
              "missing RSMB profile identity");

        auto record = scoped::Config{};
        record.build_id = std::string(32, '1');
        record.commit = std::string(40, '2');
        record.root = bundle.parent_path().string();
        record.bundle = bundle.filename().string();
        record.match = calibration_guest_match;
        record.files.emplace(executable.lexically_relative(bundle).string(), calibration_guest_sha256);
        Check(!pipl_marker::Accept(record), "PiPL fixture accepted RSMB profile");
        Check(!pipl_marker::Source(record).Capture(), "PiPL fixture opened RSMB profile");
        Check(!Loaded(executable.string()), "RSMB loaded during PiPL refusal");

        const std::string stem = "AEHLMarker" + record.build_id.substr(0, 12);
        const std::string digest = calibration_guest_sha256;
        auto otherwise_valid = record;
        otherwise_valid.root = (bundle.parent_path() / "private").string();
        otherwise_valid.bundle = stem + ".plugin";
        otherwise_valid.match = "AEHL.M." + record.build_id.substr(0, 24);
        otherwise_valid.files = {
            {"Contents/Info.plist", digest},
            {"Contents/MacOS/" + stem, digest},
            {"Contents/Resources/" + stem + ".rsrc", digest},
            {"Contents/_CodeSignature/CodeResources", digest},
        };
        Check(pipl_marker::Accept(otherwise_valid), "control profile does not have the accepted form");
        otherwise_valid.match = record.match;
        Check(!pipl_marker::Accept(otherwise_valid) && !pipl_marker::Source(otherwise_valid).Capture(),
              "PiPL fixture accepted an RSMB match name in the marker profile");
        Check(!Loaded(executable.string()), "match-name refusal loaded RSMB");
        std::cout << "PIPL_RSMB_REFUSAL=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
