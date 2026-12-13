#pragma once
#include <functional>
#include <string>

namespace binding_probe {
class Probe {
    bool consumed_ = false;
    bool executing_ = false;
    bool reentered_ = false;
public:
    bool done() const { return consumed_; }

    bool run(bool ready, bool conflict, bool expired, const std::string& challenge,
             const std::string& reply,
             const std::function<std::string(const std::string&)>& execute) {
        if (executing_) reentered_ = true;
        if (consumed_) return false;
        if (!ready && !conflict && !expired) return false;
        consumed_ = true;
        // All components come from the native host. Never evaluate file content.
        if (conflict || expired || challenge.empty() || challenge.size() > 160 ||
            challenge.find_first_not_of("0123456789abcdef:") != std::string::npos ||
            reply.size() != 32 || reply.find_first_not_of("0123456789abcdef") != std::string::npos)
            return false;
        executing_ = true;
        bool matched = false;
        try {
            const auto script = "(function(){var f=$.global.AEHLBindingReceive;"
                "return typeof f==='function'?f('" + challenge + "'):'refused';}())";
            matched = execute(script) == "seen:" + challenge + ":" + reply;
        } catch (...) { matched = false; }
        executing_ = false;
        return matched && !reentered_;
    }
};
} // namespace binding_probe
