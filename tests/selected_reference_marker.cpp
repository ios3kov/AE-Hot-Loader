#include "SelectedReferenceConfig.hpp"
#include "../agent/native/SelectedResource.hpp"
#include <atomic>
#include <cassert>
#include <cstring>
#include <future>
#include <thread>

namespace {
unsigned registry_reads = 0;
bool present = false;
AEGP_RenderQueueState state = AEGP_RenderQueueState_STOPPED;
scoped::fs::path resource, replacement;
std::chrono::steady_clock::time_point next_until;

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
    if (next_until != std::chrono::steady_clock::time_point{}) {
        std::this_thread::sleep_until(next_until);
        next_until = {};
    }
    *out = last == AEGP_InstalledEffectKey_NONE ? 796 : AEGP_InstalledEffectKey_NONE;
    return 0;
}
A_Err Match(AEGP_InstalledEffectKey key, A_char* out) {
    ++registry_reads;
    assert(key == 796);
    std::strcpy(out, present ? selected_config.match.c_str() : "foreign.effect");
    if (!replacement.empty()) {
        scoped::fs::rename(replacement, resource);
        replacement.clear();
    }
    return 0;
}

using Clock = selected::Publication::Clock;
using namespace std::chrono_literals;

scoped::fs::path Bundle(const scoped::Config& config) {
    return scoped::fs::path(config.root) / config.bundle;
}

scoped::Config Copy(const char* name) {
    auto config = selected_config;
    const auto root = scoped::fs::path(config.root).parent_path() / name;
    assert(scoped::fs::create_directory(root));
    assert(chmod(root.c_str(), 0700) == 0);
    config.root = root.string();
    scoped::fs::copy(Bundle(selected_config), Bundle(config), scoped::fs::copy_options::recursive);
    return config;
}

bool Retained(const struct stat& expected) {
    for (int fd = 0; fd < getdtablesize(); ++fd) {
        struct stat held {};
        if (!fstat(fd, &held) && held.st_dev == expected.st_dev && held.st_ino == expected.st_ino)
            return true;
    }
    return false;
}

