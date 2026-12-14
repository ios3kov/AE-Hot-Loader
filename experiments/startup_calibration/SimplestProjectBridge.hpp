#pragma once
#include "SimplestAbsence.hpp"
#include "../marker_bridge/SimplestSource.hpp"
#include <dlfcn.h>
#include <memory>

namespace simplest_project {
// A cached registry key is not proof of residence. The launcher verifies the
// signed pair before publication and again before authorizing Connect. Retain
// the exact executable across both checks and reject even a renamed duplicate.
class Bridge {
    const resident_binding::Pin pin_;
    const std::vector<std::string> symbols_;
    selected::Selection held_;
    simplest_absence::UUID uuid_{};
    bool absent_ = false, attempted_ = false;

    bool Resident() const {
        const auto images = resident_binding::Snapshot();
        const auto name = std::filesystem::path(pin_.path).filename();
        unsigned matches = 0;
        for (const auto& image : images) {
            if (image.path == pin_.path) ++matches;
            else {
                resident_binding::Require(std::filesystem::path(image.path).filename() != name,
                                          "project-bridge-alias");
                simplest_absence::CheckUUID(image.header, uuid_);
            }
        }
        resident_binding::Require(matches <= 1 && images == resident_binding::Snapshot(),
                                  "project-bridge-inventory");
        return matches == 1;
    }
    void File() const {
        resident_binding::Require(held_.Unchanged(true), "project-bridge-replaced");
        resident_binding::ReadPinned(pin_);
        resident_binding::Require(held_.Unchanged(true), "project-bridge-replaced");
    }
public:
    enum class Kind { Project, Universal };
    Bridge(resident_binding::Pin pin, bool restart, Kind kind = Kind::Project)
        : pin_(std::move(pin)), symbols_{"_AEHL_MarkerBuildIdentity",
            kind == Kind::Project ? "_AEHL_SimplestConnect" : "_AEHL_GenericConnect",
            kind == Kind::Project ? "_AEHL_BridgeCounter" : "_AEHL_GenericState", "_EffectMain"} {
        held_.Pin(pin_.path, false);
        const auto bytes = resident_binding::ReadPinned(pin_);
        uuid_ = resident_binding::Parse(bytes, symbols_).uuid;
        absent_ = !Resident();
        resident_binding::Require(restart || !absent_, "project-bridge-not-resident");
        Verify();
    }
    bool Absent() const { return absent_; }
    void Verify() const {
        File();
        resident_binding::Require(Resident() == !absent_, "project-bridge-changed");
    }
    // One attempt, only after verifying the current authorization. Never invoke
    // registration or unload a module AE may start using, even on failure.
    template<class Check> bool Admit(Check check) {
        resident_binding::Require(!attempted_, "project-bridge-repeat");
        attempted_ = true;
        Verify();
        const bool load = absent_;
        if (load) {
            check();
            Verify();
            const char* path = pin_.path.c_str();
            std::unique_ptr<void, decltype(&dlclose)> existing(
                dlopen(path, RTLD_NOLOAD | RTLD_LOCAL | RTLD_FIRST | RTLD_LAZY), dlclose);
            resident_binding::Require(!existing, "project-bridge-existing");
            File();
            void* handle = dlopen(path, RTLD_NOW | RTLD_LOCAL | RTLD_FIRST);
            resident_binding::Require(handle != nullptr, "project-bridge-load");
            absent_ = false;
            Verify();
            const auto image = resident_binding::Resolve(pin_, symbols_);
            for (const auto& symbol : image.functions)
                resident_binding::Require(dlsym(handle, symbol.first.c_str() + 1) == symbol.second,
                                          "project-bridge-symbol");
        }
        return load;
    }
};
} // namespace simplest_project
