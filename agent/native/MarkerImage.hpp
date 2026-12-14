// Authenticate only an already-loaded 7666 image, before any guest setup.
#pragma once
#include "SelectedResource.hpp"
#include "../../experiments/module_lease/Lease.hpp"
#include "../../experiments/startup_calibration/MarkerStartupState.hpp"
#include <array>
#include <libproc.h>
#include <mach/vm_prot.h>

namespace selected {
// NOLOAD can return a previous image at a reused pathname. Attribute
// each code address to the vnode behind the still-open selected FD.
template<std::size_t N>
inline bool BoundSymbols(const scoped::fs::path& path, const struct stat& file,
                         const std::array<void*, N>& symbols) {
    const void* base = nullptr;
    for (auto* symbol : symbols) {
        Dl_info location{};
        if (!dladdr(symbol, &location) || !location.dli_fbase || !location.dli_fname ||
            path != location.dli_fname || (base && base != location.dli_fbase)) return false;
        base = location.dli_fbase;
        proc_regionwithpathinfo region{};
        const auto address = reinterpret_cast<std::uintptr_t>(symbol);
        if (proc_pidinfo(getpid(), PROC_PIDREGIONPATHINFO, address,
                         &region, sizeof(region)) != sizeof(region)) return false;
        const auto& map = region.prp_prinfo;
        const auto& node = region.prp_vip.vip_vi.vi_stat;
        if (address < map.pri_address || address - map.pri_address >= map.pri_size ||
            !(map.pri_protection & VM_PROT_EXECUTE) || (map.pri_protection & VM_PROT_WRITE) ||
            node.vst_dev != static_cast<std::uint32_t>(file.st_dev) ||
            node.vst_ino != file.st_ino || node.vst_size != file.st_size) return false;
    }
    return true;
}

struct MarkerImage {
    std::shared_ptr<const Snapshot> snapshot;
    module_lease::Lease pin;
    std::array<void*, 4> symbols;

    explicit MarkerImage(std::shared_ptr<const Snapshot> source)
        : snapshot(std::move(source)), pin(snapshot->Binary().c_str()),
          symbols{pin.Symbol("AEHL_MarkerBuildIdentity"), pin.Symbol("AEHL_MarkerStartupState"),
                  pin.Symbol("EffectMain"), pin.Symbol("PluginDataEntryFunction2")} {}

    bool Bound() const {
        struct stat file {};
        return snapshot->BinaryIdentity(file) && snapshot->RecheckHeld() &&
               BoundSymbols(snapshot->Binary(), file, symbols);
    }

    bool Verify() const noexcept {
        try {
            if (!Bound()) return false;
            using Identity = const char* (*)() noexcept;
            const auto* build = reinterpret_cast<Identity>(symbols[0])();
            startup_marker::StartupState state;
            const auto& config = snapshot->config;
            return build && config.commit + ":" + config.build_id == build &&
                   reinterpret_cast<startup_marker::ReadStartupState>(symbols[1])(&state) &&
                   !state.registration_started && !state.registration_completed && !state.context_ready &&
                   !state.global_setup_calls && !state.parameter_setup_calls && !state.callback_address &&
                   state.metadata_entry_present == 1 && config.match == state.registration_match &&
                   "AEHL Marker " + config.build_id.substr(0, 12) == state.registration_name &&
                   snapshot->RecheckHeld();
        } catch (...) { return false; }
    }
};
}  // namespace selected
