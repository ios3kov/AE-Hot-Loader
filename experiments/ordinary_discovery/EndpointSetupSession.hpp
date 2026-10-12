#pragma once
#include "OneCallReceiveSession.hpp"
#include <mach/exception_types.h>
#include <array>

namespace aehl::collector {
// Injected provider results must distinguish effects from status codes. There is
// intentionally no native implementation or switch enabling these operations.
struct EndpointEffect {
    OperationResult operation{};
    EndpointReference contribution = EndpointReference::Unknown;
    bool proven_no_effect = false;
};
enum class RegistrationRoute { NotChanged, Installed, Unknown };
struct SelectedThreadBinding {
    std::uint64_t episode = 0, birth = 0, task_generation = 0, thread_id = 0;
};
struct SavedHandlerContribution {
    exception_mask_t mask = 0;
    mach_port_t name = 0;
    exception_behavior_t behavior = 0;
    thread_state_flavor_t flavor = 0;
    EndpointReference reference = EndpointReference::Absent;
    OperationResult disposal{};
};
struct SavedHandlerBlock {
    std::array<SavedHandlerContribution, EXC_TYPES_COUNT> entries{};
    std::size_t count = 0;
    bool accounting_complete = false;
};
struct RegistrationEffect {
    OperationResult operation{};
    RegistrationRoute route = RegistrationRoute::Unknown;
};
struct EndpointSetupApi {
    virtual ~EndpointSetupApi() = default;
    // These policy queries are prompt, non-reentrant and effect-free. The
    // provider retains its selected-thread dependency until session closure.
    virtual bool setup_admitted() const noexcept { return false; }
    virtual bool registration_admitted() const noexcept { return false; }
    virtual bool cleanup_admitted() const noexcept { return false; }
    virtual EndpointEffect allocate(mach_port_t&) { return {}; }
    virtual EndpointEffect make_send(mach_port_t) { return {}; }
    virtual RegistrationEffect register_selected(SelectedThreadBinding, mach_port_t,
        exception_mask_t, exception_behavior_t, thread_state_flavor_t, SavedHandlerBlock&) { return {}; }
    virtual OperationResult drop_receive(mach_port_t) { return {}; }
    virtual OperationResult drop_send(mach_port_t) { return {}; }
    virtual OperationResult drop_saved(mach_port_t) { return {}; }
};
struct EndpointSetupSnapshot {
    EndpointGrantView grant{};
    bool allocation_attempted = false, send_attempted = false, adopted = false,
        setup_unknown = false, registration_attempted = false, registration_done = false,
        registration_joined = false, active_borrow = false, registration_accounted = false,
        registration_closed = false, cleanup_unknown = false;
    RegistrationRoute route = RegistrationRoute::NotChanged;
    std::size_t saved_count = 0, saved_owned = 0, saved_unknown = 0;
    OperationResult allocation{}, send{}, registration{}, unpublished_receive_disposal{}, unpublished_send_disposal{};
    bool native_admitted = false, AE_allowed = false;
};

// A rooted, lifecycle-thread-owned session. create() returns a BORROW, not a
// deleting handle. Unknown state retains the entire object, worker, output
// storage and dependency graph. Only explicit close() may remove the root after
// all ledgers close. Roots survive handle loss and process-exit destructors;
// this is in-process retention, not crash durability or native host admission.
template<class Session = OneCallReceiveSession>
class EndpointSetupSession final {
public:
    template<class... Args>
    static EndpointSetupSession* create(std::unique_ptr<EndpointSetupApi> api,
        std::shared_ptr<TerminalChildWait> wait, std::unique_ptr<TerminalApi> task,
        std::unique_ptr<ReceiveApi> receive, std::shared_ptr<Clock> clock,
        OriginalChildIdentity child, Args&&... args) {
        if (!api || !wait || !task || !receive || !clock) return nullptr;
        // All fallible construction precedes acquisition of endpoint rights.
        auto inner = std::make_unique<Session>(std::move(task), std::move(receive), clock,
                                               child, *wait, std::forward<Args>(args)...);
        auto& r = roots();
        auto* result = new EndpointSetupSession(std::move(api), std::move(wait), std::move(inner), child);
        std::lock_guard<std::mutex> guard(r.mutex);
        for (auto& slot : r.sessions) if (!slot) {
            result->instance_ = ++r.next; slot = result; return result;
        }
        delete result; return nullptr; // no effects have occurred
    }
    EndpointSetupSession(const EndpointSetupSession&) = delete;
    EndpointSetupSession& operator=(const EndpointSetupSession&) = delete;
    EndpointSetupSession(EndpointSetupSession&&) = delete;
    EndpointSetupSession& operator=(EndpointSetupSession&&) = delete;
    std::uint64_t instance() const noexcept { return instance_; }
    // Borrow lookup is lifecycle-only. No concurrent lookup/disposal protocol.
    static EndpointSetupSession* retained(std::uint64_t id) {
        auto& r = roots(); std::lock_guard<std::mutex> guard(r.mutex);
        for (auto* p : r.sessions) if (p && p->instance_ == id && p->on_owner()) return p;
        return nullptr;
    }
    Result inspect_setup(EndpointSetupSnapshot& out) {
        if (!on_owner()) return Result::WrongThread;
        std::lock_guard<std::mutex> guard(mutex_);
        out = s_; out.grant = grant().view();
        out.allocation.name = out.send.name = out.registration.name = 0;
        if (s_.registration_done) {
            out.saved_count = saved_.count;
            for (std::size_t i = 0; i < saved_.count && i < saved_.entries.size(); ++i) {
                out.saved_owned += saved_.entries[i].reference == EndpointReference::Owned;
                out.saved_unknown += saved_.entries[i].reference == EndpointReference::Unknown;
            }
        }
        return Result::Accepted;
    }
    Result allocate_endpoint() {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || s_.allocation_attempted || s_.adopted || s_.setup_unknown) return Result::Refused;
        if (!api_->setup_admitted()) return Result::NotAdmitted;
        setup_.record_ = std::make_unique<typename EndpointGrant::Record>();
        setup_.record_->instance = instance_;
        setup_.record_->receive = EndpointReference::Unknown;
        s_.allocation_attempted = true; effect_active_ = true;
        EndpointEffect e{};
        try { e = api_->allocate(setup_.record_->name); } catch (...) {}
        effect_active_ = false; s_.allocation = e.operation;
        return settle(e, setup_.record_->receive, true);
    }
    Result create_send() {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || !setup_.record_ || s_.send_attempted || s_.adopted || s_.setup_unknown ||
            setup_.record_->receive != EndpointReference::Owned) return Result::Refused;
        if (!api_->setup_admitted()) return Result::NotAdmitted;
        s_.send_attempted = true; setup_.record_->send = EndpointReference::Unknown; effect_active_ = true;
        EndpointEffect e{};
        try { e = api_->make_send(setup_.record_->name); } catch (...) {}
        effect_active_ = false; s_.send = e.operation;
        return settle(e, setup_.record_->send, false);
    }
    Result adopt() noexcept {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || s_.setup_unknown || s_.adopted || !inner_->adopt_endpoint(setup_)) return Result::Refused;
        s_.adopted = true; return Result::Accepted; // sole private noexcept ownership commit
    }
    Result cleanup_unpublished() {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || s_.adopted || s_.setup_unknown || s_.registration_attempted || setup_.closed()) return Result::Refused;
        if (!api_->cleanup_admitted()) return Result::NotAdmitted;
        effect_active_ = true;
        auto& g = *setup_.record_;
        for (auto* ref : {&g.receive, &g.send}) if (*ref == EndpointReference::Owned) {
            *ref = EndpointReference::Unknown;
            auto e = effect([&] { return ref == &g.receive ? api_->drop_receive(g.name) : api_->drop_send(g.name); });
            if (ref == &g.receive) s_.unpublished_receive_disposal = e;
            else s_.unpublished_send_disposal = e;
            if (!success(e)) { s_.setup_unknown = true; effect_active_ = false; return Result::Unknown; }
            *ref = EndpointReference::Released;
        }
        effect_active_ = false; return Result::Accepted;
    }
    Result start_registration(SelectedThreadBinding b) {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || !s_.adopted || s_.setup_unknown || s_.registration_attempted) return Result::Refused;
        TerminalOwnerSnapshot t;
        if (inner_->inspect_task(t) != Result::Accepted || !t.interval_accepted || !t.disposition_committed || t.reference != Reference::Owned || t.expired ||
            t.child_reaped || t.wait_unknown || b.episode != child_.episode || b.birth != child_.birth ||
            !b.thread_id || b.task_generation != t.generation) return Result::Refused;
        if (!api_->registration_admitted()) return Result::NotAdmitted;
        s_.registration_attempted = s_.active_borrow = true;
        s_.route = RegistrationRoute::Unknown;
        const auto name = grant().record_->name;
        try {
            registration_ = std::thread([this, b, name] {
                RegistrationEffect e{};
                try { e = api_->register_selected(b, name, EXC_MASK_BREAKPOINT,
                           EXCEPTION_DEFAULT | MACH_EXCEPTION_CODES, THREAD_STATE_NONE, saved_); } catch (...) {}
                std::lock_guard<std::mutex> lock(mutex_);
                s_.registration = e.operation; s_.route = e.route;
                s_.registration_accounted = accounted();
                // A status alone is not a no-effect/installed-state contract.
                if (e.operation.completion != Completion::Returned ||
                    (e.route == RegistrationRoute::Installed && e.operation.code != 0)) s_.route = RegistrationRoute::Unknown;
                s_.registration_done = true;
            });
        } catch (...) {
            s_.active_borrow = false; s_.registration_done = s_.registration_joined = true;
            s_.route = RegistrationRoute::NotChanged; saved_.accounting_complete = true;
            s_.registration_accounted = true; // thread never began; no retry
            return Result::Refused;
        }
        return Result::Accepted;
    }
    Result join_registration() {
        if (!on_owner()) return Result::WrongThread;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!s_.registration_attempted || s_.registration_joined) return Result::Refused;
            if (!s_.registration_done) return Result::Busy;
        }
        if (registration_.joinable()) registration_.join();
        s_.active_borrow = false; s_.registration_joined = true;
        return s_.route == RegistrationRoute::Unknown || !s_.registration_accounted ? Result::Unknown : Result::Accepted;
    }
    Result start_receiver() {
        if (!on_owner()) return Result::WrongThread;
        if (!s_.registration_joined || s_.active_borrow || !s_.registration_accounted ||
            s_.route != RegistrationRoute::Installed || s_.registration_closed || effect_active_) return Result::Refused;
        return inner_->start_receiver();
    }
    Result cleanup_collector(EnvelopeClosureScope scope) {
        if (!on_owner()) return Result::WrongThread;
        if (effect_active_ || !inner_->registration_cleanup_ready() || s_.active_borrow || !s_.registration_joined || !s_.registration_accounted ||
            s_.route == RegistrationRoute::Unknown || s_.cleanup_unknown) return Result::Refused;
        TerminalOwnerSnapshot t; inner_->inspect_task(t);
        EnvelopeSnapshot envelope; inner_->inspect_envelope(envelope);
        if (!envelope.joined || !envelope.accounting_complete || envelope.cleanup_unknown ||
            !t.acquisition_joined || t.wait_pending || !t.target_execution_ceased || !t.child_reaped || t.wait_unknown ||
            (t.termination != TerminalAttempt::None && t.termination != TerminalAttempt::Joined) ||
            scope.episode != child_.episode || scope.birth != child_.birth || scope.task_generation != t.generation ||
            !scope.imported_resources_attributed_to_target || !scope.endpoint_queue_and_inflight_disposition_established ||
            !scope.endpoint_has_no_backup) return Result::Refused;
        if (!s_.registration_closed) {
            bool has_owned = false;
            for (std::size_t i = 0; i < saved_.count; ++i) has_owned |= saved_.entries[i].reference == EndpointReference::Owned;
            if (has_owned && !api_->cleanup_admitted()) return Result::NotAdmitted;
            effect_active_ = true;
            for (std::size_t i = 0; i < saved_.count; ++i) {
                auto& c = saved_.entries[i];
                if (c.reference != EndpointReference::Owned) continue;
                c.reference = EndpointReference::Unknown;
                c.disposal = effect([&] { return api_->drop_saved(c.name); });
                if (!success(c.disposal)) { s_.cleanup_unknown = true; effect_active_ = false; return Result::Unknown; }
                c.reference = EndpointReference::Released;
            }
            effect_active_ = false; s_.registration_closed = true;
        }
        // Route closure follows cessation; this performs no restoration or
        // exception reply and does not claim a reusable native routing policy.
        return inner_->cleanup_collector(scope);
    }
    Result dispose_task() {
        if (!on_owner() || effect_active_ || s_.active_borrow || s_.setup_unknown || s_.cleanup_unknown ||
            (s_.registration_attempted && !s_.registration_closed) || !setup_.closed()) return Result::Refused;
        return inner_->dispose_task();
    }
    bool safe_to_destroy() const {
        return on_owner() && !effect_active_ && !s_.active_borrow && !registration_.joinable() &&
            !s_.setup_unknown && !s_.cleanup_unknown && setup_.closed() &&
            (!s_.registration_attempted || s_.registration_closed) && inner_->safe_to_destroy();
    }
    Result close() {
        if (!on_owner()) return Result::WrongThread;
        if (!safe_to_destroy()) return Result::Refused;
        auto& r = roots(); { std::lock_guard<std::mutex> lock(r.mutex);
            for (auto& p : r.sessions) if (p == this) { p = nullptr; break; }
        }
        delete this; return Result::Accepted;
    }
    // Facades preserve the inner checks. Dependent template members are only
    // instantiated for the corresponding terminal/one-call profile.
    Result start_acquisition() { if (!on_owner()) return Result::WrongThread; return s_.adopted ? inner_->start_acquisition() : Result::Refused; }
    Result join_acquisition() { return inner_->join_acquisition(); }
    Result accept_interval(TerminalInterval e) { return inner_->accept_interval(e); }
    Result commit_terminal_disposition() { return inner_->commit_terminal_disposition(); }
    Result record_mutation() { return inner_->record_mutation(); }
    Result inspect_task(TerminalOwnerSnapshot& e) { return inner_->inspect_task(e); }
    Result inspect_envelope(EnvelopeSnapshot& e) { return inner_->inspect_envelope(e); }
    Result inspect(OneCallSnapshot& e) const { return inner_->inspect(e); }
    Result lose_interval() { return inner_->lose_interval(); }
    Result retire_capture() { return inner_->retire_capture(); }
    Result retire_without_capture() { return inner_->retire_without_capture(); }
    Result resolve_receive() { return inner_->resolve_receive(); }
    Result reject_candidate() { return inner_->reject_candidate(); }
    Result request_failure_termination() { return inner_->request_failure_termination(); }
    Result reserve_termination() { return inner_->reserve_termination(); }
    Result join_receiver() { return inner_->join_receiver(); }
    Result join_termination() { return inner_->join_termination(); }
    Result wait_exact() { return inner_->wait_exact(); }
    Result record_execution_cessation(TerminalCessationInterval e) { return inner_->record_execution_cessation(e); }
