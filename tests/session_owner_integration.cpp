#include "../experiments/ordinary_discovery/SessionChannels.hpp"
#include <atomic>
#include <condition_variable>
#include <functional>
#include <iostream>
#include <stdexcept>
using namespace aehl::task_control;
static void require(bool x) { if (!x) throw std::runtime_error("session assertion failed"); }
static ChildBinding identity() { ChildBinding b; b.pid=101; b.birth=7; b.episode=9; b.image_sha256[0]=1;
    b.direct_child=b.exclusive_unreaped=b.image_continuous=b.owned_disposable=true; return b; }
static bool equal(const ChildBinding& a,const ChildBinding& b) {
    return a.pid==b.pid && a.birth==b.birth && a.episode==b.episode && a.image_sha256==b.image_sha256 &&
        a.direct_child==b.direct_child && a.exclusive_unreaped==b.exclusive_unreaped && a.image_continuous==b.image_continuous && a.owned_disposable==b.owned_disposable;
}
struct FakeClock final:Clock { std::atomic<std::uint64_t> now{1}; std::uint64_t ticks() noexcept override { return now.load(); } };
struct Effects {
    std::mutex mutex; std::condition_variable cv;
    bool release_acquire=false, release_dispose=false, hold_dispose=false, ambiguous=false;
    int dispose_code=0;
    std::atomic<int> calls{0},checks{0},disposals{0};
    std::thread::id acquisition_thread{},cleanup_thread{};
    void release() { std::lock_guard<std::mutex> l(mutex); release_acquire=release_dispose=true; cv.notify_all(); }
};
struct Api final:AcquisitionApi {
    explicit Api(std::shared_ptr<Effects> p):p(std::move(p)){} std::shared_ptr<Effects> p;
    bool acquisition_admitted() const noexcept override { return true; }
    int acquire(int pid,std::uint32_t* out) override {
        require(pid==101 && *out==0); std::unique_lock<std::mutex> l(p->mutex); p->acquisition_thread=std::this_thread::get_id(); ++p->calls;
        p->cv.wait(l,[&]{return p->release_acquire;}); *out=42;
        return p->ambiguous ? 5:0;
    }
    int pid(std::uint32_t n,int* out) override { require(n==42); ++p->checks; *out=101; return 0; }
    int deallocate(std::uint32_t n) override { require(n==42); std::unique_lock<std::mutex> l(p->mutex); p->cleanup_thread=std::this_thread::get_id(); ++p->disposals;
        p->cv.wait(l,[&]{return !p->hold_dispose || p->release_dispose;}); return p->dispose_code; }
};
struct Ops final:SessionOperationsFactory {
    explicit Ops(std::shared_ptr<Effects> e):e(std::move(e)){} std::shared_ptr<Effects> e;
    std::unique_ptr<Operations> make(ChildBinding b) override { require(equal(b,identity())); return std::make_unique<PendingNativeOperations>(std::make_unique<Api>(e),b); }
};
struct ChildState { bool intact=true,valid=true,no_child=false,terminal=false,interrupted=false,lost=false,stopped=false; int waits=0,exit_requests=0,retired=0,status=17<<8; };
struct Child final:SessionChild {
    explicit Child(std::shared_ptr<ChildState> s):s(std::move(s)),owner(std::this_thread::get_id()){} std::shared_ptr<ChildState> s; std::thread::id owner;
    BindResult bind(ChildBinding& b) noexcept override { b=identity(); if (!s->valid) b.image_continuous=false; return s->no_child?BindResult::NoChild:BindResult::Bound; }
    int owned_pid() const noexcept override { return 101; }
    bool authority_intact() const noexcept override { return s->intact; }
    bool request_exit() noexcept override { if (s->retired || owner!=std::this_thread::get_id()) return false; ++s->exit_requests; return true; }
    void retire_commands() noexcept override { ++s->retired; }
    WaitReceipt wait_exact_nonblocking(int pid) noexcept override {
        if (owner!=std::this_thread::get_id() || pid!=101 || s->retired) std::terminate(); ++s->waits;
        if(s->lost) return {Completion::Returned,-1,ECHILD,0};
        if(s->interrupted) {s->interrupted=false;return {Completion::Returned,-1,EINTR,0};}
        if(s->stopped) return {Completion::Returned,pid,0,(SIGSTOP<<8)|0x7f};
        return {Completion::Returned,s->terminal?pid:0,0,s->terminal?s->status:0};
    }
};
struct IOState {
    std::mutex mutex; std::condition_variable cv;
    bool blocked=false,released=false,valid=true,throw_open=false,block_open=false,open_released=false;
    std::atomic<int> writes{0},opens{0};
    JournalResult result=JournalResult::Written;
    std::thread::id thread{};
    void release() {std::lock_guard<std::mutex> l(mutex);released=open_released=true;cv.notify_all();}
};
struct Sink final:JournalSink {
    explicit Sink(std::shared_ptr<IOState>s):s(std::move(s)){} std::shared_ptr<IOState>s;
    bool valid() const noexcept override {return s->valid;}
    JournalResult append(const AcquisitionSnapshot&,std::uint64_t) override {
        std::unique_lock<std::mutex> l(s->mutex); s->thread=std::this_thread::get_id();++s->writes;
        s->cv.wait(l,[&]{return !s->blocked || s->released;});return s->result;
    }
};
struct Factory final:JournalFactory {
    explicit Factory(std::shared_ptr<IOState>s):s(std::move(s)){}std::shared_ptr<IOState>s;
    std::unique_ptr<JournalSink> open(ChildBinding b,std::uint64_t d,std::uint32_t n,std::uint32_t q) override {
        require(equal(b,identity())&&d==1000&&n==1&&q==1);++s->opens;
        if(s->throw_open)throw std::runtime_error("owned open failure");
        if(s->block_open){std::unique_lock<std::mutex> l(s->mutex);s->cv.wait(l,[&]{return s->open_released;});}
        return std::make_unique<Sink>(s);
    }
};
struct PartialFactory final:JournalFactory {
    struct PartialSink final:JournalSink {
        PartialSink(std::string path,std::shared_ptr<IOState> state):state(std::move(state)) {
            fd=::open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600);
        }
        ~PartialSink(){if(fd>=0)close(fd);}
        bool valid() const noexcept override{return fd>=0;}
        JournalResult append(const AcquisitionSnapshot&,std::uint64_t) override {
            std::unique_lock<std::mutex> l(state->mutex);++state->writes;
            state->cv.wait(l,[&]{return state->released;});
            require(write(fd,"cut",3)==3);return JournalResult::Failed;
        }
        int fd=-1;std::shared_ptr<IOState>state;
    };
    PartialFactory(std::string path,std::shared_ptr<IOState>state):path(std::move(path)),state(std::move(state)){}
    std::unique_ptr<JournalSink> open(ChildBinding b,std::uint64_t d,std::uint32_t n,std::uint32_t q) override {
        require(equal(b,identity())&&d==1000&&n==1&&q==1);return std::make_unique<PartialSink>(path,state);
    }
    const std::string path;const std::shared_ptr<IOState>state;
};
struct Rig {
    std::shared_ptr<Effects> effects=std::make_shared<Effects>();
    std::shared_ptr<ChildState> child=std::make_shared<ChildState>();
    std::shared_ptr<IOState> io=std::make_shared<IOState>();
    std::shared_ptr<FakeClock> clock=std::make_shared<FakeClock>();
    SessionOwner session;
    explicit Rig(std::size_t limit=AsyncStateJournal::capacity):session(std::make_unique<Child>(child),std::make_unique<Ops>(effects),std::make_unique<Factory>(io),clock,1000,1,1,50,limit){}
    SessionView view(){SessionView v;require(session.snapshot(v)==Result::Accepted);return v;}
    void until(const std::function<bool(const SessionView&)>& predicate) {
        auto limit=std::chrono::steady_clock::now()+std::chrono::seconds(5);
        do {require(session.service()==Result::Accepted); if(predicate(view()))return;require(std::chrono::steady_clock::now()<limit);std::this_thread::yield();}while(true);
    }
    ~Rig(){ // Only injected records: no OS child or Mach right exists in these checks.
        effects->release();io->release();session.channel(0,ChannelEvent::Shutdown);child->terminal=true;
        until([](const SessionView&v){return (v.no_worker||v.acquisition_joined)&&(!v.journal_created||v.journal_joined);});
        // Unknown synthetic child records deliberately remain CLOSED=false.
    }
};
static void test(const char* n,const std::function<void()>& f){f();std::cout<<"{\"test\":\""<<n<<"\",\"result\":\"PASS\",\"native_acquisition\":\"NOT_RUN\",\"native_child\":\"NOT_RUN\"}\n";}
int main(int argc,char**argv){if(argc!=2)return 64;const std::string folder=argv[1];try{
 test("both_real_pipe_EOF_retires_pending_and_late_cleanup_once",[]{
    Rig r;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});
    int a[2],b[2];require(pipe(a)==0&&pipe(b)==0);SessionChannels channels(a[0],b[0]);close(a[1]);close(b[1]);
    require(channels.poll_once(r.session)==Result::Accepted);require(!r.session.channel_active(0)&&!r.session.channel_active(1));
    require(r.view().retired&&!r.view().closed&&r.child->waits==0);require(r.session.channel(0,ChannelEvent::Transient)==Result::Refused);
    r.effects->release();r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});
    require(r.effects->checks==0&&r.effects->disposals==1&&r.child->retired==1&&r.view().acquisition_joined);
    require(r.session.request_child_exit()==Result::Refused&&r.child->exit_requests==0);
    require(r.effects->cleanup_thread==r.effects->acquisition_thread);
 });
 test("POLLNVAL_removed_without_recovery_command",[]{
    Rig r;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});
    int a[2],b[2];require(pipe(a)==0&&pipe(b)==0);SessionChannels channels(a[0],b[0]);close(a[0]);
    channels.poll_once(r.session);require(!r.session.channel_active(0)&&r.view().retired&&r.child->waits==0);
    close(a[1]);close(b[1]);channels.poll_once(r.session);
 });
 test("transient_channel_input_does_not_retire_wrong_thread_has_no_effect",[]{
    Rig r;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});
    require(r.session.channel(0,ChannelEvent::Transient)==Result::Accepted&&!r.view().retired);
    std::thread t([&]{require(r.session.channel(0,ChannelEvent::EOFReached)==Result::WrongThread);require(r.session.service()==Result::WrongThread);});t.join();require(!r.view().retired);
 });
 test("blocked_writer_budget_retires_without_disk_or_acquisition_wait",[]{
    Rig r;r.io->blocked=true;r.session.start();r.until([&](const SessionView&){return r.io->writes==1&&r.effects->calls==1;});
    r.clock->now=51;r.session.service();auto v=r.view();require(v.retired&&!v.closed&&!v.acquisition_joined&&!v.journal_joined);
    require((v.reasons&static_cast<unsigned>(RetireReason::WriteBudget))!=0&&r.child->waits==0);
    r.effects->release();r.until([](const SessionView&v){return v.acquisition_joined;});
    require(r.effects->disposals==1&&r.effects->checks==0&&!r.view().journal_joined);
    r.io->release();r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});
 });
 test("journal_failed_invalid_wrongthread_or_throw_latches_before_reporting",[]{
    for(auto result:{JournalResult::Failed,JournalResult::Invalid,JournalResult::WrongThread}){
      Rig r;r.io->blocked=true;r.io->result=result;r.session.start();r.until([&](const SessionView&){return r.io->writes==1&&r.effects->calls==1;});
      r.io->release();r.until([](const SessionView&v){return v.diagnostic_failed;});
      require(r.view().retired&&r.child->waits==0);r.effects->release();r.child->terminal=true;
      r.until([](const SessionView&v){return v.closed;});require(r.effects->checks==0&&r.io->writes==1);
    }
    Rig r;r.io->throw_open=true;r.child->terminal=true;r.session.start();r.until([](const SessionView&v){return v.closed;});
    require(r.view().retired&&r.view().diagnostic_failed&&r.view().no_worker&&r.effects->calls==0);
    Rig invalid(0);invalid.child->terminal=true;require(invalid.session.start()==Result::Refused);
    invalid.until([](const SessionView&v){return v.closed;});
    require(invalid.view().diagnostic_failed&&invalid.view().no_worker&&invalid.effects->calls==0);
 });
 test("deadline_immutable_pending_disposal_keeps_final_wait_closed",[]{
    Rig r;r.effects->hold_dispose=true;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});
    r.clock->now=1000;r.session.service();
    {std::lock_guard<std::mutex> l(r.effects->mutex);r.effects->release_acquire=true;r.effects->cv.notify_all();}
    r.until([&](const SessionView&){return r.effects->disposals==1;});
    require(r.view().retired&&!r.view().acquisition_joined&&r.child->waits==0);
    r.session.channel(0,ChannelEvent::Shutdown);r.session.channel(1,ChannelEvent::Shutdown);require(r.effects->disposals==1);
    r.effects->release();r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});require(r.effects->checks==0);
 });
 test("ambiguous_acquisition_joined_but_record_and_wait_remain_unknown",[]{
    Rig r;r.effects->ambiguous=true;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});
    r.effects->release();r.until([](const SessionView&v){return v.acquisition_joined&&v.journal_joined;});
    auto v=r.view();require(v.acquisition.reference==Reference::Unknown&&!v.wait_gate&&!v.closed&&!v.no_worker&&r.child->waits==0&&r.effects->disposals==0);
 });
 test("failed_disposal_joined_without_replay_or_final_wait",[]{
    Rig r;r.effects->dispose_code=5;r.effects->release();r.session.start();
    r.until([](const SessionView&v){return v.acquisition.phase==AcquisitionPhase::Accepted;});
    r.session.channel(0,ChannelEvent::Shutdown);r.until([](const SessionView&v){return v.acquisition_joined&&v.journal_joined;});
    require(r.view().acquisition.reference==Reference::Unknown&&!r.view().closed&&r.child->waits==0&&r.effects->disposals==1);
    r.session.channel(1,ChannelEvent::Shutdown);r.session.service();require(r.effects->disposals==1);
 });
 test("normal_acceptance_shutdown_join_then_terminal_exit_other_than37",[]{
    Rig r;r.effects->release();r.session.start();r.until([](const SessionView&v){return v.acquisition.phase==AcquisitionPhase::Accepted;});
    require(!r.view().retired&&r.child->waits==0);
    r.session.channel(0,ChannelEvent::Shutdown);r.child->terminal=true;
    r.until([](const SessionView&v){return v.closed;});const int terminal=r.view().terminal_status;require(WEXITSTATUS(terminal)==17&&r.child->retired==1&&r.effects->disposals==1);
 });
 test("EINTR_stopped_and_running_are_not_terminal_reap",[]{
    Rig r;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});r.session.channel(0,ChannelEvent::Shutdown);r.effects->release();
    r.child->interrupted=true;r.until([](const SessionView&v){return v.acquisition_joined;});require(!r.view().child_reaped);
    r.child->stopped=true;r.session.service();require(!r.view().child_reaped&&r.child->retired==0);
    r.child->stopped=false;r.child->status=SIGTERM;r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});const int terminal=r.view().terminal_status;require(WIFSIGNALED(terminal));
 });
 test("ECHILD_retains_unknown_record_not_closure",[]{
    Rig r;r.session.start();r.until([&](const SessionView&){return r.effects->calls==1;});r.session.channel(0,ChannelEvent::Shutdown);r.effects->release();r.child->lost=true;
    r.until([](const SessionView&v){return v.wait_unknown&&v.journal_joined;});require(!r.view().closed&&!r.view().child_reaped);
    const auto calls=r.child->waits;r.session.service();require(r.child->waits==calls&&r.session.request_child_exit()==Result::Refused);
 });
 test("unvalidated_binding_refuses_before_worker_and_no_child_distinct",[]{
    Rig r;r.child->valid=false;r.session.start();r.session.service();require(r.effects->calls==0&&r.io->opens==0&&r.view().retired&&!r.view().closed);
    r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});require(r.child->waits>0&&r.view().no_worker);
    Rig absent;absent.child->no_child=true;absent.session.start();absent.session.service();require(absent.view().closed&&absent.view().no_worker&&absent.effects->calls==0);
 });
 test("bounded_SPSC_queue_full_duplicate_and_worker_only_sink",[]{
    auto io=std::make_shared<IOState>();io->blocked=true;AsyncStateJournal journal(std::make_unique<Factory>(io));
    require(journal.start(identity(),1000,1,1));AcquisitionSnapshot s;
    for(unsigned i=0;i<AsyncStateJournal::capacity;++i){s.revision=i;require(journal.publish(s,1)==JournalResult::Written);}
    require(journal.full()&&journal.publish(s,1)==JournalResult::Unchanged);s.revision=AsyncStateJournal::capacity+1;require(journal.publish(s,1)==JournalResult::Failed);
    require(journal.outstanding(51,50));io->release();journal.close();
    auto limit=std::chrono::steady_clock::now()+std::chrono::seconds(5);while(!journal.finished()){require(std::chrono::steady_clock::now()<limit);std::this_thread::yield();}
    require(journal.join_finished()==Result::Accepted&&journal.join_finished()==Result::Refused&&io->writes==static_cast<int>(AsyncStateJournal::capacity)&&io->thread!=std::this_thread::get_id());
 });
 test("full_queue_retires_combined_owner_and_retains_blocked_writer",[]{
    Rig r(4);r.io->block_open=true;r.io->blocked=true;r.effects->hold_dispose=true;
    r.session.start();r.session.service(); // Fresh snapshot queued before I/O ready.
    {std::lock_guard<std::mutex> l(r.io->mutex);r.io->open_released=true;r.io->cv.notify_all();}
    r.until([&](const SessionView&){return r.effects->calls==1;});
    {std::lock_guard<std::mutex> l(r.effects->mutex);r.effects->release_acquire=true;r.effects->cv.notify_all();}
    r.until([](const SessionView&v){return v.acquisition.phase==AcquisitionPhase::Accepted ||
        (v.reasons&static_cast<unsigned>(RetireReason::Queue))!=0;});
    r.session.channel(0,ChannelEvent::Shutdown);
    r.until([&](const SessionView&){return r.effects->disposals==1;});
    r.effects->release();
    r.until([](const SessionView&v){return v.acquisition_joined;});
    require((r.view().reasons&static_cast<unsigned>(RetireReason::Queue))!=0&&r.view().diagnostic_failed);
    r.io->release();r.child->terminal=true;r.until([](const SessionView&v){return v.closed;});
 });
 test("real_file_created_and_written_only_by_IO_worker",[&]{
    auto child=std::make_shared<ChildState>();auto e=std::make_shared<Effects>();auto clock=std::make_shared<FakeClock>();e->release();
    SessionOwner session(std::make_unique<Child>(child),std::make_unique<Ops>(e),std::make_unique<FileJournalFactory>(folder+"/session.jsonl"),clock,1000,1,1,50);
    require(session.start()==Result::Accepted);SessionView v;
    auto limit=std::chrono::steady_clock::now()+std::chrono::seconds(5);
    do{session.service();session.snapshot(v);require(std::chrono::steady_clock::now()<limit);std::this_thread::yield();}while(v.acquisition.phase!=AcquisitionPhase::Accepted);
    session.channel(0,ChannelEvent::Shutdown);child->terminal=true;session.run_retention();session.snapshot(v);require(v.closed&&v.journal_joined);
 });
 test("persistent_driver_services_owned_EOF_and_retains_both_pending_workers",[]{
    int a[2],b[2];require(pipe(a)==0&&pipe(b)==0);
    auto e=std::make_shared<Effects>();auto io=std::make_shared<IOState>();io->blocked=true;e->hold_dispose=true;
    auto c=std::make_shared<ChildState>();c->terminal=true;auto clock=std::make_shared<FakeClock>();
    std::atomic<bool> done{false},closed{false};
    std::thread driver([&]{
        SessionOwner session(std::make_unique<Child>(c),std::make_unique<Ops>(e),std::make_unique<Factory>(io),clock,1000,1,1,50);
        require(session.controls(std::make_unique<SessionChannels>(a[0],b[0]))==Result::Accepted);
        require(session.start()==Result::Accepted);session.run_retention();SessionView v;session.snapshot(v);closed=v.closed;done=true;
    });
    auto wait=[&](const std::function<bool()>& p){auto limit=std::chrono::steady_clock::now()+std::chrono::seconds(5);while(!p()){require(std::chrono::steady_clock::now()<limit);std::this_thread::yield();}};
    try {
        wait([&]{return e->calls==1&&io->writes==1;});close(a[1]);a[1]=-1;close(b[1]);b[1]=-1;
        clock->now=1000;require(!done.load());
        {std::lock_guard<std::mutex> l(e->mutex);e->release_acquire=true;e->cv.notify_all();}
        wait([&]{return e->disposals==1;});require(!done.load());
        e->release();require(!done.load());io->release();driver.join();
    } catch (...) {clock->now=1000;e->release();io->release();if(a[1]>=0)close(a[1]);if(b[1]>=0)close(b[1]);driver.join();throw;}
    require(done&&closed&&e->checks==0&&e->disposals==1&&c->retired==1);
 });
 test("controlled_partial_file_write_retires_and_never_replays",[&]{
    auto c=std::make_shared<ChildState>();auto e=std::make_shared<Effects>();auto io=std::make_shared<IOState>();auto clock=std::make_shared<FakeClock>();
    SessionOwner session(std::make_unique<Child>(c),std::make_unique<Ops>(e),std::make_unique<PartialFactory>(folder+"/partial-write.txt",io),clock,1000,1,1,50);
    session.start();SessionView v;auto limit=std::chrono::steady_clock::now()+std::chrono::seconds(5);
    auto drive=[&](const std::function<bool()>&p){while(!p()){session.service();session.snapshot(v);require(std::chrono::steady_clock::now()<limit);std::this_thread::yield();}};
    try{
        drive([&]{return e->calls==1&&io->writes==1;});io->release();drive([&]{return v.diagnostic_failed;});
        require(v.retired&&c->waits==0);e->release();c->terminal=true;session.run_retention();session.snapshot(v);
        require(v.closed&&io->writes==1&&e->disposals==1&&e->checks==0);
    }catch(...){io->release();e->release();c->terminal=true;session.channel(0,ChannelEvent::Shutdown);session.run_retention();throw;}
 });
 test("actual_Mach_provider_stays_inert_through_combined_owner",[]{
    auto c=std::make_shared<ChildState>();c->terminal=true;auto io=std::make_shared<IOState>();auto clock=std::make_shared<FakeClock>();
    SessionOwner session(std::make_unique<Child>(c),std::make_unique<PreparedSessionOperations>(),std::make_unique<Factory>(io),clock,1000,1,1,50);
    require(session.start()==Result::Accepted);session.run_retention();SessionView v;session.snapshot(v);
    require(v.closed&&v.acquisition_joined&&v.acquisition.reference==Reference::Absent&&v.acquisition.receipt_count==0);
 });
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}return 0;}
