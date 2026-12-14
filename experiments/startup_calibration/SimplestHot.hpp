#pragma once
#include "SimplestAbsence.hpp"
#include "../marker_bridge/SimplestSource.hpp"

namespace simplest_hot {
using resource_pass::Need;

// The original request was authenticated by Idle. No subsequent message can
// select a different module, process, host, deadline or observer.
class Selection {
    enum class Phase { Empty, Installed, Confirmed, Refused };
    Phase phase_ = Phase::Empty;
    const std::string request_, sha_;
    simplest::Source source_;

    std::string Message(const char* operation) const {
        std::string text = request_;
        constexpr char mode[] = " OWNED-SIMPLEST-HOT ";
        const auto at = text.find(mode);
        Need(at != text.npos && at + sizeof(mode) - 1 + 65 == text.size() &&
             text.back() == '\n' && resource_pass::Hex(text.substr(text.size() - 65, 64), 64),
             "hot-request");
        text.replace(at, sizeof(mode) - 1, operation);
        text.pop_back();
        return text + " " + std::to_string(source_.file.st_dev) + " " +
               std::to_string(source_.file.st_ino) + " " + sha_ + "\n";
    }
public:
    Selection(const std::string& request, const std::string& module, const std::string& sha)
        : request_(request), sha_(sha),
          source_(std::filesystem::path(module).parent_path().parent_path().parent_path().parent_path()) {
        Need(resource_pass::Canonical(module) && module == source_.binary.string() &&
             sha == source_.files.at("Contents/MacOS/Simplest"), "hot-config");
    }
    void Install(const std::string& line) {
        const auto prior = phase_;
        phase_ = Phase::Refused;
        Need(prior == Phase::Empty && source_.Capture() &&
             line == Message(" OWNED-SIMPLEST-INSTALLED "), "hot-install");
        phase_ = Phase::Installed;
    }
    void Verify() const {
        Need((phase_ == Phase::Installed || phase_ == Phase::Confirmed) && source_.Check(), "hot-replaced");
    }
    void Confirm(const std::string& line) {
        const auto prior = phase_;
        phase_ = Phase::Refused;
        Need(prior == Phase::Installed && source_.Check() &&
             line == Message(" OWNED-SIMPLEST-CONNECT "), "hot-confirm");
        phase_ = Phase::Confirmed;
    }
    std::string Bundle() const { return source_.bundle.string(); }
};
} // namespace simplest_hot
