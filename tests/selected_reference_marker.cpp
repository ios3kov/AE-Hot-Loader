#include "SelectedReferenceConfig.hpp"
#include <cassert>
#include <cstring>

namespace {
unsigned registry_reads = 0;
bool present = false;
AEGP_RenderQueueState state = AEGP_RenderQueueState_STOPPED;
scoped::fs::path resource, replacement;

A_Err QueueState(AEGP_RenderQueueState* out) {
    *out = state;
    return 0;
}
A_Err Count(A_long* out) {
    ++registry_reads;
    *out = 1;
    return 0;
}
A_Err Next(AEGP_InstalledEffectKey last, AEGP_InstalledEffectKey* out) {
    ++registry_reads;
    *out = last == AEGP_InstalledEffectKey_NONE ? 796 : AEGP_InstalledEffectKey_NONE;
    return 0;
}
A_Err Match(AEGP_InstalledEffectKey key, A_char* out) {
    ++registry_reads;
    assert(key == 796);
    std::strcpy(out, present ? selected_config.match.c_str() : "foreign.effect");
    if (!replacement.empty()) scoped::fs::rename(replacement, resource);
    return 0;
}
}

int main() {
    AEGP_RenderQueueSuite1 queue{};
    queue.AEGP_GetRenderQueueState = QueueState;
    AEGP_EffectSuite5 effects{};
    effects.AEGP_GetNumInstalledEffects = Count;
    effects.AEGP_GetNextInstalledEffect = Next;
    effects.AEGP_GetEffectMatchName = Match;
    const auto bundle = scoped::fs::path(selected_config.root) / selected_config.bundle;
    assert(selected::Inspect(selected_config, bundle, &queue, &effects) == "READERS_AND_ROLLBACK_UNPROVEN");
    assert(registry_reads == 5);
    present = true;
    assert(selected::Inspect(selected_config, bundle, &queue, &effects) == "ALREADY_PRESENT");
    assert(registry_reads == 10);
    auto wrong = selected_config;
    wrong.files.begin()->second = std::string(64, '0');
    assert(selected::Inspect(wrong, bundle, &queue, &effects) == "INVALID_SELECTION");
    assert(registry_reads == 10);
    state = AEGP_RenderQueueState_RENDERING;
    assert(selected::Inspect(selected_config, bundle, &queue, &effects) == "RENDERING");
    assert(registry_reads == 10);
    state = AEGP_RenderQueueState_STOPPED;
    resource = bundle / "Contents/Resources" / (bundle.stem().string() + ".rsrc");
    replacement = bundle.parent_path().parent_path() / "same-marker-resource";
    assert(scoped::fs::copy_file(resource, replacement));
    assert(!scoped::fs::equivalent(resource, replacement));
    assert(selected::Inspect(selected_config, bundle, &queue, &effects) == "INVALID_SELECTION");
    assert(registry_reads == 15);
}
