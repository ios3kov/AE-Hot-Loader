#pragma once
#include "ReceiveOutcome.hpp"
#include "EndpointGrant.hpp"

namespace aehl::collector {
struct ReceiveApi {
    virtual ~ReceiveApi() = default;
    // Prompt, noexcept, thread-safe, non-reentrant. No cancellation contract.
    virtual bool receive_admitted() const noexcept = 0;
    virtual bool cleanup_admitted() const noexcept = 0;
    // Unavailable means no operation was performed and no resources imported.
    // Return/exception ends access to declared buffer. Adapter must document
    // the ownership semantics of each result; synthetic tests are not native admission.
    virtual ReceiveReturn receive(std::byte*, std::size_t, mach_port_t,
                                  mach_msg_timeout_t) = 0;
    virtual OperationResult deallocate_one(mach_port_t) = 0;
    virtual OperationResult drop_receive_one(mach_port_t) = 0;
};
struct ReceiveBudget {
    std::uint64_t deadline_ticks = 0;
    mach_msg_timeout_t slice_ms = 0;
    unsigned max_attempts = 0;
};
struct EnvelopeClosureScope {
    std::uint64_t episode = 0, birth = 0, task_generation = 0;
    // External assertions, NEVER established from message IDs/audit shape.
    bool imported_resources_attributed_to_target = false;
    bool endpoint_queue_and_inflight_disposition_established = false;
    bool endpoint_has_no_backup = false;
};
struct EnvelopeSnapshot {
    ReceiveOutcome outcome{};
    std::size_t contribution_count = 0, released_count = 0;
    unsigned attempts = 0;
    bool started = false, done = false, joined = false, retired = false,
        accounting_complete = true, selected_shape = false, structural_eligible = false,
        cleanup_unknown = false, cleanup_started = false, resources_closed = false;
    bool endpoint_receive_released = false, endpoint_send_released = false;
    bool AE_allowed = false;
};

class TerminalEnvelopeSession;

// Owns privately adopted endpoint contributions, never allocates an endpoint. One
// fixed buffer/worker. No send, dispatch, target state read, cancel, destructor
// cleanup or implicit join. Outer durable supervisor must retain unresolved owners.
class SingleEnvelopeOwner final {
public:
    SingleEnvelopeOwner(std::unique_ptr<ReceiveApi> api, std::shared_ptr<Clock> clock,
                        ReceiveBudget budget)
        : api_(std::move(api)), clock_(std::move(clock)), budget_(budget),
          lifecycle_(std::this_thread::get_id()) {
        valid_ = api_ && clock_ && budget.deadline_ticks && budget.slice_ms && budget.max_attempts;
        s_.endpoint_receive_released = s_.endpoint_send_released = s_.resources_closed = true;
    }
    SingleEnvelopeOwner(const SingleEnvelopeOwner&) = delete;
    SingleEnvelopeOwner& operator=(const SingleEnvelopeOwner&) = delete;
    ~SingleEnvelopeOwner() = default;
    Result start() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_); update_time();
        if (!valid_ || !endpoint_.record_ || s_.started || s_.retired) return Result::Refused;
        if (!api_->receive_admitted()) return Result::NotAdmitted;
        s_.started = true;
        try { worker_ = std::thread([this] { receive_worker(); }); }
        catch (...) { s_.done = s_.retired = true; return Result::Unknown; }
        return Result::Accepted;
    }
    Result retire() {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_); s_.retired = true; s_.structural_eligible = false;
        if (!s_.started) s_.done = true; // proven never-started worker, not cancellation
        return Result::Accepted;
    }
    Result inspect(EnvelopeSnapshot& output) {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> lock(mutex_); update_time(); output = s_; return Result::Accepted;
    }
    Result join() {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!s_.done) return Result::Busy;
            if (s_.joined) return Result::Refused;
        }
        if (worker_.joinable()) worker_.join(); // completion publication is not a join
        std::lock_guard<std::mutex> lock(mutex_); s_.joined = true; return Result::Accepted;
    }
