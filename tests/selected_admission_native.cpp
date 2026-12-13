#include "SelectedReferenceConfig.hpp"
#include "../experiments/ordinary_discovery/SelectedModule.hpp"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
#include <future>
#include <thread>
#include <vector>

namespace {
using Clock = selected::Publication::Clock;
using namespace std::chrono_literals;
enum class Path { Valid, Paused, Rendering, LateRender, QueueError, UnknownQueue, Present, DuplicateKeys,
                  EmptyRoster, NegativeKey, NameChanged, EarlyEnd, MissingEnd, CountChanges, Unterminated, Timeout, OwnerLost,
                  Tampered, ReleaseFailure, MissingSuite, Reentrant, WrongThread };

struct Model {
    Path path = Path::Valid;
    int queues = 0, counts = 0, nexts = 0, names = 0, writes = 0;
    bool owns = true;
    Clock::time_point timeout;
    std::vector<std::string> acquired, released;
} model;

std::shared_ptr<const selected::Snapshot> snapshot;
scoped::fs::path resource;
SPBasicSuite basic;
std::string nested_status;

A_Err Queue(AEGP_RenderQueueState* value) {
    ++model.queues;
    if (model.path == Path::QueueError) return 1;
    if (model.path == Path::UnknownQueue) return 0; // leave sentinel untouched
    if (model.path == Path::Paused) *value = AEGP_RenderQueueState_PAUSED;
    else if (model.path == Path::Rendering || (model.path == Path::LateRender && model.queues > 1))
        *value = AEGP_RenderQueueState_RENDERING;
    else *value = AEGP_RenderQueueState_STOPPED;
    return 0;
}

A_Err Count(A_long* count) {
    ++model.counts;
    *count = model.path == Path::EmptyRoster ? 0 :
        model.path == Path::CountChanges && model.counts > 1 ? 3 : 2;
    return 0;
}

A_Err Next(AEGP_InstalledEffectKey last, AEGP_InstalledEffectKey* next) {
    ++model.nexts;
    if (model.path == Path::Timeout) std::this_thread::sleep_until(model.timeout + 10ms);
    if (model.path == Path::OwnerLost) model.owns = false;
    if (last == 0) *next = model.path == Path::EarlyEnd ? 0 :
        model.path == Path::NegativeKey ? -1 : 11;
    if (last == 11) *next = model.path == Path::DuplicateKeys ? 11 : 12;
    if (last == 12 && model.path != Path::MissingEnd) *next = 0;
    return 0;
}

A_Err Match(AEGP_InstalledEffectKey key, A_char* name) {
    ++model.names;
    if (model.path == Path::Unterminated) return 0; // no valid name
    const bool present = model.path == Path::Present && key == 11;
    std::strcpy(name, present ? selected_config.match.c_str() :
        key == 11 ? "foreign.one" : model.path == Path::NameChanged && model.names > 2 ?
        "foreign.changed" : "foreign.two");
    if (model.path == Path::Tampered && model.names == 1) {
        const auto original = resource.string() + ".saved";
        scoped::fs::rename(resource, original);
        scoped::fs::copy_file(original, resource); // exact bytes, different object
        return 0;
    }
    if (model.path == Path::Reentrant && model.names == 1) {
        nested_status = selected::CheckAdmission(&basic, snapshot, model.timeout, [] {return true;}).reason;
    }
    return 0;
}

A_Err Set(AEGP_RenderQueueState) {++model.writes;return 1;}
A_Err Apply(AEGP_PluginID, AEGP_LayerH, AEGP_InstalledEffectKey, AEGP_EffectRefH*) {++model.writes;return 1;}

const AEGP_RenderQueueSuite1 queue = [] {
    AEGP_RenderQueueSuite1 suite{};
    suite.AEGP_GetRenderQueueState = Queue;
    suite.AEGP_SetRenderQueueState = Set;
    return suite;
}();
const AEGP_EffectSuite5 effects = [] {
    AEGP_EffectSuite5 suite{};
    suite.AEGP_GetNumInstalledEffects = Count;
    suite.AEGP_GetNextInstalledEffect = Next;
    suite.AEGP_GetEffectMatchName = Match;
    suite.AEGP_ApplyEffect = Apply;
    return suite;
}();

SPErr Acquire(const char* name, int32 version, const void** out) {
    if (std::strcmp(name, kAEGPRenderQueueSuite) == 0 && version == kAEGPRenderQueueSuiteVersion1)
        *out = &queue;
    else if (std::strcmp(name, kAEGPEffectSuite) == 0 && version == kAEGPEffectSuiteVersion5) {
        if (model.path == Path::MissingSuite) return 1;
        *out = &effects;
    } else return 1;
    model.acquired.emplace_back(name);
    return 0;
}

SPErr Release(const char* name, int32) {
    model.released.emplace_back(name);
    return model.path == Path::ReleaseFailure && std::strcmp(name, kAEGPEffectSuite) == 0;
}

selected::Admission Run(Path path, const char* reason, int count = -1) {
    model = {};
    model.path = path;
    model.timeout = Clock::now() + (path == Path::Timeout ? 35ms : 5s);
    const auto invoke = [&] {
        return selected::CheckAdmission(&basic, snapshot, model.timeout, [] {return model.owns;});
    };
    const auto result = path == Path::WrongThread ? std::async(std::launch::async, invoke).get() : invoke();
    if (result.reason != reason || result.count != count) {
        std::fprintf(stderr, "scenario %d: expected %s/%d, got %s/%ld\n", static_cast<int>(path),
                     reason, count, result.reason.c_str(), static_cast<long>(result.count));
    }
    assert(result.reason == reason && result.count == count);
    assert(model.released == std::vector<std::string>(model.acquired.rbegin(), model.acquired.rend()));
    assert(!model.writes);
    return result;
}
}

