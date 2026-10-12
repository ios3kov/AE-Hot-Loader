#include "NativeSessionChild.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <libproc.h>
#include <signal.h>
#include <spawn.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <unistd.h>

namespace aehl::task_control {
static bool pipe_high(int& reader,int& writer) noexcept {
    int p[2];if(pipe(p))return false;
    reader=fcntl(p[0],F_DUPFD_CLOEXEC,32);writer=fcntl(p[1],F_DUPFD_CLOEXEC,32);
    close(p[0]);close(p[1]);return reader>=0&&writer>=0;
}
static bool nonblocking(int fd) noexcept {int f=fcntl(fd,F_GETFL);return f>=0&&fcntl(fd,F_SETFL,f|O_NONBLOCK)==0;}
bool NativeSessionChild::prepare_supervisor_signals() noexcept {
    // Dedicated supervisor only; process-wide contract established before workers.
    struct sigaction a{};a.sa_handler=SIG_DFL;sigemptyset(&a.sa_mask);
    if(sigaction(SIGCHLD,&a,nullptr))return false;
    a.sa_handler=SIG_IGN;if(sigaction(SIGPIPE,&a,nullptr))return false;
    sigset_t mask;sigemptyset(&mask);sigaddset(&mask,SIGCHLD);
    return pthread_sigmask(SIG_BLOCK,&mask,nullptr)==0;
}
NativeSessionChild::NativeSessionChild(std::string path,std::array<std::uint8_t,32> expected,int diagnostic,Mode mode,std::uint64_t episode,bool automatic_shutdown)
    :path_(std::move(path)),expected_digest_(expected),automatic_shutdown_(automatic_shutdown),mode_(mode),episode_(episode),owner_(std::this_thread::get_id()) {
    // Duplicate a caller-owned regular write descriptor before spawn. No implicit stderr sink.
    struct stat st{};const int f=fcntl(diagnostic,F_GETFL);
    if(diagnostic>2&&f>=0&&(f&O_ACCMODE)==O_WRONLY&&!fstat(diagnostic,&st)&&S_ISREG(st.st_mode))
        diagnostic_=fcntl(diagnostic,F_DUPFD_CLOEXEC,32);
    prepared_=diagnostic_>=0&&setup();
}
void NativeSessionChild::close_fd(int& fd) noexcept {if(fd>=0)close(fd);fd=-1;}
NativeSessionChild::~NativeSessionChild(){
    // Never silently abandon an actual unreaped child; caller must retain this scope.
    if(attempted_&&!no_child_&&!reaped_)std::terminate();
    close_fd(command_read_);close_fd(command_write_);close_fd(reply_read_);close_fd(reply_write_);close_fd(artifact_);close_fd(diagnostic_);
}
bool NativeSessionChild::on_owner() const noexcept{return owner_==std::this_thread::get_id();}
void NativeSessionChild::note(const char* e,int code,int error,int status,std::uint64_t value,int peer_pid,int peer_ppid) noexcept {
    if(event_count_==events_.size()){overflow_=true;return;}
    events_[event_count_++]={e,code,error,pid_,status,value,peer_pid,peer_ppid};
}
bool NativeSessionChild::setup() noexcept {
    if(path_.empty()||path_[0]!='/'||!episode_)return false;
    artifact_=open(path_.c_str(),O_RDONLY|O_CLOEXEC|O_NOFOLLOW);struct stat st{};
    if(artifact_<0||fstat(artifact_,&st)||!S_ISREG(st.st_mode)||st.st_size<=0||st.st_size>16*1024*1024)return false;
    CC_SHA256_CTX c;if(CC_SHA256_Init(&c)!=1)return false;char b[4096];std::size_t total=0;
    for(;;){auto n=read(artifact_,b,sizeof b);if(n<0&&errno==EINTR)continue;if(n<0)return false;if(!n)break;
        total+=static_cast<std::size_t>(n);if(total>16*1024*1024||CC_SHA256_Update(&c,b,static_cast<CC_LONG>(n))!=1)return false;}
    if(!total||CC_SHA256_Final(digest_.data(),&c)!=1||digest_!=expected_digest_)return false;
    return pipe_high(command_read_,command_write_)&&pipe_high(reply_read_,reply_write_)&&
        nonblocking(command_write_)&&nonblocking(reply_read_);
}
BindResult NativeSessionChild::bind(ChildBinding& b) noexcept {
    if(!on_owner()||attempted_)return BindResult::Unknown;
    attempted_=true;
    struct sigaction actual{}, pipe_action{};sigset_t mask;
    if(!prepared_||sigaction(SIGCHLD,nullptr,&actual)||actual.sa_handler!=SIG_DFL||
        (actual.sa_flags&SA_NOCLDWAIT)||sigaction(SIGPIPE,nullptr,&pipe_action)||pipe_action.sa_handler!=SIG_IGN||pthread_sigmask(SIG_SETMASK,nullptr,&mask)||sigismember(&mask,SIGCHLD)!=1){
        no_child_=true;note("PRESPAWN_REFUSAL");return BindResult::NoChild;}
    posix_spawnattr_t attr;posix_spawn_file_actions_t actions;
    int code=posix_spawnattr_init(&attr);bool attr_ok=code==0,actions_ok=false;
    if(!code){code=posix_spawn_file_actions_init(&actions);actions_ok=code==0;}
    auto keep=[&](int v){if(!code)code=v;};
    if(!code){sigset_t empty,defaults;sigemptyset(&empty);sigemptyset(&defaults);sigaddset(&defaults,SIGCHLD);sigaddset(&defaults,SIGPIPE);
        keep(posix_spawnattr_setsigmask(&attr,&empty));keep(posix_spawnattr_setsigdefault(&attr,&defaults));
        keep(posix_spawnattr_setflags(&attr,POSIX_SPAWN_SETSIGMASK|POSIX_SPAWN_SETSIGDEF|POSIX_SPAWN_CLOEXEC_DEFAULT));
        keep(posix_spawn_file_actions_addopen(&actions,0,"/dev/null",O_RDONLY,0));
        keep(posix_spawn_file_actions_addopen(&actions,1,"/dev/null",O_WRONLY,0));
        keep(posix_spawn_file_actions_adddup2(&actions,diagnostic_,2));
        keep(posix_spawn_file_actions_adddup2(&actions,command_read_,3));
        keep(posix_spawn_file_actions_adddup2(&actions,reply_write_,4));}
    char episode[32],mode[8];snprintf(episode,sizeof episode,"%llu",static_cast<unsigned long long>(episode_));
    snprintf(mode,sizeof mode,"%d",static_cast<int>(mode_));
    char* argv[]={const_cast<char*>(path_.c_str()),mode,episode,nullptr};
    char env[]="AEHL_CONTROL_CHILD=1";char path_env[]="PATH=/usr/bin:/bin";char* environment[]={env,path_env,nullptr};pid_t candidate=-1;
    if(!code){note("SPAWN_CALL");code=posix_spawn(&candidate,mode_==Mode::SpawnFailure?"/dev/null/aehl-control-child":path_.c_str(),&actions,&attr,argv,environment);
        // Record native ownership before any post-spawn work.
        if(!code){pid_=candidate;uncertain_=pid_<=0;}else no_child_=true;
        note("SPAWN_RETURN",code);}
    else{no_child_=true;note("SPAWN_SETUP_REFUSAL",code);}
    if(actions_ok)posix_spawn_file_actions_destroy(&actions);if(attr_ok)posix_spawnattr_destroy(&attr);
    close_fd(command_read_);close_fd(reply_write_);
    b.pid=pid_;b.episode=episode_;b.image_sha256=digest_;b.direct_child=!uncertain_&&!no_child_;b.exclusive_unreaped=b.direct_child;
    b.owned_disposable=b.direct_child;b.image_continuous=false;
    if(no_child_)return BindResult::NoChild;if(uncertain_)return BindResult::Unknown;
    return BindResult::Pending;
}
int NativeSessionChild::owned_pid() const noexcept {return on_owner()?pid_:0;}
bool NativeSessionChild::wait_authority_intact() const noexcept{return on_owner()&&attempted_&&!no_child_&&!uncertain_&&!reaped_&&pid_>0;}
BindResult NativeSessionChild::progress_binding(ChildBinding& b) noexcept {
    if(!wait_authority_intact()||retired_)return BindResult::Unknown;
    if(binding_result_!=BindResult::Pending)return binding_result_;
    struct rusage_info_v0 info{};int code=proc_pid_rusage(pid_,RUSAGE_INFO_V0,reinterpret_cast<rusage_info_t*>(&info));
    const int error=code?errno:0;++metadata_queries_;
    if(code||!birth_||(!exit_observed_&&info.ri_proc_exit_abstime))note("BIRTH_QUERY",code,error,0,code?0:info.ri_proc_start_abstime);
    exit_observed_=exit_observed_||(!code&&info.ri_proc_exit_abstime);
    if(code||!info.ri_proc_start_abstime||(birth_&&birth_!=info.ri_proc_start_abstime))return binding_result_=BindResult::Refused;
    birth_=info.ri_proc_start_abstime;b.birth=birth_;
    auto n=read(reply_read_,bytes_.data()+have_,bytes_.size()-have_);const int read_error=n<0?errno:0;
    // No event on transient empty reads: avoid filling the fixed evidence buffer.
    if(n<0&&(read_error==EAGAIN||read_error==EINTR))return BindResult::Pending;
    note("HELLO_READ",static_cast<int>(n),read_error);
    if(n<=0)return binding_result_=BindResult::Refused;
    have_+=static_cast<std::size_t>(n);if(have_!=bytes_.size())return BindResult::Pending;
    ControlHello hello{};memcpy(&hello,bytes_.data(),sizeof hello);have_=0;
    note("HELLO",0,0,0,hello.mode,hello.pid,hello.ppid);
    if(hello.magic!=control_build_token||hello.token!=control_build_token||hello.episode!=episode_||hello.pid!=pid_||hello.ppid!=getpid())return binding_result_=BindResult::Refused;
    if(hello.mode==2&&!pre_exec_){pre_exec_=true;return BindResult::Pending;}
    if(hello.mode!=0||pre_exec_)return binding_result_=BindResult::Refused;
    return binding_result_=BindResult::ControlBound;
}
bool NativeSessionChild::request_exit() noexcept {
    if(!wait_authority_intact()||exit_attempted_||retired_)return false;
    exit_attempted_=true;const char q='Q';auto n=write(command_write_,&q,1);const int error=n<0?errno:0;
    note("SHUTDOWN_WRITE",static_cast<int>(n),error);close_fd(command_write_);return n==1;
}
void NativeSessionChild::retire_commands() noexcept {
    if(!on_owner())return;retired_=true;close_fd(command_write_);close_fd(reply_read_);
}
WaitReceipt NativeSessionChild::wait_exact_nonblocking(int requested) noexcept {
    if(!wait_authority_intact()||requested!=pid_)return {Completion::Unavailable,0,0,0};
    ++waits_;int status=0;auto result=waitpid(pid_,&status,WNOHANG);const int error=result<0?errno:0;
    // Retire inside adapter before returning/logging the terminal receipt.
    if(result==pid_&&(WIFEXITED(status)||WIFSIGNALED(status))){reaped_=true;retire_commands();}
    else if(result<0&&error!=EINTR){uncertain_=true;retire_commands();}
    if(result==0&&running_waits_++==0)note("WAIT_RUNNING");
    if(result!=0)note("WAIT_RETURN",result,error,result==pid_?status:0);
    return {Completion::Returned,result,error,result==pid_?status:0};
}
} // namespace aehl::task_control
