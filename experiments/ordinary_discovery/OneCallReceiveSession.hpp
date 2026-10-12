#pragma once
#include "SingleEnvelopeOwner.hpp"

namespace aehl::collector {
// Prepared contract assertions, not a native permission or authenticated receipt.
struct ReceiveFailureScope {
    std::uint64_t episode = 0, birth = 0, task_generation = 0;
    bool destructive_receive_in_failure_scope = false;
    bool pre_accounting_exception_disposition_in_failure_scope = false;
};
enum class OneCallPhase { Fresh, Receiving, CandidateNeedsAttribution, FailureRetired };
enum class ReceiveFailureReason { None, NotStarted, KernelDestruction, PartialTransfer,
    OversizedQueued, Timeout, Interrupted, InvalidInput, AccountingUnknown, LateOrRetired, ExplicitRefusal };
struct OneCallSnapshot {
    OneCallPhase phase = OneCallPhase::Fresh;
    ReceiveFailureReason failure = ReceiveFailureReason::None;
    ReceiveOutcome outcome{};
    bool scope_validated = false, start_attempted = false, completion_consumed = false,
        capture_retired = false, termination_considered = false;
    Result termination_request = Result::Refused;
    // Structural success is never sender/subject attribution or sample acceptance.
    bool sample_accepted = false, native_admitted = false, AE_allowed = false;
};

// Sole facade for one public receive invocation. Does not expose the inner owner,
// raw message names or buffer. Retains all old closure/identity/admission checks.
// All methods are lifecycle-thread-only; no implicit effects in inspection/destruction.
class OneCallReceiveSession final {
public:
    OneCallReceiveSession(std::unique_ptr<TerminalApi> task_api, std::unique_ptr<ReceiveApi> receive_api,
                          std::shared_ptr<Clock> clock, OriginalChildIdentity child, TerminalChildWait& wait,
                          std::uint64_t deadline, mach_msg_timeout_t timeout,
                          ReceiveFailureScope scope)
        : session_(std::move(task_api), std::move(receive_api), std::move(clock), child, wait,
                   {deadline, timeout, 1}), child_(child), scope_(scope),
          lifecycle_(std::this_thread::get_id()) {}
    OneCallReceiveSession(const OneCallReceiveSession&) = delete;
    OneCallReceiveSession& operator=(const OneCallReceiveSession&) = delete;
    Result start_acquisition() { return session_.start_acquisition(); }
    Result join_acquisition() { return session_.join_acquisition(); }
    Result accept_interval(TerminalInterval e) { return session_.accept_interval(e); }
    Result commit_terminal_disposition() { return session_.commit_terminal_disposition(); }
    Result record_mutation() { return session_.record_mutation(); } // records, performs no mutation
    Result inspect_task(TerminalOwnerSnapshot& out) { return session_.inspect_task(out); }
    Result inspect_envelope(EnvelopeSnapshot& out) { return session_.inspect_envelope(out); }
    Result inspect(OneCallSnapshot& out) const {
        if (!on_owner()) return Result::WrongThread;
        out = s_; return Result::Accepted;
    }
    Result start_receiver() {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase != OneCallPhase::Fresh || s_.start_attempted) return Result::Refused;
        TerminalOwnerSnapshot task;
        const auto check = session_.inspect_task(task); if (check != Result::Accepted) return check;
        if (!task.interval_accepted || !task.disposition_committed || !task.mutated ||
            scope_.episode != child_.episode || scope_.birth != child_.birth ||
            !scope_.task_generation || scope_.task_generation != task.generation ||
            !scope_.destructive_receive_in_failure_scope ||
            !scope_.pre_accounting_exception_disposition_in_failure_scope) return Result::Refused;
        s_.scope_validated = s_.start_attempted = true; // one-shot reservation before start
        const auto result = session_.start_receiver();
        if (result == Result::Accepted) s_.phase = OneCallPhase::Receiving;
        else retire_failure(ReceiveFailureReason::NotStarted); // no termination inferred
        return result;
    }
    // Public effect boundary: after completed receive, failure retirement precedes
    // one existing object-bound termination reservation. Never uses imported names.
    // Busy means still pending, not cancellation; inspection alone has no effects.
    Result resolve_receive() {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase != OneCallPhase::Receiving || s_.completion_consumed) return Result::Refused;
        EnvelopeSnapshot envelope;
        const auto check = session_.inspect_envelope(envelope); if (check != Result::Accepted) return check;
        if (!envelope.done) return Result::Busy;
        s_.completion_consumed = true; s_.outcome = envelope.outcome;
        if (envelope.structural_eligible && envelope.selected_shape && envelope.accounting_complete &&
            envelope.outcome.kind == ReceiveKind::Delivered) {
            s_.phase = OneCallPhase::CandidateNeedsAttribution;
            return Result::Accepted; // completed classification, NOT an accepted sample
        }
        retire_failure(reason(envelope));
        return request_failure_termination();
    }
    // R2/R3 are not supplied. Caller can only reject the structural candidate.
    Result reject_candidate() {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase != OneCallPhase::CandidateNeedsAttribution) return Result::Refused;
        retire_failure(ReceiveFailureReason::ExplicitRefusal);
        return request_failure_termination();
    }
    Result retire_without_capture() {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase == OneCallPhase::FailureRetired) return Result::Refused;
        retire_failure(ReceiveFailureReason::ExplicitRefusal); return Result::Accepted;
    }
    // Explicit effect only; can request termination of the original task even when the received
    // message was never authenticated. Scope/association and backend admission are
    // independently checked. A failed reservation is not retried by this profile.
    Result request_failure_termination() {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase != OneCallPhase::FailureRetired || !s_.scope_validated || s_.termination_considered)
            return Result::Refused;
        s_.termination_considered = true;
        s_.termination_request = session_.reserve_termination();
        return s_.termination_request; // reservation result, NOT task death
    }
    Result lose_interval() {
        if (!on_owner()) return Result::WrongThread;
        retire_failure(ReceiveFailureReason::ExplicitRefusal); return session_.lose_interval();
    }
    Result join_receiver() { return session_.join_receiver(); }
    Result join_termination() { return session_.join_termination(); }
    Result wait_exact() { return session_.wait_exact(); }
    Result record_execution_cessation(TerminalCessationInterval e) { return session_.record_execution_cessation(e); }
    Result cleanup_collector(EnvelopeClosureScope scope) {
        if (!on_owner()) return Result::WrongThread;
        if (s_.phase != OneCallPhase::FailureRetired) return Result::Refused;
        return session_.cleanup_collector(scope);
    }
    Result dispose_task() { return session_.dispose_task(); }
    bool safe_to_destroy() const { return session_.safe_to_destroy(); }
