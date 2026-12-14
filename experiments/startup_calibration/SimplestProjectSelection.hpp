#pragma once
#include "SimplestAbsence.hpp"
#include "../marker_bridge/SimplestSource.hpp"
#include <sstream>

namespace simplest_project {
using resource_pass::Need;

// Only the already authenticated observer request can select a session.
// Pin the complete reviewed bundle before opening any project or panel.
class Selection {
    simplest::Source source_;
    std::string confirmation_, project_;
    bool restart_ = false, attempted_ = false;
public:
    Selection(const std::string& request, const std::string& module, const std::string& sha)
        : source_(std::filesystem::path(module).parent_path().parent_path().parent_path().parent_path()) {
        Need(resource_pass::Canonical(module) && module == source_.binary.string() &&
             sha == source_.files.at("Contents/MacOS/Simplest") && source_.Capture(), "project-version");
        std::string schema, token, pid, birth, deadline, mode, observer, dev, ino, digest;
        std::istringstream input(request);
        Need(bool(input >> schema >> token >> pid >> birth >> deadline >> mode >> observer >>
                  dev >> ino >> digest >> project_), "project-fields");
        restart_ = mode == "OWNED-SIMPLEST-RESTART";
        Need((restart_ || mode == "OWNED-SIMPLEST-PROJECT") &&
             schema == "AEHL-CAL-REQUEST-2" && resource_pass::Hex(observer, 64) &&
             resource_pass::Hex(project_, 64) && restart_ == (project_ != std::string(64, '0')),
             "project-contract");
        const auto prefix = schema+" "+token+" "+pid+" "+birth+" "+deadline+" ";
        const auto suffix = " "+observer+" "+std::to_string(source_.file.st_dev)+" "+
            std::to_string(source_.file.st_ino)+" "+sha+" "+project_+"\n";
        Need(request == prefix + mode + suffix, "project-binding");
        confirmation_ = prefix + "OWNED-SIMPLEST-CONNECT" + suffix;
    }
    void Verify() const { Need(source_.Check(), "project-replaced"); }
    void Confirm(const std::string& line) {
        const bool first = !attempted_;
        attempted_ = true;
        Need(first && line == confirmation_, "project-confirmation");
        Verify();
    }
    bool Restart() const { return restart_; }
    const std::string& Hash() const { return project_; }
    std::string Bundle() const { return source_.bundle.string(); }
};
} // namespace simplest_project
