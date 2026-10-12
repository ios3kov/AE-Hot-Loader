#pragma once
#include "AsyncStateJournal.hpp"
#include "PendingNativeOperations.hpp"
#include <sys/wait.h>

namespace aehl::task_control {
class SessionOwner;
struct SessionControl {
    virtual ~SessionControl() = default;
    virtual Result poll_once(SessionOwner&) noexcept = 0;
};
enum class BindResult { NoChild, Pending, Bound, ControlBound, Refused, Unknown };
struct WaitReceipt { Completion completion = Completion::Unavailable; int pid = 0, error = 0, status = 0; };
struct SessionChild {
    virtual ~SessionChild() = default;
    // The sole child owner supplies observed facts, never caller-supplied flags.
    // bind initiates once (spawn itself has no fixed bound). progress/authority
    // queries are nonblocking, noexcept, non-reentrant. No other reaper.
    virtual BindResult bind(ChildBinding&) noexcept = 0;
    virtual BindResult progress_binding(ChildBinding&) noexcept { return BindResult::Unknown; }
    virtual int owned_pid() const noexcept = 0;
    // Original child relationship, separate from executable/acquisition evidence.
    virtual bool wait_authority_intact() const noexcept { return authority_intact(); }
    virtual bool authority_intact() const noexcept = 0;
    virtual bool request_exit() noexcept = 0;
    virtual bool cooperative_exit_on_retire() const noexcept { return false; }
    virtual void retire_commands() noexcept = 0;
    // Exact child only; nonblocking terminal wait. Must preserve raw wait status.
    virtual WaitReceipt wait_exact_nonblocking(int pid) noexcept = 0;
};
struct SessionOperationsFactory {
    virtual ~SessionOperationsFactory() = default;
    // Construction only, no effects. Same frozen identity as journal/owner.
    virtual std::unique_ptr<Operations> make(ChildBinding) = 0;
};
class PreparedSessionOperations final : public SessionOperationsFactory {
public: std::unique_ptr<Operations> make(ChildBinding b) override { return make_prepared_native_operations(b); }
};
enum class RetireReason : std::uint32_t {
    Deadline = 1, EOFChannel = 2, ChannelError = 4, Journal = 8, Queue = 16,
    WriteBudget = 32, Identity = 64, Join = 128, Internal = 256, Shutdown = 512, InvalidInput = 1024
};
enum class ChannelEvent { EOFReached, PermanentError, Transient, Shutdown, InvalidCommand };
struct SessionView {
    bool binding_pending = false, control_bound = false, acquisition_eligible = false;
    bool retired = false, child_present = false, child_reaped = false, wait_unknown = false;
    bool acquisition_attempted = false, acquisition_joined = false, no_worker = true;
    bool journal_created = false, journal_joined = false, diagnostic_failed = false;
    bool wait_gate = false, closed = false;
    std::uint32_t reasons = 0;
    int terminal_status = 0;
    AcquisitionSnapshot acquisition{};
};

// Construct before binding/spawning. All post-bind fallible construction and
// service errors remain inside this owning scope. run_retention never returns
// while an outstanding worker or unreaped/uncertain child record survives.
// External crash/termination is ownership loss; neither this object nor a ledger
// reconstructs authority. Native SessionChild acquisition is not admitted here.
class SessionOwner final {
public:
    SessionOwner(std::unique_ptr<SessionChild> child, std::unique_ptr<SessionOperationsFactory> operations,
                 std::unique_ptr<JournalFactory> journal, std::shared_ptr<Clock> clock,
                 std::uint64_t deadline, std::uint32_t numer, std::uint32_t denom,
                 std::uint64_t write_budget, std::size_t queue_limit = AsyncStateJournal::capacity)
        : child_(std::move(child)), operations_(std::move(operations)), journal_(std::move(journal), queue_limit),
          clock_(std::move(clock)), deadline_(deadline), numer_(numer), denom_(denom),
          budget_(write_budget), lifecycle_(std::this_thread::get_id()) {}
    SessionOwner(const SessionOwner&) = delete;
    SessionOwner& operator=(const SessionOwner&) = delete;
    Result controls(std::unique_ptr<SessionControl> input) noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        if (start_attempted_ || controls_) return Result::Refused;
        controls_ = std::move(input); return Result::Accepted;
    }
    Result start() noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        if (start_attempted_) return Result::Refused;
        start_attempted_ = true;
        if (!child_ || !operations_ || !clock_ || !deadline_ || !numer_ || !denom_ || !budget_) {
            retire(RetireReason::InvalidInput); return Result::Refused;
        }
        const auto bound = child_->bind(binding_);
        if (bound == BindResult::NoChild) { retire(RetireReason::Identity); no_child_ = true; return Result::Refused; }
        view_.child_present = true;
        wait_pid_ = child_->owned_pid();
        wait_scope_ = wait_pid_ > 0 && child_->wait_authority_intact();
        handle_binding(bound);
        return view_.retired ? Result::Refused : Result::Accepted;
    }
    Result channel(unsigned index, ChannelEvent event) noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        if (index >= channels_.size()) { retire(RetireReason::InvalidInput); return Result::Refused; }
        if (!channels_[index]) return Result::Refused;
        if (event == ChannelEvent::Transient) return Result::Accepted;
        if (event == ChannelEvent::EOFReached || event == ChannelEvent::PermanentError) channels_[index] = false;
        retire(event == ChannelEvent::EOFReached ? RetireReason::EOFChannel :
               event == ChannelEvent::PermanentError ? RetireReason::ChannelError :
               event == ChannelEvent::Shutdown ? RetireReason::Shutdown : RetireReason::InvalidInput);
        return Result::Accepted;
    }
    bool channel_active(unsigned i) const noexcept { return on_lifecycle() && i < channels_.size() && channels_[i]; }
    Result request_child_exit() noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        if (!view_.child_present || !wait_scope_ || view_.child_reaped || exit_attempted_ || !child_->wait_authority_intact()) return Result::Refused;
        exit_attempted_ = true;
        if (!child_->request_exit()) { retire(RetireReason::ChannelError); return Result::Unknown; }
        return Result::Accepted; // cleanup only; never an experiment authorization
    }
    Result service() noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        if (!start_attempted_) return Result::Refused;
        try {
            if (controls_) {
                const auto polled = controls_->poll_once(*this);
                if (polled != Result::Accepted && polled != Result::Busy) retire(RetireReason::ChannelError);
            }
            const auto now = clock_ ? clock_->ticks() : 0;
            if (now < previous_ || now >= deadline_) retire(RetireReason::Deadline);
            previous_ = now;
            if (view_.child_present && wait_scope_ && !view_.child_reaped && !child_->wait_authority_intact()) {
                wait_scope_ = false; retire(RetireReason::Identity);
                if (acquisition_) acquisition_->invalidate_scope();
            }
            if (view_.binding_pending && !view_.retired) handle_binding(child_->progress_binding(binding_));
            if (view_.acquisition_eligible && !view_.child_reaped && !child_->authority_intact()) {
                view_.acquisition_eligible = false; retire(RetireReason::Identity);
                // Eligibility loss retires acquisition, but does not discard the
                // original child's wait authority or its known cleanup obligation.
            }
            if (view_.retired && child_->cooperative_exit_on_retire() && !exit_attempted_)
                request_child_exit();
            if (journal_.failed()) { view_.diagnostic_failed = true; retire(RetireReason::Journal); }
            if (!publication_stopped_ && journal_.outstanding(now, budget_)) {
                view_.diagnostic_failed = true; publication_stopped_ = true; retire(RetireReason::WriteBudget);
            }
            if (acquisition_) {
                if (!view_.acquisition_attempted && !view_.retired && journal_.ready()) {
                    view_.acquisition_attempted = true;
                    const auto start_result = acquisition_->start();
                    worker_created_ = start_result == Result::Accepted;
                    if (start_result != Result::Accepted) retire(RetireReason::Internal);
                }
                acquisition_->inspect(view_.acquisition);
                if (view_.acquisition.retired) retire(view_.acquisition.expired ? RetireReason::Deadline : RetireReason::Shutdown);
                if (view_.acquisition.result_accounted && !view_.acquisition_joined && !join_failed_) {
                    const auto joined = acquisition_->join_accounted();
                    if (joined != Result::Accepted) { join_failed_ = true; retire(RetireReason::Join); }
                    acquisition_->inspect(view_.acquisition);
                    view_.acquisition_joined = joined == Result::Accepted && view_.acquisition.joined;
                }
                if (!publication_stopped_ && !journal_.failed() && journal_.created() && !journal_closing_) {
                    const bool full = journal_.full();
                    const auto written = journal_.publish(view_.acquisition, now);
                    if (written != JournalResult::Written && written != JournalResult::Unchanged) {
                        publication_stopped_ = true; view_.diagnostic_failed = true;
                        retire(full ? RetireReason::Queue : RetireReason::Journal);
                    }
                }
            }
            view_.no_worker = !worker_created_;
            view_.wait_gate = wait_allowed();
            if (view_.wait_gate) final_wait();
            if ((view_.retired && (view_.no_worker || view_.acquisition_joined)) || view_.child_reaped) {
                journal_closing_ = true; publication_stopped_ = true; journal_.close();
            }
            if (journal_.finished() && !journal_.joined() && !journal_join_failed_) {
                const auto joined = journal_.join_finished();
                if (joined != Result::Accepted) { journal_join_failed_ = true; retire(RetireReason::Join); }
            }
            view_.journal_created = journal_.created(); view_.journal_joined = journal_.joined();
            view_.closed = (no_child_ || view_.child_reaped) && (view_.no_worker || view_.acquisition_joined) &&
                (!journal_.created() || journal_.joined()) && !join_failed_ && !journal_join_failed_;
        } catch (...) { join_failed_ = true; retire(RetireReason::Internal); }
        return Result::Accepted;
    }
    Result snapshot(SessionView& out) const noexcept {
        if (!on_lifecycle()) return Result::WrongThread;
        out = view_; return Result::Accepted;
    }
    // No client/recovery command, timeout kill, detach or cancellation is needed
    // for retention. The surrounding process must keep this thread alive.
    void run_retention() noexcept {
        if (!on_lifecycle()) return;
        for (;;) {
            service();
            if (view_.closed) return;
            try { std::this_thread::sleep_for(std::chrono::milliseconds(1)); }
            catch (...) { retire(RetireReason::Internal); }
        }
    }
