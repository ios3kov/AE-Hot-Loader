#pragma once
#include "GenericMotion.hpp"
#include "GlowScene.hpp"
#include "TwixtorScene.hpp"

namespace generic_motion {
inline std::string Retime(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids, const std::string& effect_match,
                          int parameter_count) {
    return DiagnoseRender(twixtor_scene::Script(fixture, control, deadline, revision, state, version,
                                               sha256, expected_ids, effect_match, parameter_count, true));
}
inline std::string Glow(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids, const std::string& effect_match,
                          int parameter_count) {
    return DiagnoseRender(glow_scene::Script(fixture, control, deadline, revision, state, version,
                                               sha256, expected_ids, effect_match, parameter_count));
}
} // namespace generic_motion
