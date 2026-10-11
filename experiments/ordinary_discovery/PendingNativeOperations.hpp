#pragma once
#include "TaskControlSupervisor.hpp"
#include <memory>
#include <mutex>

namespace aehl::task_control {
// Injectable syscall boundary. The actual provider is private to the .cpp and
// permanently acquisition-unadmitted in this preparation build.
struct AcquisitionApi {
    virtual ~AcquisitionApi() = default;
    // Prompt, thread-safe, noexcept, non-reentrant admission query. API methods
    // return raw Mach-style status and initialize only their declared outputs.
    virtual bool acquisition_admitted() const noexcept = 0;
    virtual int acquire(int pid, std::uint32_t* output) = 0;
    virtual int pid(std::uint32_t name, int* output) = 0;
    virtual int deallocate(std::uint32_t name) = 0;
};

class PendingNativeOperations final : public Operations {
public:
    PendingNativeOperations(std::unique_ptr<AcquisitionApi> api, ChildBinding binding)
        : api_(std::move(api)), binding_(binding) {
        bool digest = false;
        for (auto byte : binding.image_sha256) digest |= byte != 0;
        valid_ = api_ && binding.pid > 0 && binding.birth && binding.episode && digest &&
            binding.direct_child && binding.exclusive_unreaped &&
            binding.image_continuous && binding.owned_disposable;
    }
    PendingNativeOperations(const PendingNativeOperations&) = delete;
    PendingNativeOperations& operator=(const PendingNativeOperations&) = delete;
    // No implicit cleanup/retry. The enclosing owner must survive ambiguity.
    bool admitted() const noexcept override { return valid_ && api_->acquisition_admitted(); }
    OperationResult acquire(int pid) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (attempted_ || pid != binding_.pid || !admitted()) return {};
            attempted_ = busy_ = true; worker_ = std::this_thread::get_id();
            reference_ = Reference::Unknown;
            output_ = 0; // retained member storage while the native call is pending
        }
        OperationResult result{Completion::Ambiguous, -1, 0, 0};
        try { result = {Completion::Returned, api_->acquire(pid, &output_), output_, 0}; }
        catch (...) { result.name = output_; }
        {
            std::lock_guard<std::mutex> lock(mutex_);
            busy_ = false;
            if (result.completion == Completion::Returned && result.code == 0 &&
                result.name != 0 && result.name != UINT32_MAX) {
                owned_ = result.name; reference_ = Reference::Owned;
            } else if (result.completion == Completion::Returned && result.name == 0)
                reference_ = Reference::Absent;
        }
        return result;
    }
    OperationResult corroborate(std::uint32_t name) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!own_thread() || reference_ != Reference::Owned || name != owned_ ||
                check_attempted_ || busy_ || !admitted()) return {};
            check_attempted_ = busy_ = true;
        }
        int pid = 0;
        OperationResult result{Completion::Ambiguous, -1, 0, 0};
        try { const int code = api_->pid(name, &pid); result = {Completion::Returned, code, 0, pid}; }
        catch (...) { result.pid = pid; }
        { std::lock_guard<std::mutex> lock(mutex_); busy_ = false; }
        return result;
    }
    OperationResult dispose(std::uint32_t name) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!own_thread() || reference_ != Reference::Owned || name != owned_ ||
                dispose_attempted_ || busy_) return {};
            dispose_attempted_ = busy_ = true;
            reference_ = Reference::Unknown; // reserve before effect; never retry
        }
        // No acquisition eligibility/deadline/scope guard: this is our own
        // previously established contribution, not a new capability acquisition.
        OperationResult result{Completion::Ambiguous, -1, 0, 0};
        try { result = {Completion::Returned, api_->deallocate(name), 0, 0}; }
        catch (...) {}
        {
            std::lock_guard<std::mutex> lock(mutex_); busy_ = false;
            if (result.completion == Completion::Returned && result.code == 0) {
                reference_ = Reference::Released; owned_ = 0;
            }
        }
        return result;
    }
    OperationResult terminate(std::uint32_t) override { return {}; }
private:
    bool own_thread() const { return attempted_ && worker_ == std::this_thread::get_id(); }
    const std::unique_ptr<AcquisitionApi> api_;
    const ChildBinding binding_;
    bool valid_ = false;
    std::mutex mutex_;
    bool attempted_ = false, check_attempted_ = false, dispose_attempted_ = false, busy_ = false;
    std::thread::id worker_{};
    Reference reference_ = Reference::Absent;
    std::uint32_t output_ = 0, owned_ = 0;
};

std::unique_ptr<Operations> make_prepared_native_operations(ChildBinding binding);
} // namespace aehl::task_control
