#include "../experiments/ordinary_discovery/SelectedModule.hpp"

#include <cassert>
#include <cstring>
#include <functional>
#include <iostream>
#include <thread>
#include <tuple>
#include <vector>

namespace {
constexpr char match[] = "AEHL.Embedded.123456789abc";
constexpr char foreign_match[] = "Foreign.Other.Effect";
enum class EndOfRegistry { Clean, ExtraKey, Error, Unwritten };

struct Observation {
    std::vector<AEGP_RenderQueueState> observations{AEGP_RenderQueueState_STOPPED};
    unsigned queue_reads = 0, registry_reads = 0, setters = 0;
    bool queue_error = false, no_queue_output = false, registry_error = false;
    bool present = false, repeat_key = false;
    A_long reported_count = 1;
    EndOfRegistry registry_end = EndOfRegistry::Clean;
    scoped::fs::path file_changed_during_registry_read;
    std::function<void()> replace_during_registry_read;
};
Observation* active = nullptr;

A_Err queue_state(AEGP_RenderQueueState* out) {
    const auto index = active->queue_reads++;
    if (!active->no_queue_output) {
        *out = active->observations[std::min<std::size_t>(index, active->observations.size()-1)];
    }
    return active->queue_error ? 1 : 0;
}
A_Err set_queue(AEGP_RenderQueueState) {
    ++active->setters;
    return 1;
}
A_Err count(A_long* out) {
    ++active->registry_reads;
    *out = active->repeat_key ? 2 : active->reported_count;
    return active->registry_error ? 1 : 0;
}
A_Err next(AEGP_InstalledEffectKey previous, AEGP_InstalledEffectKey* out) {
    ++active->registry_reads;
    if (active->repeat_key || (previous == AEGP_InstalledEffectKey_NONE && active->reported_count > 0)) {
        *out = static_cast<AEGP_InstalledEffectKey>(123);
        return 0;
    }
    switch (active->registry_end) {
        case EndOfRegistry::Clean: *out = AEGP_InstalledEffectKey_NONE; break;
        case EndOfRegistry::ExtraKey: *out = static_cast<AEGP_InstalledEffectKey>(124); break;
        case EndOfRegistry::Error: return 1;
        case EndOfRegistry::Unwritten: break;
    }
    return 0;
}
A_Err get_match(AEGP_InstalledEffectKey key, A_char* out) {
    ++active->registry_reads;
    assert(key == static_cast<AEGP_InstalledEffectKey>(123));
    std::strcpy(out, active->present ? match : foreign_match);
    if (!active->file_changed_during_registry_read.empty()) {
        const auto fd = open(active->file_changed_during_registry_read.c_str(), O_WRONLY | O_TRUNC);
        assert(fd >= 0 && close(fd) == 0);
    }
    if (active->replace_during_registry_read) active->replace_during_registry_read();
    return 0;
}
A_Err apply(AEGP_PluginID, AEGP_LayerH, AEGP_InstalledEffectKey, AEGP_EffectRefH*) {
    ++active->setters;
    return 1;
}

std::set<int> descriptor_inventory() {
    std::set<int> descriptors;
    const int limit = getdtablesize();
    for (int fd = 0; fd < limit; ++fd) {
        if (fcntl(fd, F_GETFD) >= 0) descriptors.insert(fd);
    }
    return descriptors;
}

void check_selected_objects_held(const scoped::fs::path& root, const scoped::fs::path& bundle) {
    std::set<std::pair<dev_t, ino_t>> identities;
    for (const int fd : descriptor_inventory()) {
        struct stat metadata {};
        assert(fstat(fd, &metadata) == 0);
        identities.emplace(metadata.st_dev, metadata.st_ino);
    }
    const auto check = [&](const scoped::fs::path& path) {
        struct stat metadata {};
        assert(lstat(path.c_str(), &metadata) == 0);
        assert(identities.count({metadata.st_dev, metadata.st_ino}) == 1);
    };
    check(root);
    check(bundle);
    for (const auto& entry : scoped::fs::recursive_directory_iterator(bundle)) check(entry.path());
}

struct Fixture {
    scoped::fs::path work, bundle, resource;
    scoped::Config config;
    Observation host;
    AEGP_RenderQueueSuite1 queue {};
    AEGP_EffectSuite5 effects {};