int main() {
    basic.AcquireSuite = Acquire;
    basic.ReleaseSuite = Release;
    const auto bundle = scoped::fs::path(selected_config.root) / selected_config.bundle;
    const auto binary = bundle / "Contents/MacOS" / bundle.stem();
    assert(!dlopen(binary.c_str(), RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST));
    for (const auto& member : selected_config.files)
        if (member.first.find(".rsrc") != std::string::npos) resource = bundle / member.first;
    selected::Publication held;
    assert(held.Publish(selected_config,bundle,Clock::now()+5s,[]{return true;}) == "LOCAL_SNAPSHOT_READY");
    snapshot = held.Read();
    assert(snapshot);
    auto result = selected::CheckAdmission(&basic,snapshot,Clock::now()-1ms,[]{return true;});
    assert(result.reason == "TIMED_OUT" && result.count == -1 && model.acquired.empty());
    result = selected::CheckAdmission(&basic,snapshot,Clock::now()+5s,[]{return false;});
    assert(result.reason == "OWNER_CONFLICT" && result.count == -1 && model.acquired.empty());
    result = selected::CheckAdmission(&basic,{},Clock::now()+5s,[]{return true;});
    assert(result.reason == "INVALID_SELECTION" && result.count == -1);
    Run(Path::Valid,"OWNERSHIP_READERS_ROLLBACK_UNPROVEN",2);
    assert(model.counts == 4 && model.nexts == 6 && model.names == 4 && model.queues >= 2);
    Run(Path::Rendering,"RENDERING");
    assert(!model.counts && !model.nexts && !model.names);
    Run(Path::Paused,"PAUSED");
    assert(!model.counts && !model.nexts && !model.names);
    Run(Path::LateRender,"RENDERING");
    Run(Path::QueueError,"QUEUE_UNKNOWN");
    Run(Path::UnknownQueue,"QUEUE_UNKNOWN");
    Run(Path::Present,"ALREADY_PRESENT");
    for (auto path : {Path::DuplicateKeys, Path::EmptyRoster, Path::NegativeKey, Path::NameChanged,
                      Path::EarlyEnd, Path::MissingEnd, Path::CountChanges, Path::Unterminated})
        Run(path,"REGISTRY_UNKNOWN");
    Run(Path::Timeout,"TIMED_OUT");
    assert(model.nexts == 1 && !model.names);
    Run(Path::OwnerLost,"OWNER_CONFLICT");
    assert(model.nexts == 1 && !model.names);
    Run(Path::MissingSuite,"SUITE_UNKNOWN");
    Run(Path::ReleaseFailure,"RELEASE_FAILED");
    Run(Path::Reentrant,"OWNERSHIP_READERS_ROLLBACK_UNPROVEN",2);
    assert(nested_status == "REENTRANT");
    Run(Path::WrongThread,"QUEUE_UNKNOWN");
    assert(!model.queues && !model.names);
    Run(Path::Tampered,"INVALID_SELECTION");
    assert(held.Read() == snapshot && !dlopen(binary.c_str(), RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST));
}
