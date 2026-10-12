// Only controlled modes; normal/delayed topology has no exec/fork/handoff.
#include "NativeSessionChild.hpp"
#include <cerrno>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
using namespace aehl::task_control;
static bool hello(std::uint64_t episode,std::uint64_t mode){
    ControlHello h{control_build_token,control_build_token,episode,getpid(),getppid(),mode};
    auto n=write(4,&h,sizeof h);return n==static_cast<ssize_t>(sizeof h);
}
int main(int argc,char** argv){
    if(argc!=3||!getenv("AEHL_CONTROL_CHILD")||strcmp(getenv("AEHL_CONTROL_CHILD"),"1"))return 64;
    char* end=nullptr;long mode=strtol(argv[1],&end,10);if(!end||*end||mode<0||mode>5)return 64;
    auto episode=strtoull(argv[2],&end,10);if(!end||*end||!episode)return 64;
    if(fcntl(3,F_GETFD)<0||fcntl(4,F_GETFD)<0)return 65;
    if(mode==1)return 23;
    if(mode==3){
        if(!hello(episode,2))return 66;
        char next[]="5";char* args[]={argv[0],next,argv[2],nullptr};char env[]="AEHL_CONTROL_CHILD=1";char path_env[]="PATH=/usr/bin:/bin";char* environment[]={env,path_env,nullptr};
        execve(argv[0],args,environment);return 67;
    }
    if(mode!=2&&!hello(episode,mode==5?1:0))return 68;
    for(;;){char q=0;auto n=read(3,&q,1);if(n<0&&errno==EINTR)continue;
        if(n==0)return 19; // Protocol EOF is an explicit terminal disposition, not success.
        if(n!=1)return 69;
        if(q=='Q')return 17;
        return 70;
    }
}
