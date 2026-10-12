#pragma once

#include "PendingAcquisition.hpp"
#include <condition_variable>
#include <memory>
#include <mutex>

namespace aehl::task_control {

// PID reuse exclusion is supplied by sole original-child wait ownership.
// Launch digest identifies launch input, never continuous executable/task identity.
struct OriginalChildIdentity {
    int pid = 0;
    std::uint64_t birth = 0, episode = 0;
    std::array<std::uint8_t,32> launch_sha256{};
    bool direct_child = false, exclusive_unreaped = false, owned_disposable = false;
};
struct OriginalAcquisitionSnapshot : AcquisitionSnapshot {
    bool acquisition_succeeded = false;
    bool corroboration_succeeded = false;
};

// Acquisition-only preparation. One lifecycle thread services this object;
// its joinable worker exclusively owns Operations and every returned reference.
// Receipt names are diagnostic scalars, never an ownership handoff or callable
// capability. No attach/terminate/RELEASE/Continue is implemented.
// Separate acquisition-only route. Original-child flags are retained owner premises;
// no image or task continuity claim and no target operation beyond acquire/PID/release.
// Operations::admitted() must be prompt and non-reentrant; effect calls must
// return explicit ownership outcomes. Cleanup must support already-owned refs
// independently of experimental eligibility, or report its refusal as UNKNOWN.
class OriginalChildAcquisition final {
public:
    OriginalChildAcquisition(std::unique_ptr<Operations> operations,
                       std::shared_ptr<Clock> clock, OriginalChildIdentity binding,
                       std::uint64_t deadline)
        : operations_(std::move(operations)), clock_(std::move(clock)),
          binding_(binding), deadline_(deadline), lifecycle_(std::this_thread::get_id()) {
        bool digest = false;
        for (auto byte : binding.launch_sha256) digest |= byte != 0;
        state_.scope_intact = operations_ && clock_ && deadline != 0 && binding.pid > 0 &&
            binding.birth != 0 && binding.episode != 0 && digest && binding.direct_child &&
            binding.exclusive_unreaped && binding.owned_disposable;
    }
    OriginalChildAcquisition(const OriginalChildAcquisition&) = delete;
    OriginalChildAcquisition& operator=(const OriginalChildAcquisition&) = delete;
    OriginalChildAcquisition(OriginalChildAcquisition&&) = delete;
    OriginalChildAcquisition& operator=(OriginalChildAcquisition&&) = delete;
    // Never detach, cancel or implicitly block in destruction. The supervisor
    // must keep this owner alive until join_accounted() succeeds. Destruction
    // with a live/joinable worker terminates, as does std::thread destruction.
    // This constraint is NOT an admitted failure disposition for a live AE run.
    ~OriginalChildAcquisition() = default;