private:
    struct Roots { std::mutex mutex; std::uint64_t next = 0; std::array<EndpointSetupSession*, 256> sessions{}; };
    static Roots& roots() { static auto* r = new Roots; return *r; }
    EndpointSetupSession(std::unique_ptr<EndpointSetupApi> api, std::shared_ptr<TerminalChildWait> wait,
                         std::unique_ptr<Session> inner, OriginalChildIdentity child)
        : api_(std::move(api)), wait_(std::move(wait)), inner_(std::move(inner)), child_(child),
          lifecycle_(std::this_thread::get_id()) {}
    ~EndpointSetupSession() = default;
    bool on_owner() const noexcept { return std::this_thread::get_id() == lifecycle_; }
    EndpointGrant& grant() noexcept { return s_.adopted ? inner_->endpoint_grant() : setup_; }
    static bool success(OperationResult e) noexcept { return e.completion == Completion::Returned && e.code == 0; }
    template<class F> static OperationResult effect(F f) noexcept { try { return f(); } catch (...) { return {Completion::Ambiguous}; } }
    Result settle(EndpointEffect e, EndpointReference& ref, bool allocation) {
        if (success(e.operation) && e.contribution == EndpointReference::Owned &&
            (!allocation || (setup_.record_->name && setup_.record_->name != static_cast<mach_port_t>(-1)))) {
            ref = EndpointReference::Owned; return Result::Accepted;
        }
        if (e.operation.completion == Completion::Returned && e.operation.code != 0 &&
            e.proven_no_effect && e.contribution == EndpointReference::Absent) {
            ref = EndpointReference::Absent; return Result::Refused;
        }
        ref = EndpointReference::Unknown; s_.setup_unknown = true; return Result::Unknown;
    }
    bool accounted() const noexcept {
        if (!saved_.accounting_complete || saved_.count > saved_.entries.size()) return false;
        for (std::size_t i = 0; i < saved_.count; ++i) {
            const auto& c = saved_.entries[i];
            if (c.reference == EndpointReference::Absent && c.name == 0) continue;
            if (c.reference != EndpointReference::Owned || !c.name || c.name == static_cast<mach_port_t>(-1)) return false;
        }
        return true;
    }
    std::unique_ptr<EndpointSetupApi> api_;
    std::shared_ptr<TerminalChildWait> wait_;
    std::unique_ptr<Session> inner_;
    const OriginalChildIdentity child_;
    const std::thread::id lifecycle_;
    EndpointGrant setup_;
    EndpointSetupSnapshot s_{};
    SavedHandlerBlock saved_{};
    std::thread registration_;
    std::mutex mutex_;
    std::uint64_t instance_ = 0;
    bool effect_active_ = false;
};
} // namespace aehl::collector
