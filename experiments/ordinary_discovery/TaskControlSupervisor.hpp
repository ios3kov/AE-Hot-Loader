#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <thread>

namespace aehl::task_control {

// This core consumes evidence from an admitted lifecycle adapter. Binding flags
// are premises, not evidence that a native spawn/SIGCHLD/wait interval exists.
struct ChildBinding {
    int pid = 0;
    std::uint64_t birth = 0;
    std::uint64_t episode = 0;
    std::array<std::uint8_t, 32> image_sha256{};
    bool direct_child = false;
    bool exclusive_unreaped = false;
    bool image_continuous = false;
    bool owned_disposable = false;
};

enum class Capability { Empty, AcquireAttempted, Bound, TerminationAttempted, Retired };
enum class Reference { Absent, Owned, Released, Unknown };
enum class WaitAuthority { ExclusiveChild, Unknown };
enum class Result { Accepted, Refused, NotAdmitted, WrongThread, Busy, Expired, Unknown };
enum class Action { Acquire, Corroborate, AttachBoundary, Invalidate, Terminate, Dispose };
enum class Completion { Returned, Unavailable, Ambiguous };
struct OperationResult {
    Completion completion = Completion::Unavailable;
    int code = -1;
    std::uint32_t name = 0;
    int pid = 0;
};

struct Operations {
    virtual ~Operations() = default;
    virtual bool admitted() const noexcept = 0;
    virtual OperationResult acquire(int pid) = 0;
    virtual OperationResult corroborate(std::uint32_t name) = 0;
    virtual OperationResult terminate(std::uint32_t name) = 0;
    virtual OperationResult dispose(std::uint32_t name) = 0;
};

// Units are continuous-clock ticks, not wall-clock seconds. The launcher must
// supply a fixed, precomputed deadline using the same clock/timebase.
struct Clock {
    virtual ~Clock() = default;
    virtual std::uint64_t ticks() noexcept = 0;
};

struct Receipt {
    Action action{};
    bool returned = false;
    OperationResult outcome{};
};
struct Snapshot {
    Capability capability;
    Reference reference;
    WaitAuthority wait_authority;
    bool scope_intact;
    bool attach_started;
    bool terminate_attempted;
    bool dispose_attempted;
    bool commands_retired;
    // No claim about target exit, final reap or backend cleanup is derived here.
};

class Supervisor final {
public:
    Supervisor(Operations& operations, Clock& clock, ChildBinding binding,
               std::uint64_t absolute_deadline_ticks) noexcept
        : operations_(operations), clock_(clock), binding_(binding),
          deadline_(absolute_deadline_ticks), owner_(std::this_thread::get_id()) {
        bool digest_present = false;
        for (const auto byte : binding.image_sha256) digest_present |= byte != 0;
        scope_intact_ = binding.pid > 0 && binding.birth != 0 && binding.episode != 0 &&
                        digest_present && binding.direct_child && binding.exclusive_unreaped &&
                        binding.image_continuous && binding.owned_disposable && deadline_ != 0;
        if (!scope_intact_) wait_authority_ = WaitAuthority::Unknown;
    }
    Supervisor(const Supervisor&) = delete;
    Supervisor& operator=(const Supervisor&) = delete;
    Supervisor(Supervisor&&) = delete;
    Supervisor& operator=(Supervisor&&) = delete;
    // Intentionally no implicit OS cleanup: an unknown operation must never be
    // replayed by destruction. Explicit disposal and the ledger remain required.
    ~Supervisor() = default;

    Result acquire() noexcept {
        const auto guard = ready();
        if (guard != Result::Accepted) return guard;
        if (!scope_intact_ || attach_started_ || capability_ != Capability::Empty)
            return Result::Refused;
        capability_ = Capability::AcquireAttempted; // reserve before effect
        const auto acquired = invoke(Action::Acquire, binding_.pid, 0);
        if (acquired.completion != Completion::Returned) {
            reference_ = Reference::Unknown;
            retire();
            return Result::Unknown;
        }
        if (acquired.code != 0 || acquired.name == 0 || acquired.name == UINT32_MAX) {
            // A failed call with a non-null output cannot be presumed to own it.
            reference_ = acquired.name == 0 ? Reference::Absent : Reference::Unknown;
            retire();
            return reference_ == Reference::Absent ? Result::Refused : Result::Unknown;
        }
        name_ = acquired.name;
        reference_ = Reference::Owned;
        const auto before_corroboration = ready();
        if (!scope_intact_ || commands_retired_ || before_corroboration != Result::Accepted) {
            retire();
            return before_corroboration != Result::Accepted ? before_corroboration : Result::Refused;
        }
        const auto corroboration = invoke(Action::Corroborate, 0, name_);
        const auto after = ready();
        if (!scope_intact_ || after != Result::Accepted ||
            corroboration.completion != Completion::Returned ||
            corroboration.code != 0 || corroboration.pid != binding_.pid) {
            retire(); // still owns the one acquired reference; disposal remains separate
            if (after != Result::Accepted) return after;
            return corroboration.completion != Completion::Returned ? Result::Unknown : Result::Refused;
        }
        capability_ = Capability::Bound;
        return Result::Accepted;
    }

