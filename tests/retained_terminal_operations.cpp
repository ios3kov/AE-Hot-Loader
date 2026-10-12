#include "../experiments/ordinary_discovery/RetainedTerminalOperations.hpp"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <stdexcept>

using namespace aehl::task_control;
void require(bool b) { if (!b) throw std::runtime_error("retained adapter criterion failed"); }
struct TestClock : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct Gate {
    std::mutex mutex; std::condition_variable cv;
    bool block = false, entered = false, opened = false;
    void enter() {
        std::unique_lock<std::mutex> l(mutex); entered = true; cv.notify_all();
        if (block) cv.wait(l, [&] { return opened; });
    }
    void wait() {
        std::unique_lock<std::mutex> l(mutex);
        require(cv.wait_for(l, std::chrono::seconds(10), [&] { return entered; }));
    }
    void open() { std::lock_guard<std::mutex> l(mutex); opened = true; cv.notify_all(); }
};
struct State {
    Gate acquisition, corroboration, termination;
    std::atomic<int> a{0}, c{0}, t{0}, d{0};
    std::atomic<bool> admitted{true}, term_admitted{true};
    int acquire_code = 0, pid_code = 0, term_code = 0, dispose_code = 0, returned_pid = 123;
    std::uint32_t returned_name = 42, checked = 0, terminated = 0, disposed = 0;
    bool throw_acquire = false, throw_pid = false, throw_term = false, throw_dispose = false;
    std::thread::id acquire_thread{}, pid_thread{}, dispose_thread{};
};
struct Calls : TerminalNativeCalls {
    std::shared_ptr<State> s;
    explicit Calls(std::shared_ptr<State> v) : s(std::move(v)) {}
    bool acquisition_admitted() const noexcept override { return s->admitted.load(); }
    bool termination_admitted() const noexcept override { return s->term_admitted.load(); }
    int acquire(int pid, std::uint32_t* out) override {
        require(pid == 123 && *out == 0); ++s->a; s->acquire_thread = std::this_thread::get_id();
        s->acquisition.enter(); *out = s->returned_name;
        if (s->throw_acquire) throw std::runtime_error("injected");
        return s->acquire_code;
    }
    int pid(std::uint32_t name, int* out) override {
        require(name == 42 && *out == 0); ++s->c; s->checked = name;
        s->pid_thread = std::this_thread::get_id(); s->corroboration.enter(); *out = s->returned_pid;
        if (s->throw_pid) throw std::runtime_error("injected");
        return s->pid_code;
    }
    int terminate(std::uint32_t name) override {
        require(name == 42); ++s->t; s->terminated = name; s->termination.enter();
        if (s->throw_term) throw std::runtime_error("injected");
        return s->term_code;
    }
    int deallocate(std::uint32_t name) override {
        require(name == 42); ++s->d; s->disposed = name; s->dispose_thread = std::this_thread::get_id();
        if (s->throw_dispose) throw std::runtime_error("injected");
        return s->dispose_code;
    }
};
struct Wait : TerminalChildWait {
    int count = 0;
    bool authority_intact(const OriginalChildIdentity&) const noexcept override { return true; }
    TerminalWaitResult exact_nonblocking(int pid) override {
        require(pid == 123); ++count; return {Completion::Returned, 123, 0, 0};
    }
};
OriginalChildIdentity child() {
    OriginalChildIdentity c; c.pid = 123; c.birth = 456; c.episode = 789;
    c.launch_sha256[0] = 1; c.direct_child = c.exclusive_unreaped = c.owned_disposable = true; return c;
}
// Injected association/A01 premises, not an authenticated host interval.
TerminalInterval interval() { return {789, 456, 999, true, true}; }
struct Harness {
    std::shared_ptr<State> s = std::make_shared<State>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    Wait wait;
    RetainedTerminalOperations* adapter = nullptr; // Boundary tests only; no exported task name.
    TerminalSessionOwner owner;
    std::unique_ptr<TerminalApi> api() {
        auto p = std::make_unique<RetainedTerminalOperations>(std::make_unique<Calls>(s), child());
        adapter = p.get(); return p;
    }
    Harness() : owner(api(), clock, child(), wait, 100) {}
    TerminalOwnerSnapshot snap() { TerminalOwnerSnapshot v; require(owner.inspect(v) == Result::Accepted); return v; }
    void join_acq() {
        auto end = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (!snap().acquisition_done) { require(std::chrono::steady_clock::now() < end); std::this_thread::yield(); }
        require(owner.join_acquisition() == Result::Accepted);
    }
    void acquired() { require(owner.start_acquisition() == Result::Accepted); join_acq(); }
    void bound() { acquired(); require(owner.accept_interval(interval()) == Result::Accepted); }
    void commit() { require(owner.commit_terminal_disposition() == Result::Accepted); }
    void join_term() {
        auto end = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (snap().termination != TerminalAttempt::Accounted) {
            require(std::chrono::steady_clock::now() < end); std::this_thread::yield();
        }
        require(owner.join_termination() == Result::Accepted);
    }
    void ceased() {
        require(owner.wait_exact() == Result::Accepted);
        require(owner.record_execution_cessation({interval(), true}) == Result::Accepted);
    }
    void dispose() { owner.retire_capture(); require(owner.dispose_task() == Result::Accepted && owner.safe_to_destroy()); }
};
int main() {
    auto test = [](const char* name, auto action) { action(); std::printf("{\"case\":\"%s\",\"result\":\"PASS\"}\n", name); };
    test("retained_contribution_passes_to_joined_owner_not_released", [] {
        Harness h; h.acquired(); auto v = h.snap();
        require(v.transferred && v.corroborated && v.reference == Reference::Owned && h.s->d == 0);
        require(h.s->a == 1 && h.s->c == 1 && h.s->checked == 42);
        require(h.s->acquire_thread == h.s->pid_thread && h.s->acquire_thread != std::this_thread::get_id());
        require(v.acquired.name == 0 && !v.AE_allowed && !h.owner.safe_to_destroy());
        h.owner.retire_capture(); h.dispose();
        require(h.s->d == 1 && h.s->disposed == 42 && h.s->dispose_thread == std::this_thread::get_id());
    });
    test("pending_raw_acquisition_excludes_wait_and_cleanup", [] {
        Harness h; h.s->acquisition.block = true; h.owner.start_acquisition(); h.s->acquisition.wait();
        require(h.owner.dispose_task() == Result::Refused && h.owner.wait_exact() == Result::Refused);
        require(h.adapter->dispose(42).completion == Completion::Unavailable && h.s->d == 0);
        h.s->acquisition.open(); h.join_acq(); h.dispose();
    });
    test("pending_raw_pid_excludes_wait_and_cleanup", [] {
        Harness h; h.s->corroboration.block = true; h.owner.start_acquisition(); h.s->corroboration.wait();
        require(h.owner.wait_exact() == Result::Refused && h.adapter->dispose(42).completion == Completion::Unavailable);
        h.s->corroboration.open(); h.join_acq(); h.dispose(); require(h.wait.count == 0);
    });
    test("pending_raw_termination_reap_then_actual_join_before_release", [] {
        Harness h; h.bound(); h.commit(); h.owner.record_mutation(); h.s->termination.block = true;
        require(h.owner.reserve_termination() == Result::Accepted); h.s->termination.wait();
        h.ceased(); require(h.snap().termination == TerminalAttempt::Pending && h.s->d == 0);
        require(h.owner.dispose_task() == Result::Refused && h.owner.join_termination() == Result::Busy);
        require(h.adapter->dispose(42).completion == Completion::Unavailable);
        h.s->termination.open(); h.join_term(); h.dispose(); require(h.s->t == 1 && h.s->d == 1);
    });
    test("late_known_acquisition_cleanup_only_no_pid_call", [] {
        Harness h; h.s->acquisition.block = true; h.owner.start_acquisition(); h.s->acquisition.wait();
        h.clock->now = 101; h.s->acquisition.open(); h.join_acq();
        require(h.s->c == 0 && !h.snap().corroborated); h.dispose(); require(h.s->d == 1);
    });
    test("pid_mismatch_cleans_known_contribution_without_control", [] {
        Harness h; h.s->returned_pid = 124; h.acquired(); h.commit();
        require(!h.snap().corroborated && h.owner.reserve_termination() == Result::Refused);
        h.dispose(); require(h.s->t == 0 && h.s->d == 1);
    });
    test("pid_exception_keeps_known_cleanup_contribution", [] {
        Harness h; h.s->throw_pid = true; h.acquired();
        require(!h.snap().corroborated && h.snap().reference == Reference::Owned); h.dispose();
    });
    test("error_zero_output_is_absent_without_disposal", [] {
        Harness h; h.s->acquire_code = 5; h.s->returned_name = 0; h.acquired();
        require(h.snap().reference == Reference::Absent && h.s->c == 0 && h.s->d == 0 && h.owner.safe_to_destroy());
    });
    // Fabricated names only. UNKNOWN mock records may die here; native records
    // must remain durably owned. These cases do not demonstrate that driver.
    test("anomalous_outputs_never_guess_owned_reference", [] {
        for (int which = 0; which != 4; ++which) {
            Harness h;
            if (which == 0) h.s->acquire_code = 5;
            if (which == 1) h.s->returned_name = 0;
            if (which == 2) h.s->returned_name = UINT32_MAX;
            if (which == 3) h.s->throw_acquire = true;
            h.acquired(); require(h.snap().reference == Reference::Unknown && h.s->c == 0 && h.s->d == 0);
            require(h.owner.dispose_task() == Result::Refused && !h.owner.safe_to_destroy());
        }
    });
    test("disposal_error_or_throw_reserved_once_no_retry", [] {
        for (int which = 0; which != 2; ++which) {
            Harness h; h.s->dispose_code = 5; h.s->throw_dispose = which; h.acquired(); h.owner.retire_capture();
            require(h.owner.dispose_task() == Result::Unknown && h.snap().reference == Reference::Unknown);
            require(h.owner.dispose_task() == Result::Refused && h.s->d == 1 && !h.owner.safe_to_destroy());
        }
    });
    test("termination_error_or_throw_not_death_and_not_replayed", [] {
        for (int which = 0; which != 2; ++which) {
            Harness h; h.s->term_code = 5; h.s->throw_term = which; h.bound(); h.commit();
            require(h.owner.reserve_termination() == Result::Accepted); h.join_term();
            require(!h.snap().child_reaped && !h.snap().target_execution_ceased && h.s->d == 0);
            require(h.owner.reserve_termination() == Result::Refused && h.owner.dispose_task() == Result::Refused);
            h.ceased(); h.dispose(); require(h.s->t == 1);
        }
    });
    test("post_binding_expiry_keeps_terminal_duties", [] {
        Harness h; h.bound(); h.commit(); h.owner.record_mutation(); h.clock->now = 101;
        require(h.owner.reserve_termination() == Result::Accepted); h.join_term(); h.ceased(); h.dispose();
    });
    test("admission_revocation_does_not_prevent_local_cleanup", [] {
        Harness h; h.acquired(); h.s->admitted = h.s->term_admitted = false; h.dispose(); require(h.s->d == 1);
    });
    test("wrong_actor_or_name_has_no_raw_effect", [] {
        Harness h;
        require(h.adapter->acquire(123).operation.completion == Completion::Unavailable);
        std::thread wrong([&] { require(h.adapter->acquire(124).operation.completion == Completion::Unavailable); }); wrong.join();
        h.acquired(); require(h.adapter->corroborate(42).completion == Completion::Unavailable);
        require(h.adapter->terminate(42).completion == Completion::Unavailable);
        require(h.adapter->dispose(41).completion == Completion::Unavailable);
        std::thread cleanup([&] { require(h.adapter->dispose(42).completion == Completion::Unavailable); }); cleanup.join();
        require(h.s->a == 1 && h.s->c == 1 && h.s->t == 0 && h.s->d == 0); h.dispose();
    });
    test("one_shot_acquire_and_corroboration_on_same_worker", [] {
        auto s = std::make_shared<State>(); RetainedTerminalOperations adapter(std::make_unique<Calls>(s), child());
        std::thread worker([&] {
            require(adapter.acquire(123).contribution == Reference::Owned);
            require(adapter.acquire(123).operation.completion == Completion::Unavailable);
            require(adapter.corroborate(41).completion == Completion::Unavailable);
            require(adapter.corroborate(42).completion == Completion::Returned);
            require(adapter.corroborate(42).completion == Completion::Unavailable);
        }); worker.join();
        require(adapter.dispose(42).completion == Completion::Returned);
        require(adapter.dispose(42).completion == Completion::Unavailable && s->a == 1 && s->c == 1 && s->d == 1);
    });
    test("unadmitted_raw_acquisition_never_called", [] {
        Harness h; h.s->admitted = false; h.acquired();
        require(h.owner.safe_to_destroy() && h.s->a == 0 && h.s->c == 0 && h.s->d == 0);
    });
    test("invalid_binding_has_no_raw_call", [] {
        auto s = std::make_shared<State>(); auto c = child(); c.launch_sha256.fill(0);
        RetainedTerminalOperations adapter(std::make_unique<Calls>(s), c);
        std::thread worker([&] { require(adapter.acquire(123).operation.completion == Completion::Unavailable); }); worker.join();
        require(!adapter.acquisition_admitted() && s->a == 0);
    });
    test("private_prepared_native_provider_remains_inert", [] {
        auto clock = std::make_shared<TestClock>(); Wait wait;
        auto api = make_prepared_retained_terminal_api(child());
        require(!api->acquisition_admitted() && !api->termination_admitted());
        TerminalSessionOwner owner(std::move(api), clock, child(), wait, 100);
        require(owner.start_acquisition() == Result::Accepted);
        TerminalOwnerSnapshot v; auto end = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        do { require(owner.inspect(v) == Result::Accepted); require(std::chrono::steady_clock::now() < end); }
        while (!v.acquisition_done);
        require(owner.join_acquisition() == Result::Accepted && owner.safe_to_destroy() && !v.AE_allowed && wait.count == 0);
    });
}