private:
    friend class TerminalEnvelopeSession;
    template<class> friend class EndpointSetupSession;
    // Called before workers start, on the lifecycle thread. No allocation or effect.
    bool adopt_endpoint(EndpointGrant& source) noexcept {
        if (!on_owner() || !valid_ || endpoint_.record_ || s_.started || s_.retired || !source.ready()) return false;
        endpoint_.record_ = std::move(source.record_); // sole nonthrowing commit
        endpoint_.record_->holder = EndpointHolder::Envelope;
        s_.endpoint_receive_released = s_.endpoint_send_released = s_.resources_closed = false;
        return true;
    }
    // Caller is the private outer session, which proves its own task cessation
    // and validates the scope tuple. This local method cannot establish them.
    Result cleanup_after_cessation(const EnvelopeClosureScope& scope) {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!s_.joined || !s_.retired || !s_.accounting_complete || s_.cleanup_unknown ||
                s_.resources_closed || s_.cleanup_started || !scope.imported_resources_attributed_to_target ||
                !scope.endpoint_queue_and_inflight_disposition_established || !scope.endpoint_has_no_backup)
                return Result::Refused;
            if (!api_->cleanup_admitted()) return Result::NotAdmitted;
            s_.cleanup_started = true; // reserve the whole transaction before any effect
        }
        for (std::size_t i = 0; i < ledger_.count; ++i) {
            const auto name = ledger_.contributions[i].name;
            { std::lock_guard<std::mutex> lock(mutex_); ledger_.contributions[i].state = ContributionState::Unknown; }
            const auto out = effect([&] { return api_->deallocate_one(name); });
            std::lock_guard<std::mutex> lock(mutex_);
            auto& contribution = ledger_.contributions[i]; contribution.disposal = out;
            if (out.completion != Completion::Returned || out.code != 0) {
                s_.cleanup_unknown = true; return Result::Unknown; // freeze ALL groups and task, not only equal names
            }
            contribution.state = ContributionState::Released; ++s_.released_count;
        }
        if (endpoint_.record_ && endpoint_.record_->receive == EndpointReference::Owned) {
            endpoint_.record_->receive = EndpointReference::Unknown;
            endpoint_receive_result_ = effect([&] { return api_->drop_receive_one(endpoint_.record_->name); });
            if (!accept_cleanup(endpoint_receive_result_, true)) return Result::Unknown;
            endpoint_.record_->receive = EndpointReference::Released;
        }
        if (endpoint_.record_ && endpoint_.record_->send == EndpointReference::Owned) {
            endpoint_.record_->send = EndpointReference::Unknown;
            endpoint_send_result_ = effect([&] { return api_->deallocate_one(endpoint_.record_->name); });
            if (!accept_cleanup(endpoint_send_result_, false)) return Result::Unknown;
            endpoint_.record_->send = EndpointReference::Released;
        }
        std::lock_guard<std::mutex> lock(mutex_); s_.resources_closed = true; return Result::Accepted;
    }
public:
    bool safe_to_destroy() const {
        if (!on_owner()) return false;
        std::lock_guard<std::mutex> lock(mutex_);
        return !worker_.joinable() && s_.resources_closed && !s_.cleanup_unknown;
    }
private:
    template<class Call> static OperationResult effect(Call call) noexcept {
        try { return call(); } catch (...) { return {Completion::Ambiguous, -1, 0, 0}; }
    }
    bool accept_cleanup(OperationResult out, bool receive) {
        std::lock_guard<std::mutex> lock(mutex_);
        if (out.completion != Completion::Returned || out.code != 0) { s_.cleanup_unknown = true; return false; }
        if (receive) s_.endpoint_receive_released = true; else s_.endpoint_send_released = true;
        return true;
    }
    bool on_owner() const noexcept { return lifecycle_ == std::this_thread::get_id(); }
    void update_time() noexcept {
        if (!clock_) return;
        const auto now = clock_->ticks();
        if (now < previous_ || now >= budget_.deadline_ticks) { s_.retired = true; s_.structural_eligible = false; }
        previous_ = now;
    }
    void receive_worker() {
        for (;;) {
            {
                std::lock_guard<std::mutex> lock(mutex_); update_time();
                if (s_.retired || s_.attempts == budget_.max_attempts || !api_->receive_admitted()) {
                    s_.done = s_.retired = true; return;
                }
                ++s_.attempts; storage_.fill(std::byte{}); // prior result proved no message, or first call
            }
            ReceiveReturn received{Completion::Ambiguous, KERN_FAILURE, 0, false};
            try { received = api_->receive(storage_.data(), storage_.size(), endpoint_.record_->name, budget_.slice_ms); }
            catch (...) {} // Keep storage and Unknown accounting; never retry.
            const auto outcome = classify_receive(received);
            auto ledger = decode_envelope(storage_.data(), storage_.size(), received, outcome, endpoint_.record_->name);
            std::lock_guard<std::mutex> lock(mutex_); update_time();
            raw_return_ = received; s_.outcome = outcome;
            if (outcome.kind == ReceiveKind::RetryNoMessage && !s_.retired && s_.attempts < budget_.max_attempts) continue;
            ledger_ = ledger; s_.contribution_count = ledger.count;
            s_.accounting_complete = ledger.accounting_complete &&
                outcome.base != MACH_RCV_INVALID_NAME && outcome.base != MACH_RCV_PORT_DIED;
            // No imported envelope does not prove the transferred endpoint still exists.
            s_.selected_shape = ledger.selected_shape;
            s_.structural_eligible = !s_.retired && ledger.selected_shape; // structural only, NOT sender/invocation admission
            if (!s_.structural_eligible) s_.retired = true;
            s_.done = true; return;
        }
    }
    const std::unique_ptr<ReceiveApi> api_;
    const std::shared_ptr<Clock> clock_;
    EndpointGrant endpoint_;
    const ReceiveBudget budget_;
    const std::thread::id lifecycle_;
    mutable std::mutex mutex_;
    bool valid_ = false;
    std::uint64_t previous_ = 0;
    alignas(16) std::array<std::byte, receive_capacity> storage_{};
    ReceiveReturn raw_return_{};
    EnvelopeLedger ledger_{};
    EnvelopeSnapshot s_{};
    OperationResult endpoint_receive_result_{}, endpoint_send_result_{};
    std::thread worker_;
};

