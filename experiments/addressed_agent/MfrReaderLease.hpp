#pragma once
// Only the opt-in recovery Agent owns this reference. Never call either
// export returned by dlsym. The host supplies both anchors via the effect.
#include "../module_lease/Lease.hpp"
#include <cstdint>
#include <memory>
#include <pthread.h>
#include <string>
#include <sys/stat.h>

namespace mfr {
class ReaderLease {
    std::string path_;
    std::unique_ptr<module_lease::Lease> pin_;
    const void* main_;
    const void* registration_;
    std::weak_ptr<const void> watcher_;
    struct stat source_{};

    static void Require(bool condition) {
        if (!condition) throw std::runtime_error("reader lease refused");
    }
    bool Source(struct stat& info) const noexcept {
        return !lstat(path_.c_str(), &info) && S_ISREG(info.st_mode) && info.st_nlink == 1 &&
               info.st_ino && info.st_size > 0;
    }

public:
    ReaderLease(const char* absolute, const void* effect_main, const void* registration)
        : path_(absolute ? absolute : ""), main_(effect_main), registration_(registration) {
        Require(pthread_main_np() && Source(source_));
        pin_ = std::make_unique<module_lease::Lease>(path_.c_str());
        Require(Check(main_, registration_));
    }
    ReaderLease(const ReaderLease&) = delete;
    ReaderLease& operator=(const ReaderLease&) = delete;
    std::uint64_t Device() const noexcept { return source_.st_dev; }
    std::uint64_t Inode() const noexcept { return source_.st_ino; }
    bool Idle() const noexcept { return watcher_.expired(); }

    bool Check(const void* main, const void* registration) const noexcept {
        struct stat info{};
        Dl_info a{}, b{};
        if (!pthread_main_np() || !pin_ || !main || !registration || main == registration ||
            main != main_ || registration != registration_ || !Source(info) ||
            info.st_dev != source_.st_dev || info.st_ino != source_.st_ino || info.st_size != source_.st_size ||
            info.st_ctimespec.tv_sec != source_.st_ctimespec.tv_sec ||
            info.st_ctimespec.tv_nsec != source_.st_ctimespec.tv_nsec ||
            !dladdr(main, &a) || !dladdr(registration, &b) || !a.dli_fbase || a.dli_fbase != b.dli_fbase ||
            !a.dli_fname || !b.dli_fname || path_ != a.dli_fname || path_ != b.dli_fname) return false;
        try {
            return pin_->Symbol("EffectMain") == main && pin_->Symbol("PluginDataEntryFunction2") == registration;
        } catch (...) { return false; }
    }

    bool Check() const noexcept { return Check(main_, registration_); }

    void Watch(const std::shared_ptr<const void>& session) {
        Require(pthread_main_np() && pin_ && session && Idle());
        watcher_ = session;
    }
    int Close() {
        Require(pthread_main_np() && pin_ && Idle());
        watcher_.reset();
        auto once = std::move(pin_);
        return once->Close();
    }
    ~ReaderLease() {
        // Normal teardown runs on the main thread only after Idle(). If the
        // process exits during live work, let process teardown reclaim the
        // image. Never close it beneath a worker or retry an uncertain close.
        if (pin_ && (!Idle() || !pthread_main_np())) (void)pin_.release();
    }
};
} // namespace mfr
