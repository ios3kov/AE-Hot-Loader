// Offline 7666 ownership only. No initial load, registration or AE calls.
#pragma once
#include "SelectedResource.hpp"
#include "../../experiments/module_lease/Lease.hpp"
#include "../../experiments/startup_calibration/MarkerStartupState.hpp"
#include <array>
#include <atomic>
#include <cstring>
#include <dispatch/dispatch.h>
#include <libproc.h>
#include <mach/vm_prot.h>
#include <optional>
#include <pthread.h>

namespace selected {
class Executable {
    struct Image {
        std::shared_ptr<const Snapshot> snapshot;
        module_lease::Lease pin;
        std::array<void*, 4> symbols;
        std::atomic<unsigned> readers{0};

        explicit Image(std::shared_ptr<const Snapshot> source)
            : snapshot(std::move(source)), pin(snapshot->Binary().c_str()),
              symbols{pin.Symbol("AEHL_MarkerBuildIdentity"), pin.Symbol("AEHL_MarkerStartupState"),
                      pin.Symbol("EffectMain"), pin.Symbol("PluginDataEntryFunction2")} {}

        // NOLOAD can return a previous image at a reused pathname. Attribute
        // each code address to the vnode behind the still-open selected FD.
        bool Bound() const {
            struct stat file {};
            if (!snapshot->BinaryIdentity(file) || !snapshot->RecheckHeld()) return false;
            const auto path = snapshot->Binary();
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

    // Normal callers explicitly Close on main. If an owner is abandoned
    // during a read, even the fallback destructor must never unload on a worker.
    static void Dispose(Image* image) noexcept {
        if (pthread_main_np()) delete image;
        else dispatch_async_f(dispatch_get_main_queue(), image,
                              [](void* value) { delete static_cast<Image*>(value); });
    }
    std::mutex mutex_;
    std::shared_ptr<Image> image_;
    bool attempted_ = false;
    bool cancelled_ = false;

public:
    class Reader {
        friend class Executable;
        std::shared_ptr<Image> image_;
        explicit Reader(const std::shared_ptr<Image>& image) : image_(image) {
            image_->readers.fetch_add(1, std::memory_order_relaxed);
        }
    public:
        Reader(Reader&&) noexcept = default;
        ~Reader() { if (image_) image_->readers.fetch_sub(1, std::memory_order_release); }
        bool Verify() const noexcept { return image_ && image_->Verify(); }
    };

    bool Acquire(std::shared_ptr<const Snapshot> snapshot, Publication::Clock::time_point deadline) {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (attempted_ || cancelled_) return false;
            attempted_ = true;
        }
        if (!pthread_main_np() || !snapshot || Publication::Clock::now() >= deadline ||
            !snapshot->RecheckHeld() || Publication::Clock::now() >= deadline) return false;
        try {
            std::shared_ptr<Image> candidate(new Image(std::move(snapshot)), Dispose);
            if (Publication::Clock::now() >= deadline || !candidate->Verify()) return false;
            std::lock_guard<std::mutex> lock(mutex_);
            if (cancelled_ || Publication::Clock::now() >= deadline) return false;
            image_ = std::move(candidate);
            return true;
        } catch (...) { return false; }
    }

    std::optional<Reader> Read() {
        std::lock_guard<std::mutex> lock(mutex_);
        if (cancelled_ || !image_) return {};
        return Reader(image_);
    }

    bool Cancel() {
        std::lock_guard<std::mutex> lock(mutex_);
        if (cancelled_) return false;
        cancelled_ = true;
        return true;
    }

    bool Close() {
        if (!pthread_main_np()) return false;
        std::shared_ptr<Image> retiring;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!cancelled_ || !image_ || image_->readers.load(std::memory_order_acquire)) return false;
            retiring = std::move(image_);
        }
        return retiring->pin.Close() == 0;
    }
};
}  // namespace selected
