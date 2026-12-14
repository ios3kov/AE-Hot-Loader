#pragma once
#include "MotionScene.hpp"

namespace rsmb_motion {
// The observer authenticates the module on disk and its loaded image. The
// script binds its receipt to that exact profile and the existing project.
inline std::string Script(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids = {}) {
    if (version != "6.4.1" || sha256 != "2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2")
        throw std::invalid_argument("invalid RSMB reference");
    return motion_scene::Script(fixture, control, deadline, revision, state, version, sha256,
                                expected_ids, "Smart Motion Blur 3.x", 14);
}
} // namespace rsmb_motion