    Fixture() {
        char pattern[] = "/private/tmp/aehl-selected-tests-XXXXXX";
        const char* made = mkdtemp(pattern);
        assert(made);
        work = made;
        const auto root = work / "scan-root";
        const std::string stem = "AEHLPairEmbedded123456789abc";
        bundle = root / (stem + ".plugin");
        const std::string resource_name = "Contents/Resources/" + stem + ".rsrc";
        resource = bundle / resource_name;
        scoped::fs::create_directory(root);
        assert(chmod(root.c_str(), 0700) == 0);
        config = {"123456789abc", std::string(40, 'f'), "", "", root.string(),
                  bundle.filename().string(), "", match, {}};
        for (const auto& name : {resource_name, "Contents/MacOS/" + stem,
                 std::string("Contents/Info.plist"), std::string("Contents/_CodeSignature/CodeResources")}) {
            const auto file = bundle / name;
            scoped::fs::create_directories(file.parent_path());
            const auto fd = open(file.c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
            assert(fd >= 0 && write(fd, "pinned", 6) == 6 && close(fd) == 0);
            config.files.emplace(name, scoped::Hash("pinned"));
        }
        queue.AEGP_GetRenderQueueState = queue_state;
        queue.AEGP_SetRenderQueueState = set_queue;
        effects.AEGP_GetNumInstalledEffects = count;
        effects.AEGP_GetNextInstalledEffect = next;
        effects.AEGP_GetEffectMatchName = get_match;
        effects.AEGP_ApplyEffect = apply;
    }

    ~Fixture() { scoped::fs::remove_all(work); }

    std::string inspect(const scoped::fs::path& selection) {
        active = &host;
        const auto descriptors = descriptor_inventory();
        const auto result = selected::Inspect(config, selection, &queue, &effects);
        assert(host.setters == 0);
        assert(descriptor_inventory() == descriptors);
        return result;
    }
};
}

int main() {
    {
        Fixture f;
        std::string status;
        std::thread from_worker([&] { status = f.inspect(f.bundle); });
        from_worker.join();
        assert(status == "QUEUE_UNKNOWN" && f.host.queue_reads == 0 && f.host.registry_reads == 0);
    }
    for (const auto& [state, status] : std::vector<std::pair<AEGP_RenderQueueState, std::string>>{
        {AEGP_RenderQueueState_RENDERING, "RENDERING"},
        {AEGP_RenderQueueState_PAUSED, "PAUSED"},
        {static_cast<AEGP_RenderQueueState>(999), "QUEUE_UNKNOWN"},
    }) {
        Fixture f;
        f.host.observations = {state};
        assert(f.inspect(f.bundle) == status && f.host.registry_reads == 0);
    }
    { Fixture f; f.host.queue_error = true;
      assert(f.inspect(f.bundle) == "QUEUE_UNKNOWN" && f.host.registry_reads == 0); }
    { Fixture f; f.host.no_queue_output = true;
      assert(f.inspect(f.bundle) == "QUEUE_UNKNOWN" && f.host.registry_reads == 0); }
    { Fixture f; f.queue.AEGP_GetRenderQueueState = nullptr;
      assert(f.inspect(f.bundle) == "QUEUE_UNKNOWN" && f.host.registry_reads == 0); }
    { Fixture f; assert(f.inspect(f.work / "Other.plugin") == "INVALID_SELECTION" && f.host.registry_reads == 0); }
    { Fixture f; const auto fd = open(f.resource.c_str(), O_WRONLY | O_TRUNC);
      assert(fd >= 0 && close(fd) == 0);
      assert(f.inspect(f.bundle) == "INVALID_SELECTION" && f.host.registry_reads == 0); }
    { Fixture f; assert(scoped::fs::remove(f.resource));
      assert(f.inspect(f.bundle) == "INVALID_SELECTION" && f.host.registry_reads == 0); }
    { Fixture f; f.host.registry_error = true;
      assert(f.inspect(f.bundle) == "REGISTRY_UNKNOWN"); }
    { Fixture f; f.host.repeat_key = true;
      assert(f.inspect(f.bundle) == "REGISTRY_UNKNOWN"); }
    { Fixture f; f.host.present = true;
      assert(f.inspect(f.bundle) == "ALREADY_PRESENT"); }
    { Fixture f; f.host.observations = {AEGP_RenderQueueState_STOPPED, AEGP_RenderQueueState_STOPPED,
                                       AEGP_RenderQueueState_RENDERING};
      assert(f.inspect(f.bundle) == "RENDERING" && f.host.registry_reads > 0); }
    { Fixture f; f.host.file_changed_during_registry_read = f.resource;
      assert(f.inspect(f.bundle) == "INVALID_SELECTION" && f.host.registry_reads > 0); }
    {
        Fixture f;
        const auto replacement = f.work / "replacement.rsrc";
        assert(scoped::fs::copy_file(f.resource, replacement));
        assert(!scoped::fs::equivalent(f.resource, replacement));
        f.host.replace_during_registry_read = [&] {
            scoped::fs::rename(replacement, f.resource);
        };
        assert(f.inspect(f.bundle) == "INVALID_SELECTION" && f.host.registry_reads > 0);
    }
    {
        Fixture f;
        const auto replacement = f.work / "replacement.plugin";
        scoped::fs::copy(f.bundle, replacement, scoped::fs::copy_options::recursive);
        assert(!scoped::fs::equivalent(f.bundle, replacement));
        f.host.replace_during_registry_read = [&] {
            check_selected_objects_held(f.bundle.parent_path(), f.bundle);
            scoped::fs::rename(f.bundle, f.work / "previous.plugin");
            scoped::fs::rename(replacement, f.bundle);
        };
        assert(f.inspect(f.bundle) == "INVALID_SELECTION" && f.host.registry_reads > 0);
    }
    { Fixture f; assert(f.inspect(f.bundle) == "READERS_AND_ROLLBACK_UNPROVEN" && f.host.registry_reads > 0); }
    { Fixture f; f.host.reported_count = 0;
      assert(f.inspect(f.bundle) == "READERS_AND_ROLLBACK_UNPROVEN"); }

    bool incomplete_registries_refused = true;
    for (const auto& [count, end, description] : std::vector<std::tuple<A_long, EndOfRegistry, std::string>>{
        {0, EndOfRegistry::ExtraKey, "zero count with a readable first key"},
        {1, EndOfRegistry::ExtraKey, "stable count with a readable successor"},
        {1, EndOfRegistry::Error, "error advancing after the last reported key"},
        {1, EndOfRegistry::Unwritten, "success without writing a terminal key"},
    }) {
        Fixture f;
        f.host.reported_count = count;
        f.host.registry_end = end;
        const auto status = f.inspect(f.bundle);
        if (status != "REGISTRY_UNKNOWN") {
            std::cerr << description << " yielded " << status << '\n';
            incomplete_registries_refused = false;
        }
    }
    assert(incomplete_registries_refused);
    std::cout << "PASS: selected module/read-only render gate; no SDK mutators called\n";
}
