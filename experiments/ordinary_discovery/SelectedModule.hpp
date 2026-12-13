// An observation only. No loader, dispatch hook, or "allowed" result.
// Use the clean, pinned Config emitted by selected_module.py.
#pragma once
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "../../agent/native/SelectedResource.hpp"
#include <cstring>
#include <pthread.h>
#include <utility>
#include <vector>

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

using Inventory = std::vector<std::pair<AEGP_InstalledEffectKey, std::string>>;

// The public suite exposes installed match names, not a binding between an
// installed key, the selected file, and its version. Any match is a conflict.
inline std::string Observe(const std::string& match, const AEGP_RenderQueueSuite1* queue,
                           const AEGP_EffectSuite5* effects, Publication::Clock::time_point deadline,
                           Inventory* inventory = nullptr, const std::function<bool()>& owns = {},
                           bool verify = false) {
    const auto stop = [&]() -> const char* {
        if (Publication::Clock::now() >= deadline) return "TIMED_OUT";
        if (owns && !owns()) return "OWNER_CONFLICT";
        return Publication::Clock::now() >= deadline ? "TIMED_OUT" : nullptr;
    };
    if (const auto* reason = stop()) return reason;
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (!effects || !effects->AEGP_GetNumInstalledEffects ||
        !effects->AEGP_GetNextInstalledEffect || !effects->AEGP_GetEffectMatchName)
        return "REGISTRY_UNKNOWN";
    A_long count = -1, end_count = -1;
    if (const auto* reason = stop()) return reason;
    if (effects->AEGP_GetNumInstalledEffects(&count) || count < 0 || count > 20000)
        return "REGISTRY_UNKNOWN";
    if (inventory && (count == 0 || count > 8192)) return "REGISTRY_UNKNOWN";
    if (verify && (!inventory || inventory->size() != static_cast<std::size_t>(count)))
        return "REGISTRY_UNKNOWN";
    std::set<AEGP_InstalledEffectKey> seen;
    AEGP_InstalledEffectKey previous = AEGP_InstalledEffectKey_NONE;
    bool present = false;
    for (A_long i = 0; i < count; ++i) {
        if (const auto* reason = stop()) return reason;
        AEGP_InstalledEffectKey key = AEGP_InstalledEffectKey_NONE;
        char name[AEGP_MAX_EFFECT_MATCH_NAME_SIZE];
        std::memset(name, 0xff, sizeof(name));
        if (effects->AEGP_GetNextInstalledEffect(previous, &key) ||
            key == AEGP_InstalledEffectKey_NONE || (inventory && key < 0) ||
            !seen.insert(key).second) return "REGISTRY_UNKNOWN";
        if (verify && (*inventory)[i].first != key) return "REGISTRY_UNKNOWN";
        if (const auto* reason = stop()) return reason;
        if (effects->AEGP_GetEffectMatchName(key, name) ||
            !std::memchr(name, 0, sizeof(name)) || !name[0]) return "REGISTRY_UNKNOWN";
        if (inventory) {
            if (match == name) return "ALREADY_PRESENT";
            if (verify && (*inventory)[i].second != name) return "REGISTRY_UNKNOWN";
            if (!verify) inventory->emplace_back(key, name);
        } else if (match == name) present = true;
        previous = key;
    }
    // Count alone cannot establish the end of the cursor sequence, even
    // for count == 0. An untouched output must not look like an explicit end.
    AEGP_InstalledEffectKey tail = -1;
    if (const auto* reason = stop()) return reason;
    if (effects->AEGP_GetNextInstalledEffect(previous, &tail) ||
        tail != AEGP_InstalledEffectKey_NONE) return "REGISTRY_UNKNOWN";
    if (const auto* reason = stop()) return reason;
    if (effects->AEGP_GetNumInstalledEffects(&end_count) || end_count != count)
        return "REGISTRY_UNKNOWN";
    if (const auto* reason = stop()) return reason;
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (const auto* reason = stop()) return reason;
    // Even a stable count plus STOPPED cannot exclude preview, render
    // workers, other readers, or partial writes without a verified rollback.
    return present ? "ALREADY_PRESENT" : "READERS_AND_ROLLBACK_UNPROVEN";
}

struct Admission {
    std::string reason;
    A_long count = -1;
};

// Only the validation Agent supplies a retained snapshot. Even two matching
// traversals cannot lock AE readers or provide ownership and rollback.
inline Admission CheckAdmission(SPBasicSuite* api, const std::shared_ptr<const Snapshot>& snapshot,
                                 Publication::Clock::time_point deadline,
                                 const std::function<bool()>& owns) {
    static thread_local bool active = false;
    if (active) return {"REENTRANT"};
    active = true;
    struct Reset { ~Reset() { active = false; } } reset;
    if (!pthread_main_np()) return {"QUEUE_UNKNOWN"};
    if (!api || !api->AcquireSuite || !api->ReleaseSuite) return {"SUITE_UNKNOWN"};
    const AEGP_RenderQueueSuite1* queue = nullptr;
    const AEGP_EffectSuite5* effects = nullptr;
    bool have_queue = false, have_effects = false;
    const auto stop = [&]() -> const char* {
        if (Publication::Clock::now() >= deadline) return "TIMED_OUT";
        if (!owns || !owns()) return "OWNER_CONFLICT";
        if (!snapshot || !snapshot->RecheckHeld()) return "INVALID_SELECTION";
        if (!owns()) return "OWNER_CONFLICT";
        return Publication::Clock::now() >= deadline ? "TIMED_OUT" : nullptr;
    };
    const auto inspect = [&]() -> Admission {
        if (const auto* reason = stop()) return {reason};
        have_queue = !api->AcquireSuite(kAEGPRenderQueueSuite, kAEGPRenderQueueSuiteVersion1,
                                        reinterpret_cast<const void**>(&queue));
        if (!have_queue || !queue) return {"SUITE_UNKNOWN"};
        if (const auto* reason = stop()) return {reason};
        if (const auto* reason = QueueBlocker(queue)) return {reason};
        if (const auto* reason = stop()) return {reason};
        have_effects = !api->AcquireSuite(kAEGPEffectSuite, kAEGPEffectSuiteVersion5,
                                          reinterpret_cast<const void**>(&effects));
        if (!have_effects || !effects) return {"SUITE_UNKNOWN"};
        Inventory inventory;
        for (const bool verify : {false, true}) {
            const auto reason = Observe(snapshot->config.match, queue, effects, deadline, &inventory, owns, verify);
            if (reason != "READERS_AND_ROLLBACK_UNPROVEN") return {reason};
            if (const auto* failure = stop()) return {failure};
        }
        return {"OWNERSHIP_READERS_ROLLBACK_UNPROVEN", static_cast<A_long>(inventory.size())};
    };
    Admission result{"REGISTRY_UNKNOWN"};
    try { result = inspect(); } catch (...) { /* Keep the refusal and release both suites. */ }
    const bool released_effects = !have_effects || !api->ReleaseSuite(kAEGPEffectSuite, kAEGPEffectSuiteVersion5);
    const bool released_queue = !have_queue || !api->ReleaseSuite(kAEGPRenderQueueSuite, kAEGPRenderQueueSuiteVersion1);
    if (!released_effects || !released_queue) return {"RELEASE_FAILED"};
    if (result.count > 0) {
        if (const auto* failure = stop()) return {failure};
    }
    return result;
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
