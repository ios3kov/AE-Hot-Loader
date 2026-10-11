#include "../experiments/ordinary_discovery/NativeTaskControl.hpp"
#include <functional>
#include <iostream>
#include <stdexcept>
#include <type_traits>

using namespace aehl::task_control;
static_assert(!std::is_copy_constructible_v<Supervisor>);
static_assert(!std::is_move_constructible_v<Supervisor>);

static void require(bool condition) {
    if (!condition) throw std::runtime_error("contract assertion failed");
}
struct FakeClock final : Clock {
    std::uint64_t now = 1;
    std::uint64_t ticks() noexcept override { return now; }
};
struct FakeOperations final : Operations {
    bool allowed = true;
    int acquire_calls = 0, corroborate_calls = 0, terminate_calls = 0, dispose_calls = 0;
    int acquired_pid = 0;
    std::uint32_t terminated_name = 0, disposed_name = 0;
    OperationResult acquisition{Completion::Returned, 0, 42, 0};
    OperationResult corroboration{Completion::Returned, 0, 0, 101};
    OperationResult termination{Completion::Returned, 0, 0, 0};
    OperationResult disposal{Completion::Returned, 0, 0, 0};
    std::function<void()> on_acquire, on_corroborate, on_terminate, on_dispose;
    bool admitted() const noexcept override { return allowed; }
    OperationResult acquire(int pid) override {
        ++acquire_calls; acquired_pid = pid;
        if (on_acquire) on_acquire();
        return acquisition;
    }
    OperationResult corroborate(std::uint32_t) override {
        ++corroborate_calls;
        if (on_corroborate) on_corroborate();
        return corroboration;
    }
    OperationResult terminate(std::uint32_t name) override {
        ++terminate_calls; terminated_name = name;
        if (on_terminate) on_terminate();
        return termination;
    }
    OperationResult dispose(std::uint32_t name) override {
        ++dispose_calls; disposed_name = name;
        if (on_dispose) on_dispose();
        return disposal;
    }
};
static ChildBinding binding() {
    ChildBinding b;
    b.pid = 101; b.birth = 7; b.episode = 9; b.image_sha256[0] = 1;
    b.direct_child = b.exclusive_unreaped = b.image_continuous = b.owned_disposable = true;
    return b;
}
struct Harness {
    FakeOperations ops;
    FakeClock clock;
    Supervisor supervisor{ops, clock, binding(), 100};
};
static void run(const char* name, const std::function<void()>& test) {
    test();
    std::cout << "{\"scope\":\"OFFLINE_INJECTED_OPERATIONS\",\"test\":\""
              << name << "\",\"result\":\"PASS\"}\n";
}

