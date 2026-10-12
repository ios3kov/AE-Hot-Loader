#include "../experiments/ordinary_discovery/NativeSessionChild.hpp"
#include "../experiments/ordinary_discovery/ContinuousDeadline.hpp"
#include "../experiments/ordinary_discovery/SessionChannels.hpp"
#include <cstdio>
#include <stdexcept>
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
using namespace aehl::task_control;
struct NoJournal final:JournalFactory {std::unique_ptr<JournalSink> open(ChildBinding,std::uint64_t,std::uint32_t,std::uint32_t) override {std::abort();}};
static void require_at(bool v,int line){if(!v)throw std::runtime_error("native session assertion at line "+std::to_string(line));}
#define require(value) require_at((value),__LINE__)
struct Writer {int fd=-1;~Writer(){if(fd>=0)close(fd);}void end(){if(fd>=0)close(fd);fd=-1;}};
struct Guard {SessionOwner& owner;~Guard(){SessionView v;owner.snapshot(v);if(!v.closed){owner.channel(0,ChannelEvent::Shutdown);owner.request_child_exit();owner.run_retention();}}};
static void run(const char* name,const char* path,NativeSessionChild::Mode mode,bool eof){
    require(NativeSessionChild::prepare_supervisor_signals());
    auto clock=std::make_shared<PendingContinuousClock>();std::uint64_t sampled,deadline;mach_timebase_info_data_t timebase;
    require(native_deadline(1000000000ULL,sampled,timebase,deadline));
    std::array<std::uint8_t,32> expected{};
    for(unsigned i=0;i<32;++i){unsigned n=0;require(std::sscanf(&AEHL_CONTROL_SHA[2*i],"%2x",&n)==1);expected[i]=static_cast<std::uint8_t>(n);}
    const std::string diagnostic=std::string(path)+"."+name+".stderr";
    Writer error_file{open(diagnostic.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600)};
    require(error_file.fd>2);
    auto child=std::make_unique<NativeSessionChild>(path,expected,error_file.fd,mode,123,mode!=NativeSessionChild::Mode::Normal);auto* record=child.get();
    SessionOwner owner(std::move(child),std::make_unique<PreparedSessionOperations>(),std::make_unique<NoJournal>(),clock,deadline,timebase.numer,timebase.denom,deadline-sampled);
    int a[2],b[2];require(pipe(a)==0);Writer peer_a{a[1]};require(pipe(b)==0);Writer peer_b{b[1]};
    require(owner.controls(std::make_unique<SessionChannels>(a[0],b[0]))==Result::Accepted);
    auto started=owner.start();Guard guard{owner};require(owner.start()==Result::Refused);
    SessionView v;owner.snapshot(v);
    if(mode==NativeSessionChild::Mode::SpawnFailure){require(started==Result::Refused);}
    else{require(started==Result::Accepted&&v.binding_pending&&record->owned_pid()>0);}
    if(mode==NativeSessionChild::Mode::Normal){
        const auto count=record->event_count();
        std::thread outsider([&]{ChildBinding x{};require(!record->request_exit()&&record->owned_pid()==0&&record->progress_binding(x)==BindResult::Unknown&&record->wait_exact_nonblocking(1).completion==Completion::Unavailable);});
        outsider.join();require(record->event_count()==count);
    }
    if(mode==NativeSessionChild::Mode::Delayed){
        // Actual pending child: no consuming wait, and EOF remains serviceable.
        for(int i=0;i<4;++i){owner.service();owner.snapshot(v);require(v.binding_pending&&!v.retired&&record->waits()==0);}
        if(eof)peer_a.end();
    }
    if(mode==NativeSessionChild::Mode::Normal){
        // Q is not sent by automatic policy: identified child stays in its read.
        do {owner.service();owner.snapshot(v);}while(!v.retired);
        require(v.control_bound&&record->running_waits()>0);
        require(owner.request_child_exit()==Result::Accepted);
    }
    owner.run_retention();owner.snapshot(v);
    require(v.closed&&v.no_worker&&!v.acquisition_attempted&&!v.journal_created&&!v.acquisition_eligible&&!record->overflowed());
    const auto waits=record->waits(),queries=record->metadata_queries();const auto events=record->event_count();
    require(owner.request_child_exit()==Result::Refused&&record->request_exit()==false);
    ChildBinding unused{};require(record->progress_binding(unused)==BindResult::Unknown);
    owner.service();require(record->waits()==waits&&record->metadata_queries()==queries&&record->event_count()==events);
    require(record->wait_exact_nonblocking(record->owned_pid()).completion==Completion::Unavailable);
    int status=v.terminal_status;
    if(mode==NativeSessionChild::Mode::SpawnFailure)require(!v.child_present&&waits==0&&queries==0);
    else{
        require(v.child_reaped&&record->reaped()&&WIFEXITED(status));
        require(WEXITSTATUS(status)==(mode==NativeSessionChild::Mode::EarlyExit?23:17));
        if(mode==NativeSessionChild::Mode::Normal){
            if(!v.control_bound||!record->running_waits()){
                std::fprintf(stderr,"normal: control=%d running=%u reasons=%u status=%d\n",v.control_bound,record->running_waits(),v.reasons,status);
                for(std::size_t i=0;i<record->event_count();++i){const auto& e=record->events()[i];std::fprintf(stderr,"%s code=%d error=%d value=%llu peer=%d parent=%d\n",e.event,e.code,e.error,static_cast<unsigned long long>(e.value),e.peer_pid,e.peer_ppid);}
            }
            require(v.control_bound&&record->running_waits()>0);
        }
        if(mode==NativeSessionChild::Mode::Reexec)require(!v.control_bound&&queries>=2);
        if(mode==NativeSessionChild::Mode::Delayed)require(v.retired&&!v.control_bound&&((v.reasons&static_cast<unsigned>(eof?RetireReason::EOFChannel:RetireReason::Deadline))!=0));
    }
    std::printf("{\"test\":\"%s\",\"result\":\"PASS\",\"pid\":%d,\"reaped\":%s,\"raw_status\":%d,\"waits\":%u,\"running_waits\":%u,\"metadata_queries\":%u,\"native_acquisition\":\"NOT_RUN\",\"events\":[",name,record->owned_pid(),v.child_reaped?"true":"false",status,waits,record->running_waits(),queries);
    for(std::size_t i=0;i<events;++i){const auto& e=record->events()[i];std::printf("%s{\"event\":\"%s\",\"code\":%d,\"error\":%d,\"pid\":%d,\"status\":%d,\"value\":%llu,\"peer_pid\":%d,\"peer_ppid\":%d}",i?",":"",e.event,e.code,e.error,e.pid,e.status,static_cast<unsigned long long>(e.value),e.peer_pid,e.peer_ppid);}
    std::puts("]}");
}
int main(int argc,char**argv){if(argc!=3||std::string(argv[1])!="--control-child"||std::string(argv[2])!=AEHL_CONTROL_PATH)return 64;
 try {run("normal_actual_child",argv[2],NativeSessionChild::Mode::Normal,false);
 run("early_exit_before_binding",argv[2],NativeSessionChild::Mode::EarlyExit,false);
 run("definite_spawn_failure",argv[2],NativeSessionChild::Mode::SpawnFailure,false);
 run("delayed_binding_EOF",argv[2],NativeSessionChild::Mode::Delayed,true);
 run("delayed_binding_deadline",argv[2],NativeSessionChild::Mode::Delayed,false);
 run("controlled_same_PID_reexec_refused_wait_preserved",argv[2],NativeSessionChild::Mode::Reexec,false);
 }catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
 return 0;
}
