#include "endpoint_setup_fixture.hpp"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <functional>
#include <stdexcept>
#include <vector>

using namespace aehl::collector;
void require(bool b) { if (!b) throw std::runtime_error("single-envelope criterion failed"); }
struct TestClock : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct Gate {
    std::mutex mutex; std::condition_variable cv;
    bool blocked = false, entered = false, opened = false;
    void enter() {
        std::unique_lock<std::mutex> l(mutex); entered = true; cv.notify_all();
        if (blocked) cv.wait(l, [&] { return opened; });
    }
    void wait() {
        std::unique_lock<std::mutex> l(mutex);
        require(cv.wait_for(l, std::chrono::seconds(10), [&] { return entered; }));
    }
    void open() { std::lock_guard<std::mutex> l(mutex); opened = true; cv.notify_all(); }
};
#pragma pack(push, 4)
struct Wire {
    mach_msg_header_t head;
    mach_msg_body_t body;
    mach_msg_port_descriptor_t thread, task;
    NDR_record_t ndr;
    exception_type_t exception;
    mach_msg_type_number_t count;
    std::int64_t codes[2];
};
#pragma pack(pop)
static_assert(offsetof(Wire, codes) == 68 && sizeof(Wire) == 84);
struct Packet {
    std::array<std::byte, receive_capacity> bytes{};
    ReceiveReturn result{Completion::Returned, MACH_MSG_SUCCESS, 136, true};
};
template<class T> void put(Packet& p, std::size_t offset, T field) {
    require(offset <= p.bytes.size() && sizeof(field) <= p.bytes.size() - offset);
    std::memcpy(p.bytes.data() + offset, &field, sizeof(field));
}
Packet packet(mach_port_t task = 42) {
    Packet p; Wire wire{};
    wire.head.msgh_bits = MACH_MSGH_BITS(MACH_MSG_TYPE_PORT_SEND_ONCE, 0) | MACH_MSGH_BITS_COMPLEX;
    wire.head.msgh_size = sizeof(Wire); wire.head.msgh_remote_port = 77;
    wire.head.msgh_local_port = 60; wire.head.msgh_id = 2405;
    wire.body.msgh_descriptor_count = 2;
    wire.thread.name = 55; wire.thread.disposition = MACH_MSG_TYPE_PORT_SEND; wire.thread.type = MACH_MSG_PORT_DESCRIPTOR;
    wire.task = wire.thread; wire.task.name = task;
    wire.ndr = NDR_record; wire.exception = EXC_BREAKPOINT; wire.count = 2; wire.codes[0] = 1; wire.codes[1] = 2;
    put(p, 0, wire);
    mach_msg_audit_trailer_t trailer{};
    trailer.msgh_trailer_type = MACH_MSG_TRAILER_FORMAT_0; trailer.msgh_trailer_size = sizeof(trailer);
    put(p, sizeof(wire), trailer); return p;
}
struct ReceiveState {
    Gate gate;
    std::atomic<bool> admitted{true}, cleanup{true};
    std::atomic<unsigned> calls{0};
    std::vector<Packet> packets{packet()}; // immutable while receiver runs
    std::uintptr_t first_buffer = 0;
    bool throw_receive = false, throw_cleanup = false;
    unsigned fail_cleanup_at = 0;
    std::vector<std::pair<char, mach_port_t>> effects; // lifecycle thread only after actual receiver join
    std::function<void()> during_cleanup;
};
struct Receiver : ReceiveApi {
    std::shared_ptr<ReceiveState> s;
    explicit Receiver(std::shared_ptr<ReceiveState> p) : s(std::move(p)) {}
    bool receive_admitted() const noexcept override { return s->admitted.load(); }
    bool cleanup_admitted() const noexcept override { return s->cleanup.load(); }
    ReceiveReturn receive(std::byte* buffer, std::size_t capacity, mach_port_t endpoint, mach_msg_timeout_t timeout) override {
        require(capacity == receive_capacity && endpoint == 60 && timeout == 10);
        const auto index = s->calls.fetch_add(1); require(index < s->packets.size());
        if (!s->first_buffer) s->first_buffer = reinterpret_cast<std::uintptr_t>(buffer);
        require(s->first_buffer == reinterpret_cast<std::uintptr_t>(buffer) && s->first_buffer % 16 == 0);
        s->gate.enter(); std::memcpy(buffer, s->packets[index].bytes.data(), capacity);
        if (s->throw_receive) throw std::runtime_error("injected unknown copyout");
        return s->packets[index].result;
    }
    OperationResult effect(char kind, mach_port_t name) {
        s->effects.emplace_back(kind, name);
        if (s->during_cleanup) s->during_cleanup();
        if (s->effects.size() == s->fail_cleanup_at) {
            if (s->throw_cleanup) throw std::runtime_error("injected cleanup ambiguity");
            return {Completion::Returned, 5, 0, 0};
        }
        return {Completion::Returned, 0, 0, 0};
    }
    OperationResult deallocate_one(mach_port_t n) override { return effect('D', n); }
    OperationResult drop_receive_one(mach_port_t n) override { return effect('R', n); }
};
struct TaskState {
    Gate termination; std::atomic<int> acquire{0}, dispose{0}, terminate{0};
};
struct TaskApi : TerminalApi {
    std::shared_ptr<TaskState> s;
    explicit TaskApi(std::shared_ptr<TaskState> p) : s(std::move(p)) {}
    bool acquisition_admitted() const noexcept override { return true; }
    bool termination_admitted() const noexcept override { return true; }
    RetainedAcquireResult acquire(int pid) override { require(pid == 123); ++s->acquire; return {{Completion::Returned, 0, 42, 0}, Reference::Owned}; }
    OperationResult corroborate(std::uint32_t name) override { require(name == 42); return {Completion::Returned, 0, 0, 123}; }
    OperationResult terminate(std::uint32_t name) override {
        require(name == 42); ++s->terminate; s->termination.enter(); return {Completion::Returned, 0, 0, 0};
    }
    OperationResult dispose(std::uint32_t name) override { require(name == 42); ++s->dispose; return {Completion::Returned, 0, 0, 0}; }
};
struct Wait : TerminalChildWait {
    int calls = 0; bool echild = false;
    bool authority_intact(const OriginalChildIdentity&) const noexcept override { return true; }
    TerminalWaitResult exact_nonblocking(int pid) override {
        require(pid == 123); ++calls;
        return echild ? TerminalWaitResult{Completion::Returned, -1, ECHILD, 0} : TerminalWaitResult{Completion::Returned, 123, 0, 0};
    }
};
OriginalChildIdentity child() {
    OriginalChildIdentity c; c.pid = 123; c.birth = 456; c.episode = 789; c.launch_sha256[0] = 1;
    c.direct_child = c.exclusive_unreaped = c.owned_disposable = true; return c;
}
TerminalInterval interval() { return {789, 456, 999, true, true}; } // injected A01 association, no host evidence
EnvelopeClosureScope scope() { return {789, 456, 999, true, true, true}; } // injected sender/queue assertions only
struct Harness {
    std::shared_ptr<ReceiveState> rx = std::make_shared<ReceiveState>();
    std::shared_ptr<TaskState> tx = std::make_shared<TaskState>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    std::shared_ptr<Wait> wait_keep = std::make_shared<Wait>();
    Wait& wait = *wait_keep;
    EndpointSetupSession<TerminalEnvelopeSession>& session;
    Harness() : session(aehl::fixture::prepared<TerminalEnvelopeSession>(wait_keep,
                        std::make_unique<TaskApi>(tx), std::make_unique<Receiver>(rx), clock, child(), ReceiveBudget{100, 10, 3})) {}
    ~Harness() { if (session.safe_to_destroy()) require(session.close()==Result::Accepted); }
    TerminalOwnerSnapshot task() { TerminalOwnerSnapshot v; require(session.inspect_task(v) == Result::Accepted); return v; }
    EnvelopeSnapshot envelope() { EnvelopeSnapshot v; require(session.inspect_envelope(v) == Result::Accepted); return v; }
    template<class Predicate> void until(Predicate ready) {
        auto end = std::chrono::steady_clock::now() + std::chrono::seconds(10);
        while (!ready()) { require(std::chrono::steady_clock::now() < end); std::this_thread::yield(); }
    }
    void bound() {
        require(session.start_acquisition() == Result::Accepted); until([&] { return task().acquisition_done; });
        require(session.join_acquisition() == Result::Accepted);
        require(session.accept_interval(interval()) == Result::Accepted);
        require(session.commit_terminal_disposition() == Result::Accepted);
        require(session.record_mutation() == Result::Accepted);
        aehl::fixture::registered(session);
    }
    void start() { bound(); require(session.start_receiver() == Result::Accepted); }
    void join() { until([&] { return envelope().done; }); require(session.join_receiver() == Result::Accepted); }
    void ceased() { require(session.wait_exact() == Result::Accepted); require(session.record_execution_cessation({interval(), true}) == Result::Accepted); }
    void close() {
        ceased(); require(session.cleanup_collector(scope()) == Result::Accepted);
        require(tx->dispose == 0); require(session.dispose_task() == Result::Accepted && session.safe_to_destroy());
    }
};
int main() {
    auto test = [](const char* name, auto action) { action(); std::printf("{\"case\":\"%s\",\"result\":\"PASS\"}\n", name); };
    test("success_three_imports_join_then_endpoint_then_retained_task", [] {
        Harness h; h.start(); h.join(); auto e = h.envelope();
        require(e.selected_shape && e.structural_eligible && e.contribution_count == 3 && !e.AE_allowed);
        require(h.session.dispose_task() == Result::Refused && h.rx->effects.empty()); h.close();
        require(h.rx->effects == std::vector<std::pair<char,mach_port_t>>{{'D',77},{'D',55},{'D',42},{'R',60},{'D',60}});
        require(h.tx->dispose == 1 && h.rx->calls == 1);
    });
    test("same_names_are_separate_contributions_not_deduplicated", [] {
        Harness h; auto p = packet(55); h.rx->packets = {p}; h.start(); h.join(); h.close();
        require(h.rx->effects[1] == h.rx->effects[2] && h.rx->effects.size() == 5 && h.tx->dispose == 1);
    });
    test("semantic_refusal_preserves_known_resource_ledger", [] {
        Harness h; auto p = packet(); put(p, offsetof(Wire, head)+offsetof(mach_msg_header_t,msgh_id), mach_msg_id_t(2406));
        h.rx->packets = {p}; h.start(); h.join(); require(!h.envelope().selected_shape && h.envelope().contribution_count == 3); h.close();
    });
    test("unexpected_known_voucher_is_accounted_not_silently_dropped", [] {
        Harness h; auto p = packet();
        mach_msg_header_t header{}; std::memcpy(&header,p.bytes.data(),sizeof(header));
        header.msgh_bits = MACH_MSGH_BITS_SET(MACH_MSG_TYPE_PORT_SEND_ONCE, 0, MACH_MSG_TYPE_PORT_SEND, MACH_MSGH_BITS_COMPLEX);
        header.msgh_voucher_port = 88; put(p,0,header);
        h.rx->packets = {p}; h.start(); h.join();
        require(!h.envelope().selected_shape && h.envelope().accounting_complete && h.envelope().contribution_count == 4);
        h.close(); require(h.rx->effects.size() == 6 && h.rx->effects[1].second == 88);
    });
    test("short_declared_or_truncated_audit_keeps_imports_refuses_shape", [] {
        for (int i = 0; i != 2; ++i) {
            Harness h; auto p = packet();
            if (!i) put(p, sizeof(Wire)+offsetof(mach_msg_audit_trailer_t,msgh_trailer_size), mach_msg_trailer_size_t(32));
            else p.result.storage_bound = 100;
            h.rx->packets = {p}; h.start(); h.join(); require(!h.envelope().selected_shape && h.envelope().accounting_complete); h.close();
        }
    });
    test("timeout_and_interruption_retry_only_known_no_message", [] {
        Harness h; auto a = packet(), b = packet(); a.result.raw = MACH_RCV_TIMED_OUT; b.result.raw = MACH_RCV_INTERRUPTED;
        h.rx->packets = {a,b,packet()}; h.start(); h.join(); require(h.envelope().attempts == 3 && h.envelope().contribution_count == 3); h.close();
    });
    test("retry_attempt_budget_ends_without_decoding_stale_bytes", [] {
        Harness h; auto p = packet(); p.result.raw = MACH_RCV_TIMED_OUT; h.rx->packets = {p,p,p};
        h.start(); h.join(); require(h.envelope().retired && h.envelope().contribution_count == 0 && h.rx->calls == 3); h.close();
        require(h.rx->effects.size() == 2);
    });
    test("large_error_is_queued_not_imported", [] {
        Harness h; auto p = packet(); p.result.raw = MACH_RCV_TOO_LARGE; h.rx->packets = {p};
        h.start(); h.join(); require(h.envelope().outcome.kind == ReceiveKind::QueuedUnreceived && h.envelope().contribution_count == 0);
        h.ceased(); auto s = scope(); s.endpoint_queue_and_inflight_disposition_established = false;
        require(h.session.cleanup_collector(s) == Result::Refused && h.rx->effects.empty());
        require(h.session.cleanup_collector(scope()) == Result::Accepted); require(h.session.dispose_task() == Result::Accepted);
    });
    test("header_error_and_invalid_data_do_not_decode_destroyed_numbers", [] {
        for (auto code : {MACH_RCV_HEADER_ERROR | MACH_MSG_IPC_SPACE, MACH_RCV_INVALID_DATA}) {
            Harness h; auto p = packet(); p.result.raw = code; h.rx->packets = {p}; h.start(); h.join();
            require(h.envelope().outcome.kind == ReceiveKind::KernelDestroyed && h.envelope().contribution_count == 0);
            h.close(); require(h.rx->effects.size() == 2);
        }
    });
    test("body_error_preserves_partial_imports_and_shortage_bits", [] {
        for (int missing = 0; missing != 3; ++missing) {
            Harness h; auto p = packet(); p.result.raw = MACH_RCV_BODY_ERROR | MACH_MSG_IPC_KERNEL | MACH_MSG_VM_SPACE;
            if (missing == 1) put(p, offsetof(Wire,thread)+offsetof(mach_msg_port_descriptor_t,name), mach_port_t(MACH_PORT_NULL));
            if (missing == 2) {
                put(p, offsetof(Wire,thread)+offsetof(mach_msg_port_descriptor_t,name), mach_port_t(MACH_PORT_NULL));
                put(p, offsetof(Wire,task)+offsetof(mach_msg_port_descriptor_t,name), mach_port_t(MACH_PORT_NULL));
            }
            h.rx->packets = {p}; h.start(); h.join(); auto e = h.envelope();
            require(e.outcome.kind == ReceiveKind::PartialBody && e.outcome.shortage_bits == (MACH_MSG_IPC_KERNEL | MACH_MSG_VM_SPACE));
            require(e.contribution_count == std::size_t(3-missing) && !e.structural_eligible); h.close();
            require(h.rx->effects.size() == std::size_t(5-missing));
        }
    });
    test("pending_receiver_does_not_block_reap_but_blocks_all_cleanup", [] {
        Harness h; h.rx->gate.blocked = true; h.start(); h.rx->gate.wait(); h.ceased();
        require(h.session.join_receiver() == Result::Busy && h.session.cleanup_collector(scope()) == Result::Refused);
        require(h.session.dispose_task() == Result::Refused && !h.session.safe_to_destroy() && h.rx->effects.empty());
        h.session.retire_capture(); h.rx->gate.open(); h.join(); require(h.envelope().contribution_count == 3 && !h.envelope().structural_eligible);
        require(h.session.cleanup_collector(scope()) == Result::Accepted && h.session.dispose_task() == Result::Accepted);
    });
    test("done_publication_does_not_substitute_for_actual_join", [] {
        Harness h; h.start(); h.until([&] { return h.envelope().done; }); h.ceased();
        require(!h.envelope().joined && h.session.cleanup_collector(scope()) == Result::Refused && h.tx->dispose == 0);
        h.join(); require(h.session.cleanup_collector(scope()) == Result::Accepted && h.session.dispose_task() == Result::Accepted);
    });
    test("expiry_late_receive_preserves_imports_no_deadline_renewal", [] {
        Harness h; h.rx->gate.blocked = true; h.start(); h.rx->gate.wait(); h.clock->now = 101;
        h.rx->gate.open(); h.join(); require(h.envelope().retired && !h.envelope().structural_eligible && h.envelope().contribution_count == 3); h.close();
    });
    test("clock_rollback_retires_late_structural_sample", [] {
        Harness h; h.rx->gate.blocked = true; h.start(); h.rx->gate.wait(); h.clock->now = 0;
        h.rx->gate.open(); h.join(); require(h.envelope().retired && !h.envelope().structural_eligible && h.envelope().contribution_count == 3);
        h.clock->now = 2; h.close();
    });
    test("unstarted_retired_receiver_has_proven_zero_calls_and_closes_endpoint", [] {
        Harness h; h.bound(); h.rx->admitted = false;
        require(h.session.start_receiver() == Result::NotAdmitted);
        require(h.session.retire_capture() == Result::Accepted && h.session.join_receiver() == Result::Accepted);
        require(!h.envelope().started && h.envelope().joined && h.rx->calls == 0);
        h.close(); require(h.rx->effects.size() == 2 && h.tx->dispose == 1);
    });
    test("pending_termination_and_receiver_independent_reap_then_both_joins", [] {
        Harness h; h.rx->gate.blocked = h.tx->termination.blocked = true; h.start(); h.rx->gate.wait();
        require(h.session.reserve_termination() == Result::Accepted); h.tx->termination.wait(); h.ceased();
        h.rx->gate.open(); h.join(); require(h.session.cleanup_collector(scope()) == Result::Refused);
        h.tx->termination.open(); h.until([&] { return h.task().termination == TerminalAttempt::Accounted; });
        require(h.session.join_termination() == Result::Accepted);
        require(h.session.cleanup_collector(scope()) == Result::Accepted && h.session.dispose_task() == Result::Accepted);
    });
    test("cleanup_requires_scope_tuple_sender_and_queue_backup_contract", [] {
        Harness h; h.start(); h.join(); h.ceased();
        for (int i = 0; i != 6; ++i) {
            auto s = scope();
            if (i == 0) ++s.episode; if (i == 1) ++s.birth; if (i == 2) ++s.task_generation;
            if (i == 3) s.imported_resources_attributed_to_target = false;
            if (i == 4) s.endpoint_queue_and_inflight_disposition_established = false;
            if (i == 5) s.endpoint_has_no_backup = false;
            require(h.session.cleanup_collector(s) == Result::Refused && h.rx->effects.empty());
        }
        require(h.session.cleanup_collector(scope()) == Result::Accepted && h.session.dispose_task() == Result::Accepted);
    });
    test("reentrant_cleanup_cannot_repeat_reserved_transaction", [] {
        Harness h; h.start(); h.join(); h.ceased();
        h.rx->during_cleanup = [&] { require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused); };
        require(h.session.cleanup_collector(scope()) == Result::Accepted && h.rx->effects.size() == 5);
        h.rx->during_cleanup = {}; require(h.session.dispose_task() == Result::Accepted);
    });
    test("wrong_lifecycle_thread_has_no_effect", [] {
        Harness h; h.start(); h.join(); h.ceased();
        std::thread foreign([&] {
            EnvelopeSnapshot e; require(h.session.inspect_envelope(e) == Result::WrongThread);
            require(h.session.join_receiver() == Result::WrongThread && h.session.cleanup_collector(scope()) == Result::WrongThread);
            require(h.session.dispose_task() == Result::Refused && !h.session.safe_to_destroy());
        }); foreign.join(); require(h.rx->effects.empty());
        require(h.session.cleanup_collector(scope()) == Result::Accepted && h.session.dispose_task() == Result::Accepted);
    });
    test("private_native_provider_unadmitted_including_cleanup", [] {
        auto api = make_prepared_receive_api(); std::array<std::byte,receive_capacity> data{};
        require(!api->receive_admitted() && !api->cleanup_admitted());
        require(api->receive(data.data(), data.size(), 60, 10).completion == Completion::Unavailable);
        require(api->deallocate_one(42).completion == Completion::Unavailable && api->drop_receive_one(60).completion == Completion::Unavailable);
    });
    // UNKNOWN records below contain ONLY fabricated names. Their destruction is
    // not a native retention witness; a native supervisor must keep them durably.
    test("unsupported_ool_guarded_or_unknown_layout_retains_prefix", [] {
        for (auto type : {MACH_MSG_OOL_DESCRIPTOR, MACH_MSG_OOL_PORTS_DESCRIPTOR, MACH_MSG_GUARDED_PORT_DESCRIPTOR}) {
            Harness h; auto p = packet(); mach_msg_port_descriptor_t d{};
            std::memcpy(&d,p.bytes.data()+offsetof(Wire,task),sizeof(d)); d.type = type; put(p,offsetof(Wire,task),d);
            h.rx->packets = {p}; h.start(); h.join(); h.ceased();
            require(!h.envelope().accounting_complete && h.envelope().contribution_count == 2);
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused && h.rx->effects.empty());
        }
    });
    test("unknown_return_or_exception_never_retries_or_guesses_cleanup", [] {
        for (int i = 0; i != 3; ++i) {
            Harness h; auto p = packet();
            if (!i) p.result.raw = 0x12345678;
            if (i == 1) p.result.raw = MACH_MSG_SUCCESS | MACH_MSG_IPC_SPACE;
            if (i == 2) h.rx->throw_receive = true;
            h.rx->packets = {p}; h.start(); h.join(); h.ceased();
            require(h.envelope().outcome.kind == ReceiveKind::AccountingUnknown && h.rx->calls == 1);
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused && !h.session.safe_to_destroy());
        }
    });
    test("ambiguous_cleanup_freezes_even_coalesced_task_and_endpoint", [] {
        for (int i = 0; i != 2; ++i) {
            Harness h; h.rx->packets = {packet(55)}; h.rx->fail_cleanup_at = 2; h.rx->throw_cleanup = i;
            h.start(); h.join(); h.ceased(); require(h.session.cleanup_collector(scope()) == Result::Unknown);
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused);
            require(h.rx->effects.size() == 2 && h.tx->dispose == 0 && !h.session.safe_to_destroy());
        }
    });
    test("endpoint_disposal_failure_keeps_task_and_is_never_replayed", [] {
        for (unsigned step : {4u,5u}) {
            Harness h; h.rx->fail_cleanup_at = step; h.start(); h.join(); h.ceased();
            require(h.session.cleanup_collector(scope()) == Result::Unknown);
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused);
            require(h.rx->effects.size() == step && h.tx->dispose == 0 && !h.session.safe_to_destroy());
        }
    });
    test("echild_or_interval_loss_cannot_open_collector_cleanup", [] {
        for (int i = 0; i != 2; ++i) {
            Harness h; h.start(); h.join();
            if (!i) { h.wait.echild = true; require(h.session.wait_exact() == Result::Unknown); }
            else { h.ceased(); require(h.session.lose_interval() == Result::Accepted); }
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.session.dispose_task() == Result::Refused && h.rx->effects.empty());
        }
    });
    test("new_receiver_forbidden_after_echild_or_termination_started", [] {
        for (int i = 0; i != 2; ++i) {
            Harness h; h.bound();
            if (!i) { h.wait.echild = true; require(h.session.wait_exact() == Result::Unknown); }
            else {
                require(h.session.reserve_termination() == Result::Accepted);
                h.until([&] { return h.task().termination == TerminalAttempt::Accounted; });
                require(h.session.join_termination() == Result::Accepted);
            }
            require(h.session.start_receiver() == Result::Refused && h.rx->calls == 0 && h.rx->effects.empty());
            require(h.session.dispose_task() == Result::Refused && !h.session.safe_to_destroy());
        }
    });
    test("endpoint_identity_errors_do_not_guess_owned_receive_cleanup", [] {
        for (auto code : {MACH_RCV_INVALID_NAME, MACH_RCV_PORT_DIED}) {
            Harness h; auto p = packet(); p.result.raw = code; h.rx->packets = {p}; h.start(); h.join(); h.ceased();
            require(h.envelope().outcome.kind == ReceiveKind::FinalNoMessage && !h.envelope().accounting_complete);
            require(h.session.cleanup_collector(scope()) == Result::Refused && h.rx->effects.empty());
        }
    });
    test("invalid_extents_and_descriptor_counts_never_dispatch_or_destroy", [] {
        for (int i = 0; i != 4; ++i) {
            Harness h; auto p = packet();
            if (i == 0) p.result.storage_bound = 12;
            if (i == 1) p.result.storage_bound = receive_capacity+1;
            if (i == 2) put(p,offsetof(Wire,head)+offsetof(mach_msg_header_t,msgh_size),mach_msg_size_t(UINT32_MAX));
            if (i == 3) put(p,offsetof(Wire,body),mach_msg_body_t{3});
            h.rx->packets = {p}; h.start(); h.join(); h.ceased();
            require(!h.envelope().accounting_complete && h.session.cleanup_collector(scope()) == Result::Refused && h.rx->effects.empty());
        }
    });
}
