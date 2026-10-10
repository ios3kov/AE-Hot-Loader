// Owned disposable process only. SIGSTOP is a cooperative release boundary.
#include <cstdint>
#include <cstdio>
#include <csignal>
#include <pthread.h>
#include <unistd.h>

struct Anchor {
    uint64_t episode, call, thread, key, function, pair, fp, sp, site;
};
static_assert(sizeof(Anchor) == 72, "explicit owned anchor extent");
extern "C" void sw_load(const uint64_t*, const Anchor*);
extern "C" char sw_consumer;
asm(".text\n.p2align 2\n.globl _sw_load\n_sw_load:\n"
    "stp x29,x30,[sp,#-16]!\nmov x29,sp\n"
    "ldr q0,[x0]\n.globl _sw_consumer\n_sw_consumer:\n"
    "mov x2,v0.d[0]\nldp x29,x30,[sp],#16\nret\n");

extern "C" __attribute__((noinline)) int sw_invoke() {
    alignas(16) const uint64_t pair[2] = {0x1122334455667788ULL, 0x99aabbccddeeff00ULL};
    uint64_t thread = 0, sp = 0;
    if (pthread_threadid_np(nullptr, &thread) != 0) return 3;
    asm volatile("mov %0,sp" : "=r"(sp));
    const Anchor anchor = {0x53575445524d3031ULL, 1, thread, 1,
        reinterpret_cast<uint64_t>(&sw_load), reinterpret_cast<uint64_t>(pair),
        reinterpret_cast<uint64_t>(__builtin_frame_address(0)), sp,
        reinterpret_cast<uint64_t>(&sw_consumer)};
    std::printf("READY %llx %llu\n", static_cast<unsigned long long>(reinterpret_cast<uint64_t>(&anchor)),
                static_cast<unsigned long long>(thread));
    std::fflush(stdout);
    if (raise(SIGSTOP) != 0) return 4;
    sw_load(pair, &anchor); // exactly one direct call; terminal observer never resumes the consumer
    return 0;
}
int main() { return sw_invoke(); }
