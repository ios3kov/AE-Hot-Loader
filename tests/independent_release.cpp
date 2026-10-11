#include "../experiments/startup_calibration/IndependentRelease.hpp"
#include <cassert>
#include <cstring>
#include <iostream>
using namespace startup_terminal;
static int calls=0;
static const std::string nonce(32,'a'); // Public owned-fixture value, not host credentials.
int Match(int key,char* output) { ++calls;std::strcpy(output,"marker");return key; }
void Send(int fd,const std::string& message) {
    assert(write(fd,message.data(),message.size())==static_cast<ssize_t>(message.size()));
    assert(close(fd)==0);
}
int main(int argc,char** argv) {
    if(argc==3 && std::strcmp(argv[1],"--inherited")==0) {
        ReleasePipe pipe(std::stoi(argv[2]));
        char output[16]{};
        Context context{5,1,Clock::now()+std::chrono::seconds(2),
            [&](const Anchor*,const Anchor& anchor) {
                std::cout<<ReleaseFrame(nonce,getpid(),1,anchor,context.deadline)<<std::flush;
            },[]{return true;},[]{return 0;},
            [&](const Anchor& anchor,Clock::time_point deadline) {
                return pipe.Consume(ReleaseFrame(nonce,getpid(),1,anchor,deadline),deadline);
            }};
        Scope scope(context);
        try { Invoke(&Match,7,output); } catch(const Refusal&) {}
        std::cout<<"CALLS="<<calls<<"\n";
        return 0;
    }
    for(int mode=0;mode<19;++mode) {
        int fds[2];assert(::pipe(fds)==0);
        ReleasePipe pipe(fds[0]);
        char output[16]{};calls=0;
        Context context{5,1,Clock::now()+std::chrono::milliseconds(40),
            [](const Anchor*,const Anchor&){},[]{return true;},[]{return 0;},
            [&](const Anchor& anchor,Clock::time_point deadline) {
                auto changed=anchor;auto n=nonce;std::uint64_t pid=getpid(),birth=1;
                auto selected=deadline;
                if(mode==1) n[0]='b';
                if(mode==2) ++pid;
                if(mode==3) ++birth;
                if(mode>=4 && mode<=10) ++changed[static_cast<std::size_t>(mode-3)];
                if(mode==17) ++changed[8];
                if(mode==18) ++changed[0];
                if(mode==11) selected+=std::chrono::nanoseconds(1);
                auto frame=ReleaseFrame(n,pid,birth,changed,selected);
                if(mode==12) frame+=frame; // Duplicate before EOF.
                if(mode==13) frame.resize(frame.size()-5);
                if(mode==14) frame.clear(); // EOF without message.
                if(mode==15) frame[frame.find("anchor_sha256=")+14]='z';
                if(mode==16) { // No EOF: the original deadline must refuse, never renew.
                    const auto expected=ReleaseFrame(nonce,getpid(),1,anchor,deadline);
                    assert(write(fds[1],expected.data(),expected.size())==static_cast<ssize_t>(expected.size()));
                    const auto accepted=pipe.Consume(expected,deadline);
                    assert(close(fds[1])==0);return accepted;
                }
                Send(fds[1],frame);
                const auto expected=ReleaseFrame(nonce,getpid(),1,anchor,deadline);
                const bool result=pipe.Consume(expected,deadline);
                assert(!pipe.Consume(expected,deadline)); // Even refusal is one-shot.
                return result;
            }};
        Scope scope(context);
        bool refused=false;
        try { Invoke(&Match,7,output); } catch(const Refusal&) {refused=true;}
        assert(refused==(mode!=0));assert(calls==(mode==0));
        assert(context.state==(mode==0?State::Completed:State::Refused));
        assert(close(fds[0])==0);
    }
    unsetenv("AEHL_INDEPENDENT_RELEASE_FD");
    try {ReleaseDescriptorFromEnvironment();assert(false);} catch(const Refusal&) {}
    for(const char* text:{"-1","3x","2147483648","9999999999999999"}) {
        setenv("AEHL_INDEPENDENT_RELEASE_FD",text,1);
        try {ReleaseDescriptorFromEnvironment();assert(false);} catch(const Refusal&) {}
    }
    int fds[2];assert(::pipe(fds)==0);
    try {ReleasePipe invalid(fds[1]);assert(false);} catch(const Refusal&) {}
    close(fds[0]);close(fds[1]);
    std::cout<<"PASS_INDEPENDENT_RELEASE_19_PATHS\n";
}
