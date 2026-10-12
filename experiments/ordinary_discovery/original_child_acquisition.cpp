#include "OriginalChildAcquisition.hpp"
#include "OriginalChildOperations.hpp"
#include "ContinuousDeadline.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <CoreFoundation/CoreFoundation.h>
#include <Security/Security.h>
#include <Security/SecTask.h>
#include <mach/mach.h>
#include <mach-o/dyld.h>
#include <libproc.h>
#include <spawn.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <signal.h>
#include <fcntl.h>
#include <unistd.h>
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <memory>
#include <string>
#include <chrono>

#ifndef AEHL_ACQUIRE_AE_PATH
#error exact launch input required
#endif
#ifndef AEHL_ACQUIRE_AE_SHA
#error exact launch digest required
#endif
using namespace aehl::task_control;
namespace {
template<class T> struct CFRef {
    T value; explicit CFRef(T v):value(v){} ~CFRef(){if(value)CFRelease(value);}
    CFRef(const CFRef&)=delete; CFRef& operator=(const CFRef&)=delete;
};
// All output belongs to a regular per-episode diagnostic file. No credentials.
bool emit(const char* event,int pid=0,int code=0,std::uint64_t value=0) {
    const bool ok=std::printf("{\"event\":\"%s\",\"supervisor\":%d,\"pid\":%d,\"code\":%d,\"value\":%llu}\n",
        event,getpid(),pid,code,static_cast<unsigned long long>(value))>0 && std::fflush(stdout)==0;
    return ok;
}
bool self_caller() {
    CFRef<SecTaskRef> task(SecTaskCreateFromSelf(nullptr)); if(!task.value)return false;
    CFErrorRef raw=nullptr;
    CFRef<CFTypeRef> entitlement(SecTaskCopyValueForEntitlement(task.value,CFSTR("com.apple.security.cs.debugger"),&raw));
    CFRef<CFErrorRef> error(raw);
    const bool ok=!error.value && entitlement.value && CFGetTypeID(entitlement.value)==CFBooleanGetTypeID() &&
        CFBooleanGetValue(static_cast<CFBooleanRef>(entitlement.value));
    SecCodeRef raw_code=nullptr; if(SecCodeCopySelf(kSecCSDefaultFlags,&raw_code)!=errSecSuccess)return false;
    CFRef<SecCodeRef> code(raw_code);CFDictionaryRef raw_info=nullptr;
    if(SecCodeCopySigningInformation(code.value,kSecCSSigningInformation,&raw_info)!=errSecSuccess)return false;
    CFRef<CFDictionaryRef> info(raw_info);
    auto hash=static_cast<CFDataRef>(CFDictionaryGetValue(info.value,kSecCodeInfoUnique));
    if(!hash || CFGetTypeID(hash)!=CFDataGetTypeID() || CFDataGetLength(hash)!=20)return false;
    char hex[41]{};auto bytes=CFDataGetBytePtr(hash);
    for(int i=0;i<20;++i)std::snprintf(hex+2*i,3,"%02x",bytes[i]);
    char path[PROC_PIDPATHINFO_MAXSIZE]{};std::uint32_t extent=sizeof path;
    if(_NSGetExecutablePath(path,&extent)!=0)return false;
    // Path is not interpolated into JSON; separate bounded byte record avoids escaping.
    const bool logged=emit(ok?"SELF_DEBUGGER_TRUE":"SELF_DEBUGGER_REFUSED") &&
        std::printf("{\"event\":\"SELF_CDHASH\",\"hex\":\"%s\"}\n",hex)>0 && std::fflush(stdout)==0;
    return ok&&logged;
}
bool file_matches(std::array<std::uint8_t,32>& digest) {
    int fd=open(AEHL_ACQUIRE_AE_PATH,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);if(fd<0)return false;
    struct stat st{};bool ok=!fstat(fd,&st)&&S_ISREG(st.st_mode)&&st.st_size>0&&st.st_size<=64*1024*1024;
    CC_SHA256_CTX hash;ok=ok&&CC_SHA256_Init(&hash)==1;char block[8192];std::size_t total=0;
    while(ok){auto n=read(fd,block,sizeof block);if(n<0&&errno==EINTR)continue;
        if(n<0){ok=false;break;}if(!n)break;total+=static_cast<std::size_t>(n);
        ok=total<=64*1024*1024&&CC_SHA256_Update(&hash,block,static_cast<CC_LONG>(n))==1;}
    close(fd);ok=ok&&total>0&&CC_SHA256_Final(digest.data(),&hash)==1;
    char hex[65]{};for(int i=0;i<32;++i)std::snprintf(hex+2*i,3,"%02x",digest[i]);
    return ok&&std::strcmp(hex,AEHL_ACQUIRE_AE_SHA)==0;
}
// Conservative name guard; no PID-based adoption of an existing instance.
bool no_existing_ae() {
    std::array<pid_t,32768> pids{};int n=proc_listallpids(pids.data(),static_cast<int>(sizeof pids));
    if(n<=0 || n>=static_cast<int>(pids.size()))return false;
    for(int i=0;i<n;++i){if(pids[i]<=0)continue;char name[1024]{};
        if(proc_name(pids[i],name,sizeof name)>0 && std::strcmp(name,"After Effects")==0)return false;}
    return true; // process-list race excluded by no unrelated launches premise
}
class AcquisitionSystemApi final : public AcquisitionApi {
public:
    bool acquisition_admitted() const noexcept override{return true;}
    int acquire(int pid,std::uint32_t* output) override{return task_for_pid(mach_task_self(),pid,output);}
    int pid(std::uint32_t name,int* output) override{return pid_for_task(name,output);}
    int deallocate(std::uint32_t name) override{return mach_port_deallocate(mach_task_self(),name);}
};
static_assert(sizeof(mach_port_t)==sizeof(std::uint32_t) && MACH_PORT_NULL==0 && MACH_PORT_DEAD==UINT32_MAX);
// Dedicated original-child owner. No general PID signalling, task control or destructor cleanup.
class DirectAE final {
public:
    int pid=0; std::uint64_t birth=0;bool spawned=false,reaped=false,uncertain=false;
    bool launch() {
        posix_spawnattr_t attr;posix_spawn_file_actions_t actions;
        int e=posix_spawnattr_init(&attr);if(e)return emit("ATTR_REFUSED",0,e)&&false;
        e=posix_spawn_file_actions_init(&actions);bool action_ok=e==0;
        auto keep=[&](int v){if(!e)e=v;};
        if(!e){sigset_t empty,defaults;sigemptyset(&empty);sigemptyset(&defaults);
            sigaddset(&defaults,SIGCHLD);sigaddset(&defaults,SIGPIPE);
            keep(posix_spawnattr_setsigmask(&attr,&empty));keep(posix_spawnattr_setsigdefault(&attr,&defaults));
            keep(posix_spawnattr_setflags(&attr,POSIX_SPAWN_SETSIGMASK|POSIX_SPAWN_SETSIGDEF|POSIX_SPAWN_CLOEXEC_DEFAULT));
            keep(posix_spawn_file_actions_addopen(&actions,0,"/dev/null",O_RDONLY,0));
            keep(posix_spawn_file_actions_adddup2(&actions,1,1));keep(posix_spawn_file_actions_adddup2(&actions,2,2));}
        std::array<std::string,5> env;const char* keys[]={"HOME","USER","LOGNAME","TMPDIR"};
        char* environment[6]{};std::size_t count=0;
        for(auto key:keys){auto v=getenv(key);if(v){env[count]=std::string(key)+"="+v;environment[count]=env[count].data();++count;}}
        env[count]="PATH=/usr/bin:/bin";environment[count]=env[count].data();
        char* argv[]={const_cast<char*>(AEHL_ACQUIRE_AE_PATH),nullptr};pid_t candidate=-1;
        if(!e){if(!emit("SPAWN_RESERVED"))e=EIO;
            else{e=posix_spawn(&candidate,AEHL_ACQUIRE_AE_PATH,&actions,&attr,argv,environment);
                if(!e){pid=candidate;spawned=true;uncertain=pid<=0;}}}
        if(action_ok)posix_spawn_file_actions_destroy(&actions);posix_spawnattr_destroy(&attr);
        const bool journal_ok=emit("SPAWN_RETURN",pid,e);return journal_ok&&!e&&spawned&&!uncertain;
    }
    bool observe() {
        if(!spawned||reaped||uncertain)return false;
        struct rusage_info_v0 info{};
        int e=proc_pid_rusage(pid,RUSAGE_INFO_V0,reinterpret_cast<rusage_info_t*>(&info));
        if(e||!info.ri_proc_start_abstime||(birth&&birth!=info.ri_proc_start_abstime))return false;
        birth=info.ri_proc_start_abstime;char path[PROC_PIDPATHINFO_MAXSIZE]{};
        int len=proc_pidpath(pid,path,sizeof path);
        return !info.ri_proc_exit_abstime&&len>0&&std::strcmp(path,AEHL_ACQUIRE_AE_PATH)==0;
    }
    bool wait_once() {
        if(!spawned||reaped||uncertain)return false;
        int status=0;auto got=waitpid(pid,&status,WNOHANG);int err=got<0?errno:0;
        if(got==pid&&(WIFEXITED(status)||WIFSIGNALED(status))){reaped=true;
            emit("TERMINAL_REAP",pid,status);return true;}
        if(got<0&&err!=EINTR){uncertain=true;emit("WAIT_UNCERTAIN",pid,err);}
        return false;
    }
    ~DirectAE(){if(spawned&&!reaped)std::terminate();}
};
void pause_service(){std::this_thread::sleep_for(std::chrono::milliseconds(20));}
// Failure ownership never destroyed: unknown reference/child or stuck syscall stays retained.
[[noreturn]] void retain_unknown(){for(;;)pause_service();}
}
int main(int argc,char** argv) {
    if(argc==2&&std::strcmp(argv[1],"--self-entitlement")==0)return self_caller()?0:2;
    if(argc==2&&std::strcmp(argv[1],"--describe")==0){emit("ACQUISITION_ONLY_CANDIDATE");return 0;}
    if(argc!=2||std::strcmp(argv[1],"--original-child-trial")!=0){emit("CLI_REFUSED");return 64;}
    struct stat out{},err{};int input_flags=fcntl(0,F_GETFL);
    if(fstat(1,&out)||fstat(2,&err)||!S_ISREG(out.st_mode)||!S_ISREG(err.st_mode)||
       input_flags<0||fcntl(0,F_SETFL,input_flags|O_NONBLOCK)!=0||!self_caller()||!no_existing_ae())return 70;
    // No competing child reaper; signal mask established before workers.
    struct sigaction sa{};sa.sa_handler=SIG_DFL;sigemptyset(&sa.sa_mask);
    if(sigaction(SIGCHLD,&sa,nullptr))return 70;
    sa.sa_handler=SIG_IGN;if(sigaction(SIGPIPE,&sa,nullptr))return 70;
    sigset_t mask;sigemptyset(&mask);sigaddset(&mask,SIGCHLD);
    if(pthread_sigmask(SIG_BLOCK,&mask,nullptr))return 70;
    OriginalChildIdentity identity{};if(!file_matches(identity.launch_sha256))return 70;
    auto clock=std::make_shared<PendingContinuousClock>();DirectAE child;
    if(!child.launch()){if(child.spawned)retain_unknown();return 71;}
    // Acquiring is separately gated on a blank/exclusive UI check by the controller.
    const auto episode=clock->ticks();identity.episode=episode;
    std::uint64_t sampled=0,deadline=0;mach_timebase_info_data_t timebase{};
    if(!native_deadline(180000000000ULL,sampled,timebase,deadline)){emit("DEADLINE_REFUSED",child.pid);retain_unknown();}
    bool observed=child.observe();if(observed)observed=emit("INITIAL_IMAGE_AND_BIRTH",child.pid,0,child.birth);
    char expected[160];std::snprintf(expected,sizeof expected,"START %d %llu %llu\n",child.pid,
        static_cast<unsigned long long>(child.birth),static_cast<unsigned long long>(episode));
    const bool ready_logged=emit("WAITING_BLANK_START",child.pid,0,episode);
    // Exactly one bounded record, no application quit on EOF; ordinary external quit required.
    char input[160]{};std::size_t have=0;bool start=false,retired=!observed||!ready_logged;
    while(!retired&&!start){if(clock->ticks()>=deadline){retired=true;break;}
        auto n=read(0,input+have,sizeof input-have);int e=n<0?errno:0;
        if(n<0&&(e==EAGAIN||e==EINTR)){pause_service();continue;}
        if(n<=0){retired=true;break;}have+=static_cast<std::size_t>(n);
        if(have==sizeof input){retired=true;break;}
        if(std::memchr(input,'\n',have)){start=have==std::strlen(expected)&&!memcmp(input,expected,have);retired=!start;}
    }
    if(!start||!child.observe()){emit("NO_ACQUISITION",child.pid);while(!child.reaped){child.wait_once();pause_service();}return 2;}
    identity.pid=child.pid;identity.birth=child.birth;
    identity.direct_child=identity.exclusive_unreaped=identity.owned_disposable=true;
    if(!native_deadline(120000000000ULL,sampled,timebase,deadline)){emit("DEADLINE_REFUSED",child.pid);retain_unknown();}
    if(!emit("CALL_READY",child.pid,0,deadline)){while(!child.reaped){child.wait_once();pause_service();}return 74;}
    // Persistent storage is intentionally retained on unknown closure. Construction
    // failure occurs before worker start; never unwind the original child owner.
    OriginalChildAcquisition* persistent=nullptr;
    try {persistent=new OriginalChildAcquisition(std::make_unique<OriginalChildOperations>(std::make_unique<AcquisitionSystemApi>(),identity),clock,identity,deadline);}
    catch(...){emit("OWNER_ALLOCATION_REFUSED",child.pid);retain_unknown();}
    auto& acquisition=*persistent;
    const auto result=acquisition.start();if(result!=Result::Accepted){emit("WORKER_REFUSED",child.pid,static_cast<int>(result));retain_unknown();}
    OriginalAcquisitionSnapshot snapshot{};std::uint64_t revision=UINT64_MAX;bool journal_ok=true,channel_retired=false;
    for(;;){
        // EOF or any additional input irrevocably retires acceptance, not cleanup.
        if(!channel_retired){char extra;auto n=read(0,&extra,1);
            if(n>=0||(errno!=EAGAIN&&errno!=EINTR)){channel_retired=true;acquisition.close();}}
        acquisition.inspect(snapshot);
        if(snapshot.revision!=revision){revision=snapshot.revision;
            journal_ok=emit("ACQUISITION_STATE",child.pid,static_cast<int>(snapshot.phase),static_cast<std::uint64_t>(snapshot.reference))&&journal_ok;
            if(!journal_ok)acquisition.close();}
        if(snapshot.result_accounted)break;
        pause_service();
    }
    try{if(acquisition.join_accounted()!=Result::Accepted)retain_unknown();}
    catch(...){emit("JOIN_UNKNOWN_RETAINED",child.pid);retain_unknown();}
    acquisition.inspect(snapshot);
    for(std::size_t i=0;i<snapshot.receipt_count;++i){const auto& r=snapshot.receipts[i];
        std::printf("{\"event\":\"MACH_RECEIPT\",\"action\":%d,\"returned\":%s,\"code\":%d,\"name\":%u,\"pid\":%d}\n",
            static_cast<int>(r.action),r.returned?"true":"false",r.outcome.code,r.outcome.name,r.outcome.pid);}
    if(std::fflush(stdout))journal_ok=false;
    emit("WORKER_JOINED",child.pid,snapshot.corroboration_succeeded?1:0,snapshot.acquisition_succeeded?1:0);
    if(!snapshot.final_reap_prerequisite){emit("ACCOUNTING_UNKNOWN_RETAINED",child.pid);retain_unknown();}
    emit("WAITING_ORDINARY_QUIT",child.pid);while(!child.reaped){child.wait_once();pause_service();}
    emit("SESSION_CLOSED",child.pid);delete persistent;return journal_ok?0:74;
}
