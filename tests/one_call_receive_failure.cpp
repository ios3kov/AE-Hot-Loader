#include "one_call_receive_fixture.hpp"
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