// No accessors for either inner owner. All task disposal passes through this
// facade; an external receiver_done Boolean cannot unlock it.
class TerminalEnvelopeSession final {
public:
    TerminalEnvelopeSession(std::unique_ptr<TerminalApi> task_api, std::unique_ptr<ReceiveApi> receive_api,
                            std::shared_ptr<Clock> clock, OriginalChildIdentity child, TerminalChildWait& wait,
                            ReceiveBudget budget)
        : task_(std::move(task_api), clock, child, wait, budget.deadline_ticks),
          envelope_(std::move(receive_api), std::move(clock), budget), child_(child) {}
    Result start_acquisition() { return task_.start_acquisition(); }
    Result join_acquisition() { return task_.join_acquisition(); }
    Result inspect_task(TerminalOwnerSnapshot& out) { return task_.inspect(out); }
    Result inspect_envelope(EnvelopeSnapshot& out) { return envelope_.inspect(out); }
    Result accept_interval(TerminalInterval e) { return task_.accept_interval(e); }
    Result lose_interval() { envelope_.retire(); return task_.lose_interval(); }
    Result commit_terminal_disposition() { return task_.commit_terminal_disposition(); }
    Result record_mutation() { return task_.record_mutation(); } // record only, never performs a mutation
    Result start_receiver() {
        TerminalOwnerSnapshot s;
        const auto result = task_.inspect(s); if (result != Result::Accepted) return result;
        if (!s.interval_accepted || !s.disposition_committed || !s.mutated || s.child_reaped || s.expired || s.wait_unknown ||
            s.termination != TerminalAttempt::None) return Result::Refused;
        return envelope_.start();
    }
    Result retire_capture() { const auto r = task_.retire_capture(); if (r == Result::Accepted) envelope_.retire(); return r; }
    Result join_receiver() { return envelope_.join(); }
    Result reserve_termination() { return task_.reserve_termination(); }
    Result join_termination() { return task_.join_termination(); }
    Result wait_exact() { return task_.wait_exact(); }
    Result record_execution_cessation(TerminalCessationInterval e) { return task_.record_execution_cessation(e); }
    Result cleanup_collector(EnvelopeClosureScope scope) {
        TerminalOwnerSnapshot s;
        const auto result = task_.inspect(s); if (result != Result::Accepted) return result;
        if (!s.target_execution_ceased || !s.child_reaped || s.wait_unknown ||
            (s.termination != TerminalAttempt::None && s.termination != TerminalAttempt::Joined) ||
            scope.episode != child_.episode || scope.birth != child_.birth || scope.task_generation != s.generation)
            return Result::Refused;
        envelope_.retire(); return envelope_.cleanup_after_cessation(scope);
    }
    Result dispose_task() { return envelope_.safe_to_destroy() ? task_.dispose_task() : Result::Refused; }
    bool safe_to_destroy() const { return envelope_.safe_to_destroy() && task_.safe_to_destroy(); }
private:
    friend class OneCallReceiveSession;
    template<class> friend class EndpointSetupSession;
    bool registration_cleanup_ready() const noexcept { return true; }
    bool adopt_endpoint(EndpointGrant& grant) noexcept { return envelope_.adopt_endpoint(grant); }
    EndpointGrant& endpoint_grant() noexcept { return envelope_.endpoint_; }
    TerminalSessionOwner task_;
    SingleEnvelopeOwner envelope_;
    const OriginalChildIdentity child_;
};
std::unique_ptr<ReceiveApi> make_prepared_receive_api();
} // namespace aehl::collector
