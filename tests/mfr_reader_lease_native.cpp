#include "../experiments/addressed_agent/MfrReaderLease.hpp"
#include <cassert>
#include <dlfcn.h>
#include <exception>
#include <filesystem>
#include <future>
#include <sys/stat.h>
#include <unistd.h>

namespace {
constexpr int flags = RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST;

void Absent(const char* absolute) {
    assert(!dlopen(absolute, flags));
}

template<class Fn> void Refused(Fn fn) {
    bool refused = false;
    try {fn();}
    catch (const std::exception&) {refused = true;}
    assert(refused);
}

void Controlled(const char* reader, const char* foreign, const char* alias, const char* absent,
                const char* incomplete) {
    Absent(reader);
    Absent(foreign);
    Absent(absent);
    const auto local = reinterpret_cast<const void*>(&Controlled);
    Refused([&] { mfr::ReaderLease lease(reader, local, local); });
    Absent(reader);

    auto* original = dlopen(reader, RTLD_NOW | RTLD_LOCAL);
    auto* other = dlopen(foreign, RTLD_NOW | RTLD_LOCAL);
    assert(original && other && original != other);
    auto* effect = dlsym(original, "EffectMain");
    auto* registration = dlsym(original, "PluginDataEntryFunction2");
    auto* wrong = dlsym(other, "EffectMain");
    auto* wrong_registration = dlsym(other, "PluginDataEntryFunction2");
    assert(effect && registration && wrong && wrong_registration && effect != wrong);

    Refused([&] { mfr::ReaderLease lease(absent, effect, registration); });
    Refused([&] { mfr::ReaderLease lease(foreign, effect, registration); });
    Refused([&] { mfr::ReaderLease lease(reader, wrong, wrong_registration); });
    Refused([&] { mfr::ReaderLease lease(reader, effect, wrong_registration); });
    Refused([&] { mfr::ReaderLease lease(reader, registration, effect); });
    Refused([&] { mfr::ReaderLease lease(reader, nullptr, registration); });
    Refused([&] { mfr::ReaderLease lease(alias, effect, registration); });
    Refused([&] { mfr::ReaderLease lease("synthetic.plugin", effect, registration); });
    auto* partial = dlopen(incomplete, RTLD_NOW | RTLD_LOCAL);
    assert(partial && !dlsym(partial, "PluginDataEntryFunction2"));
    Refused([&] { mfr::ReaderLease lease(incomplete, dlsym(partial, "EffectMain"), registration); });
    assert(dlclose(partial) == 0);
    Absent(incomplete);

    {
        mfr::ReaderLease lease(reader, effect, registration);
        assert(lease.Check(effect, registration));
        struct stat identity{};
        assert(stat(reader, &identity) == 0);
        assert(lease.Device() == static_cast<std::uint64_t>(identity.st_dev));
        assert(lease.Inode() == static_cast<std::uint64_t>(identity.st_ino));
        assert(!lease.Check(wrong, wrong_registration));
        assert(!lease.Check(registration, effect));
        assert(!lease.Check(nullptr, registration));
        // Force an independent lifetime: the original loader reference goes
        // away, but both tested exports remain valid under the lease.
        assert(dlclose(original) == 0);
        assert(lease.Check(effect, registration));
        assert(reinterpret_cast<int (*)()>(effect)() == 796);
        assert(reinterpret_cast<int (*)()>(registration)() == 101);

        auto session = std::make_shared<const int>(796);
        assert(lease.Idle());
        lease.Watch(session);
        assert(!lease.Idle());
        Refused([&] { (void)lease.Close(); });
        assert(lease.Check(effect, registration));
        session.reset();
        assert(lease.Idle());
        auto nested = mfr::ReaderLease(reader, effect, registration);
        assert(nested.Check(effect, registration));
        assert(lease.Close() == 0);
        assert(!lease.Check(effect, registration));
        Refused([&] { (void)lease.Close(); });
        assert(nested.Check(effect, registration));
        assert(reinterpret_cast<int (*)()>(effect)() == 796);
        assert(nested.Close() == 0);
        Absent(reader);
    }

    assert(dlclose(other) == 0);
    Absent(foreign);

    original = dlopen(reader, RTLD_NOW | RTLD_LOCAL);
    assert(original);
    effect = dlsym(original, "EffectMain");
    registration = dlsym(original, "PluginDataEntryFunction2");
    {
        mfr::ReaderLease abort(reader, effect, registration);
        assert(dlclose(original) == 0 && abort.Check(effect, registration));
    }
    Absent(reader);

    original = dlopen(reader, RTLD_NOW | RTLD_LOCAL);
    assert(original);
    effect = dlsym(original, "EffectMain");
    registration = dlsym(original, "PluginDataEntryFunction2");
    auto background = std::async(std::launch::async, [&] {
        Refused([&] {mfr::ReaderLease lease(reader, effect, registration);});
    });
    background.get();
    mfr::ReaderLease changed(reader, effect, registration);
    const auto replacement = std::string(reader) + ".replaced";
    std::filesystem::rename(reader, replacement);
    std::filesystem::copy_file(replacement, reader);
    assert(!changed.Check(effect, registration)); // Identical bytes, different inode.
    std::filesystem::remove(reader);
    std::filesystem::rename(replacement, reader);
    assert(changed.Close() == 0 && dlclose(original) == 0);
    Absent(reader);
}
}

int main(int argc, char** argv) {
    assert(argc == 6);
    Controlled(argv[1], argv[2], argv[3], argv[4], argv[5]);
}