private:
    template<class> friend class EndpointSetupSession;
    bool registration_cleanup_ready() const noexcept { return s_.phase == OneCallPhase::FailureRetired; }
    bool adopt_endpoint(EndpointGrant& grant) noexcept { return session_.adopt_endpoint(grant); }
    EndpointGrant& endpoint_grant() noexcept { return session_.endpoint_grant(); }
    bool on_owner() const noexcept { return lifecycle_ == std::this_thread::get_id(); }
    void retire_failure(ReceiveFailureReason why) {
        s_.phase = OneCallPhase::FailureRetired; s_.failure = why;
        // Owned lifecycle identity already checked by every caller.
        session_.retire_capture(); s_.capture_retired = true;
    }
    static ReceiveFailureReason reason(const EnvelopeSnapshot& e) noexcept {
        switch (e.outcome.kind) {
            case ReceiveKind::KernelDestroyed: return ReceiveFailureReason::KernelDestruction;
            case ReceiveKind::PartialBody: return ReceiveFailureReason::PartialTransfer;
            case ReceiveKind::QueuedUnreceived: return ReceiveFailureReason::OversizedQueued;
            case ReceiveKind::RetryNoMessage:
                return e.outcome.base == MACH_RCV_TIMED_OUT ? ReceiveFailureReason::Timeout : ReceiveFailureReason::Interrupted;
            case ReceiveKind::AccountingUnknown: return ReceiveFailureReason::AccountingUnknown;
            case ReceiveKind::FinalNoMessage: return ReceiveFailureReason::InvalidInput;
            case ReceiveKind::NotCalled: return ReceiveFailureReason::NotStarted;
            case ReceiveKind::Delivered:
                return !e.accounting_complete ? ReceiveFailureReason::AccountingUnknown :
                    (!e.selected_shape ? ReceiveFailureReason::InvalidInput : ReceiveFailureReason::LateOrRetired);
        }
        return ReceiveFailureReason::AccountingUnknown;
    }
    TerminalEnvelopeSession session_;
    const OriginalChildIdentity child_;
    const ReceiveFailureScope scope_;
    const std::thread::id lifecycle_;
    OneCallSnapshot s_{};
};
} // namespace aehl::collector