    Result start() {
        if (!on_lifecycle()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        if (state_.phase != AcquisitionPhase::Fresh || state_.retired || !state_.scope_intact)
            return Result::Refused;
        update_time();
        if (state_.retired) return state_.result;
        state_.phase = AcquisitionPhase::Reserved;
        changed();
        try { worker_ = std::thread([this] { run(); }); }
        catch (...) {
            retire(Result::Unknown);
            state_.phase = AcquisitionPhase::Accounted;
            state_.result_accounted = true;
            changed();
            return Result::Unknown;
        }
        return Result::Accepted; // reservation, not acquisition acceptance
    }

    Result inspect(OriginalAcquisitionSnapshot& output) {
        if (!on_lifecycle()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time();
        output = state_; // synchronized scalar ledger; no borrowed worker state
        return Result::Accepted;
    }

    Result close() {
        if (!on_lifecycle()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time();
        retire(Result::Refused);
        return Result::Accepted; // requests cleanup, never cancels an in-flight call
    }

    Result invalidate_scope() {
        if (!on_lifecycle()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        state_.scope_intact = false;
        state_.final_reap_prerequisite = false;
        retire(Result::Refused);
        return Result::Accepted;
    }

    Result join_accounted() {
        if (!on_lifecycle()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!state_.result_accounted) return Result::Busy;
            if (state_.joined) return Result::Refused;
        }
        // Accounting is not a thread-exit receipt. This actual join provides it;
        // no fixed completion bound is promised even for this final tail.
        if (worker_.joinable()) worker_.join();
        std::lock_guard<std::mutex> lock(mutex_);
        state_.joined = true;
        state_.phase = AcquisitionPhase::Joined;
        state_.final_reap_prerequisite = state_.scope_intact &&
            (state_.reference == Reference::Absent || state_.reference == Reference::Released);
        changed();
        return Result::Accepted;
    }

private:
    bool on_lifecycle() const noexcept { return std::this_thread::get_id() == lifecycle_; }
    void changed() noexcept { ++state_.revision; }
    void retire(Result why) noexcept {
        if (!state_.retired) { state_.retired = true; state_.result = why; changed(); }
    }
    // Clock reads and acceptance decisions share the same lock. The supplied
    // continuous-tick Clock must be prompt, noexcept and non-reentrant.
    void update_time() noexcept {
        if (state_.expired || !clock_) return;
        const auto now = clock_->ticks();
        if (now < previous_ || now >= deadline_) {
            state_.expired = true;
            retire(Result::Expired);
            changed();
        }
        previous_ = now;
    }
    OperationResult perform(Action action, std::uint32_t name = 0) {
        std::size_t slot;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            // Exactly acquire, optional corroborate, optional disposal; all
            // reservations occur before effects, with no retry after ambiguity.
            if (state_.receipt_count == state_.receipts.size())
                return {Completion::Ambiguous, -1, 0, 0};
            slot = state_.receipt_count++;
            state_.receipts[slot] = {action, false, {}};
            changed();
        }
        OperationResult out{Completion::Ambiguous, -1, 0, 0};
        try {
            if (action == Action::Acquire) out = operations_->acquire(binding_.pid);
            else if (action == Action::Corroborate) out = operations_->corroborate(name);
            else if (action == Action::Dispose) out = operations_->dispose(name);
        } catch (...) { /* possible effect already happened: never replay */ }
        {
            std::lock_guard<std::mutex> lock(mutex_);
            state_.receipts[slot] = {action, out.completion == Completion::Returned, out};
            changed();
        }
        return out;
    }
    void accounted() noexcept {
        state_.phase = AcquisitionPhase::Accounted;
        state_.result_accounted = true;
        changed();
    }
    void run() {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            update_time();
            if (state_.retired || !operations_->admitted()) {
                retire(Result::NotAdmitted);
                accounted();
                return;
            }
            state_.phase = AcquisitionPhase::CallPending;
            state_.reference = Reference::Unknown;
            changed(); // commits one call; timeout does not cancel its reservation
        }
        const auto acquired = perform(Action::Acquire);
        bool corroborate = false;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            update_time();
            if (acquired.completion != Completion::Returned || acquired.code != 0 ||
                acquired.name == 0 || acquired.name == UINT32_MAX) {
                state_.reference = acquired.completion == Completion::Returned && acquired.code != 0 && acquired.name == 0
                    ? Reference::Absent : Reference::Unknown;
                retire(state_.reference == Reference::Absent ? Result::Refused : Result::Unknown);
                accounted();
                return;
            }
            owned_name_ = acquired.name; // worker-only ownership, never exported as a capability
            state_.reference = Reference::Owned;
            state_.acquisition_succeeded = true;
            if (!state_.retired && state_.scope_intact && operations_->admitted()) {
                state_.phase = AcquisitionPhase::Corroborating;
                corroborate = true;
                changed();
            } else retire(Result::NotAdmitted);
        }
        if (corroborate) {
            const auto checked = perform(Action::Corroborate, owned_name_);
            std::unique_lock<std::mutex> lock(mutex_);
            update_time();
            if (!state_.retired && state_.scope_intact && operations_->admitted() &&
                checked.completion == Completion::Returned && checked.code == 0 &&
                checked.pid == binding_.pid) {
                state_.phase = AcquisitionPhase::Accepted;
                state_.result = Result::Accepted;
                changed();
                state_.corroboration_succeeded = true;
            } else retire(checked.completion == Completion::Returned ? Result::Refused : Result::Unknown);
        }
        {
            std::lock_guard<std::mutex> lock(mutex_);
            state_.phase = AcquisitionPhase::CleanupPending;
            retire(Result::Refused);
            changed();
        }
        // Cleanup-only obligation: intentionally independent of episode expiry,
        // child scope and experimental admission. The injected adapter must
        // permit disposal of its own known reference; a refused/ambiguous call
        // is recorded UNKNOWN, never retried. No corroboration on a late result.
        const auto name = owned_name_;
        owned_name_ = 0;
        const auto disposed = perform(Action::Dispose, name);
        {
            std::lock_guard<std::mutex> lock(mutex_);
            state_.reference = disposed.completion == Completion::Returned && disposed.code == 0
                ? Reference::Released : Reference::Unknown;
            accounted();
        }
    }

    const std::unique_ptr<Operations> operations_;
    const std::shared_ptr<Clock> clock_;
    const OriginalChildIdentity binding_;
    const std::uint64_t deadline_;
    const std::thread::id lifecycle_;
    std::mutex mutex_;
    OriginalAcquisitionSnapshot state_{};
    std::uint64_t previous_ = 0;
    std::uint32_t owned_name_ = 0;
    // Declared last: a joined worker is required before dependent state dies.
    std::thread worker_;
};
} // namespace aehl::task_control
