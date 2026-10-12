#pragma once

#include "OriginalChildAcquisition.hpp"
#include <cerrno>
#include <sys/wait.h>

namespace aehl::task_control {

// A concrete adapter must establish ownership; a nonzero name alone does not.
struct RetainedAcquireResult {
    OperationResult operation{};
    Reference contribution = Reference::Unknown;
};
struct TerminalApi {
    virtual ~TerminalApi() = default;
    // Prompt, noexcept, non-reentrant policy queries, never native operations.
    virtual bool acquisition_admitted() const noexcept = 0;
    virtual bool termination_admitted() const noexcept = 0;
    virtual RetainedAcquireResult acquire(int) = 0;
    virtual OperationResult corroborate(std::uint32_t) = 0;
    virtual OperationResult terminate(std::uint32_t) = 0;
    // Lifecycle-thread disposal of a transferred contribution, unlike the old
    // acquisition-thread-bound adapter. Must not depend on capture deadline.
    virtual OperationResult dispose(std::uint32_t) = 0;
};
// No native binding or runtime activation switch in this preparation.
struct UnadmittedTerminalApi final : TerminalApi {
    bool acquisition_admitted() const noexcept override { return false; }
    bool termination_admitted() const noexcept override { return false; }
    RetainedAcquireResult acquire(int) override { return {}; }
    OperationResult corroborate(std::uint32_t) override { return {}; }
    OperationResult terminate(std::uint32_t) override { return {}; }
    OperationResult dispose(std::uint32_t) override { return {}; }
};
struct TerminalWaitResult {
    Completion completion = Completion::Unavailable;
    int pid = -1, error = 0, status = 0;
};
struct TerminalChildWait {
    virtual ~TerminalChildWait() = default;
    // Prompt/non-reentrant query; stable original-child interval must cover
    // workers until join. Not an instantaneous PID/birth comparison contract.
    virtual bool authority_intact(const OriginalChildIdentity&) const noexcept = 0;
    virtual TerminalWaitResult exact_nonblocking(int) = 0;
};
// External evidence assertions; neither ID equality nor PID corroboration
// proves this interval. No collector/native mechanism supplies it in this build.
struct TerminalInterval {
    std::uint64_t episode = 0, birth = 0, task_generation = 0;
    bool current_task_child = false, image_interval = false;
};
// Post-reap evidence for the entire process-wide interval, beginning before
// acquisition/corroboration and ending at this owner's exact terminal wait.
// An adapter must establish this premise independently; callback gating, PID
// equality and repeated image samples cannot populate it. Still assertions only:
// there is no authenticated native evidence provider in this preparation.
struct TerminalCessationInterval {
    TerminalInterval association{};
    bool process_wide_same_task_no_exec_through_reap = false;
};
enum class RetainedAcquisitionPhase { Fresh, Pending, ReturnedKnown,
    Corroborating, AssociationAccepted, Transferred, Accounted, Joined };
enum class TerminalAttempt { None, Reserved, Pending, Accounted, Joined };
struct TerminalOwnerSnapshot {
    RetainedAcquisitionPhase acquisition = RetainedAcquisitionPhase::Fresh;
    TerminalAttempt termination = TerminalAttempt::None;
    Reference reference = Reference::Absent;
    bool retired = false, expired = false, acquisition_done = false,
         acquisition_joined = false, transferred = false, corroborated = false,
         interval_accepted = false, disposition_committed = false, mutated = false,
         child_reaped = false, wait_unknown = false, target_execution_ceased = false,
         disposal_attempted = false, wait_pending = false;
    int terminal_status = 0;
    OperationResult acquired{}, corroboration{}, termination_result{}, disposal{};
    std::uint64_t generation = 0, revision = 0;
    bool AE_allowed = false;
};

// One lifecycle thread, one acquisition worker, at most one termination worker.
// This component owns only the task contribution. Collector/envelope integration
// and full session closure are intentionally absent. No raw callable name export.
class TerminalSessionOwner final {
public:
    TerminalSessionOwner(std::unique_ptr<TerminalApi> api, std::shared_ptr<Clock> clock,
                         OriginalChildIdentity child, TerminalChildWait& wait,
                         std::uint64_t deadline)
        : api_(std::move(api)), clock_(std::move(clock)), child_(child), wait_(wait),
          deadline_(deadline), lifecycle_(std::this_thread::get_id()) {
        bool digest = false;
        for (auto b : child.launch_sha256) digest |= b != 0;
        valid_ = api_ && clock_ && deadline && child.pid > 0 && child.birth &&
            child.episode && digest && child.direct_child && child.exclusive_unreaped &&
            child.owned_disposable;
    }
    TerminalSessionOwner(const TerminalSessionOwner&) = delete;
    TerminalSessionOwner& operator=(const TerminalSessionOwner&) = delete;
    TerminalSessionOwner(TerminalSessionOwner&&) = delete;
    TerminalSessionOwner& operator=(TerminalSessionOwner&&) = delete;
    // No detach, cancellation, implicit native release, wait or join. A joinable
    // std::thread fails fast on destruction. The supervisor MUST retain this
    // object and dependencies while safe_to_destroy() is false, including
    // accounted UNKNOWN references. This is not an admitted AE failure policy.
    ~TerminalSessionOwner() = default;