void TestPublication(const AEGP_RenderQueueSuite1* queue, const AEGP_EffectSuite5* effects) {
    const auto a = Copy("snapshot-a");
    const auto b = Copy("snapshot-b");
    const auto c = Copy("snapshot-c");
    selected::Publication store;
    assert(!store.Read());
    assert(selected::Inspect(store, a, Bundle(a), queue, effects, Clock::now() + 5s) ==
           "READERS_AND_ROLLBACK_UNPROVEN");
    const auto deadline = [] { return Clock::now() + 5s; };
    const auto ready = [] { return true; };
    auto previous = store.Read();
    assert(previous && previous->config.root == a.root);
    const auto file = a.files.begin()->first;
    const auto part = Bundle(a) / file;
    struct stat before {};
    assert(lstat(part.c_str(), &before) == 0 && Retained(before));
    const auto original = scoped::Read(part, 16 * 1024 * 1024);
    assert(previous->bytes.at(file) == original);
    const int fd = open(part.c_str(), O_WRONLY | O_NOFOLLOW);
    assert(fd >= 0);
    const char corrupt = original.front() == 'X' ? 'Y' : 'X';
    assert(pwrite(fd, &corrupt, 1, 0) == 1 && close(fd) == 0);
    struct stat changed {};
    assert(lstat(part.c_str(), &changed) == 0 && before.st_dev == changed.st_dev && before.st_ino == changed.st_ino);
    assert(scoped::Read(part, 16 * 1024 * 1024) != original);
    assert(store.Read()->bytes.at(file) == original);
    assert(store.Publish(a, Bundle(a), deadline(), ready) == "INVALID_SELECTION");
    assert(store.Read() == previous);

    bool inspected = false;
    assert(store.Publish(b, Bundle(b), Clock::now() - 1s, [&] {
        inspected = true;
        return true;
    }) == "TIMED_OUT");
    assert(!inspected && store.Read() == previous);
    assert(store.Publish(b, Bundle(b), deadline(), [] { return false; }) == "REFUSED");
    assert(store.Read() == previous);
    assert(store.Publish(b, Bundle(b), deadline(), []() -> bool { throw std::runtime_error("test"); }) ==
           "REFUSED");
    assert(store.Read() == previous);
    assert(store.Publish(b, Bundle(b), deadline(), [&] {
        assert(store.Read() == previous);
        assert(store.Publish(c, Bundle(c), deadline(), ready) == "REENTRANT");
        return false;
    }) == "REFUSED");
    assert(store.Read() == previous);
    const auto reads_before_render = registry_reads;
    state = AEGP_RenderQueueState_RENDERING;
    assert(selected::Inspect(store, b, Bundle(b), queue, effects, deadline()) == "RENDERING");
    assert(store.Read() == previous && registry_reads == reads_before_render);
    state = AEGP_RenderQueueState_STOPPED;
    assert(selected::Inspect(store, b, Bundle(b), queue, nullptr, deadline()) == "REGISTRY_UNKNOWN");
    assert(store.Read() == previous);
    const auto reads_before_timeout = registry_reads;
    next_until = Clock::now() + 500ms;
    assert(selected::Inspect(store, b, Bundle(b), queue, effects, next_until) == "TIMED_OUT");
    assert(next_until == Clock::time_point{} && registry_reads == reads_before_timeout + 2);
    assert(store.Read() == previous);
    bool expired_during_validation = false;
    const auto expiring = Clock::now() + 500ms;
    assert(store.Publish(b, Bundle(b), expiring, [&] {
        expired_during_validation = true;
        std::this_thread::sleep_until(expiring);
        return true;
    }) == "TIMED_OUT");
    assert(expired_during_validation && store.Read() == previous);
    auto wrong = b;
    wrong.files.begin()->second[0] = '0';
    assert(store.Publish(wrong, Bundle(wrong), deadline(), ready) == "INVALID_SELECTION");
    assert(store.Read() == previous);
    const auto altered = Bundle(b) / file;
    assert(store.Publish(b, Bundle(b), deadline(), [&] {
        const int target = open(altered.c_str(), O_WRONLY | O_NOFOLLOW);
        assert(target >= 0);
        assert(pwrite(target, &corrupt, 1, 0) == 1 && close(target) == 0);
        return true;
    }) == "INVALID_SELECTION");
    assert(store.Read() == previous);
    const int restore = open(altered.c_str(), O_WRONLY | O_NOFOLLOW);
    assert(restore >= 0);
    assert(pwrite(restore, original.data(), 1, 0) == 1 && close(restore) == 0);
    const auto duplicate = scoped::fs::path(b.root).parent_path() / "candidate-replacement";
    assert(scoped::fs::copy_file(altered, duplicate));
    assert(!scoped::fs::equivalent(altered, duplicate));
    assert(store.Publish(b, Bundle(b), deadline(), [&] {
        scoped::fs::rename(duplicate, altered);
        return true;
    }) == "INVALID_SELECTION");
    assert(store.Read() == previous);

    std::promise<void> entered, unblock;
    auto wait = unblock.get_future();
    auto entered_future = entered.get_future();
    auto writer = std::async(std::launch::async, [&] {
        return store.Publish(b, Bundle(b), deadline(), [&] {
            entered.set_value();
            wait.get();
            return true;
        });
    });
    if (entered_future.wait_for(2s) != std::future_status::ready) {
        unblock.set_value();
        assert(false && "writer never reached validation");
    }
    constexpr unsigned reader_count = 4;
    std::promise<void> begin;
    auto begin_reading = begin.get_future().share();
    std::atomic<unsigned> started{0};
    std::vector<std::future<void>> readers;
    for (unsigned n = 0; n < reader_count; ++n) {
        readers.push_back(std::async(std::launch::async, [&] {
            if (++started == reader_count) begin.set_value();
            begin_reading.wait();
            for (int i = 0; i < 100; ++i) {
                const auto read = store.Read();
                assert(read == previous && read->bytes.at(file) == original);
            }
        }));
    }
    const auto reader_deadline = Clock::now() + 1s;
    for (auto& reader : readers) {
        const auto status = reader.wait_until(reader_deadline);
        if (status != std::future_status::ready) unblock.set_value();
        assert(status == std::future_status::ready && "reader blocked behind validator");
        reader.get();
    }
    std::atomic<bool> published{false};
    started = 0;
    readers.clear();
    for (unsigned n = 0; n < reader_count; ++n) {
        readers.push_back(std::async(std::launch::async, [&] {
            assert(store.Read() == previous);
            ++started;
            do {
                const auto read = store.Read();
                assert(read && (read->config.root == a.root || read->config.root == c.root));
                assert(read->bytes.size() == a.files.size() && read->bytes.at(file) == original);
            } while (!published.load());
            assert(store.Read()->config.root == c.root);
        }));
    }
    const auto start_deadline = Clock::now() + 1s;
    while (started < reader_count) {
        assert(Clock::now() < start_deadline && "readers did not start");
        std::this_thread::yield();
    }
    auto other = std::async(std::launch::async, [&] {
        auto result = store.Publish(c, Bundle(c), deadline(), ready);
        published = true;
        return result;
    });
    const auto concurrent = other.wait_for(1s);
    if (concurrent != std::future_status::ready) unblock.set_value();
    assert(concurrent == std::future_status::ready && "second writer blocked behind first validator");
    assert(other.get() == "LOCAL_SNAPSHOT_READY");
    for (auto& reader : readers) reader.get();
    const auto current = store.Read();
    assert(current != previous && current->config.root == c.root);
    unblock.set_value();
    assert(writer.get() == "STALE_WRITER");
    assert(store.Read() == current);
    assert(scoped::fs::remove(part));
    assert(previous->bytes.at(file) == original && Retained(before));
    previous.reset();
    assert(!Retained(before));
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
    present = false;
    TestPublication(&queue, &effects);
}
