#include "SelectedReferenceConfig.hpp"
#include "../agent/native/SelectedExecutable.hpp"
#include "../experiments/startup_calibration/MarkerStartupState.hpp"
#include <cassert>
#include <cstring>
#include <dlfcn.h>
#include <future>
#include <string_view>

namespace {
using Clock = selected::Publication::Clock;
using namespace std::chrono_literals;
constexpr int no_load = RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST;

void VerifyZeroRegistration(void* handle) {
    const auto identify = reinterpret_cast<const char*(*)()>(
        dlsym(handle, "AEHL_MarkerBuildIdentity"));
    const auto startup = reinterpret_cast<startup_marker::ReadStartupState>(
        dlsym(handle, "AEHL_MarkerStartupState"));
    assert(identify && startup);
    const auto identity = selected_config.commit + ":" + selected_config.build_id;
    assert(std::strcmp(identify(), identity.c_str()) == 0);
    startup_marker::StartupState state;
    assert(startup(&state));
    assert(state.metadata_entry_present == 1 && state.registration_started == 0 &&
           state.registration_completed == 0 && !state.callback_address && !state.registration_on_main &&
           !state.global_setup_calls && !state.parameter_setup_calls && !state.context_ready);
    assert(std::strcmp(state.registration_match, selected_config.match.c_str()) == 0);
}

struct Sync {
    std::promise<void> acquired, verify, verified, release;
};

void ConcurrentDrain(selected::Executable& owner, const scoped::fs::path& binary) {
    Sync first, second;
    const auto work = [&](Sync& gate) {
        auto reader = owner.Read();
        assert(reader && reader->Verify());
        gate.acquired.set_value();
        gate.verify.get_future().get();
        assert(reader->Verify()); // Cancellation protects acquired readers.
        gate.verified.set_value();
        gate.release.get_future().get();
        reader.reset();
    };

    auto a = std::async(std::launch::async, work, std::ref(first));
    auto b = std::async(std::launch::async, work, std::ref(second));
    first.acquired.get_future().get();
    second.acquired.get_future().get();
    assert(!owner.Close());
    auto cancelled = std::async(std::launch::async, [&] {return owner.Cancel();});
    assert(cancelled.get());
    assert(!owner.Cancel() && !owner.Read() && !owner.Close());
    first.verify.set_value();
    second.verify.set_value();
    first.verified.get_future().get();
    second.verified.get_future().get();
    first.release.set_value();
    a.get();
    assert(!owner.Close()); // The second read still owns its view.
    second.release.set_value();
    b.get();
    auto wrong_thread = std::async(std::launch::async, [&] {return owner.Close();});
    assert(!wrong_thread.get());
    auto* still = dlopen(binary.c_str(), no_load);
    assert(still);
    VerifyZeroRegistration(still);
    assert(dlclose(still) == 0);
    assert(owner.Close() && !owner.Close() && !owner.Read());
    assert(!dlopen(binary.c_str(), no_load));
}
}

int main(int argc, char** argv) {
    assert(argc == 2);
    const std::string_view mode(argv[1]);
    const auto bundle = scoped::fs::path(selected_config.root) / selected_config.bundle;
    const auto binary = bundle / "Contents/MacOS" / bundle.stem();
    selected::Publication store;
    assert(store.Publish(selected_config,bundle,Clock::now()+5s,[]{return true;}) == "LOCAL_SNAPSHOT_READY");
    const auto snapshot = store.Read();
    assert(snapshot);
    assert(!dlopen(binary.c_str(), no_load));

    selected::Executable owner;
    assert(!owner.Read() && !owner.Close());
    if (mode == "unloaded") {
        assert(!owner.Acquire(snapshot, Clock::now()+5s));
        assert(!dlopen(binary.c_str(), no_load));
        auto* initial = dlopen(binary.c_str(), RTLD_NOW | RTLD_LOCAL | RTLD_FIRST);
        assert(initial);
        assert(!owner.Acquire(snapshot, Clock::now()+5s));
        assert(!owner.Read());
        assert(dlclose(initial) == 0 && !dlopen(binary.c_str(), no_load));
        return 0;
    }

    auto* initial = dlopen(binary.c_str(), RTLD_NOW | RTLD_LOCAL | RTLD_FIRST);
    assert(initial);
    VerifyZeroRegistration(initial);
    if (mode == "cancelled-before-acquire") {
        auto cancelled = std::async(std::launch::async, [&] {return owner.Cancel();});
        assert(cancelled.get());
        assert(!owner.Acquire(snapshot, Clock::now()+5s));
        assert(!owner.Read() && !owner.Close());
        assert(store.Read() == snapshot);
        assert(dlclose(initial) == 0 && !dlopen(binary.c_str(), no_load));
        return 0;
    }
    if (mode == "expired") {
        assert(!owner.Acquire(snapshot, Clock::now()-1ms));
        assert(!owner.Acquire(snapshot, Clock::now()+5s));
        assert(!owner.Read());
        assert(dlclose(initial) == 0 && !dlopen(binary.c_str(), no_load));
        return 0;
    }
    if (mode == "tampered" || mode == "stale-image") {
        const auto saved = bundle.parent_path().parent_path() / "original-executable";
        scoped::fs::rename(binary, saved);
        scoped::fs::copy_file(saved, binary); // Identical file bytes, different inode.
        auto candidate = snapshot;
        if (mode == "stale-image") {
            assert(store.Publish(selected_config,bundle,Clock::now()+5s,[]{return true;}) ==
                   "LOCAL_SNAPSHOT_READY");
            candidate = store.Read();
            assert(candidate != snapshot && candidate->RecheckHeld());
            // Darwin's NOLOAD did not resolve the new inode. It returns the
            // original mapping at this pathname despite the valid new snapshot.
            auto* stale = dlopen(binary.c_str(), no_load);
            assert(stale && dlsym(stale, "AEHL_MarkerBuildIdentity") ==
                   dlsym(initial, "AEHL_MarkerBuildIdentity"));
            assert(dlclose(stale) == 0);
        }
        assert(!owner.Acquire(candidate, Clock::now()+5s));
        assert(!owner.Read());
        scoped::fs::remove(binary);
        scoped::fs::rename(saved, binary);
        assert(!owner.Acquire(snapshot, Clock::now()+5s));
        assert(dlclose(initial) == 0 && !dlopen(binary.c_str(), no_load));
        return 0;
    }
    assert(mode == "readers");
    assert(owner.Acquire(snapshot, Clock::now()+5s));
    assert(!owner.Acquire(snapshot, Clock::now()+5s));
    assert(dlclose(initial) == 0);
    ConcurrentDrain(owner,binary);
    assert(store.Read() == snapshot);
}