int main() {
    try {
        run("native_adapter_refuses_all_four_calls", [] {
            NativeMachOperations ops;
            require(!ops.admitted());
            // These methods must return before reaching any Mach operation.
            require(ops.acquire(101).completion == Completion::Unavailable);
            require(ops.corroborate(42).completion == Completion::Unavailable);
            require(ops.terminate(42).completion == Completion::Unavailable);
            require(ops.dispose(42).completion == Completion::Unavailable);
            FakeClock clock;
            Supervisor s(ops, clock, binding(), 100);
            require(s.acquire() == Result::NotAdmitted && s.receipt_count() == 0);
        });
        run("missing_child_premises_refuse_before_effect", [] {
            for (int premise = 0; premise < 8; ++premise) {
                FakeOperations ops; FakeClock clock; auto b = binding();
                switch (premise) {
                    case 0: b.pid = 0; break;
                    case 1: b.birth = 0; break;
                    case 2: b.episode = 0; break;
                    case 3: b.image_sha256.fill(0); break;
                    case 4: b.direct_child = false; break;
                    case 5: b.exclusive_unreaped = false; break;
                    case 6: b.image_continuous = false; break;
                    case 7: b.owned_disposable = false; break;
                }
                Supervisor s(ops, clock, b, 100);
                require(s.acquire() == Result::Refused && ops.acquire_calls == 0);
                require(s.snapshot().wait_authority == WaitAuthority::Unknown);
            }
        });
        run("one_acquisition_and_no_post_attach_reacquisition", [] {
            Harness h;
            require(h.supervisor.begin_attach() == Result::Refused);
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.ops.acquired_pid == 101 && h.ops.acquire_calls == 1);
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.begin_attach() == Result::Accepted);
            require(h.supervisor.acquire() == Result::Refused && h.ops.acquire_calls == 1);
        });
        run("failed_acquisition_has_no_replay", [] {
            Harness h; h.ops.acquisition = {Completion::Returned, 5, 0, 0};
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.terminate() == Result::Refused);
            require(h.supervisor.dispose() == Result::Refused);
            require(h.ops.acquire_calls == 1 && h.ops.corroborate_calls == 0);
            require(h.supervisor.snapshot().reference == Reference::Absent);
        });
        run("failed_nonnull_output_is_not_presumed_owned", [] {
            Harness h; h.ops.acquisition = {Completion::Returned, 5, 42, 0};
            require(h.supervisor.acquire() == Result::Unknown);
            require(h.supervisor.snapshot().reference == Reference::Unknown);
            require(h.supervisor.dispose() == Result::Refused && h.ops.dispose_calls == 0);
        });
        run("null_and_dead_name_success_outputs_refused", [] {
            for (const auto name : {0U, UINT32_MAX}) {
                Harness h; h.ops.acquisition.name = name;
                require(h.supervisor.acquire() != Result::Accepted);
                require(h.ops.corroborate_calls == 0 && h.ops.terminate_calls == 0);
            }
        });
        run("ambiguous_acquisition_is_never_replayed", [] {
            Harness h; h.ops.on_acquire = [] { throw std::runtime_error("after effect"); };
            require(h.supervisor.acquire() == Result::Unknown);
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.snapshot().reference == Reference::Unknown);
            require(!h.supervisor.receipts()[0].returned && h.ops.acquire_calls == 1);
        });
        run("wrong_pid_keeps_only_local_reference_disposal", [] {
            Harness h; h.ops.corroboration.pid = 202;
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.terminate() == Result::Refused);
            require(h.supervisor.dispose() == Result::Accepted && h.ops.disposed_name == 42);
            require(h.ops.terminate_calls == 0);
        });
        run("ambiguous_corroboration_preserves_disposal_obligation", [] {
            Harness h; h.ops.on_corroborate = [] { throw std::runtime_error("uncertain"); };
            require(h.supervisor.acquire() == Result::Unknown);
            require(h.supervisor.snapshot().reference == Reference::Owned);
            require(h.supervisor.dispose() == Result::Accepted);
        });
        run("scope_loss_during_acquisition_stops_later_query", [] {
            Harness h; h.ops.on_acquire = [&] { require(h.supervisor.invalidate_scope() == Result::Accepted); };
            require(h.supervisor.acquire() == Result::Refused);
            require(h.ops.corroborate_calls == 0 && h.ops.terminate_calls == 0);
            require(h.supervisor.dispose() == Result::Accepted);
        });
        run("scope_loss_during_corroboration_cannot_bind", [] {
            Harness h; h.ops.on_corroborate = [&] { h.supervisor.invalidate_scope(); };
            require(h.supervisor.acquire() == Result::Refused);
            require(h.supervisor.begin_attach() == Result::Refused);
            require(h.supervisor.terminate() == Result::Refused);
        });
        run("admission_loss_during_acquisition_stops_later_query", [] {
            Harness h; h.ops.on_acquire = [&] { h.ops.allowed = false; };
            require(h.supervisor.acquire() == Result::NotAdmitted);
            require(h.ops.corroborate_calls == 0 && h.ops.terminate_calls == 0);
            require(h.supervisor.snapshot().capability == Capability::Retired);
            require(h.supervisor.snapshot().reference == Reference::Owned);
        });
        run("reentrant_effect_is_refused_before_second_call", [] {
            Harness h; Result nested = Result::Accepted;
            h.ops.on_acquire = [&] { nested = h.supervisor.acquire(); };
            require(h.supervisor.acquire() == Result::Accepted);
            require(nested == Result::Busy && h.ops.acquire_calls == 1);
        });
        run("different_thread_cannot_acquire_or_invalidate", [] {
            Harness h; Result a = Result::Accepted, b = Result::Accepted;
            std::thread other([&] { a = h.supervisor.acquire(); b = h.supervisor.invalidate_scope(); });
            other.join();
            require(a == Result::WrongThread && b == Result::WrongThread);
            require(h.ops.acquire_calls == 0 && h.supervisor.snapshot().scope_intact);
        });
        run("attach_loses_wait_authority_without_losing_task_reference", [] {
            Harness h;
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.begin_attach() == Result::Accepted);
            require(h.supervisor.snapshot().wait_authority == WaitAuthority::Unknown);
            require(h.supervisor.snapshot().reference == Reference::Owned);
            require(h.supervisor.terminate() == Result::Accepted && h.ops.terminated_name == 42);
            require(h.supervisor.snapshot().wait_authority == WaitAuthority::Unknown);
            require(h.supervisor.snapshot().reference == Reference::Owned);
        });
        run("termination_error_never_retries_or_falls_back_to_pid", [] {
            Harness h; h.ops.termination.code = 5;
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.terminate() == Result::Refused);
            require(h.supervisor.terminate() == Result::Refused && h.ops.terminate_calls == 1);
            require(h.supervisor.acquire() == Result::Refused && h.ops.acquire_calls == 1);
            require(h.supervisor.dispose() == Result::Accepted);
        });
        run("ambiguous_termination_never_retries", [] {
            Harness h; h.ops.on_terminate = [] { throw std::runtime_error("after effect"); };
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.terminate() == Result::Unknown);
            require(h.supervisor.terminate() == Result::Refused && h.ops.terminate_calls == 1);
            require(h.supervisor.dispose() == Result::Accepted);
        });
        run("foreign_scope_refuses_termination_but_can_drop_own_reference", [] {
            Harness h;
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.invalidate_scope() == Result::Accepted);
            require(h.supervisor.terminate() == Result::Refused && h.ops.terminate_calls == 0);
            require(h.supervisor.dispose() == Result::Accepted);
        });
        run("normal_reference_retirement_does_not_terminate", [] {
            Harness h;
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.dispose() == Result::Accepted);
            require(h.supervisor.snapshot().reference == Reference::Released);
            require(h.ops.terminate_calls == 0);
            require(h.supervisor.terminate() == Result::Refused);
            require(h.supervisor.dispose() == Result::Refused && h.ops.dispose_calls == 1);
        });
        run("disposal_error_leaves_unknown_and_no_stale_name_retry", [] {
            Harness h; h.ops.disposal.code = 5;
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.dispose() == Result::Unknown);
            require(h.supervisor.snapshot().reference == Reference::Unknown);
            require(h.supervisor.dispose() == Result::Refused && h.ops.dispose_calls == 1);
            require(h.supervisor.terminate() == Result::Refused);
        });
        run("reentry_during_disposal_cannot_use_retired_name", [] {
            Harness h; Result nested = Result::Accepted;
            h.ops.on_dispose = [&] { nested = h.supervisor.terminate(); };
            require(h.supervisor.acquire() == Result::Accepted);
            require(h.supervisor.dispose() == Result::Accepted);
            require(nested == Result::Busy && h.ops.terminate_calls == 0);
        });
        run("deadline_equal_or_clock_rollback_refuses_new_effects", [] {
            Harness h; h.clock.now = 100;
            require(h.supervisor.acquire() == Result::Expired && h.ops.acquire_calls == 0);
            Harness k; k.clock.now = 10;
            require(k.supervisor.acquire() == Result::Accepted);
            k.clock.now = 9;
            require(k.supervisor.terminate() == Result::Expired && k.ops.terminate_calls == 0);
        });
        run("expiry_during_acquisition_prevents_corroboration", [] {
            Harness h; h.ops.on_acquire = [&] { h.clock.now = 100; };
            require(h.supervisor.acquire() == Result::Expired && h.ops.corroborate_calls == 0);
            require(h.supervisor.snapshot().reference == Reference::Owned);
        });
        run("expiry_during_corroboration_prevents_binding", [] {
            Harness h; h.ops.on_corroborate = [&] { h.clock.now = 100; };
            require(h.supervisor.acquire() == Result::Expired);
            require(h.supervisor.begin_attach() == Result::Expired);
            require(h.supervisor.snapshot().reference == Reference::Owned);
        });
        run("expired_deadline_cannot_be_renewed_by_clock_reset", [] {
            Harness h;
            require(h.supervisor.acquire() == Result::Accepted);
            h.clock.now = 100;
            require(h.supervisor.dispose() == Result::Expired);
            h.clock.now = 50;
            require(h.supervisor.dispose() == Result::Expired && h.ops.dispose_calls == 0);
            require(h.supervisor.snapshot().reference == Reference::Owned);
        });
        run("destructor_never_replays_unknown_disposal", [] {
            FakeOperations ops; FakeClock clock;
            {
                Supervisor s(ops, clock, binding(), 100);
                require(s.acquire() == Result::Accepted);
                ops.on_dispose = [] { throw std::runtime_error("after effect"); };
                require(s.dispose() == Result::Unknown);
            }
            require(ops.dispose_calls == 1 && ops.terminate_calls == 0);
        });
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
