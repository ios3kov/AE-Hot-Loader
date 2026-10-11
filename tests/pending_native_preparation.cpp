#include "../experiments/ordinary_discovery/PendingNativeOperations.hpp"
#include "../experiments/ordinary_discovery/ContinuousDeadline.hpp"
#include "../experiments/ordinary_discovery/PendingStateJournal.hpp"
#include <atomic>
#include <chrono>
#include <functional>
#include <iostream>
#include <stdexcept>
#include <string>
#include <type_traits>
using namespace aehl::task_control;
static void require(bool value) { if (!value) throw std::runtime_error("contract assertion failed"); }
static_assert(!std::is_copy_constructible_v<PendingNativeOperations>);
static_assert(!std::is_move_constructible_v<PendingNativeOperations>);
static ChildBinding binding() {
    ChildBinding b; b.pid = 101; b.birth = 7; b.episode = 9; b.image_sha256[0] = 1;
    b.direct_child = b.exclusive_unreaped = b.image_continuous = b.owned_disposable = true; return b;
}
struct FakeState {
    std::atomic<bool> allowed{true};
    std::atomic<int> acquired{0}, checked{0}, disposed{0};
    std::mutex mutex; std::condition_variable changed;
    bool block = false, released = false, throw_acquire = false, throw_dispose = false;
    int code = 0, dispose_code = 0;
    std::uint32_t name = 42, disposed_name = 0;
    bool initialized = false;
    std::function<void()> in_check;
    void release() { std::lock_guard<std::mutex> l(mutex); released = true; changed.notify_all(); }
    void await() {
        std::unique_lock<std::mutex> l(mutex);
        require(changed.wait_for(l, std::chrono::seconds(5), [&]{ return acquired.load() == 1; }));
    }
};
struct FakeApi final : AcquisitionApi {
    explicit FakeApi(std::shared_ptr<FakeState> s) : s(std::move(s)) {}
    std::shared_ptr<FakeState> s;
    bool acquisition_admitted() const noexcept override { return s->allowed.load(); }
    int acquire(int pid, std::uint32_t* output) override {
        std::unique_lock<std::mutex> l(s->mutex);
        require(pid == 101); s->initialized = *output == 0; ++s->acquired; s->changed.notify_all();
        s->changed.wait(l, [&]{ return !s->block || s->released; });
        *output = s->name;
        if (s->throw_acquire) throw std::runtime_error("ambiguous acquisition");
        return s->code;
    }
    int pid(std::uint32_t name, int* output) override {
        require(name == 42 && *output == 0); ++s->checked;
        if (s->in_check) s->in_check();
        *output = 101; return 0;
    }
    int deallocate(std::uint32_t name) override {
        ++s->disposed; s->disposed_name = name;
        if (s->throw_dispose) throw std::runtime_error("ambiguous disposal");
        return s->dispose_code;
    }
};
struct TestClock final : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct Harness {
    std::shared_ptr<FakeState> state = std::make_shared<FakeState>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    PendingAcquisition owner;
    Harness() : owner(std::make_unique<PendingNativeOperations>(std::make_unique<FakeApi>(state), binding()), clock, binding(), 100) {}
    AcquisitionSnapshot snapshot() { AcquisitionSnapshot s; require(owner.inspect(s) == Result::Accepted); return s; }
    AcquisitionSnapshot join() {
        const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(5);
        while (!snapshot().result_accounted) { require(std::chrono::steady_clock::now() < limit); std::this_thread::yield(); }
        require(owner.join_accounted() == Result::Accepted); return snapshot();
    }
    ~Harness() { state->release(); owner.close(); auto s = snapshot(); if (!s.joined && s.phase != AcquisitionPhase::Fresh) join(); }
};
static void run(const char* name, const std::function<void()>& test) {
    test(); std::cout << "{\"test\":\"" << name << "\",\"result\":\"PASS\",\"native_acquisition\":\"NOT_RUN\"}\n";
}
int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "--vectors") {
        std::uint64_t now, duration; std::uint32_t numer, denom;
        while (std::cin >> now >> duration >> numer >> denom) {
            std::uint64_t value = 777;
            const bool ok = deadline_from_ns(now, duration, numer, denom, value);
            std::cout << "{\"ok\":" << (ok ? "true" : "false") << ",\"deadline\":" << value << "}\n";
        }
        return std::cin.eof() ? 0 : 64;
    }
    if (argc != 2) return 64;
    const std::string folder = argv[1];
    try {
        run("actual_provider_is_inert_and_cannot_dispose_arbitrary_name", [] {
            auto op = make_prepared_native_operations(binding()); require(!op->admitted());
            require(op->acquire(101).completion == Completion::Unavailable);
            require(op->corroborate(42).completion == Completion::Unavailable);
            require(op->dispose(42).completion == Completion::Unavailable);
            require(op->terminate(42).completion == Completion::Unavailable);
        });
        run("own_cleanup_survives_lost_acquisition_admission_once", [] {
            auto s = std::make_shared<FakeState>(); PendingNativeOperations op(std::make_unique<FakeApi>(s), binding());
            require(op.acquire(101).name == 42 && s->initialized); s->allowed = false;
            require(!op.admitted() && op.corroborate(42).completion == Completion::Unavailable);
            require(op.dispose(42).code == 0 && s->disposed == 1 && s->disposed_name == 42);
            require(op.dispose(42).completion == Completion::Unavailable && s->disposed == 1 && s->checked == 0);
        });
        run("wrong_name_and_wrong_worker_have_no_effect", [] {
            auto s = std::make_shared<FakeState>(); PendingNativeOperations op(std::make_unique<FakeApi>(s), binding()); op.acquire(101);
            require(op.dispose(43).completion == Completion::Unavailable);
            std::thread other([&]{ require(op.dispose(42).completion == Completion::Unavailable); require(op.corroborate(42).completion == Completion::Unavailable); }); other.join();
            require(s->disposed == 0 && s->checked == 0); require(op.dispose(42).code == 0);
        });
        run("PID_mismatch_invalid_binding_and_call_replay_refuse", [] {
            auto s = std::make_shared<FakeState>(); PendingNativeOperations op(std::make_unique<FakeApi>(s), binding());
            require(op.acquire(102).completion == Completion::Unavailable && s->acquired == 0);
            require(op.acquire(101).code == 0); require(op.acquire(101).completion == Completion::Unavailable);
            require(op.corroborate(42).pid == 101 && op.corroborate(42).completion == Completion::Unavailable);
            require(op.terminate(42).completion == Completion::Unavailable); op.dispose(42);
            auto invalid = binding(); invalid.birth = 0; PendingNativeOperations absent(std::make_unique<FakeApi>(s), invalid);
            require(!absent.admitted() && absent.acquire(101).completion == Completion::Unavailable && s->acquired == 1);
        });
        run("nonnull_error_output_never_becomes_owned_cleanup", [] {
            auto s = std::make_shared<FakeState>(); s->code = 5; PendingNativeOperations op(std::make_unique<FakeApi>(s), binding());
            const auto r = op.acquire(101); require(r.code == 5 && r.name == 42);
            require(op.dispose(42).completion == Completion::Unavailable && s->disposed == 0);
        });
        run("raw_no_right_error_is_absent_and_never_disposed", [] {
            Harness h; h.state->code = 5; h.state->name = 0; h.owner.start();
            const auto s = h.join();
            require(s.reference == Reference::Absent && s.final_reap_prerequisite &&
                    s.receipt_count == 1 && s.receipts[0].outcome.code == 5 &&
                    s.receipts[0].outcome.name == 0 && h.state->checked == 0 && h.state->disposed == 0);
        });
        run("dead_name_constant_and_throw_after_output_preserve_unknown", [] {
            for (bool throwing : {false, true}) {
                auto s = std::make_shared<FakeState>(); s->name = throwing ? 42 : UINT32_MAX; s->throw_acquire = throwing;
                PendingNativeOperations op(std::make_unique<FakeApi>(s), binding()); const auto r = op.acquire(101);
                require(r.name == s->name && (!throwing || r.completion == Completion::Ambiguous));
                require(op.dispose(r.name).completion == Completion::Unavailable && s->disposed == 0);
            }
        });
        run("disposal_error_or_ambiguity_has_no_retry", [] {
            for (bool throwing : {false, true}) {
                auto s = std::make_shared<FakeState>(); s->dispose_code = 5; s->throw_dispose = throwing;
                PendingNativeOperations op(std::make_unique<FakeApi>(s), binding()); op.acquire(101);
                const auto r = op.dispose(42); require(throwing ? r.completion == Completion::Ambiguous : r.code == 5);
                require(op.dispose(42).completion == Completion::Unavailable && s->disposed == 1);
            }
        });
        run("nested_cleanup_during_corroboration_refuses", [] {
            auto s = std::make_shared<FakeState>(); PendingNativeOperations op(std::make_unique<FakeApi>(s), binding()); op.acquire(101);
            s->in_check = [&]{ require(op.dispose(42).completion == Completion::Unavailable); };
            require(op.corroborate(42).pid == 101 && s->disposed == 0); require(op.dispose(42).code == 0);
        });
        run("core_late_cleanup_uses_owned_adapter_and_real_journal", [&] {
            Harness h; h.state->block = true;
            PendingStateJournal journal((folder + "/late.jsonl").c_str(), binding(), 100, 1, 1); require(journal.valid());
            require(h.owner.start() == Result::Accepted); h.state->await();
            h.clock->now = 100; auto s = h.snapshot();
            require(s.expired && !s.result_accounted && h.owner.join_accounted() == Result::Busy);
            require(journal.append(s, 100) == JournalResult::Written); h.state->allowed = false;
            h.state->release(); s = h.join(); require(s.reference == Reference::Released && s.final_reap_prerequisite);
            require(h.state->checked == 0 && h.state->disposed == 1 && s.receipt_count == 2);
            require(journal.append(s, 101) == JournalResult::Written);
        });
        run("scope_loss_cleans_local_reference_without_reap_clearance", [] {
            Harness h; h.state->block = true; h.owner.start(); h.state->await(); h.owner.invalidate_scope(); h.state->release();
            const auto s = h.join(); require(s.reference == Reference::Released && !s.final_reap_prerequisite && h.state->disposed == 1);
        });
        run("native_continuous_clock_fixed_deadline_retires_pending_fake_call", [&] {
            auto s = std::make_shared<FakeState>(); s->block = true;
            auto clock = std::make_shared<PendingContinuousClock>();
            std::uint64_t sampled = 0, deadline = 0; mach_timebase_info_data_t tb{};
            require(native_deadline(1000000000, sampled, tb, deadline));
            PendingAcquisition owner(std::make_unique<PendingNativeOperations>(std::make_unique<FakeApi>(s), binding()), clock, binding(), deadline);
            require(owner.start() == Result::Accepted);
            AcquisitionSnapshot state;
            try {
                s->await(); const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(5);
                do { owner.inspect(state); if (state.expired) break; require(std::chrono::steady_clock::now() < limit); std::this_thread::sleep_for(std::chrono::milliseconds(2)); } while (true);
                require(!state.result_accounted && owner.join_accounted() == Result::Busy);
            } catch (...) { s->release(); owner.close(); do { owner.inspect(state); std::this_thread::yield(); } while (!state.result_accounted); owner.join_accounted(); throw; }
            s->release(); do { owner.inspect(state); std::this_thread::yield(); } while (!state.result_accounted);
            owner.join_accounted(); owner.inspect(state); require(state.expired && state.reference == Reference::Released && s->checked == 0);
            PendingStateJournal journal((folder + "/continuous.jsonl").c_str(), binding(), deadline, tb.numer, tb.denom);
            require(journal.append(state, clock->ticks()) == JournalResult::Written);
        });
        run("journal_duplicate_backward_invalid_and_wrong_thread_refuse", [&] {
            const auto path = folder + "/guards.jsonl"; PendingStateJournal journal(path.c_str(), binding(), 100, 1, 1); require(journal.valid());
            AcquisitionSnapshot s; s.revision = 2; require(journal.append(s, 1) == JournalResult::Written);
            require(journal.append(s, 1) == JournalResult::Unchanged); s.revision = 1; require(journal.append(s, 1) == JournalResult::Invalid);
            s.revision = 3; s.receipt_count = 4; require(journal.append(s, 1) == JournalResult::Invalid);
            s.receipt_count = 0; s.joined = true; require(journal.append(s, 1) == JournalResult::Invalid); s.joined = false;
            s.receipt_count = 1; s.receipts[0].outcome.completion = Completion::Returned;
            require(journal.append(s, 1) == JournalResult::Invalid); s.receipt_count = 0;
            std::thread other([&]{ require(journal.append(s, 1) == JournalResult::WrongThread); }); other.join();
            PendingStateJournal existing(path.c_str(), binding(), 100, 1, 1); require(!existing.valid());
            PendingStateJournal invalid(nullptr, binding(), 100, 1, 1); require(!invalid.valid());
            auto no_identity = binding(); no_identity.birth = 0;
            PendingStateJournal missing((folder + "/missing.jsonl").c_str(), no_identity, 100, 1, 1);
            require(!missing.valid());
        });
        run("unknown_reference_journal_never_claims_final_wait_or_closure", [&] {
            Harness h; h.state->throw_dispose = true; h.state->block = true; h.owner.start(); h.state->await(); h.owner.close(); h.state->release();
            auto s = h.join(); require(s.reference == Reference::Unknown && !s.final_reap_prerequisite);
            PendingStateJournal journal((folder + "/unknown.jsonl").c_str(), binding(), 100, 1, 1);
            require(journal.append(s, 2) == JournalResult::Written);
        });
        run("clock_zero_overflow_and_round_up_contract", [] {
            std::uint64_t out = 777; require(deadline_from_ns(100, 100, 125, 3, out) && out == 103);
            out = 777; require(!deadline_from_ns(UINT64_MAX, 1, 1, 1, out) && out == 777);
            require(!deadline_from_ns(1, 0, 1, 1, out) && out == 777);
            require(!deadline_from_ns(1, 1, 0, 1, out) && out == 777);
            require(!deadline_from_ns(1, UINT64_MAX, 1, 2, out) && out == 777);
        });
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
    return 0;
}
