// An observation only. No loader, dispatch hook, or "allowed" result.
// Use the clean, pinned Config emitted by selected_module.py.
#pragma once
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "ScopedDiscoveryGate.hpp"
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

inline bool Matches(const scoped::Config& c, const std::filesystem::path& path) {
    const auto hex = [](const std::string& s, size_t length) {
        return s.size() == length && s.find_first_not_of("0123456789abcdef") == std::string::npos;
    };
    const auto stem = "AEHLPairEmbedded" + c.build_id;
    if (!hex(c.build_id, 12) || !hex(c.commit, 40) || c.build_id == "88019a1a01a7" ||
        c.match != "AEHL.Embedded." + c.build_id || c.bundle != stem + ".plugin" ||
        c.root.find('\0') != std::string::npos || path != std::filesystem::path(c.root) / c.bundle ||
        c.files.size() != 4) return false;
    for (const std::string& key : std::vector<std::string>{
             "Contents/Info.plist", "Contents/_CodeSignature/CodeResources",
             "Contents/MacOS/" + stem, "Contents/Resources/" + stem + ".rsrc"}) {
        const auto it = c.files.find(key);
        if (it == c.files.end() || !hex(it->second, 64)) return false;
    }
    try {
        scoped::OwnedEvidence(c.root);
        scoped::NoLinks(path);
        // Never follow an unexpected nested bundle or read its contents.
        const std::set<std::string> dirs{
            "Contents", "Contents/MacOS", "Contents/Resources", "Contents/_CodeSignature"};
        for (const auto& entry : std::filesystem::recursive_directory_iterator(path)) {
            const auto relative = entry.path().lexically_relative(path).string();
            if (entry.is_symlink() ||
                (entry.is_directory() ? !dirs.count(relative) : !c.files.count(relative))) return false;
        }
        scoped::VerifyScope(c);
        return true;
    } catch (...) {
        return false;
    }
}

// The public suite exposes installed match names, not a binding between an
// installed key, the selected file, and its version. Any match is a conflict.
inline std::string Inspect(const scoped::Config& c, const std::filesystem::path& path,
                           const AEGP_RenderQueueSuite1* queue, const AEGP_EffectSuite5* effects) {
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (!Matches(c, path)) return "INVALID_SELECTION";
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (!effects || !effects->AEGP_GetNumInstalledEffects ||
        !effects->AEGP_GetNextInstalledEffect || !effects->AEGP_GetEffectMatchName)
        return "REGISTRY_UNKNOWN";
    A_long count = -1, end_count = -1;
    if (effects->AEGP_GetNumInstalledEffects(&count) || count < 0 || count > 20000)
        return "REGISTRY_UNKNOWN";
    std::set<AEGP_InstalledEffectKey> seen;
    AEGP_InstalledEffectKey previous = AEGP_InstalledEffectKey_NONE;
    bool present = false;
    for (A_long i = 0; i < count; ++i) {
        AEGP_InstalledEffectKey key = AEGP_InstalledEffectKey_NONE;
        char name[AEGP_MAX_EFFECT_MATCH_NAME_SIZE];
        std::memset(name, 0xff, sizeof(name));
        if (effects->AEGP_GetNextInstalledEffect(previous, &key) ||
            key == AEGP_InstalledEffectKey_NONE || !seen.insert(key).second ||
            effects->AEGP_GetEffectMatchName(key, name) ||
            !std::memchr(name, 0, sizeof(name)) || !name[0]) return "REGISTRY_UNKNOWN";
        if (c.match == name) present = true;
        previous = key;
    }
    // Count alone cannot establish the end of the cursor sequence, even
    // for count == 0. An untouched output must not look like an explicit end.
    AEGP_InstalledEffectKey tail = -1;
    if (effects->AEGP_GetNextInstalledEffect(previous, &tail) ||
        tail != AEGP_InstalledEffectKey_NONE ||
        effects->AEGP_GetNumInstalledEffects(&end_count) || end_count != count)
        return "REGISTRY_UNKNOWN";
    if (const auto* reason = QueueBlocker(queue)) return reason;
    if (!Matches(c, path)) return "INVALID_SELECTION";
    // Even a stable count plus STOPPED cannot exclude preview, render
    // workers, other readers, or partial writes without a verified rollback.
    return present ? "ALREADY_PRESENT" : "READERS_AND_ROLLBACK_UNPROVEN";
}
}  // namespace selected
