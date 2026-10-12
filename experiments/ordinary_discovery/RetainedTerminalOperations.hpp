#pragma once

#include "TerminalSessionOwner.hpp"

namespace aehl::task_control {
// Raw-call seam. Its return ends access to declared output storage; methods may
// block and have no cancellation contract. Policy queries are prompt, noexcept,
// thread-safe and non-reentrant. Real provider stays private and unadmitted.
struct TerminalNativeCalls {
    virtual ~TerminalNativeCalls() = default;
    virtual bool acquisition_admitted() const noexcept = 0;
    virtual bool termination_admitted() const noexcept = 0;
    virtual int acquire(int, std::uint32_t*) = 0;
    virtual int pid(std::uint32_t, int*) = 0;
    virtual int terminate(std::uint32_t) = 0;
    virtual int deallocate(std::uint32_t) = 0;
};

// Adapter is exclusively owned by TerminalSessionOwner. That owner enforces
// actual joins, accepted interval and terminal cessation before applicable
// disposal. This adapter enforces the raw-call/contribution boundary; it does
// not authenticate the child's image or grant task-control permission.
class RetainedTerminalOperations final : public TerminalApi {
public:
    RetainedTerminalOperations(std::unique_ptr<TerminalNativeCalls> calls,
                               OriginalChildIdentity child)
        : calls_(std::move(calls)), child_(child), lifecycle_(std::this_thread::get_id()) {
        bool digest = false;
        for (auto byte : child.launch_sha256) digest |= byte != 0;
        valid_ = calls_ && child.pid > 0 && child.birth && child.episode && digest &&
            child.direct_child && child.exclusive_unreaped && child.owned_disposable;
    }
    RetainedTerminalOperations(const RetainedTerminalOperations&) = delete;
    RetainedTerminalOperations& operator=(const RetainedTerminalOperations&) = delete;
    // No implicit release, retry, join or native action. The outer owner must
    // survive pending calls and ambiguous contribution/disposal accounting.
    ~RetainedTerminalOperations() = default;

    bool acquisition_admitted() const noexcept override {
        return valid_ && calls_->acquisition_admitted();
    }
    bool termination_admitted() const noexcept override {
        return valid_ && calls_->termination_admitted();
    }
    RetainedAcquireResult acquire(int pid) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!acquisition_admitted() || pid != child_.pid || acquire_attempted_ ||
                std::this_thread::get_id() == lifecycle_) return {};
            acquire_attempted_ = busy_ = true;
            acquisition_thread_ = std::this_thread::get_id();
            output_ = 0; reference_ = Reference::Unknown;
        }
        OperationResult out{Completion::Ambiguous, -1, 0, 0};
        try { const int code = calls_->acquire(pid, &output_);
              out = {Completion::Returned, code, output_, 0}; }
        catch (...) { out.name = output_; }
        std::lock_guard<std::mutex> lock(mutex_);
        busy_ = false;
        if (out.completion == Completion::Returned && out.code == 0 &&
            out.name != 0 && out.name != UINT32_MAX) {
            reference_ = Reference::Owned; name_ = out.name;
        } else if (out.completion == Completion::Returned && out.code != 0 && out.name == 0)
            reference_ = Reference::Absent;
        // Ownership passes in the explicit returned contribution. name_ is
        // only that contribution's identity ledger, not another user reference.
        // There is no deallocation at acquisition/corroboration return.
        return {out, reference_};
    }
    OperationResult corroborate(std::uint32_t name) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (std::this_thread::get_id() != acquisition_thread_ || busy_ ||
                reference_ != Reference::Owned || name != name_ || check_attempted_ ||
                dispose_attempted_ || terminate_attempted_ || !acquisition_admitted()) return {};
            check_attempted_ = busy_ = true; pid_output_ = 0;
        }
        OperationResult out{Completion::Ambiguous, -1, 0, 0};
        try { const int code = calls_->pid(name, &pid_output_);
              out = {Completion::Returned, code, 0, pid_output_}; }
        catch (...) { out.pid = pid_output_; }
        std::lock_guard<std::mutex> lock(mutex_);
        busy_ = false;
        corroborated_ = out.completion == Completion::Returned && out.code == 0 && out.pid == child_.pid;
        return out;
    }
    OperationResult terminate(std::uint32_t name) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (std::this_thread::get_id() == lifecycle_ || busy_ ||
                reference_ != Reference::Owned || name != name_ || !corroborated_ ||
                terminate_attempted_ || dispose_attempted_ || !termination_admitted()) return {};
            terminate_attempted_ = busy_ = true;
        }
        auto out = effect([&] { return calls_->terminate(name); });
        { std::lock_guard<std::mutex> lock(mutex_); busy_ = false; }
        return out; // Never release or manufacture terminal wait/cessation.
    }
    OperationResult dispose(std::uint32_t name) override {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (std::this_thread::get_id() != lifecycle_ || busy_ ||
                reference_ != Reference::Owned || name != name_ || dispose_attempted_) return {};
            dispose_attempted_ = busy_ = true;
            reference_ = Reference::Unknown; name_ = 0; // reserve before effect
        }
        // Known local contribution cleanup survives capture expiry, failed PID
        // corroboration and admission revocation. Higher-level joins/cessation
        // gates are enforced by TerminalSessionOwner, not guessed here.
        auto out = effect([&] { return calls_->deallocate(name); });
        std::lock_guard<std::mutex> lock(mutex_);
        busy_ = false;
        if (out.completion == Completion::Returned && out.code == 0) reference_ = Reference::Released;
        return out;
    }
private:
    template<class Call> static OperationResult effect(Call call) noexcept {
        try { return {Completion::Returned, call(), 0, 0}; }
        catch (...) { return {Completion::Ambiguous, -1, 0, 0}; }
    }
    const std::unique_ptr<TerminalNativeCalls> calls_;
    const OriginalChildIdentity child_;
    const std::thread::id lifecycle_;
    mutable std::mutex mutex_;
    bool valid_ = false, acquire_attempted_ = false, check_attempted_ = false,
         terminate_attempted_ = false, dispose_attempted_ = false, busy_ = false,
         corroborated_ = false;
    Reference reference_ = Reference::Absent;
    std::thread::id acquisition_thread_{};
    std::uint32_t output_ = 0, name_ = 0;
    int pid_output_ = 0;
};

// No flags/env/config or mutable policy switch. Returns an adapter wrapping a
// private permanently unadmitted provider, not a callable raw Mach provider.
std::unique_ptr<TerminalApi> make_prepared_retained_terminal_api(OriginalChildIdentity);
} // namespace aehl::task_control
