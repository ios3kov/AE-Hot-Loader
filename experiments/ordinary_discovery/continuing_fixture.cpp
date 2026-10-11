// New continuation contract. Existing terminal fixture/binary remain untouched.
#include <cstdint>
#include <cstdio>
#include <csignal>
#include <pthread.h>
struct Anchor { uint64_t episode, call, thread, key, function, pair, fp, sp, site; };
static_assert(sizeof(Anchor)==72,"explicit anchor");
extern "C" uint64_t sw_load(const uint64_t*,const Anchor*);
extern "C" char sw_consumer;
asm(".text\n.p2align 2\n.globl _sw_load\n_sw_load:\n"
    "stp x29,x30,[sp,#-16]!\nmov x29,sp\nldr q0,[x0]\n"
    ".globl _sw_consumer\n_sw_consumer:\nmov x0,v0.d[0]\n"
    "ldp x29,x30,[sp],#16\nret\n");
struct Result { int status; uint64_t value; };
extern "C" __attribute__((noinline)) Result sw_invoke() {
    alignas(16) const uint64_t pair[2]={0x1122334455667788ULL,0x99aabbccddeeff00ULL};
    uint64_t thread=0,sp=0;
    if(pthread_threadid_np(nullptr,&thread)!=0)return {3,0};
    asm volatile("mov %0,sp":"=r"(sp));
    const Anchor anchor={0x53575445524d3031ULL,1,thread,1,
        reinterpret_cast<uint64_t>(&sw_load),reinterpret_cast<uint64_t>(pair),
        reinterpret_cast<uint64_t>(__builtin_frame_address(0)),sp,
        reinterpret_cast<uint64_t>(&sw_consumer)};
    std::printf("READY %llx %llu\n",static_cast<unsigned long long>(reinterpret_cast<uint64_t>(&anchor)),static_cast<unsigned long long>(thread));
    std::fflush(stdout);
    if(raise(SIGSTOP)!=0)return {4,0};
    const uint64_t value=sw_load(pair,&anchor);
    const int status=value==0x1122334455667788ULL?0:2;
    std::printf("RETURN 1 1 %d %016llx\n",status,static_cast<unsigned long long>(value));
    std::fflush(stdout);
    return {status,value};
}
extern "C" __attribute__((noinline)) Result owned_callback() {
    const Result result=sw_invoke();
    std::printf("SCOPE_COMPLETE 1 1 %d %016llx\n",result.status,static_cast<unsigned long long>(result.value));
    std::fflush(stdout);
    return result;
}
extern "C" __attribute__((noinline)) int next_callback(Result result) {
    std::printf("NEXT_CALLBACK 1 1 %d %016llx\n",result.status,static_cast<unsigned long long>(result.value));
    std::fflush(stdout);
    return result.status;
}
int main() {
    const Result result=owned_callback();
    return next_callback(result); // outside the preceding callback, no second load
}