private:
    void handle_binding(BindResult result) noexcept {
        view_.binding_pending = result == BindResult::Pending;
        if (result == BindResult::Pending) return;
        if (result == BindResult::ControlBound) {
            view_.control_bound = true;
            // Control-child acceptance supplies no acquisition/image-continuity grant.
            retire(RetireReason::Shutdown); return;
        }
        if (result != BindResult::Bound || !valid_binding(binding_) || binding_.pid != wait_pid_ ||
            !wait_scope_ || !child_->authority_intact()) {
            retire(RetireReason::Identity); return;
        }
        view_.acquisition_eligible = true;
        try {
            auto op = operations_->make(binding_);
            if (!op) { retire(RetireReason::Internal); return; }
            acquisition_ = std::make_unique<PendingAcquisition>(std::move(op), clock_, binding_, deadline_);
            if (!journal_.start(binding_, deadline_, numer_, denom_)) retire(RetireReason::Journal);
        } catch (...) { retire(RetireReason::Internal); }
    }
    static bool valid_binding(const ChildBinding& b) noexcept {
        bool image = false; for (auto byte : b.image_sha256) image |= byte != 0;
        return b.pid > 0 && b.birth && b.episode && image && b.direct_child && b.exclusive_unreaped && b.image_continuous && b.owned_disposable;
    }
    bool on_lifecycle() const noexcept { return lifecycle_ == std::this_thread::get_id(); }
    void retire(RetireReason reason) noexcept {
        // Latch BEFORE any cleanup/diagnostic attempt. No journal is required.
        view_.retired = true; view_.reasons |= static_cast<std::uint32_t>(reason);
        if (reason == RetireReason::Journal || reason == RetireReason::Queue || reason == RetireReason::WriteBudget) {
            view_.diagnostic_failed = true; publication_stopped_ = true;
        }
        try { if (acquisition_) acquisition_->close(); }
        catch (...) { join_failed_ = true; view_.reasons |= static_cast<std::uint32_t>(RetireReason::Internal); }
    }
    bool wait_allowed() const noexcept {
        if (!wait_scope_ || !view_.child_present || view_.child_reaped || view_.wait_unknown || join_failed_ || !child_->wait_authority_intact()) return false;
        if (view_.no_worker) return view_.retired &&
            (!view_.acquisition.result_accounted || view_.acquisition_joined);
        return view_.acquisition_joined && view_.acquisition.result_accounted && view_.acquisition.final_reap_prerequisite &&
            (view_.acquisition.reference == Reference::Absent || view_.acquisition.reference == Reference::Released);
    }
    void final_wait() noexcept {
        const auto receipt = child_->wait_exact_nonblocking(wait_pid_);
        if (receipt.completion == Completion::Returned && receipt.pid == 0 && receipt.error == 0) return;
        if (receipt.completion == Completion::Returned && receipt.pid == -1 && receipt.error == EINTR) return;
        if (receipt.completion != Completion::Returned || receipt.pid != wait_pid_ || receipt.error != 0) {
            view_.wait_unknown = true; wait_scope_ = false; view_.wait_gate = false; retire(RetireReason::Identity); return;
        }
        if (!WIFEXITED(receipt.status) && !WIFSIGNALED(receipt.status)) return;
        // Same lifecycle transition retires every child-directed operation.
        view_.terminal_status = receipt.status; view_.child_reaped = true; view_.wait_gate = false;
        child_->retire_commands(); retire(RetireReason::Shutdown);
    }
    const std::unique_ptr<SessionChild> child_;
    const std::unique_ptr<SessionOperationsFactory> operations_;
    AsyncStateJournal journal_;
    const std::shared_ptr<Clock> clock_;
    const std::uint64_t deadline_;
    const std::uint32_t numer_, denom_;
    const std::uint64_t budget_;
    const std::thread::id lifecycle_;
    std::unique_ptr<PendingAcquisition> acquisition_;
    std::unique_ptr<SessionControl> controls_;
    int wait_pid_ = 0;
    ChildBinding binding_{};
    SessionView view_{};
    std::array<bool, 2> channels_{true, true};
    std::uint64_t previous_ = 0;
    bool start_attempted_ = false, wait_scope_ = false, no_child_ = false, exit_attempted_ = false;
    bool publication_stopped_ = false, journal_closing_ = false, join_failed_ = false, journal_join_failed_ = false;
    bool worker_created_ = false;
};
} // namespace aehl::task_control