    Result start_acquisition() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time();
        if (!valid_ || s_.retired || s_.acquisition != RetainedAcquisitionPhase::Fresh)
            return Result::Refused;
        if (!wait_.authority_intact(child_)) return Result::Refused;
        s_.acquisition = RetainedAcquisitionPhase::Pending;
        s_.reference = Reference::Unknown; ++s_.revision;
        try { acquisition_ = std::thread([this] { acquire_worker(); }); }
        catch (...) { s_.reference = Reference::Absent; finish_acquisition(); s_.retired = true; return Result::Unknown; }
        return Result::Accepted;
    }
    Result inspect(TerminalOwnerSnapshot& output) {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time(); output = s_;
        // Expose result classification, never the retained callable port name.
        output.acquired.name = output.corroboration.name = 0;
        output.termination_result.name = output.disposal.name = 0;
        return Result::Accepted;
    }
    Result retire_capture() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        s_.retired = true; ++s_.revision; return Result::Accepted;
    }
    Result join_acquisition() {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!s_.acquisition_done) return Result::Busy;
            if (s_.acquisition_joined) return Result::Refused;
        }
        if (acquisition_.joinable()) acquisition_.join(); // actual, no time bound
        std::lock_guard<std::mutex> lock(mutex_);
        s_.acquisition_joined = true; s_.acquisition = RetainedAcquisitionPhase::Joined;
        ++s_.revision; return Result::Accepted;
    }
    Result accept_interval(TerminalInterval evidence) {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time();
        if (s_.retired || interval_lost_ || !s_.acquisition_joined || !s_.corroborated ||
            s_.reference != Reference::Owned || s_.interval_accepted ||
            evidence.episode != child_.episode || evidence.birth != child_.birth ||
            !evidence.task_generation || !evidence.current_task_child || !evidence.image_interval)
            return Result::Refused;
        s_.interval_accepted = true; s_.generation = evidence.task_generation;
        ++s_.revision; return Result::Accepted;
    }
    Result lose_interval() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        interval_lost_ = true; s_.interval_accepted = false; s_.retired = true;
        s_.target_execution_ceased = false; // Retrospective continuity doubt invalidates the inference.
        ++s_.revision; return Result::Accepted;
    }
    Result commit_terminal_disposition() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        if (!valid_ || !s_.acquisition_joined || s_.disposition_committed) return Result::Refused;
        s_.disposition_committed = true; s_.retired = true; ++s_.revision;
        return Result::Accepted;
    }
    // Records an externally admitted effect; performs no mutation. The native
    // effect would require its own arming/routing scope, absent from this build.
    Result record_mutation() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        update_time();
        if (!s_.disposition_committed || !s_.interval_accepted || interval_lost_ ||
            s_.expired || s_.mutated || s_.child_reaped || s_.wait_unknown || s_.disposal_attempted ||
            s_.termination != TerminalAttempt::None || s_.reference != Reference::Owned)
            return Result::Refused;
        s_.mutated = true; ++s_.revision; return Result::Accepted;
    }
    Result reserve_termination() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        if (!s_.disposition_committed || !s_.acquisition_joined ||
            !s_.interval_accepted || interval_lost_ || s_.child_reaped || s_.wait_unknown ||
            s_.reference != Reference::Owned || s_.disposal_attempted ||
            s_.termination != TerminalAttempt::None) return Result::Refused;
        if (!wait_.authority_intact(child_)) { s_.wait_unknown = true; return Result::Unknown; }
        if (!api_->termination_admitted()) return Result::NotAdmitted;
        s_.termination = TerminalAttempt::Reserved; ++s_.revision;
        const auto borrowed = name_; // continuous ownership until actual join
        try { termination_ = std::thread([this, borrowed] {
            { std::lock_guard<std::mutex> lock(mutex_); s_.termination = TerminalAttempt::Pending; ++s_.revision; }
            auto out = effect([&] { return api_->terminate(borrowed); });
            std::lock_guard<std::mutex> lock(mutex_);
            s_.termination_result = out; s_.termination = TerminalAttempt::Accounted;
            ++s_.revision;
        }); }
        catch (...) { s_.termination = TerminalAttempt::Accounted; ++s_.revision; return Result::Unknown; }
        return Result::Accepted; // reserved, not a termination-result/death receipt
    }
    Result join_termination() {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (s_.termination != TerminalAttempt::Accounted) return Result::Busy;
        }
        if (termination_.joinable()) termination_.join();
        std::lock_guard<std::mutex> lock(mutex_);
        s_.termination = TerminalAttempt::Joined; ++s_.revision; return Result::Accepted;
    }
    Result wait_exact() {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            // Join closes ALL PID-directed acquisition/corroboration operations.
            // No task release or termination join requirement appears here.
            if (!valid_ || !s_.disposition_committed || !s_.acquisition_joined ||
                s_.child_reaped || s_.wait_unknown || s_.wait_pending) return Result::Refused;
            if (!wait_.authority_intact(child_)) { s_.wait_unknown = true; ++s_.revision; return Result::Unknown; }
            s_.wait_pending = true; ++s_.revision;
        }
        TerminalWaitResult out{};
        try { out = wait_.exact_nonblocking(child_.pid); }
        catch (...) { out.completion = Completion::Ambiguous; }
        std::lock_guard<std::mutex> lock(mutex_);
        s_.wait_pending = false; ++s_.revision;
        if (out.completion == Completion::Returned && ((out.pid == 0 && out.error == 0) ||
            (out.pid == -1 && out.error == EINTR))) return Result::Busy;
        if (out.completion != Completion::Returned || out.error != 0 || out.pid != child_.pid) {
            s_.wait_unknown = true; return Result::Unknown;
        }
        if (out.status < 0 || out.status > 0xffff) { s_.wait_unknown = true; return Result::Unknown; }
        if (!WIFEXITED(out.status) && !WIFSIGNALED(out.status)) return Result::Busy;
        s_.child_reaped = true; s_.terminal_status = out.status;
        s_.retired = true; return Result::Accepted;
    }
    // Derives associated-target execution cessation from an already recorded
    // terminal child wait and the full interval premise. No port-death claim,
    // task query, termination-result inference or additional native operation.
    Result record_execution_cessation(TerminalCessationInterval evidence) {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_);
        const auto& association = evidence.association;
        if (!s_.child_reaped || s_.target_execution_ceased || !s_.interval_accepted || interval_lost_ ||
            s_.reference != Reference::Owned || s_.disposal_attempted ||
            association.task_generation != s_.generation || association.episode != child_.episode ||
            association.birth != child_.birth || !association.current_task_child || !association.image_interval ||
            !evidence.process_wide_same_task_no_exec_through_reap) return Result::Refused;
        s_.target_execution_ceased = true; ++s_.revision; return Result::Accepted;
    }
    Result dispose_task() {
        if (!on_owner()) return Result::WrongThread;
        std::uint32_t owned;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!s_.retired || !s_.acquisition_joined || !termination_quiescent() ||
                s_.reference != Reference::Owned || s_.disposal_attempted || s_.wait_pending ||
                ((s_.mutated || s_.termination != TerminalAttempt::None) &&
                    (!s_.child_reaped || !s_.target_execution_ceased))) return Result::Refused;
            s_.disposal_attempted = true; s_.reference = Reference::Unknown;
            owned = name_; name_ = 0; ++s_.revision; // reserve before effect, never retry
        }
        auto out = effect([&] { return api_->dispose(owned); });
        std::lock_guard<std::mutex> lock(mutex_);
        s_.disposal = out;
        if (out.completion == Completion::Returned && out.code == 0) s_.reference = Reference::Released;
        ++s_.revision;
        return s_.reference == Reference::Released ? Result::Accepted : Result::Unknown;
    }
    bool safe_to_destroy() const {
        if (!on_owner()) return false;
        std::lock_guard<std::mutex> lock(mutex_);
        return !acquisition_.joinable() && !termination_.joinable() && !s_.wait_pending &&
            (s_.reference == Reference::Absent || s_.reference == Reference::Released);
    }