    // Reservation before calling a future attach adapter; this does NOT perform
    // attach or restore original-parent wait authority after it.
    Result begin_attach() noexcept {
        const auto guard = ready();
        if (guard != Result::Accepted) return guard;
        if (!scope_intact_ || capability_ != Capability::Bound || attach_started_)
            return Result::Refused;
        attach_started_ = true;
        wait_authority_ = WaitAuthority::Unknown;
        append(Action::AttachBoundary);
        return Result::Accepted;
    }

    Result invalidate_scope() noexcept {
        if (std::this_thread::get_id() != owner_) return Result::WrongThread;
        if (!scope_intact_) return Result::Refused;
        // Even a callback during a reserved operation can invalidate its premise.
        scope_intact_ = false;
        wait_authority_ = WaitAuthority::Unknown;
        retire();
        append(Action::Invalidate);
        return Result::Accepted;
    }

    Result terminate() noexcept {
        const auto guard = ready();
        if (guard != Result::Accepted) return guard;
        if (!scope_intact_ || commands_retired_ || capability_ != Capability::Bound ||
            reference_ != Reference::Owned || terminate_attempted_)
            return Result::Refused;
        terminate_attempted_ = true;
        capability_ = Capability::TerminationAttempted;
        const auto outcome = invoke(Action::Terminate, 0, name_);
        retire(); // no retry or later PID fallback, even on a definite error
        if (outcome.completion != Completion::Returned) return Result::Unknown;
        // KERN_SUCCESS is an API result, not a wait/reap/absence receipt.
        return outcome.code == 0 ? Result::Accepted : Result::Refused;
    }

    Result dispose() noexcept {
        const auto guard = ready();
        if (guard != Result::Accepted) return guard;
        if (reference_ != Reference::Owned || dispose_attempted_) return Result::Refused;
        const auto owned_name = name_;
        dispose_attempted_ = true;
        retire();
        name_ = 0; // retire every command using this integer before dropping the ref
        const auto outcome = invoke(Action::Dispose, 0, owned_name);
        if (outcome.completion == Completion::Returned && outcome.code == 0) {
            reference_ = Reference::Released;
            return Result::Accepted;
        }
        reference_ = Reference::Unknown; // no implicit destructor retry
        return Result::Unknown;
    }

    // Owner-thread inspection only. Other threads must use the future serialized
    // command transport, not concurrently inspect this object.
    Snapshot snapshot() const noexcept {
        return {capability_, reference_, wait_authority_, scope_intact_, attach_started_,
                terminate_attempted_, dispose_attempted_, commands_retired_};
    }
    const std::array<Receipt, 16>& receipts() const noexcept { return receipts_; }
    std::size_t receipt_count() const noexcept { return count_; }

private:
    Result ready() noexcept {
        if (std::this_thread::get_id() != owner_) return Result::WrongThread;
        if (busy_) return Result::Busy;
        if (!operations_.admitted()) return Result::NotAdmitted;
        return within_deadline();
    }
    Result within_deadline() noexcept {
        if (expired_) return Result::Expired;
        const auto now = clock_.ticks();
        if (now < previous_ticks_ || now >= deadline_) {
            expired_ = true;
            retire();
            return Result::Expired;
        }
        previous_ticks_ = now;
        return Result::Accepted;
    }
    void retire() noexcept {
        commands_retired_ = true;
        capability_ = Capability::Retired;
    }
    void append(Action action) noexcept {
        if (count_ < receipts_.size()) receipts_[count_++] = {action, false, {}};
    }
    OperationResult invoke(Action action, int pid, std::uint32_t name) noexcept {
        if (count_ == receipts_.size()) return {Completion::Ambiguous, -1, 0, 0};
        const auto slot = count_++;
        receipts_[slot] = {action, false, {}}; // no allocation after reserving effect
        busy_ = true;
        OperationResult outcome{Completion::Ambiguous, -1, 0, 0};
        try {
            switch (action) {
                case Action::Acquire: outcome = operations_.acquire(pid); break;
                case Action::Corroborate: outcome = operations_.corroborate(name); break;
                case Action::Terminate: outcome = operations_.terminate(name); break;
                case Action::Dispose: outcome = operations_.dispose(name); break;
                default: break;
            }
        } catch (...) {
            // The operation might have completed before throwing: never retry it.
        }
        busy_ = false;
        receipts_[slot].returned = outcome.completion == Completion::Returned;
        receipts_[slot].outcome = outcome;
        return outcome;
    }

    Operations& operations_;
    Clock& clock_;
    const ChildBinding binding_;
    const std::uint64_t deadline_;
    const std::thread::id owner_;
    std::array<Receipt, 16> receipts_{};
    std::size_t count_ = 0;
    std::uint64_t previous_ticks_ = 0;
    Capability capability_ = Capability::Empty;
    Reference reference_ = Reference::Absent;
    WaitAuthority wait_authority_ = WaitAuthority::ExclusiveChild;
    std::uint32_t name_ = 0;
    bool scope_intact_ = false;
    bool attach_started_ = false;
    bool terminate_attempted_ = false;
    bool dispose_attempted_ = false;
    bool commands_retired_ = false;
    bool busy_ = false;
    bool expired_ = false;
};
} // namespace aehl::task_control
