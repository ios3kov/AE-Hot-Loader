#include "../experiments/ordinary_discovery/OriginalChildOperations.hpp"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <stdexcept>
#include <functional>
using namespace aehl::task_control;
void require(bool b){if(!b)throw std::runtime_error("original-child criterion failed");}
struct FakeClock:Clock{std::atomic<std::uint64_t> now{1};std::uint64_t ticks()noexcept override{return now.load();}};
struct State {
    std::mutex mutex;std::condition_variable cv;bool block=false,unblock=false,throw_acquire=false,throw_dispose=false;
    int code=0,check_code=0,check_pid=123,dispose_code=0,a=0,c=0,d=0;std::uint32_t name=42,disposed=0;
    std::thread::id thread{};bool bad_thread=false;std::function<void()> after;
};
struct Api:AcquisitionApi {
    std::shared_ptr<State> s;explicit Api(std::shared_ptr<State> v):s(v){}
    bool acquisition_admitted()const noexcept override{return true;}
    void identify(){if(s->thread==std::thread::id{})s->thread=std::this_thread::get_id();s->bad_thread|=s->thread!=std::this_thread::get_id();}
    int acquire(int pid,std::uint32_t* out)override{std::unique_lock<std::mutex> l(s->mutex);identify();require(pid==123);++s->a;s->cv.notify_all();
        s->cv.wait(l,[&]{return !s->block||s->unblock;});*out=s->name;if(s->after)s->after();if(s->throw_acquire)throw 1;return s->code;}
    int pid(std::uint32_t name,int* out)override{std::lock_guard<std::mutex> l(s->mutex);identify();require(name==s->name);++s->c;*out=s->check_pid;return s->check_code;}
    int deallocate(std::uint32_t name)override{std::lock_guard<std::mutex> l(s->mutex);identify();++s->d;s->disposed=name;if(s->throw_dispose)throw 2;return s->dispose_code;}
};
OriginalChildIdentity identity(){OriginalChildIdentity b;b.pid=123;b.birth=7;b.episode=9;b.launch_sha256[0]=1;b.direct_child=b.exclusive_unreaped=b.owned_disposable=true;return b;}
struct Harness {
    std::shared_ptr<State>s=std::make_shared<State>();std::shared_ptr<FakeClock> clock=std::make_shared<FakeClock>();
    OriginalChildAcquisition owner;explicit Harness(OriginalChildIdentity b=identity()):owner(std::make_unique<OriginalChildOperations>(std::make_unique<Api>(s),b),clock,b,100){}
    OriginalAcquisitionSnapshot view(){OriginalAcquisitionSnapshot v;require(owner.inspect(v)==Result::Accepted);return v;}
    void release(){std::lock_guard<std::mutex> l(s->mutex);s->unblock=true;s->cv.notify_all();}
    void wait_call(){std::unique_lock<std::mutex> l(s->mutex);require(s->cv.wait_for(l,std::chrono::seconds(5),[&]{return s->a==1;}));}
    OriginalAcquisitionSnapshot finish(){auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(5);
        while(!view().result_accounted){require(std::chrono::steady_clock::now()<deadline);std::this_thread::yield();}
        require(owner.join_accounted()==Result::Accepted);auto v=view();require(v.joined&&!s->bad_thread);return v;}
    ~Harness(){release();owner.close();if(view().phase!=AcquisitionPhase::Fresh&&!view().joined){while(!view().result_accounted)std::this_thread::yield();owner.join_accounted();}}
};
void test(const char* n,const std::function<void()>& f){f();std::printf("{\"test\":\"%s\",\"result\":\"PASS\"}\n",n);}
int main(){
    test("immediate_release_without_close",[]{Harness h;require(h.owner.start()==Result::Accepted);auto v=h.finish();require(v.corroboration_succeeded&&v.acquisition_succeeded&&v.reference==Reference::Released&&v.final_reap_prerequisite);require(h.s->a==1&&h.s->c==1&&h.s->d==1&&h.s->disposed==42);require(h.owner.start()==Result::Refused&&h.owner.join_accounted()==Result::Refused);});
    test("late_success_skips_pid_releases_once",[]{Harness h;h.s->block=true;require(h.owner.start()==Result::Accepted);h.wait_call();h.clock->now=101;auto p=h.view();require(p.expired&&!p.final_reap_prerequisite&&h.owner.join_accounted()==Result::Busy);h.release();auto v=h.finish();require(v.reference==Reference::Released&&!v.corroboration_succeeded&&h.s->c==0&&h.s->d==1);});
    test("channel_retirement_not_cancellation",[]{Harness h;h.s->block=true;require(h.owner.start()==Result::Accepted);h.wait_call();h.owner.close();require(!h.view().result_accounted);h.release();auto v=h.finish();require(v.reference==Reference::Released&&h.s->c==0&&h.s->a==1&&h.s->d==1);});
    test("failed_acquire_null_no_dispose",[]{Harness h;h.s->code=5;h.s->name=0;h.owner.start();auto v=h.finish();require(v.reference==Reference::Absent&&v.final_reap_prerequisite&&!v.acquisition_succeeded&&h.s->d==0&&h.s->c==0);});
    test("success_null_accounting_unknown",[]{Harness h;h.s->name=0;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&!v.final_reap_prerequisite&&h.s->d==0);});
    test("failure_nonnull_no_speculative_dispose",[]{Harness h;h.s->code=5;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&!v.final_reap_prerequisite&&h.s->d==0);});
    test("success_dead_name_anomaly",[]{Harness h;h.s->name=UINT32_MAX;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&!v.final_reap_prerequisite&&h.s->d==0);});
    test("pid_mismatch_still_cleanup",[]{Harness h;h.s->check_pid=124;h.owner.start();auto v=h.finish();require(!v.corroboration_succeeded&&v.reference==Reference::Released&&h.s->d==1);});
    test("pid_error_still_cleanup",[]{Harness h;h.s->check_code=5;h.owner.start();auto v=h.finish();require(!v.corroboration_succeeded&&v.reference==Reference::Released&&h.s->d==1);});
    test("dispose_error_no_replay_no_wait",[]{Harness h;h.s->dispose_code=5;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&!v.final_reap_prerequisite&&h.s->d==1);h.owner.close();require(h.s->d==1);});
    test("ambiguous_acquire_no_guess",[]{Harness h;h.s->throw_acquire=true;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&h.s->d==0&&h.s->c==0&&!v.final_reap_prerequisite);});
    test("ambiguous_dispose_no_replay",[]{Harness h;h.s->throw_dispose=true;h.owner.start();auto v=h.finish();require(v.reference==Reference::Unknown&&h.s->d==1&&!v.final_reap_prerequisite);});
    test("expiry_after_acquire",[]{Harness h;h.s->after=[&]{h.clock->now=101;};h.owner.start();auto v=h.finish();require(v.expired&&h.s->c==0&&h.s->d==1&&v.reference==Reference::Released);});
    test("wrong_lifecycle_thread",[]{Harness h;std::thread t([&]{OriginalAcquisitionSnapshot v;require(h.owner.start()==Result::WrongThread&&h.owner.inspect(v)==Result::WrongThread&&h.owner.close()==Result::WrongThread);});t.join();require(h.s->a==0);});
    test("refuse_before_start",[]{Harness h;h.owner.close();require(h.owner.start()==Result::Refused&&h.s->a==0);});
    test("invalid_original_child",[]{for(int which=0;which<6;++which){auto b=identity();if(which==0)b.pid=0;if(which==1)b.birth=0;if(which==2)b.episode=0;if(which==3)b.direct_child=false;if(which==4)b.exclusive_unreaped=false;if(which==5)b.owned_disposable=false;Harness h(b);require(h.owner.start()==Result::Refused&&h.s->a==0);}});
    test("native_veneer_wrong_owner_and_replay",[]{auto s=std::make_shared<State>();OriginalChildOperations op(std::make_unique<Api>(s),identity());auto got=op.acquire(123);require(got.code==0);std::thread t([&]{require(op.dispose(42).completion==Completion::Unavailable&&op.corroborate(42).completion==Completion::Unavailable);});t.join();require(op.terminate(42).completion==Completion::Unavailable);require(op.dispose(42).code==0&&op.dispose(42).completion==Completion::Unavailable&&op.acquire(123).completion==Completion::Unavailable&&s->d==1);});
}
