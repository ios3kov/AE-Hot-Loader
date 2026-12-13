// An observation only. No loader, dispatch hook, or "allowed" result.
// Use the clean, pinned Config emitted by selected_module.py.
#pragma once
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "../../agent/native/SelectedResource.hpp"
#include <cstring>
#include <pthread.h>

namespace selected {
inline const char* QueueBlocker(const AEGP_RenderQueueSuite1* queue) {
    AEGP_RenderQueueState state = static_cast<AEGP_RenderQueueState>(-1);
    if (pthread_main_np() != 1 || !queue || !queue->AEGP_GetRenderQueueState ||
        queue->AEGP_GetRenderQueueState(&state))
        return "QUEUE_UNKNOWN";
    switch (state) {
        case AEGP_RenderQueueState_STOPPED: return nullptr;
        case AEGP_RenderQueueState_PAUSED: return "PAUSED";
        case AEGP_RenderQueueState_RENDERING: return "RENDERING";
        default: return "QUEUE_UNKNOWN";
    }
}

// The public suite exposes installed match names, not a binding between an
// installed key, the selected file, and its version. Any match is a conflict.
inline std::string Observe(const std::string& match, const AEGP_RenderQueueSuite1* queue,
                           const AEGP_EffectSuite5* effects, Publication::Clock::time_point deadline) {
    const auto expired = [&] { return Publication::Clock::now() >= deadline; };
    if (expired()) return "TIMED_OUT";
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (!effects || !effects->AEGP_GetNumInstalledEffects ||
        !effects->AEGP_GetNextInstalledEffect || !effects->AEGP_GetEffectMatchName)
        return "REGISTRY_UNKNOWN";
    A_long count = -1, end_count = -1;
    if (expired()) return "TIMED_OUT";
    if (effects->AEGP_GetNumInstalledEffects(&count) || count < 0 || count > 20000)
        return "REGISTRY_UNKNOWN";
    std::set<AEGP_InstalledEffectKey> seen;
    AEGP_InstalledEffectKey previous = AEGP_InstalledEffectKey_NONE;
    bool present = false;
    for (A_long i = 0; i < count; ++i) {
        if (expired()) return "TIMED_OUT";
        AEGP_InstalledEffectKey key = AEGP_InstalledEffectKey_NONE;
        char name[AEGP_MAX_EFFECT_MATCH_NAME_SIZE];
        std::memset(name, 0xff, sizeof(name));
        if (effects->AEGP_GetNextInstalledEffect(previous, &key) ||
            key == AEGP_InstalledEffectKey_NONE || !seen.insert(key).second) return "REGISTRY_UNKNOWN";
        if (expired()) return "TIMED_OUT";
        if (effects->AEGP_GetEffectMatchName(key, name) ||
            !std::memchr(name, 0, sizeof(name)) || !name[0]) return "REGISTRY_UNKNOWN";
        if (match == name) present = true;
        previous = key;
    }
    // Count alone cannot establish the end of the cursor sequence, even
    // for count == 0. An untouched output must not look like an explicit end.
    AEGP_InstalledEffectKey tail = -1;
    if (expired()) return "TIMED_OUT";
    if (effects->AEGP_GetNextInstalledEffect(previous, &tail) ||
        tail != AEGP_InstalledEffectKey_NONE) return "REGISTRY_UNKNOWN";
    if (expired()) return "TIMED_OUT";
    if (effects->AEGP_GetNumInstalledEffects(&end_count) || end_count != count)
        return "REGISTRY_UNKNOWN";
    if (expired()) return "TIMED_OUT";
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (expired()) return "TIMED_OUT";
    // Even a stable count plus STOPPED cannot exclude preview, render
    // workers, other readers, or partial writes without a verified rollback.
    return present ? "ALREADY_PRESENT" : "READERS_AND_ROLLBACK_UNPROVEN";
}

// The returned status always blocks AE mutation. Only the local marker
// snapshot may be published, and only after a complete, conflict-free read.
inline std::string Inspect(Publication& store, const scoped::Config& c, const scoped::fs::path& path,
                           const AEGP_RenderQueueSuite1* queue, const AEGP_EffectSuite5* effects,
                           Publication::Clock::time_point deadline) {
    static thread_local bool inspecting = false;
    if (inspecting) return "REENTRANT";
    inspecting = true;
    struct Reset { bool& active; ~Reset() { active = false; } } reset{inspecting};
    if (Publication::Clock::now() >= deadline) return "TIMED_OUT";
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (ReferenceMarker(c)) {
        std::string observation;
        const auto match = c.match;
        auto result = store.Publish(c, path, deadline, [&] {
            observation = Observe(match, queue, effects, deadline);
            return observation == "READERS_AND_ROLLBACK_UNPROVEN";
        });
        if (result == "LOCAL_SNAPSHOT_READY" || (result == "REFUSED" && !observation.empty()))
            return observation;
        return result;
    }
    // Historical Embedded controls remain inspection-only.
    Selection selection;
    if (!Matches(c, path, &selection)) return "INVALID_SELECTION";
    auto result = Observe(c.match, queue, effects, deadline);
    if (!selection.Unchanged() || !Matches(c, path) || !selection.Unchanged()) return "INVALID_SELECTION";
    return result;
}

inline std::string Inspect(const scoped::Config& c, const scoped::fs::path& path,
                           const AEGP_RenderQueueSuite1* queue, const AEGP_EffectSuite5* effects) {
    Publication local;
    return Inspect(local, c, path, queue, effects, Publication::Clock::time_point::max());
}
}  // namespace selected
