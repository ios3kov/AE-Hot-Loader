#pragma once
#include "IsolatedGlow.hpp"

namespace generic_motion {
// Use the same guarded moving precomp as the temporal calibration. Keep the
// effect's own defaults, and render the same instant for all three requests.
inline std::string Picked(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids, const std::string& effect_match,
                          int parameter_count) {
    if ((state != "OFF" && state != "ON" && state != "REPEAT" && state != "CHECK" && state != "FINAL") ||
        ((state == "OFF" || state == "ON") != (parameter_count == -1)))
        throw std::invalid_argument("invalid pick render state");
    const auto step = state == "OFF" ? "OFF_A" : state == "ON" ? "A" : state == "REPEAT" ? "B" : state;
    auto script = SelectGlowPng(Script(fixture, control, deadline, revision, step, version,
                                       sha256, expected_ids, effect_match, parameter_count));
    const auto replace = [&script](const std::string& site, const std::string& value) {
        const auto pos = script.find(site);
        if (pos == script.npos || script.find(site, pos + site.size()) != script.npos)
            throw std::logic_error("ambiguous pick render site");
        script.replace(pos, site.size(), value);
    };
    // Only the internal scene transitions use the legacy state names.
    replace("var frame=(state==='OFF_A' || state==='A')?4:12,", "var frame=12,");
    replace("var out=root+'/queue-'+state,", "var job="+startup_queue::Quote(state)+",out=root+'/queue-'+job,");
    replace("'\\nstate='+state+", "'\\nstate='+job+");
    replace("fx && valid(fx.numProperties)", "fx && (fx.numProperties===0 || valid(fx.numProperties))");
    return script;
}
} // namespace generic_motion
