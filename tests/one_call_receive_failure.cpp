#include "../experiments/ordinary_discovery/OneCallReceiveSession.hpp"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <functional>
#include <stdexcept>
#include <vector>
// Synthetic wire/providers adapted from the pinned previous owned test fixture.
// No Mach ports, native task effects, child process or receiver IPC are created.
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
    bool admitted = true, termination_error = false;
};
struct TaskApi : TerminalApi {
    std::shared_ptr<TaskState> s;
    explicit TaskApi(std::shared_ptr<TaskState> p) : s(std::move(p)) {}
    bool acquisition_admitted() const noexcept override { return true; }
    bool termination_admitted() const noexcept override { return s->admitted; }
    RetainedAcquireResult acquire(int pid) override { require(pid == 123); ++s->acquire; return {{Completion::Returned, 0, 42, 0}, Reference::Owned}; }
    OperationResult corroborate(std::uint32_t name) override { require(name == 42); return {Completion::Returned, 0, 0, 123}; }
    OperationResult terminate(std::uint32_t name) override {
        require(name == 42); ++s->terminate; s->termination.enter(); return {Completion::Returned, s->termination_error ? 5 : 0, 0, 0};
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

ReceiveFailureScope failure_scope() { return {789,456,999,true,true}; }
struct Harness {
    std::shared_ptr<ReceiveState> rx = std::make_shared<ReceiveState>();
    std::shared_ptr<TaskState> tx = std::make_shared<TaskState>();
    std::shared_ptr<TestClock> clock = std::make_shared<TestClock>();
    Wait wait;
    OneCallReceiveSession session;
    explicit Harness(ReceiveFailureScope f = failure_scope(), bool native_inert = false)
      : session(std::make_unique<TaskApi>(tx), native_inert ? make_prepared_receive_api() : std::make_unique<Receiver>(rx),
                clock,child(),wait,{60,true,true},100,10,f) {}
    TerminalOwnerSnapshot task() { TerminalOwnerSnapshot v; require(session.inspect_task(v)==Result::Accepted); return v; }
    EnvelopeSnapshot envelope() { EnvelopeSnapshot v; require(session.inspect_envelope(v)==Result::Accepted); return v; }
    OneCallSnapshot state() { OneCallSnapshot v; require(session.inspect(v)==Result::Accepted); return v; }
    template<class P> void until(P ready) {
        const auto end=std::chrono::steady_clock::now()+std::chrono::seconds(10);
        while(!ready()) { require(std::chrono::steady_clock::now()<end); std::this_thread::yield(); }
    }
    void bound() {
        require(session.start_acquisition()==Result::Accepted); until([&]{return task().acquisition_done;});
        require(session.join_acquisition()==Result::Accepted);
        require(session.accept_interval(interval())==Result::Accepted);
        require(session.commit_terminal_disposition()==Result::Accepted);
        require(session.record_mutation()==Result::Accepted);
    }
    void start() { bound(); require(session.start_receiver()==Result::Accepted); }
    void complete() { until([&]{return envelope().done;}); }
    void joined() { complete(); require(session.join_receiver()==Result::Accepted); }
    void term_join() { until([&]{return task().termination==TerminalAttempt::Accounted;}); require(session.join_termination()==Result::Accepted); }
    void ceased() { require(session.wait_exact()==Result::Accepted); require(session.record_execution_cessation({interval(),true})==Result::Accepted); }
    void close(bool termination=true) {
        if(termination) term_join();
        if(!envelope().joined) require(session.join_receiver()==Result::Accepted);
        ceased(); require(session.cleanup_collector(scope())==Result::Accepted);
        require(tx->dispose==0); require(session.dispose_task()==Result::Accepted&&session.safe_to_destroy());
    }
    void failed(ReceiveFailureReason why, Result outcome=Result::Accepted) {
        complete(); require(session.resolve_receive()==outcome);
        const auto s=state(); require(s.phase==OneCallPhase::FailureRetired && s.failure==why &&
            s.capture_retired && s.termination_considered && !s.sample_accepted && !s.native_admitted && !s.AE_allowed);
        require(task().retired && rx->calls==1);
        require(session.resolve_receive()==Result::Refused && session.start_receiver()==Result::Refused &&
            session.request_failure_termination()==Result::Refused);
        require(rx->calls==1&&rx->effects.empty()&&tx->dispose==0);
    }
};
void raw(Harness& h,mach_msg_return_t code) { h.rx->packets[0].result.raw=code; }
int main() {
    auto test=[](const char* name,auto action){action();std::printf("{\"case\":\"%s\",\"result\":\"PASS\"}\n",name);};
    test("timeout_is_one_call_failure_not_retry",[]{
        Harness h; h.rx->packets.push_back(packet()); raw(h,MACH_RCV_TIMED_OUT);
        h.start(); h.failed(ReceiveFailureReason::Timeout); require(h.envelope().contribution_count==0); h.close();
    });
    test("interruption_is_one_call_failure_not_retry",[]{
        Harness h; h.rx->packets.push_back(packet()); raw(h,MACH_RCV_INTERRUPTED);
        h.start(); h.failed(ReceiveFailureReason::Interrupted); h.close();
    });
    test("header_destruction_requests_original_task_without_message_identity",[]{
        Harness h; raw(h,MACH_RCV_HEADER_ERROR|MACH_MSG_IPC_SPACE);
        put(h.rx->packets[0],offsetof(Wire,task.name),mach_port_t{999});
        h.start(); h.failed(ReceiveFailureReason::KernelDestruction);
        require(h.envelope().contribution_count==0&&!h.envelope().selected_shape);
        require(h.state().outcome.shortage_bits==MACH_MSG_IPC_SPACE); h.close(); require(h.tx->terminate==1);
    });
    test("invalid_data_destruction_has_no_held_envelope",[]{
        Harness h; raw(h,MACH_RCV_INVALID_DATA); h.start(); h.failed(ReceiveFailureReason::KernelDestruction);
        require(h.envelope().contribution_count==0); h.close();
    });
    test("invalid_notify_destruction_retains_raw_code",[]{
        Harness h; raw(h,MACH_RCV_INVALID_NOTIFY); h.start(); h.failed(ReceiveFailureReason::KernelDestruction);
        require(h.state().outcome.raw==MACH_RCV_INVALID_NOTIFY); h.close();
    });
    test("partial_body_keeps_each_contribution_until_all_closure_gates",[]{
        Harness h; raw(h,MACH_RCV_BODY_ERROR|MACH_MSG_VM_KERNEL); h.start(); h.failed(ReceiveFailureReason::PartialTransfer);
        require(h.envelope().contribution_count==3&&!h.envelope().structural_eligible);
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.session.dispose_task()==Result::Refused);
        h.close(); require(h.rx->effects.size()==5);
    });
    test("oversized_remains_queued_no_resize_or_replacement_receive",[]{
        Harness h; h.rx->packets.push_back(packet()); raw(h,MACH_RCV_TOO_LARGE);
        h.start(); h.failed(ReceiveFailureReason::OversizedQueued);
        h.term_join(); require(h.session.join_receiver()==Result::Accepted); h.ceased();
        auto missing=scope(); missing.endpoint_queue_and_inflight_disposition_established=false;
        require(h.session.cleanup_collector(missing)==Result::Refused&&h.rx->effects.empty());
        require(h.session.cleanup_collector(scope())==Result::Accepted); require(h.session.dispose_task()==Result::Accepted);
    });
    test("unknown_raw_result_still_requests_terminal_failure_but_never_cleanup",[]{
        Harness h; raw(h,123456); h.start(); h.failed(ReceiveFailureReason::AccountingUnknown);
        h.term_join(); require(h.session.join_receiver()==Result::Accepted); h.ceased();
        require(!h.envelope().accounting_complete&&h.session.cleanup_collector(scope())==Result::Refused);
        require(h.session.dispose_task()==Result::Refused&&!h.session.safe_to_destroy());
    });
    test("ambiguous_receive_return_no_retry_no_resource_guess",[]{
        Harness h; h.rx->throw_receive=true; h.start(); h.failed(ReceiveFailureReason::AccountingUnknown);
        h.term_join(); require(h.session.join_receiver()==Result::Accepted); h.ceased();
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.rx->effects.empty());
    });
    test("unsupported_ool_layout_terminal_failure_and_unknown_retention",[]{
        Harness h; mach_msg_port_descriptor_t unsupported{}; unsupported.type=MACH_MSG_OOL_DESCRIPTOR;
        put(h.rx->packets[0],offsetof(Wire,thread),unsupported);
        h.start(); h.failed(ReceiveFailureReason::AccountingUnknown); h.term_join();
        require(h.session.join_receiver()==Result::Accepted); h.ceased();
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.session.dispose_task()==Result::Refused);
    });
    test("semantic_refusal_keeps_imports_and_enters_terminal_path",[]{
        Harness h; put(h.rx->packets[0],offsetof(Wire,head.msgh_id),mach_msg_id_t{99});
        h.start(); h.failed(ReceiveFailureReason::InvalidInput); require(h.envelope().contribution_count==3); h.close();
    });
    test("late_success_is_failure_no_new_deadline_and_keeps_imports",[]{
        Harness h; h.rx->gate.blocked=true; h.start(); h.rx->gate.wait(); h.clock->now=100;
        h.rx->gate.open(); h.failed(ReceiveFailureReason::LateOrRetired); require(h.envelope().contribution_count==3); h.close();
    });
    test("pending_receive_never_mistaken_for_timeout_or_join",[]{
        Harness h; h.rx->gate.blocked=true; h.start(); h.rx->gate.wait();
        require(h.session.resolve_receive()==Result::Busy&&h.session.join_receiver()==Result::Busy);
        require(h.tx->terminate==0&&!h.state().completion_consumed);
        h.rx->gate.open(); h.complete(); require(h.session.resolve_receive()==Result::Accepted);
        require(h.state().phase==OneCallPhase::CandidateNeedsAttribution);
        require(h.session.reject_candidate()==Result::Accepted); h.close();
    });
    test("structural_success_cannot_be_sample_or_identity_acceptance",[]{
        Harness h; h.start(); h.complete(); require(h.session.resolve_receive()==Result::Accepted);
        require(h.state().phase==OneCallPhase::CandidateNeedsAttribution&&!h.state().sample_accepted&&h.tx->terminate==0);
        require(h.session.resolve_receive()==Result::Refused&&h.session.start_receiver()==Result::Refused);
        require(h.session.reject_candidate()==Result::Accepted&&h.session.reject_candidate()==Result::Refused); h.close();
    });
    test("missing_scope_flags_prevent_receive_and_termination",[]{
        for(unsigned which=0;which<2;++which) {
            auto f=failure_scope(); if(which==0)f.destructive_receive_in_failure_scope=false;
            else f.pre_accounting_exception_disposition_in_failure_scope=false;
            Harness h(f); h.bound(); require(h.session.start_receiver()==Result::Refused);
            require(h.rx->calls==0&&h.tx->terminate==0&&!h.state().scope_validated);
            require(h.session.retire_without_capture()==Result::Accepted);
            require(h.session.request_failure_termination()==Result::Refused); h.close(false);
        }
    });
    test("stale_scope_tuple_prevents_receive",[]{
        for(unsigned which=0;which<3;++which) {
            auto f=failure_scope(); if(which==0)++f.episode; if(which==1)++f.birth; if(which==2)++f.task_generation;
            Harness h(f); h.bound(); require(h.session.start_receiver()==Result::Refused);
            require(h.rx->calls==0&&h.tx->terminate==0); h.session.retire_without_capture(); h.close(false);
        }
    });
    test("unadmitted_termination_one_attempt_retains_until_external_cessation",[]{
        Harness h; h.tx->admitted=false; raw(h,MACH_RCV_INVALID_DATA); h.start();
        h.failed(ReceiveFailureReason::KernelDestruction,Result::NotAdmitted);
        require(h.tx->terminate==0&&h.state().termination_request==Result::NotAdmitted);
        require(h.session.dispose_task()==Result::Refused); h.close(false);
    });
    test("interval_loss_blocks_failure_termination_and_all_cleanup",[]{
        Harness h; h.rx->gate.blocked=true; raw(h,MACH_RCV_INVALID_DATA); h.start(); h.rx->gate.wait();
        h.session.lose_interval(); h.rx->gate.open(); h.joined();
        require(h.session.request_failure_termination()==Result::Refused&&h.tx->terminate==0);
        h.session.wait_exact(); require(h.session.record_execution_cessation({interval(),true})==Result::Refused);
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.session.dispose_task()==Result::Refused);
    });
    test("echild_blocks_failure_termination_without_message_authentication",[]{
        Harness h; h.rx->gate.blocked=true; raw(h,MACH_RCV_HEADER_ERROR|MACH_MSG_IPC_KERNEL);
        h.start(); h.rx->gate.wait(); h.wait.echild=true;
        require(h.session.wait_exact()==Result::Unknown); h.rx->gate.open();
        h.failed(ReceiveFailureReason::KernelDestruction,Result::Refused);
        require(h.tx->terminate==0); require(h.session.join_receiver()==Result::Accepted);
        require(h.session.record_execution_cessation({interval(),true})==Result::Refused);
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.session.dispose_task()==Result::Refused);
    });
    test("termination_pending_does_not_block_exact_wait_but_blocks_disposal",[]{
        Harness h; raw(h,MACH_RCV_HEADER_ERROR|MACH_MSG_IPC_KERNEL); h.tx->termination.blocked=true;
        h.start(); h.failed(ReceiveFailureReason::KernelDestruction); h.tx->termination.wait();
        require(h.session.join_receiver()==Result::Accepted); h.ceased();
        require(h.session.cleanup_collector(scope())==Result::Refused&&h.tx->dispose==0);
        h.tx->termination.open(); h.term_join(); require(h.session.cleanup_collector(scope())==Result::Accepted);
        require(h.session.dispose_task()==Result::Accepted);
    });
    test("termination_error_is_not_cessation_or_retry_authority",[]{
        Harness h; raw(h,MACH_RCV_TIMED_OUT); h.tx->termination_error=true;
        h.start(); h.failed(ReceiveFailureReason::Timeout); h.term_join();
        require(h.task().termination_result.code==5&&!h.task().target_execution_ceased);
        require(h.session.dispose_task()==Result::Refused); h.close(false); require(h.tx->terminate==1);
    });
    test("foreign_thread_has_no_transition_or_effect",[]{
        Harness h; h.start(); h.complete();
        std::thread other([&]{OneCallSnapshot s;require(h.session.resolve_receive()==Result::WrongThread);
            require(h.session.inspect(s)==Result::WrongThread&&h.session.request_failure_termination()==Result::WrongThread);});
        other.join(); require(h.tx->terminate==0&&!h.state().completion_consumed);
        require(h.session.resolve_receive()==Result::Accepted); require(h.session.reject_candidate()==Result::Accepted); h.close();
    });
    test("real_provider_remains_inert_despite_injected_scope",[]{
        Harness h(failure_scope(),true); h.bound(); require(h.session.start_receiver()==Result::NotAdmitted);
        require(h.state().phase==OneCallPhase::FailureRetired&&h.rx->calls==0);
        require(h.session.join_receiver()==Result::Accepted); h.ceased();
        require(h.session.cleanup_collector(scope())==Result::NotAdmitted&&h.session.dispose_task()==Result::Refused);
        require(!h.state().native_admitted&&!h.state().AE_allowed);
    });
}
