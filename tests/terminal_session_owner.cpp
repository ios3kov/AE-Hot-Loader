#include "../experiments/ordinary_discovery/TerminalSessionOwner.hpp"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <functional>
#include <stdexcept>

using namespace aehl::task_control;
void require(bool condition) { if (!condition) throw std::runtime_error("terminal owner criterion failed"); }
struct TestClock : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct Gate {
    std::mutex mutex;
    std::condition_variable cv;
    bool block = false, entered = false, opened = false;
    void enter() {
        std::unique_lock<std::mutex> lock(mutex);
        entered = true; cv.notify_all();
        if (block) cv.wait(lock, [&] { return opened; });
    }
    void wait_entered() {
        std::unique_lock<std::mutex> lock(mutex);
        require(cv.wait_for(lock, std::chrono::seconds(10), [&] { return entered; }));
    }
    void open() { std::lock_guard<std::mutex> lock(mutex); opened = true; cv.notify_all(); }
};
struct FakeState {
    Gate acquisition, corroboration, termination, disposal;
    std::atomic<int> a{0}, c{0}, t{0}, d{0};
    std::atomic<bool> acquire_admit{true}, terminate_admit{true};
    RetainedAcquireResult acquire_result{{Completion::Returned, 0, 42, 0}, Reference::Owned};
    OperationResult check{Completion::Returned, 0, 0, 123};
    OperationResult term{Completion::Returned, 0, 0, 0};
    OperationResult release{Completion::Returned, 0, 0, 0};
    bool throw_acquire = false, throw_termination = false;
    int requested_pid = 0;
    std::uint32_t checked_name = 0, terminated_name = 0, released_name = 0;
};
struct FakeApi : TerminalApi {
    std::shared_ptr<FakeState> s;
    explicit FakeApi(std::shared_ptr<FakeState> state) : s(std::move(state)) {}
    bool acquisition_admitted() const noexcept override { return s->acquire_admit.load(); }
    bool termination_admitted() const noexcept override { return s->terminate_admit.load(); }
    RetainedAcquireResult acquire(int pid) override {
        ++s->a; s->requested_pid = pid; s->acquisition.enter();
        if (s->throw_acquire) throw std::runtime_error("injected acquisition ambiguity");
        return s->acquire_result;
    }
    OperationResult corroborate(std::uint32_t name) override {
        ++s->c; s->checked_name = name; s->corroboration.enter(); return s->check;
    }
    OperationResult terminate(std::uint32_t name) override {
        ++s->t; s->terminated_name = name; s->termination.enter();
        if (s->throw_termination) throw std::runtime_error("injected termination ambiguity");
        return s->term;
    }
    OperationResult dispose(std::uint32_t name) override {
        ++s->d; s->released_name = name; s->disposal.enter(); return s->release;
    }
};
struct FakeWait : TerminalChildWait {
    std::atomic<bool> intact{true};
    int calls = 0, requested = 0;
    TerminalWaitResult result{Completion::Returned, 123, 0, 0};
    std::function<void()> during;
    bool authority_intact(const OriginalChildIdentity&) const noexcept override { return intact.load(); }
    TerminalWaitResult exact_nonblocking(int pid) override {
        ++calls; requested = pid; if (during) during(); return result;
    }
};
OriginalChildIdentity child() {
    OriginalChildIdentity c;
    c.pid = 123; c.birth = 456; c.episode = 789; c.launch_sha256[0] = 1;
    c.direct_child = c.exclusive_unreaped = c.owned_disposable = true;
    return c;
}
TerminalInterval interval() { return {789, 456, 999, true, true}; }
TerminalCessationInterval cessation() { return {interval(), true}; }
struct Harness {
    std::shared_ptr<FakeState> s = std::make_shared<FakeState>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    FakeWait wait;
    TerminalSessionOwner owner;
    explicit Harness(OriginalChildIdentity c = child())
        : owner(std::make_unique<FakeApi>(s), clock, c, wait, 100) {}
    TerminalOwnerSnapshot snapshot() {
        TerminalOwnerSnapshot out; require(owner.inspect(out) == Result::Accepted); return out;
    }
    void join_acquisition() {
        auto until = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (!snapshot().acquisition_done) {
            require(std::chrono::steady_clock::now() < until); std::this_thread::yield();
        }
        require(owner.join_acquisition() == Result::Accepted);
    }
    void acquired() { require(owner.start_acquisition() == Result::Accepted); join_acquisition(); }
    void bound() { acquired(); require(owner.accept_interval(interval()) == Result::Accepted); }
    void commit() { require(owner.commit_terminal_disposition() == Result::Accepted); }
    void join_termination() {
        auto until = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (snapshot().termination != TerminalAttempt::Accounted) {
            require(std::chrono::steady_clock::now() < until); std::this_thread::yield();
        }
        require(owner.join_termination() == Result::Accepted);
    }
    void exit_and_cessation() {
        require(owner.wait_exact() == Result::Accepted);
        require(owner.record_execution_cessation(cessation()) == Result::Accepted);
    }
    void dispose() { require(owner.dispose_task() == Result::Accepted); require(owner.safe_to_destroy()); }
};
int main() {
    auto test = [](const char* name, auto action) {
        action(); std::printf("{\"case\":\"%s\",\"result\":\"PASS\"}\n", name);
    };
    test("joined_acquisition_retains_exactly_one_without_release", [] {
        Harness h; h.acquired(); auto s = h.snapshot();
        require(s.transferred && s.corroborated && s.reference == Reference::Owned && s.acquisition_joined);
        require(s.acquired.name == 0 && s.corroboration.name == 0);
        require(h.s->a == 1 && h.s->c == 1 && h.s->d == 0 && h.s->checked_name == 42);
        require(!h.owner.safe_to_destroy() && !s.AE_allowed);
        require(h.owner.start_acquisition() == Result::Refused);
        h.owner.retire_capture(); h.dispose(); require(h.s->d == 1 && h.s->released_name == 42);
    });
    test("wait_refused_during_acquisition", [] {
        Harness h; h.s->acquisition.block = true; h.owner.start_acquisition(); h.s->acquisition.wait_entered();
        require(h.owner.wait_exact() == Result::Refused && h.owner.commit_terminal_disposition() == Result::Refused);
        require(h.owner.join_acquisition() == Result::Busy && h.wait.calls == 0);
        h.s->acquisition.open(); h.join_acquisition(); h.owner.retire_capture(); h.dispose();
    });
    test("publication_is_not_join_receipt", [] {
        Harness h; h.owner.start_acquisition();
        auto until = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (!h.snapshot().acquisition_done) {
            require(std::chrono::steady_clock::now() < until); std::this_thread::yield();
        }
        require(h.snapshot().transferred && !h.snapshot().acquisition_joined && h.s->d == 0);
        require(h.owner.wait_exact() == Result::Refused && h.owner.dispose_task() == Result::Refused);
        h.join_acquisition(); h.owner.retire_capture(); h.dispose();
    });
    test("wait_refused_during_pid_corroboration", [] {
        Harness h; h.s->corroboration.block = true; h.owner.start_acquisition(); h.s->corroboration.wait_entered();
        require(h.owner.wait_exact() == Result::Refused && h.owner.reserve_termination() == Result::Refused);
        require(h.wait.calls == 0 && h.s->d == 0);
        h.s->corroboration.open(); h.join_acquisition(); h.owner.retire_capture(); h.dispose();
    });
    test("terminal_reap_while_termination_pending_then_real_join", [] {
        Harness h; h.bound(); h.commit(); h.owner.record_mutation(); h.s->termination.block = true;
        require(h.owner.reserve_termination() == Result::Accepted); h.s->termination.wait_entered();
        require(h.owner.dispose_task() == Result::Refused && h.owner.join_termination() == Result::Busy);
        h.exit_and_cessation(); auto s = h.snapshot();
        require(s.child_reaped && s.termination == TerminalAttempt::Pending && s.reference == Reference::Owned);
        require(h.wait.requested == 123 && h.s->terminated_name == 42 && h.s->d == 0);
        require(h.owner.reserve_termination() == Result::Refused && h.owner.wait_exact() == Result::Refused);
        h.s->termination.open(); h.join_termination(); h.dispose(); require(h.s->t == 1 && h.s->d == 1);
    });
    test("termination_success_is_not_reap_or_cessation", [] {
        Harness h; h.bound(); h.commit(); h.owner.reserve_termination(); h.join_termination();
        auto s = h.snapshot(); require(!s.child_reaped && !s.target_execution_ceased && s.termination_result.code == 0);
        require(h.owner.dispose_task() == Result::Refused);
        h.exit_and_cessation(); h.dispose();
    });
    test("termination_error_then_independent_exit", [] {
        Harness h; h.s->term.code = 5; h.bound(); h.commit(); h.owner.reserve_termination(); h.join_termination();
        require(h.snapshot().termination_result.code == 5 && !h.snapshot().child_reaped);
        require(h.owner.reserve_termination() == Result::Refused); h.exit_and_cessation(); h.dispose();
    });
    test("ambiguous_termination_never_replayed", [] {
        Harness h; h.s->throw_termination = true; h.bound(); h.commit(); h.owner.reserve_termination(); h.join_termination();
        require(h.snapshot().termination_result.completion == Completion::Ambiguous);
        require(h.owner.reserve_termination() == Result::Refused && h.s->t == 1);
        h.exit_and_cessation(); h.dispose();
    });
    test("late_acquisition_transfers_cleanup_only_without_pid_check", [] {
        Harness h; h.s->acquisition.block = true; h.owner.start_acquisition(); h.s->acquisition.wait_entered();
        h.clock->now = 100; require(h.snapshot().expired); h.s->acquisition.open(); h.join_acquisition();
        auto s = h.snapshot(); require(s.transferred && !s.corroborated && s.reference == Reference::Owned);
        require(h.s->c == 0 && h.s->d == 0 && h.owner.accept_interval(interval()) == Result::Refused);
        h.commit(); require(h.owner.reserve_termination() == Result::Refused); h.dispose();
    });
    test("expiry_during_corroboration_blocks_association_not_cleanup", [] {
        Harness h; h.s->corroboration.block = true; h.owner.start_acquisition(); h.s->corroboration.wait_entered();
        h.clock->now = 101; h.snapshot(); h.s->corroboration.open(); h.join_acquisition();
        require(!h.snapshot().corroborated && h.owner.accept_interval(interval()) == Result::Refused);
        h.dispose();
    });
    test("capture_expiry_after_binding_keeps_terminal_obligation", [] {
        Harness h; h.bound(); h.commit(); h.owner.record_mutation(); h.clock->now = 101; h.snapshot();
        require(h.owner.reserve_termination() == Result::Accepted); h.join_termination(); h.exit_and_cessation(); h.dispose();
    });
    test("expiry_before_first_mutation_refuses_arming_record", [] {
        Harness h; h.bound(); h.commit(); h.clock->now = 101;
        require(h.owner.record_mutation() == Result::Refused && !h.snapshot().mutated);
        // Already accepted interval does not become permission to restart capture.
        h.dispose();
    });
    test("pid_mismatch_transferred_only_for_local_cleanup", [] {
        Harness h; h.s->check.pid = 124; h.acquired();
        require(h.snapshot().transferred && !h.snapshot().corroborated && h.s->d == 0);
        h.commit(); require(h.owner.reserve_termination() == Result::Refused); h.dispose();
    });
    test("no_reference_error_needs_no_disposal", [] {
        Harness h; h.s->acquire_result = {{Completion::Returned, 5, 0, 0}, Reference::Absent}; h.acquired();
        require(h.snapshot().reference == Reference::Absent && h.s->c == 0 && h.s->d == 0 && h.owner.safe_to_destroy());
    });
    test("lost_interval_refuses_new_control", [] {
        Harness h; h.bound(); h.owner.lose_interval(); h.commit();
        require(h.owner.reserve_termination() == Result::Refused && h.s->t == 0); h.dispose();
    });
    test("lost_child_interval_before_return_skips_corroboration", [] {
        Harness h; h.s->acquisition.block = true; h.owner.start_acquisition(); h.s->acquisition.wait_entered();
        h.wait.intact = false; h.s->acquisition.open(); h.join_acquisition();
        require(h.s->c == 0 && !h.snapshot().corroborated && h.snapshot().transferred);
        h.dispose();
    });
    test("invalid_original_child_and_no_wait_authority", [] {
        for (int which = 0; which != 7; ++which) {
            auto c = child();
            if (which == 0) c.pid = 0;
            if (which == 1) c.birth = 0;
            if (which == 2) c.episode = 0;
            if (which == 3) c.direct_child = false;
            if (which == 4) c.exclusive_unreaped = false;
            if (which == 5) c.owned_disposable = false;
            Harness h(c); if (which == 6) h.wait.intact = false;
            require(h.owner.start_acquisition() == Result::Refused && h.s->a == 0 && h.owner.safe_to_destroy());
        }
    });
    test("unadmitted_termination_not_reserved", [] {
        Harness h; h.s->terminate_admit = false; h.bound(); h.commit();
        require(h.owner.reserve_termination() == Result::NotAdmitted && h.snapshot().termination == TerminalAttempt::None);
        h.dispose();
    });
    test("wrong_lifecycle_thread_has_no_effect", [] {
        Harness h;
        std::thread foreign([&] {
            TerminalOwnerSnapshot out;
            require(h.owner.start_acquisition() == Result::WrongThread && h.owner.inspect(out) == Result::WrongThread);
            require(h.owner.reserve_termination() == Result::WrongThread && h.owner.wait_exact() == Result::WrongThread);
            require(h.owner.record_execution_cessation(cessation()) == Result::WrongThread);
            require(h.owner.dispose_task() == Result::WrongThread && !h.owner.safe_to_destroy());
        }); foreign.join(); require(h.s->a == 0 && h.s->d == 0 && h.wait.calls == 0);
    });
    test("wrong_interval_and_cessation_generations_refused", [] {
        Harness h; h.acquired(); auto wrong = interval(); wrong.birth++;
        require(h.owner.accept_interval(wrong) == Result::Refused);
        require(h.owner.accept_interval(interval()) == Result::Accepted); h.commit(); h.owner.record_mutation();
        require(h.owner.record_execution_cessation(cessation()) == Result::Refused);
        require(h.owner.wait_exact() == Result::Accepted); wrong = interval(); wrong.task_generation++;
        require(h.owner.record_execution_cessation({wrong, true}) == Result::Refused);
        require(h.owner.dispose_task() == Result::Refused);
        require(h.owner.record_execution_cessation({interval(), false}) == Result::Refused);
        require(h.owner.record_execution_cessation(cessation()) == Result::Accepted); h.dispose();
    });
    test("terminal_wait_plus_full_interval_needs_no_port_death_sensor", [] {
        Harness h; h.bound(); h.commit(); require(h.owner.record_mutation() == Result::Accepted);
        require(h.owner.wait_exact() == Result::Accepted);
        require(h.snapshot().child_reaped && !h.snapshot().target_execution_ceased);
        require(h.owner.dispose_task() == Result::Refused && h.s->d == 0);
        // Exact child wait alone cannot authorize disposal of a mutated target.
        require(h.owner.record_execution_cessation({interval(), false}) == Result::Refused);
        for (int which = 0; which != 5; ++which) {
            auto e = cessation();
            if (which == 0) ++e.association.episode;
            if (which == 1) ++e.association.birth;
            if (which == 2) ++e.association.task_generation;
            if (which == 3) e.association.current_task_child = false;
            if (which == 4) e.association.image_interval = false;
            require(h.owner.record_execution_cessation(e) == Result::Refused);
        }
        require(!h.snapshot().target_execution_ceased && h.s->d == 0);
        require(h.owner.record_execution_cessation(cessation()) == Result::Accepted);
        require(h.snapshot().target_execution_ceased);
        require(h.owner.record_execution_cessation(cessation()) == Result::Refused);
        h.dispose(); require(h.s->t == 0 && h.s->d == 1);
    });
    test("unassociated_child_terminal_wait_cannot_establish_target_cessation", [] {
        Harness h; h.acquired(); h.commit();
        require(h.owner.wait_exact() == Result::Accepted && h.snapshot().child_reaped);
        require(h.owner.record_execution_cessation(cessation()) == Result::Refused);
        require(!h.snapshot().target_execution_ceased);
        h.dispose(); // Unmutated local contribution cleanup, not terminal collector closure.
    });
    test("released_contribution_cannot_supply_retained_task_cessation", [] {
        Harness h; h.bound(); h.commit(); require(h.owner.wait_exact() == Result::Accepted);
        h.dispose(); // No mutation/control attempt; own contribution can be released locally.
        require(h.owner.record_execution_cessation(cessation()) == Result::Refused);
        require(!h.snapshot().target_execution_ceased && h.s->d == 1);
    });
    test("nonterminal_waits_do_not_reap", [] {
        Harness h; h.bound(); h.commit();
        for (auto out : {TerminalWaitResult{Completion::Returned, 0, 0, 0},
             TerminalWaitResult{Completion::Returned, -1, EINTR, 0},
             TerminalWaitResult{Completion::Returned, 123, 0, 0x137f}}) {
            h.wait.result = out; require(h.owner.wait_exact() == Result::Busy && !h.snapshot().child_reaped);
        }
        h.wait.result = {Completion::Returned, 123, 0, 0}; h.exit_and_cessation(); h.dispose();
    });
    test("echild_retires_wait_and_new_termination", [] {
        Harness h; h.bound(); h.commit(); h.wait.result = {Completion::Returned, -1, ECHILD, 0};
        require(h.owner.wait_exact() == Result::Unknown && h.snapshot().wait_unknown);
        require(h.owner.wait_exact() == Result::Refused && h.owner.reserve_termination() == Result::Refused);
        require(!h.snapshot().child_reaped && h.wait.calls == 1); h.dispose(); // no target mutation
    });
    test("wrong_wait_pid_is_unknown_not_reap", [] {
        Harness h; h.bound(); h.commit(); h.wait.result.pid = 124;
        require(h.owner.wait_exact() == Result::Unknown && !h.snapshot().child_reaped);
        require(h.owner.wait_exact() == Result::Refused); h.dispose();
    });
    test("lost_wait_authority_refuses_effect", [] {
        Harness h; h.bound(); h.commit(); h.wait.intact = false;
        require(h.owner.reserve_termination() == Result::Unknown && h.s->t == 0);
        require(h.owner.wait_exact() == Result::Refused && h.wait.calls == 0); h.dispose();
    });
    test("duplicate_disposal_has_no_second_effect", [] {
        Harness h; h.acquired(); h.owner.retire_capture(); h.dispose();
        require(h.owner.dispose_task() == Result::Refused && h.s->d == 1);
    });
    // These UNKNOWN cases use fabricated names only. Their mocked records may
    // die at test end; a native supervisor must retain them indefinitely instead.
    // safe_to_destroy remains false and the component never performs cleanup.
    test("retrospective_interval_loss_invalidates_cessation_and_mutated_cleanup", [] {
        Harness h; h.bound(); h.commit(); require(h.owner.record_mutation() == Result::Accepted);
        h.exit_and_cessation(); require(h.snapshot().target_execution_ceased);
        require(h.owner.lose_interval() == Result::Accepted);
        require(!h.snapshot().target_execution_ceased);
        require(h.owner.record_execution_cessation(cessation()) == Result::Refused);
        require(h.owner.dispose_task() == Result::Refused && h.s->d == 0 && !h.owner.safe_to_destroy());
        // Fabricated contribution only. A native supervisor must retain this
        // unresolved record and dependencies; this test does not prove retention.
    });
    test("unknown_acquisition_does_not_guess_ownership", [] {
        Harness h; h.s->acquire_result.contribution = Reference::Unknown; h.acquired();
        require(h.snapshot().reference == Reference::Unknown && !h.snapshot().transferred && h.s->c == 0);
        require(h.owner.dispose_task() == Result::Refused && !h.owner.safe_to_destroy() && h.s->d == 0);
    });
    test("acquisition_exception_preserves_unknown", [] {
        Harness h; h.s->throw_acquire = true; h.acquired();
        require(h.snapshot().reference == Reference::Unknown && h.s->c == 0 && h.s->d == 0);
        require(!h.owner.safe_to_destroy());
    });
    test("failed_disposal_retains_unknown_never_retries", [] {
        Harness h; h.s->release.code = 5; h.acquired(); h.owner.retire_capture();
        require(h.owner.dispose_task() == Result::Unknown && h.snapshot().reference == Reference::Unknown);
        require(h.owner.dispose_task() == Result::Refused && h.s->d == 1 && !h.owner.safe_to_destroy());
    });
    test("reentrant_wait_cannot_reap_twice_or_release_borrow", [] {
        Harness h; h.bound(); h.commit();
        h.wait.during = [&] {
            require(h.owner.wait_exact() == Result::Refused && h.owner.dispose_task() == Result::Refused);
        };
        h.exit_and_cessation(); h.dispose(); require(h.wait.calls == 1);
    });
    test("inert_adapter_executes_no_native_operation", [] {
        auto clock = std::make_shared<TestClock>(); FakeWait wait;
        TerminalSessionOwner owner(std::make_unique<UnadmittedTerminalApi>(), clock, child(), wait, 100);
        require(owner.start_acquisition() == Result::Accepted);
        TerminalOwnerSnapshot s;
        for (;;) { owner.inspect(s); if (s.acquisition_done) break; std::this_thread::yield(); }
        require(owner.join_acquisition() == Result::Accepted && owner.safe_to_destroy() && !s.AE_allowed);
        require(owner.reserve_termination() == Result::Refused && wait.calls == 0);
    });
}
