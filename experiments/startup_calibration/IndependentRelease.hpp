#pragma once
// Owned inherited one-way pipe only; creation/provenance remains a launcher gate.
#include "TerminalReaderGate.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <cerrno>
#include <cstdlib>
#include <fcntl.h>
#include <poll.h>
#include <string>
#include <sys/stat.h>
#include <unistd.h>

namespace startup_terminal {
inline int ReleaseDescriptorFromEnvironment() {
    const char* value=std::getenv("AEHL_INDEPENDENT_RELEASE_FD");
    if(!value || !*value) throw Refusal("missing inherited RELEASE pipe");
    unsigned number=0;
    for(std::size_t i=0;value[i];++i) {
        if(i>=10 || value[i]<'0' || value[i]>'9' || number>214748364u ||
           (number==214748364u && value[i]>'7')) throw Refusal("invalid RELEASE descriptor");
        number=number*10u+static_cast<unsigned>(value[i]-'0');
    }
    return static_cast<int>(number);
}
inline std::string AnchorDigest(const Anchor& anchor) {
    std::string canonical="AEHL-ANCHOR-1\n";
    for(auto word:anchor) canonical+=std::to_string(word)+"\n";
    unsigned char digest[CC_SHA256_DIGEST_LENGTH]{};
    CC_SHA256(canonical.data(),static_cast<CC_LONG>(canonical.size()),digest);
    constexpr char hex[]="0123456789abcdef";
    std::string result; result.reserve(64);
    for(auto byte:digest) { result+=hex[byte>>4];result+=hex[byte&15]; }
    return result;
}
inline std::string ReleaseFrame(const std::string& nonce,std::uint64_t pid,
    std::uint64_t birth,const Anchor& anchor,Clock::time_point deadline) {
    if(nonce.size()!=32 || nonce.find_first_not_of("0123456789abcdef")!=nonce.npos ||
       !pid || !birth || !anchor[1] || !anchor[2] || !anchor[3] || !anchor[5])
        throw Refusal("invalid RELEASE identity");
    std::string result="AEHL-RELEASE-1\nnonce="+nonce+"\npid="+std::to_string(pid)+
        "\nbirth="+std::to_string(birth)+"\ndeadline_ns="+
        std::to_string(deadline.time_since_epoch().count())+"\n";
    for(std::size_t i=0;i<anchor.size();++i)
        result+="word"+std::to_string(i)+"="+std::to_string(anchor[i])+"\n";
    return result+"anchor_sha256="+AnchorDigest(anchor)+"\nEND\n";
}
class ReleasePipe {
    int fd_=-1;
    bool consumed_=false;
public:
    explicit ReleasePipe(int inherited) {
        struct stat info{};
        const int flags=fcntl(inherited,F_GETFL);
        if(inherited<3 || flags<0 || (flags&O_ACCMODE)!=O_RDONLY ||
           fstat(inherited,&info)!=0 || !S_ISFIFO(info.st_mode))
            throw Refusal("invalid inherited RELEASE pipe");
        fd_=fcntl(inherited,F_DUPFD_CLOEXEC,3);
        if(fd_<0) throw Refusal("RELEASE pipe duplicate failed");
        if(fcntl(fd_,F_SETFL,flags|O_NONBLOCK)!=0) {
            close(fd_);fd_=-1;throw Refusal("RELEASE nonblocking failed");
        }
    }
    ~ReleasePipe() { if(fd_>=0) close(fd_); }
    ReleasePipe(const ReleasePipe&)=delete;
    ReleasePipe& operator=(const ReleasePipe&)=delete;
    bool Consume(const std::string& expected,Clock::time_point deadline) {
        if(consumed_ || expected.empty() || expected.size()>1024) return false;
        consumed_=true; // Even a partial/error attempt consumes the episode.
        std::string received; received.reserve(expected.size());
        for(;;) {
            const auto now=Clock::now();
            if(now>=deadline) return false;
            const auto remaining=std::chrono::duration_cast<std::chrono::milliseconds>(deadline-now).count();
            // Short waits never renew the original deadline; EOF is mandatory.
            pollfd item{fd_,POLLIN,0};
            const int ready=poll(&item,1,static_cast<int>(remaining>100?100:remaining+1));
            if(ready<0) { if(errno==EINTR) continue;return false; }
            if(!ready) continue;
            if(item.revents&(POLLERR|POLLNVAL)) return false;
            char bytes[128];
            const auto n=read(fd_,bytes,sizeof(bytes));
            if(n<0) { if(errno==EINTR || errno==EAGAIN) continue;return false; }
            if(n==0) return Clock::now()<deadline && received==expected;
            if(received.size()+static_cast<std::size_t>(n)>expected.size()) return false;
            received.append(bytes,static_cast<std::size_t>(n));
        }
    }
};
} // namespace startup_terminal