private:
    template<class F> static OperationResult effect(F call) noexcept {
        try { return call(); } catch (...) { return {Completion::Ambiguous, -1, 0, 0}; }
    }
    bool on_owner() const noexcept { return std::this_thread::get_id() == lifecycle_; }
    bool termination_quiescent() const noexcept {
        return s_.termination == TerminalAttempt::None || s_.termination == TerminalAttempt::Joined;
    }
    void update_time() noexcept {
        if (!clock_ || s_.expired) return;
        auto now = clock_->ticks();
        if (now < previous_ || now >= deadline_) { s_.expired = s_.retired = true; ++s_.revision; }
        previous_ = now;
    }
    void finish_acquisition() noexcept {
        s_.acquisition_done = true; s_.acquisition = RetainedAcquisitionPhase::Accounted;
        ++s_.revision;
    }
    void acquire_worker() {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            update_time();
            if (s_.retired || !api_->acquisition_admitted()) {
                s_.reference = Reference::Absent; s_.retired = true; finish_acquisition(); return;
            }
        }
        RetainedAcquireResult acquired{};
        try { acquired = api_->acquire(child_.pid); }
        catch (...) { acquired.operation.completion = Completion::Ambiguous; }
        bool check = false;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            update_time(); s_.acquired = acquired.operation;
            const auto& out = acquired.operation;
            if (out.completion == Completion::Returned && out.code == 0 &&
                out.name != 0 && out.name != UINT32_MAX && acquired.contribution == Reference::Owned) {
                s_.acquisition = RetainedAcquisitionPhase::ReturnedKnown;
                // Worker temporarily owns this established contribution. It
                // will transfer once even if association is refused/expired.
                check = !s_.retired && api_->acquisition_admitted() && wait_.authority_intact(child_);
                if (check) s_.acquisition = RetainedAcquisitionPhase::Corroborating;
            } else {
                s_.reference = out.completion == Completion::Returned && out.code != 0 && out.name == 0 &&
                    acquired.contribution == Reference::Absent ? Reference::Absent : Reference::Unknown;
                s_.retired = true; finish_acquisition(); return;
            }
            ++s_.revision;
        }
        OperationResult checked{};
        if (check) checked = effect([&] { return api_->corroborate(acquired.operation.name); });
        std::lock_guard<std::mutex> lock(mutex_);
        update_time(); s_.corroboration = checked;
        s_.corroborated = check && !s_.retired && api_->acquisition_admitted() && wait_.authority_intact(child_) &&
            checked.completion == Completion::Returned && checked.code == 0 && checked.pid == child_.pid;
        if (s_.corroborated) s_.acquisition = RetainedAcquisitionPhase::AssociationAccepted;
        else s_.retired = true;
        name_ = acquired.operation.name; // synchronized one-contribution transfer
        acquired.operation.name = 0; // worker relinquishes disposal authority
        s_.reference = Reference::Owned; s_.transferred = true;
        s_.acquisition = RetainedAcquisitionPhase::Transferred;
        finish_acquisition(); // completion publication, still not an actual join
    }
    const std::unique_ptr<TerminalApi> api_;
    const std::shared_ptr<Clock> clock_;
    const OriginalChildIdentity child_;
    TerminalChildWait& wait_;
    const std::uint64_t deadline_;
    const std::thread::id lifecycle_;
    mutable std::mutex mutex_;
    TerminalOwnerSnapshot s_{};
    bool valid_ = false, interval_lost_ = false;
    std::uint64_t previous_ = 0;
    std::uint32_t name_ = 0;
    std::thread acquisition_, termination_;
};
} // namespace aehl::task_control
