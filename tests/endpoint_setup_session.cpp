#include "one_call_receive_fixture.hpp"
#include <type_traits>
static_assert(!std::is_copy_constructible_v<EndpointGrant>);
static_assert(!std::is_copy_assignable_v<EndpointGrant>);
static_assert(std::is_nothrow_move_constructible_v<EndpointGrant>);
static_assert(!std::is_move_assignable_v<EndpointGrant>);
static_assert(!std::is_constructible_v<EndpointGrant, mach_port_t, bool, bool>);
using Setup = EndpointSetupSession<>;
static_assert(!std::is_destructible_v<Setup>); // caller cannot destroy an unresolved journal
struct SetupState {
    EndpointEffect allocation{{Completion::Returned,0},EndpointReference::Owned,false};
    EndpointEffect send{{Completion::Returned,0},EndpointReference::Owned,false};
    RegistrationEffect registration{{Completion::Returned,0},RegistrationRoute::Installed};
    SavedHandlerBlock outputs{};
    OperationResult disposal{Completion::Returned,0};
    Gate gate;
    int alloc_calls=0, send_calls=0, register_calls=0;
    std::vector<std::pair<char,mach_port_t>> effects;
    std::function<void()> on_allocate, on_send, on_drop;
    bool throw_allocate=false, throw_send=false, throw_register=false, throw_dispose=false;
    mach_port_t allocated_name=60;
    const SavedHandlerBlock* output_address=nullptr;
    SetupState() { outputs.accounting_complete=true; }
};
struct SetupApi final : EndpointSetupApi {
    std::shared_ptr<SetupState> s;
    explicit SetupApi(std::shared_ptr<SetupState> p):s(std::move(p)){}
    bool setup_admitted() const noexcept override { return true; }
    bool registration_admitted() const noexcept override { return true; }
    bool cleanup_admitted() const noexcept override { return true; }
    EndpointEffect allocate(mach_port_t& out) override {
        ++s->alloc_calls; out=s->allocated_name;
        if(s->on_allocate) s->on_allocate();
        if(s->throw_allocate) throw std::runtime_error("allocate uncertain");
        return s->allocation;
    }
    EndpointEffect make_send(mach_port_t name) override {
        require(name==s->allocated_name); ++s->send_calls;
        if(s->on_send) s->on_send();
        if(s->throw_send) throw std::runtime_error("send uncertain");
        return s->send;
    }
    RegistrationEffect register_selected(SelectedThreadBinding b,mach_port_t name,
        exception_mask_t mask,exception_behavior_t behavior,thread_state_flavor_t flavor,SavedHandlerBlock& out) override {
        require(b.thread_id==1234&&name==s->allocated_name&&mask==EXC_MASK_BREAKPOINT&&
            behavior==static_cast<exception_behavior_t>(EXCEPTION_DEFAULT|MACH_EXCEPTION_CODES)&&flavor==THREAD_STATE_NONE);
        ++s->register_calls; s->output_address=&out; s->gate.enter();
        out=s->outputs;
        if(s->throw_register) throw std::runtime_error("registration uncertain");
        return s->registration;
    }
    OperationResult drop(char kind,mach_port_t name) {
        s->effects.emplace_back(kind,name);
        if(s->on_drop) s->on_drop();
        if(s->throw_dispose) throw std::runtime_error("disposal uncertain");
        return s->disposal;
    }
    OperationResult drop_receive(mach_port_t name) override { return drop('R',name); }
    OperationResult drop_send(mach_port_t name) override { return drop('S',name); }
    OperationResult drop_saved(mach_port_t name) override { return drop('H',name); }
};
struct SetupHarness {
    std::shared_ptr<SetupState> ep=std::make_shared<SetupState>();
    std::shared_ptr<ReceiveState> rx=std::make_shared<ReceiveState>();
    std::shared_ptr<TaskState> tx=std::make_shared<TaskState>();
    std::shared_ptr<TestClock> clock=std::make_shared<TestClock>();
    std::shared_ptr<Wait> wait=std::make_shared<Wait>();
    Setup* session;
    explicit SetupHarness(bool inert=false,std::uint64_t deadline=100)
      :session(Setup::create(inert?std::unique_ptr<EndpointSetupApi>(std::make_unique<EndpointSetupApi>()):
          std::make_unique<SetupApi>(ep),wait,std::make_unique<TaskApi>(tx),std::make_unique<Receiver>(rx),
          clock,child(),deadline,10,failure_scope())) { require(session); }
    ~SetupHarness() { if(session&&session->safe_to_destroy()) require(session->close()==Result::Accepted); }
    EndpointSetupSnapshot snapshot() { EndpointSetupSnapshot s; require(session->inspect_setup(s)==Result::Accepted); return s; }
    template<class P> void until(P p) { auto end=std::chrono::steady_clock::now()+std::chrono::seconds(10);
        while(!p()) { require(std::chrono::steady_clock::now()<end);std::this_thread::yield(); } }
    void endpoint() { require(session->allocate_endpoint()==Result::Accepted&&session->create_send()==Result::Accepted); }
    void adopt() { endpoint();require(session->adopt()==Result::Accepted); }
    void bound() {
        adopt(); require(session->start_acquisition()==Result::Accepted);
        until([&]{TerminalOwnerSnapshot t;session->inspect_task(t);return t.acquisition_done;});
        require(session->join_acquisition()==Result::Accepted&&session->accept_interval(interval())==Result::Accepted&&
            session->commit_terminal_disposition()==Result::Accepted&&session->record_mutation()==Result::Accepted);
    }
    void register_start() { require(session->start_registration({789,456,999,1234})==Result::Accepted); }
    Result register_join() { until([&]{return snapshot().registration_done;});return session->join_registration(); }
    void received_ceased() {
        require(session->start_receiver()==Result::Accepted);
        until([&]{EnvelopeSnapshot e; session->inspect_envelope(e);return e.done;});
        require(session->join_receiver()==Result::Accepted&&session->retire_without_capture()==Result::Accepted&&session->wait_exact()==Result::Accepted&&
            session->record_execution_cessation({interval(),true})==Result::Accepted);
    }
};
int main() {
    auto test=[](const char* name,auto action){action();std::printf("{\"case\":\"%s\",\"result\":\"PASS\"}\n",name);std::fflush(stdout);};
    test("native_provider_is_inert_without_reserving_operations",[]{
        SetupHarness h(true);require(h.session->allocate_endpoint()==Result::NotAdmitted);
        require(!h.snapshot().allocation_attempted&&!h.snapshot().native_admitted&&!h.snapshot().AE_allowed);
        require(h.session->adopt()==Result::Refused&&h.session->start_acquisition()==Result::Refused);
    });
    test("known_allocation_failure_retains_no_contribution_and_cannot_retry",[]{
        SetupHarness h;h.ep->allocation={{Completion::Returned,5},EndpointReference::Absent,true};
        require(h.session->allocate_endpoint()==Result::Refused&&h.session->allocate_endpoint()==Result::Refused);
        require(h.ep->alloc_calls==1&&h.snapshot().grant.receive==EndpointReference::Absent&&h.session->safe_to_destroy());
    });
    test("allocation_name_is_not_ownership_and_unknown_blocks_cleanup",[]{
        SetupHarness h;h.ep->allocation.contribution=EndpointReference::Unknown;
        require(h.session->allocate_endpoint()==Result::Unknown&&h.session->create_send()==Result::Refused&&
            h.session->adopt()==Result::Refused&&h.session->cleanup_unpublished()==Result::Refused&&
            h.session->close()==Result::Refused&&h.session->dispose_task()==Result::Refused);
        require(h.ep->effects.empty()&&h.snapshot().setup_unknown);
    });
    test("allocation_exception_preserves_output_storage_and_journal",[]{
        SetupHarness h;h.ep->throw_allocate=true;require(h.session->allocate_endpoint()==Result::Unknown);
        require(h.snapshot().grant.receive==EndpointReference::Unknown&&!h.session->safe_to_destroy());
    });
    test("invalid_allocated_name_cannot_form_owned_grant",[]{
        for(mach_port_t name:{mach_port_t{0},static_cast<mach_port_t>(-1)}) {
            SetupHarness h;h.ep->allocated_name=name;require(h.session->allocate_endpoint()==Result::Unknown&&h.ep->send_calls==0);
        }
    });
    test("known_send_failure_allows_only_unpublished_receive_cleanup",[]{
        SetupHarness h;require(h.session->allocate_endpoint()==Result::Accepted);
        h.ep->send={{Completion::Returned,5},EndpointReference::Absent,true};
        require(h.session->create_send()==Result::Refused&&h.session->adopt()==Result::Refused);
        require(h.session->cleanup_unpublished()==Result::Accepted&&h.ep->effects==std::vector<std::pair<char,mach_port_t>>{{'R',60}});
        require(h.session->cleanup_unpublished()==Result::Refused&&h.session->safe_to_destroy());
    });
    test("unknown_send_freezes_receive_and_send_even_after_handle_loss",[]{
        std::uint64_t id=0;std::weak_ptr<Wait> wait;std::weak_ptr<SetupState> api;
        {
            SetupHarness h;require(h.session->allocate_endpoint()==Result::Accepted);
            h.ep->throw_send=true;require(h.session->create_send()==Result::Unknown);
            id=h.session->instance();wait=h.wait;api=h.ep;h.session=nullptr;
        } // all original fixture handles and dependencies have now been destroyed
        auto* borrow=Setup::retained(id);require(borrow&&!wait.expired()&&!api.expired());
        require(borrow->cleanup_unpublished()==Result::Refused&&borrow->close()==Result::Refused&&api.lock()->effects.empty());
    });
    test("single_handoff_relinquishes_setup_and_cannot_be_repeated",[]{
        SetupHarness h;h.endpoint();auto pre=h.snapshot();require(pre.grant.holder==EndpointHolder::Setup);
        require(h.session->adopt()==Result::Accepted);auto post=h.snapshot();
        require(post.grant.instance==pre.grant.instance&&post.grant.holder==EndpointHolder::Envelope&&post.grant.receive==EndpointReference::Owned);
        require(h.session->adopt()==Result::Refused&&h.session->cleanup_unpublished()==Result::Refused&&h.ep->alloc_calls==1&&h.ep->send_calls==1);
    });
    test("failed_private_handoff_retains_setup_owner",[]{
        SetupHarness h(false,0);h.endpoint();require(h.session->adopt()==Result::Refused);
        require(h.snapshot().grant.holder==EndpointHolder::Setup&&h.session->cleanup_unpublished()==Result::Accepted&&h.session->safe_to_destroy());
    });
    test("missing_dependency_refuses_factory_before_effects",[]{
        auto ep=std::make_shared<SetupState>();auto* s=Setup::create(std::make_unique<SetupApi>(ep),{},
            std::make_unique<TaskApi>(std::make_shared<TaskState>()),std::make_unique<Receiver>(std::make_shared<ReceiveState>()),
            std::make_shared<TestClock>(),child(),100,10,failure_scope());
        require(!s&&ep->alloc_calls==0);
    });
    test("setup_reentry_cannot_replace_or_dispose_pending_grant",[]{
        SetupHarness h;h.ep->on_allocate=[&]{require(h.session->allocate_endpoint()==Result::Refused&&h.session->adopt()==Result::Refused&&
            h.session->cleanup_unpublished()==Result::Refused&&h.session->close()==Result::Refused);};h.endpoint();
        require(h.session->cleanup_unpublished()==Result::Accepted&&h.ep->effects.size()==2);
    });
    test("ambiguous_unpublished_disposal_is_recorded_not_retried",[]{
        SetupHarness h;h.endpoint();h.ep->disposal={Completion::Ambiguous};
        require(h.session->cleanup_unpublished()==Result::Unknown&&h.session->cleanup_unpublished()==Result::Refused);
        require(h.ep->effects.size()==1&&h.snapshot().unpublished_receive_disposal.completion==Completion::Ambiguous&&
            h.snapshot().grant.receive==EndpointReference::Unknown&&h.snapshot().grant.send==EndpointReference::Owned);
    });
    test("registration_requires_selected_task_generation_and_disposition",[]{
        SetupHarness h;h.bound();
        for(auto b:{SelectedThreadBinding{788,456,999,1234},{789,455,999,1234},{789,456,998,1234},{789,456,999,0}})
            require(h.session->start_registration(b)==Result::Refused);
        require(!h.snapshot().registration_attempted&&h.ep->register_calls==0);
    });
    test("pending_borrow_and_expiry_never_authorize_disposal_or_retry",[]{
        SetupHarness h;h.bound();h.ep->gate.blocked=true;h.register_start();h.ep->gate.wait();
        require(h.snapshot().active_borrow&&h.session->join_registration()==Result::Busy);
        const auto* storage=h.ep->output_address;h.clock->now=100;
        require(h.session->start_receiver()==Result::Refused&&h.session->start_registration({789,456,999,1234})==Result::Refused&&
            h.session->cleanup_collector(scope())==Result::Refused&&h.session->dispose_task()==Result::Refused&&h.session->close()==Result::Refused);
        h.ep->gate.open();require(h.register_join()==Result::Accepted&&!h.snapshot().active_borrow&&h.ep->output_address==storage);
        require(h.session->start_receiver()==Result::Refused&&h.ep->register_calls==1);
    });
    test("completed_worker_is_still_borrowed_until_join",[]{
        SetupHarness h;h.bound();h.register_start();h.until([&]{return h.snapshot().registration_done;});
        require(h.snapshot().active_borrow&&h.session->start_receiver()==Result::Refused&&h.session->dispose_task()==Result::Refused);
        require(h.register_join()==Result::Accepted&&h.session->join_registration()==Result::Refused);
    });
    test("duplicate_saved_names_and_endpoint_name_are_distinct_contributions",[]{
        SetupHarness h;h.ep->outputs.count=4;
        for(std::size_t i=0;i<3;++i)h.ep->outputs.entries[i]={EXC_MASK_BREAKPOINT,i==2?60u:55u,EXCEPTION_DEFAULT,THREAD_STATE_NONE,EndpointReference::Owned,{}};
        h.ep->outputs.entries[3]={EXC_MASK_BAD_ACCESS,0,EXCEPTION_STATE,THREAD_STATE_NONE,EndpointReference::Absent,{}};
        h.bound();h.register_start();require(h.register_join()==Result::Accepted&&h.snapshot().saved_owned==3&&h.snapshot().saved_count==4);
        h.received_ceased();auto missing=scope();missing.endpoint_has_no_backup=false;
        require(h.session->cleanup_collector(missing)==Result::Refused&&h.ep->effects.empty());
        require(h.session->cleanup_collector(scope())==Result::Accepted);
        require(h.ep->effects==std::vector<std::pair<char,mach_port_t>>{{'H',55},{'H',55},{'H',60}}&&h.rx->effects.size()==5);
        require(h.snapshot().registration_closed&&h.snapshot().saved_owned==0&&h.session->dispose_task()==Result::Accepted&&h.session->safe_to_destroy());
    });
    test("partial_unknown_registration_retains_saved_rights_and_route",[]{
        SetupHarness h;h.ep->outputs.count=2;h.ep->outputs.accounting_complete=false;
        h.ep->outputs.entries[0].name=55;h.ep->outputs.entries[0].reference=EndpointReference::Owned;
        h.ep->outputs.entries[1].name=66;h.ep->outputs.entries[1].reference=EndpointReference::Unknown;
        h.ep->registration={{Completion::Returned,5},RegistrationRoute::Unknown};
        h.bound();h.register_start();require(h.register_join()==Result::Unknown);
        auto s=h.snapshot();require(s.saved_owned==1&&s.saved_unknown==1&&s.route==RegistrationRoute::Unknown);
        require(h.session->start_receiver()==Result::Refused&&h.session->cleanup_collector(scope())==Result::Refused&&
            h.session->dispose_task()==Result::Refused&&h.session->close()==Result::Refused&&h.ep->effects.empty());
    });
    test("registration_exception_retains_written_outputs",[]{
        SetupHarness h;h.ep->outputs.count=1;h.ep->outputs.entries[0].name=55;h.ep->outputs.entries[0].reference=EndpointReference::Owned;
        h.ep->throw_register=true;h.bound();h.register_start();require(h.register_join()==Result::Unknown);
        require(h.snapshot().saved_owned==1&&h.snapshot().route==RegistrationRoute::Unknown);
    });
    test("oversized_output_count_is_unknown_not_truncated_to_success",[]{
        SetupHarness h;h.ep->outputs.count=EXC_TYPES_COUNT+1;h.bound();h.register_start();
        require(h.register_join()==Result::Unknown&&!h.snapshot().registration_accounted&&h.session->start_receiver()==Result::Refused);
    });
    test("returned_error_does_not_imply_no_registration_effect",[]{
        SetupHarness h;h.ep->registration={{Completion::Returned,5},RegistrationRoute::Installed};
        h.bound();h.register_start();require(h.register_join()==Result::Unknown&&h.snapshot().route==RegistrationRoute::Unknown);
    });
    test("known_no_change_result_is_not_a_receiver_authorization",[]{
        SetupHarness h;h.ep->registration={{Completion::Returned,5},RegistrationRoute::NotChanged};
        h.bound();h.register_start();require(h.register_join()==Result::Accepted&&h.snapshot().route==RegistrationRoute::NotChanged);
        require(h.session->start_receiver()==Result::Refused&&h.session->start_registration({789,456,999,1234})==Result::Refused);
    });
    test("saved_disposal_ambiguity_blocks_endpoint_and_task_release",[]{
        SetupHarness h;h.ep->outputs.count=2;
        for(std::size_t i=0;i<2;++i) {h.ep->outputs.entries[i].name=55;h.ep->outputs.entries[i].reference=EndpointReference::Owned;}
        h.bound();h.register_start();require(h.register_join()==Result::Accepted);h.received_ceased();h.ep->throw_dispose=true;
        require(h.session->cleanup_collector(scope())==Result::Unknown&&h.ep->effects.size()==1&&h.rx->effects.empty());
        require(h.session->cleanup_collector(scope())==Result::Refused&&h.session->dispose_task()==Result::Refused&&h.session->close()==Result::Refused);
        require(h.snapshot().saved_unknown==1&&h.snapshot().saved_owned==1&&h.tx->dispose==0);
    });
    test("pending_receive_blocks_saved_right_disposal",[]{
        SetupHarness h;h.ep->outputs.count=1;h.ep->outputs.entries[0].name=55;h.ep->outputs.entries[0].reference=EndpointReference::Owned;
        h.bound();h.register_start();require(h.register_join()==Result::Accepted);h.rx->gate.blocked=true;
        require(h.session->start_receiver()==Result::Accepted);h.rx->gate.wait();
        require(h.session->retire_without_capture()==Result::Accepted&&h.session->wait_exact()==Result::Accepted&&h.session->record_execution_cessation({interval(),true})==Result::Accepted);
        require(h.session->cleanup_collector(scope())==Result::Refused&&h.ep->effects.empty());
        h.rx->gate.open();h.until([&]{EnvelopeSnapshot e;h.session->inspect_envelope(e);return e.done;});
        require(h.session->join_receiver()==Result::Accepted&&h.session->cleanup_collector(scope())==Result::Accepted&&h.session->dispose_task()==Result::Accepted);
    });
    test("root_survives_pending_worker_and_all_original_handle_destruction",[]{
        SetupHarness h;h.bound();h.ep->gate.blocked=true;h.register_start();h.ep->gate.wait();
        auto id=h.session->instance();auto* p=h.session;auto weak=std::weak_ptr<Wait>(h.wait);h.wait.reset();h.session=nullptr;
        require(Setup::retained(id)==p&&!weak.expired());h.ep->gate.open();
        EndpointSetupSnapshot s;h.until([&]{p->inspect_setup(s);return s.registration_done;});
        require(p->join_registration()==Result::Accepted&&p->close()==Result::Refused);
    });
    test("wrong_lifecycle_thread_cannot_setup_handoff_or_release",[]{
        SetupHarness h;std::thread foreign([&]{EndpointSetupSnapshot s;
            require(h.session->allocate_endpoint()==Result::WrongThread&&h.session->create_send()==Result::WrongThread&&
                h.session->adopt()==Result::WrongThread&&h.session->inspect_setup(s)==Result::WrongThread&&
                h.session->join_registration()==Result::WrongThread&&h.session->close()==Result::WrongThread);
            require(!h.session->safe_to_destroy()&&Setup::retained(h.session->instance())==nullptr);
        });foreign.join();require(h.ep->alloc_calls==0);
    });
    test("successful_close_removes_root_and_retained_dependencies",[]{
        SetupHarness h;h.endpoint();auto id=h.session->instance();auto weak=std::weak_ptr<Wait>(h.wait);h.wait.reset();
        require(h.session->cleanup_unpublished()==Result::Accepted&&h.session->close()==Result::Accepted);h.session=nullptr;
        require(Setup::retained(id)==nullptr&&weak.expired());
    });
    test("known_no_change_route_can_close_after_zero_call_retirement_and_cessation",[]{
        SetupHarness h;h.ep->registration={{Completion::Returned,5},RegistrationRoute::NotChanged};
        h.bound();h.register_start();require(h.register_join()==Result::Accepted);
        require(h.session->retire_without_capture()==Result::Accepted&&h.session->join_receiver()==Result::Accepted&&
            h.session->wait_exact()==Result::Accepted&&h.session->record_execution_cessation({interval(),true})==Result::Accepted);
        require(h.session->cleanup_collector(scope())==Result::Accepted&&h.session->dispose_task()==Result::Accepted&&h.session->safe_to_destroy());
        require(h.rx->calls==0&&h.rx->effects.size()==2);
    });
    test("owned_null_saved_name_cannot_open_receive_or_disposal",[]{
        SetupHarness h;h.ep->outputs.count=1;h.ep->outputs.entries[0].reference=EndpointReference::Owned;
        h.bound();h.register_start();require(h.register_join()==Result::Unknown&&!h.snapshot().registration_accounted);
        require(h.session->start_receiver()==Result::Refused&&h.session->cleanup_collector(scope())==Result::Refused&&h.ep->effects.empty());
    });
    test("second_unpublished_disposal_failure_preserves_first_completed_effect",[]{
        SetupHarness h;h.endpoint();h.ep->on_drop=[&]{
            require(h.session->cleanup_unpublished()==Result::Refused&&h.session->dispose_task()==Result::Refused);
            if(h.ep->effects.size()==2)h.ep->disposal={Completion::Ambiguous};
        };
        require(h.session->cleanup_unpublished()==Result::Unknown);
        auto s=h.snapshot();require(s.grant.receive==EndpointReference::Released&&s.grant.send==EndpointReference::Unknown&&
            s.unpublished_send_disposal.completion==Completion::Ambiguous&&h.ep->effects.size()==2);
        require(h.session->cleanup_unpublished()==Result::Refused);
    });
    test("saved_rights_remain_until_one_call_capture_is_explicitly_retired",[]{
        SetupHarness h;h.ep->outputs.count=1;h.ep->outputs.entries[0].name=55;h.ep->outputs.entries[0].reference=EndpointReference::Owned;
        h.bound();h.register_start();require(h.register_join()==Result::Accepted&&h.session->start_receiver()==Result::Accepted);
        h.until([&]{EnvelopeSnapshot e;h.session->inspect_envelope(e);return e.done;});
        require(h.session->join_receiver()==Result::Accepted&&h.session->wait_exact()==Result::Accepted&&
            h.session->record_execution_cessation({interval(),true})==Result::Accepted);
        require(h.session->cleanup_collector(scope())==Result::Refused&&h.ep->effects.empty());
        require(h.session->retire_without_capture()==Result::Accepted&&h.session->cleanup_collector(scope())==Result::Accepted&&
            h.session->dispose_task()==Result::Accepted);
    });

    test("full_root_registry_refuses_before_acquisition_and_keeps_existing_journals",[]{
        std::vector<Setup*> borrows;auto ep=std::make_shared<SetupState>();
        for(std::size_t i=0;i<257;++i) {
            auto* p=Setup::create(std::make_unique<SetupApi>(ep),std::make_shared<Wait>(),
                std::make_unique<TaskApi>(std::make_shared<TaskState>()),std::make_unique<Receiver>(std::make_shared<ReceiveState>()),
                std::make_shared<TestClock>(),child(),100,10,failure_scope());
            if(!p)break;
            borrows.push_back(p);
        }
        require(!borrows.empty()&&borrows.size()<257&&ep->alloc_calls==0&&ep->send_calls==0);
        for(auto* p:borrows) {auto id=p->instance();require(Setup::retained(id)==p&&p->close()==Result::Accepted&&Setup::retained(id)==nullptr);}
    });

}
