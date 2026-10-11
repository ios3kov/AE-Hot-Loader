#include "SessionChannels.hpp"
#include <cstdio>
#include <cstring>
int main(int argc,char**argv){
    if(argc!=2||std::strcmp(argv[1],"--describe")!=0){std::fputs("{\"status\":\"BLOCKED_BEFORE_LAUNCH\",\"AE_allowed\":false}\n",stderr);return 64;}
    aehl::task_control::PreparedSessionOperations factory;
    auto op=factory.make({});
    if(op->admitted()||op->acquire(101).completion!=aehl::task_control::Completion::Unavailable||
       op->dispose(42).completion!=aehl::task_control::Completion::Unavailable)return 70;
    std::puts("{\"status\":\"SESSION_OWNER_PREPARATION_ONLY\",\"AE_allowed\":false,\"native_acquisition\":\"NOT_RUN\",\"native_child\":\"NOT_ADMITTED\",\"approval_consumed\":false}");return 0;
}
