#include "../experiments/ordinary_discovery/PendingAcquisition.hpp"
#include "../experiments/ordinary_discovery/NativeTaskControl.hpp"
#include <atomic>
#include <chrono>
#include <functional>
#include <iostream>
#include <stdexcept>
#include <type_traits>

using namespace aehl::task_control;
static_assert(!std::is_copy_constructible_v<PendingAcquisition>);
static_assert(!std::is_move_constructible_v<PendingAcquisition>);
static void require(bool ok) { if (!ok) throw std::runtime_error("contract assertion failed"); }
struct TestClock final : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct Control {
    std::mutex mutex;
    std::condition_variable changed;
    bool allowed = true, block_acquire = false, block_check = false, block_dispose = false;
    bool released = false, throw_acquire = false, throw_dispose = false;
    int acquired = 0, checked = 0, disposed = 0, terminated = 0;
    int pid = 0;
    std::uint32_t disposed_name = 0;
    std::thread::id worker{};
    bool wrong_operation_thread = false;
    OperationResult acquisition{Completion::Returned, 0, 42, 0};
    OperationResult check{Completion::Returned, 0, 0, 101};
    OperationResult disposal{Completion::Returned, 0, 0, 0};
    std::function<void()> after_acquire;
    void wait_for(int Control::* field) {
        std::unique_lock<std::mutex> lock(mutex);
        require(changed.wait_for(lock, std::chrono::seconds(5), [&] { return this->*field != 0; }));
    }
    void release() {
        std::lock_guard<std::mutex> lock(mutex); released = true; changed.notify_all();
    }
};
struct TestOperations final : Operations {
    explicit TestOperations(std::shared_ptr<Control> c) : c(std::move(c)) {}
    std::shared_ptr<Control> c;
    bool admitted() const noexcept override {
        std::lock_guard<std::mutex> lock(c->mutex); return c->allowed;
    }
    void identify() {
        if (c->worker == std::thread::id{}) c->worker = std::this_thread::get_id();
        c->wrong_operation_thread |= c->worker != std::this_thread::get_id();
    }
    OperationResult acquire(int pid) override {
        std::unique_lock<std::mutex> lock(c->mutex);
        identify(); ++c->acquired; c->pid = pid; c->changed.notify_all();
        c->changed.wait(lock, [&] { return !c->block_acquire || c->released; });
        if (c->throw_acquire) throw std::runtime_error("injected ambiguous acquire");
        if (c->after_acquire) c->after_acquire();
        return c->acquisition;
    }
    OperationResult corroborate(std::uint32_t) override {
        std::unique_lock<std::mutex> lock(c->mutex);
        identify(); ++c->checked; c->changed.notify_all();
        c->changed.wait(lock, [&] { return !c->block_check || c->released; });
        return c->check;
    }
    OperationResult dispose(std::uint32_t name) override {
        std::unique_lock<std::mutex> lock(c->mutex);
        identify(); ++c->disposed; c->disposed_name = name; c->changed.notify_all();
        c->changed.wait(lock, [&] { return !c->block_dispose || c->released; });
        if (c->throw_dispose) throw std::runtime_error("injected ambiguous dispose");
        return c->disposal;
    }
    OperationResult terminate(std::uint32_t) override {
        std::lock_guard<std::mutex> lock(c->mutex); ++c->terminated; return {};
    }
};
static ChildBinding binding() {
    ChildBinding b;
    b.pid = 101; b.birth = 7; b.episode = 9; b.image_sha256[0] = 1;
    b.direct_child = b.exclusive_unreaped = b.image_continuous = b.owned_disposable = true;
    return b;
}
struct Harness {
    std::shared_ptr<Control> c = std::make_shared<Control>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    PendingAcquisition owner;
    explicit Harness(ChildBinding b = binding(), std::uint64_t deadline = 100)
        : owner(std::make_unique<TestOperations>(c), clock, b, deadline) {}
    AcquisitionSnapshot snapshot() {
        AcquisitionSnapshot s; require(owner.inspect(s) == Result::Accepted); return s;
    }
    AcquisitionSnapshot await(const std::function<bool(const AcquisitionSnapshot&)>& predicate) {
        const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(5);
        do {
            auto s = snapshot(); if (predicate(s)) return s;
            std::this_thread::yield();
        } while (std::chrono::steady_clock::now() < limit);
        throw std::runtime_error("owned test scheduling deadline");
    }
    AcquisitionSnapshot join() {
        await([](auto s) { return s.result_accounted; });
        require(owner.join_accounted() == Result::Accepted); return snapshot();
    }
    ~Harness() {
        // Cooperative test teardown only: injected operations always unblock.
        // A real pending Mach operation has no corresponding release hook.
        c->release(); owner.close();
        if (!snapshot().joined && snapshot().phase != AcquisitionPhase::Fresh) join();
    }
};
static void run(const char* name, const std::function<void()>& test) {
    test();
    std::cout << "{\"scope\":\"OFFLINE_BLOCKING_OPERATIONS\",\"test\":\""
              << name << "\",\"result\":\"PASS\"}\n";
}
int main() {
    try {
        run("accepted_right_stays_on_worker_until_explicit_cleanup_and_join", [] {
            Harness h; require(h.owner.start() == Result::Accepted);
            auto s = h.await([](auto s) { return s.phase == AcquisitionPhase::Accepted; });
            require(s.reference == Reference::Owned && !s.final_reap_prerequisite);
            require(h.owner.join_accounted() == Result::Busy);
            require(h.owner.start() == Result::Refused);
            h.owner.close(); s = h.join();
            require(s.reference == Reference::Released && s.final_reap_prerequisite);
            require(h.owner.join_accounted() == Result::Refused);
            std::lock_guard<std::mutex> lock(h.c->mutex);
            require(h.c->acquired == 1 && h.c->checked == 1 && h.c->disposed == 1 &&
                    h.c->disposed_name == 42 && h.c->pid == 101 && h.c->terminated == 0 &&
                    !h.c->wrong_operation_thread && h.c->worker != std::this_thread::get_id());
        });
        run("pending_call_does_not_block_lifecycle_or_allow_reap", [] {
            Harness h; h.c->block_acquire = true; h.owner.start(); h.c->wait_for(&Control::acquired);
            h.clock->now = 100;
            auto s = h.snapshot(); require(s.expired && s.retired && !s.result_accounted);
            require(s.phase == AcquisitionPhase::CallPending && !s.final_reap_prerequisite);
            require(h.owner.join_accounted() == Result::Busy && h.owner.start() == Result::Refused);
            h.clock->now = 1; require(h.snapshot().expired); // expiry is irreversible
            h.c->release(); s = h.join();
            require(s.result == Result::Expired && s.reference == Reference::Released);
            require(h.c->checked == 0 && h.c->disposed == 1 && h.c->acquired == 1);
        });
        run("late_return_without_controller_timeout_is_cleanup_only", [] {
            Harness h; h.c->after_acquire = [&] { h.clock->now = 101; };
            h.owner.start(); auto s = h.join();
            require(s.expired && s.reference == Reference::Released && h.c->checked == 0);
        });
        run("deadline_during_corroboration_never_accepts_result", [] {
            Harness h; h.c->block_check = true; h.owner.start(); h.c->wait_for(&Control::checked);
            h.clock->now = 100; require(h.snapshot().expired);
            h.c->release(); auto s = h.join();
            require(s.result == Result::Expired && s.reference == Reference::Released);
        });
        run("clock_rollback_retires_pending_operation", [] {
            Harness h; h.clock->now = 10; h.c->block_acquire = true;
            h.owner.start(); h.c->wait_for(&Control::acquired); h.clock->now = 9;
            require(h.snapshot().expired); h.c->release();
            require(h.join().reference == Reference::Released && h.c->checked == 0);
        });
        run("expiry_after_acceptance_disposes_without_new_control_call", [] {
            Harness h; h.owner.start(); h.await([](auto s) { return s.phase == AcquisitionPhase::Accepted; });
            h.clock->now = 100; require(h.snapshot().expired);
            require(h.join().reference == Reference::Released && h.c->terminated == 0);
        });
        run("explicit_close_pending_is_not_cancellation", [] {
            Harness h; h.c->block_acquire = true; h.owner.start(); h.c->wait_for(&Control::acquired);
            h.owner.close(); require(!h.snapshot().result_accounted);
            require(h.owner.join_accounted() == Result::Busy);
            h.c->release(); require(h.join().reference == Reference::Released && h.c->checked == 0);
        });
        run("scope_loss_keeps_local_cleanup_but_blocks_reap_premise", [] {
            Harness h; h.c->block_acquire = true; h.owner.start(); h.c->wait_for(&Control::acquired);
            h.owner.invalidate_scope(); h.c->release(); auto s = h.join();
            require(s.reference == Reference::Released && !s.final_reap_prerequisite && h.c->checked == 0);
        });
        run("definite_error_is_raw_error_not_user_cancel", [] {
            Harness h; h.c->acquisition = {Completion::Returned, 5, 0, 0}; h.owner.start();
            auto s = h.join(); require(s.reference == Reference::Absent && s.result == Result::Refused);
            require(s.receipts[0].outcome.code == 5 && h.c->checked == 0 && h.c->disposed == 0);
        });
        run("late_definite_error_without_reference_has_no_disposal", [] {
            Harness h; h.c->acquisition = {Completion::Returned, 5, 0, 0};
            h.c->after_acquire = [&] { h.clock->now = 100; }; h.owner.start(); auto s = h.join();
            require(s.reference == Reference::Absent && s.result == Result::Expired && h.c->disposed == 0);
        });
        run("failed_nonnull_or_dead_name_is_unknown_and_not_disposed", [] {
            for (const auto out : {OperationResult{Completion::Returned, 5, 42, 0},
                                   OperationResult{Completion::Returned, 0, UINT32_MAX, 0}}) {
                Harness h; h.c->acquisition = out; h.owner.start(); auto s = h.join();
                require(s.reference == Reference::Unknown && !s.final_reap_prerequisite);
                require(h.c->disposed == 0 && h.c->checked == 0 && h.owner.start() == Result::Refused);
            }
        });
        run("ambiguous_and_throwing_acquisition_never_replays", [] {
            for (bool throws : {false, true}) {
                Harness h; h.c->throw_acquire = throws;
                h.c->acquisition = {Completion::Ambiguous, 0, 42, 0}; h.owner.start();
                auto s = h.join(); require(s.reference == Reference::Unknown && h.c->acquired == 1);
                require(!s.receipts[0].returned && h.c->checked == 0 && h.c->disposed == 0);
            }
        });
        run("wrong_pid_and_ambiguous_corroboration_release_owned_reference", [] {
            for (const auto out : {OperationResult{Completion::Returned, 0, 0, 202},
                                   OperationResult{Completion::Ambiguous, 0, 0, 101}}) {
                Harness h; h.c->check = out; h.owner.start(); auto s = h.join();
                require(s.result != Result::Accepted && s.reference == Reference::Released);
                require(h.c->disposed == 1);
            }
        });
        run("disposal_error_or_ambiguity_has_no_retry_or_reap_clearance", [] {
            for (int failure = 0; failure < 3; ++failure) {
                Harness h;
                h.c->disposal = {failure == 1 ? Completion::Ambiguous : Completion::Returned, 5, 0, 0};
                h.c->throw_dispose = failure == 2; h.c->check.pid = 202;
                h.owner.start(); auto s = h.join();
                require(s.reference == Reference::Unknown && !s.final_reap_prerequisite && h.c->disposed == 1);
                h.owner.close(); require(h.owner.start() == Result::Refused && h.c->disposed == 1);
            }
        });
        run("pending_disposal_retains_owner_and_keeps_controller_responsive", [] {
            Harness h; h.c->block_dispose = true; h.c->check.pid = 202;
            h.owner.start(); h.c->wait_for(&Control::disposed); h.clock->now = 100;
            auto s = h.snapshot(); require(s.phase == AcquisitionPhase::CleanupPending && !s.result_accounted);
            require(!s.final_reap_prerequisite && h.owner.join_accounted() == Result::Busy);
            h.c->release(); require(h.join().reference == Reference::Released);
        });
        run("admission_loss_cannot_enable_use_of_late_reference", [] {
            Harness h; h.c->block_acquire = true; h.owner.start(); h.c->wait_for(&Control::acquired);
            { std::lock_guard<std::mutex> lock(h.c->mutex); h.c->allowed = false; }
            h.c->release(); auto s = h.join();
            require(s.reference == Reference::Released && h.c->checked == 0 && h.c->disposed == 1);
        });
        run("missing_scope_or_initial_expiry_refuses_before_call", [] {
            for (int missing = 0; missing < 9; ++missing) {
                auto b = binding();
                if (missing == 0) b.pid = 0;
                if (missing == 1) b.birth = 0;
                if (missing == 2) b.episode = 0;
                if (missing == 3) b.image_sha256.fill(0);
                if (missing == 4) b.direct_child = false;
                if (missing == 5) b.exclusive_unreaped = false;
                if (missing == 6) b.image_continuous = false;
                if (missing == 7) b.owned_disposable = false;
                Harness h(b); if (missing == 8) h.clock->now = 100;
                require(h.owner.start() != Result::Accepted && h.c->acquired == 0);
            }
        });
        run("wrong_thread_cannot_start_close_inspect_or_join", [] {
            Harness h; std::thread other([&] {
                AcquisitionSnapshot s;
                require(h.owner.start() == Result::WrongThread);
                require(h.owner.close() == Result::WrongThread);
                require(h.owner.invalidate_scope() == Result::WrongThread);
                require(h.owner.inspect(s) == Result::WrongThread);
                require(h.owner.join_accounted() == Result::WrongThread);
            }); other.join(); require(h.c->acquired == 0);
        });
        run("native_gate_stays_unadmitted_on_worker", [] {
            auto clock = std::make_shared<TestClock>();
            PendingAcquisition owner(std::make_unique<NativeMachOperations>(), clock, binding(), 100);
            require(owner.start() == Result::Accepted);
            AcquisitionSnapshot s;
            const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(5);
            do { owner.inspect(s); std::this_thread::yield(); }
            while (!s.result_accounted && std::chrono::steady_clock::now() < limit);
            require(s.result_accounted && s.result == Result::NotAdmitted && s.receipt_count == 0);
            require(owner.join_accounted() == Result::Accepted);
        });
        run("owner_retains_dependencies_after_caller_releases_them", [] {
            auto clock = std::make_shared<TestClock>();
            auto c = std::make_shared<Control>(); c->block_acquire = true;
            std::weak_ptr<TestClock> weak_clock = clock;
            std::weak_ptr<Control> weak_control = c;
            auto owner = std::make_unique<PendingAcquisition>(
                std::make_unique<TestOperations>(c), clock, binding(), 100);
            clock.reset(); c.reset();
            require(!weak_clock.expired() && !weak_control.expired());
            require(owner->start() == Result::Accepted);
            weak_control.lock()->wait_for(&Control::acquired);
            owner->close(); weak_control.lock()->release();
            AcquisitionSnapshot s;
            const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(5);
            do { owner->inspect(s); std::this_thread::yield(); }
            while (!s.result_accounted && std::chrono::steady_clock::now() < limit);
            require(s.result_accounted && owner->join_accounted() == Result::Accepted);
            owner.reset(); require(weak_clock.expired() && weak_control.expired());
        });
        run("preserved_legacy_core_reproduces_expired_disposal_gap", [] {
            auto c = std::make_shared<Control>(); auto clock = std::make_shared<TestClock>();
            TestOperations ops(c); c->after_acquire = [&] { clock->now = 100; };
            Supervisor core(ops, *clock, binding(), 100);
            require(core.acquire() == Result::Expired && core.snapshot().reference == Reference::Owned);
            require(core.dispose() == Result::Expired && c->disposed == 0);
            // Name 42 is injected, never an actual Mach right.
        });
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
