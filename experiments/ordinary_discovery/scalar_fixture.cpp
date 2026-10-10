// Owned control only. The assembly windows mirror selected transfer instructions,
// not Adobe object layouts or an Adobe ownership contract.
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <thread>

extern "C" void scalar_plug(void*, uint64_t);
extern "C" void scalar_flt(void*, const void*);
asm(R"(
.text
.globl _scalar_plug
_scalar_plug:
 stp x19, x30, [sp, #-16]!
 mov x19, x0
 mov x0, x1
.globl _scalar_plug_start
_scalar_plug_start:
 stp xzr, xzr, [x19, #0x50]
 str x0, [x19, #0x48]
.globl _scalar_plug_end
_scalar_plug_end:
 ldp x19, x30, [sp], #16
 ret
.globl _scalar_flt
_scalar_flt:
 stp x19, x30, [sp, #-16]!
.globl _scalar_flt_start
_scalar_flt_start:
 ldp x9, x8, [x1]
 cbz x8, 1f
 add x10, x8, #8
 mov w11, #1
 ldadd w11, w10, [x10]
1:
 ldr x19, [x0, #0xc8]
 stp x9, x8, [x0, #0xc0]
.globl _scalar_flt_end
_scalar_flt_end:
 ldp x19, x30, [sp], #16
 ret
)");

int main() {
    std::atomic<bool> running{true}, ready{false};
    std::atomic<uint64_t> ticks{0};
    std::thread worker([&] {
        ready.store(true);
        while (running.load()) ticks.fetch_add(1);
    });
    while (!ready.load()) std::this_thread::yield();
    alignas(16) uint64_t destination[32]{};
    alignas(16) uint64_t owner[2]{0, 41};
    uint64_t pair[2]{0x12345678, 0};
    scalar_plug(destination, 0x11223344);
    bool good = destination[9] == 0x11223344 && destination[10] == 0 && destination[11] == 0;
    scalar_flt(destination, pair);
    good = good && destination[24] == pair[0] && destination[25] == 0;
    pair[1] = reinterpret_cast<uint64_t>(owner);
    scalar_flt(destination, pair);
    good = good && destination[24] == pair[0] && destination[25] == pair[1] && owner[1] == 42;
    scalar_plug(destination, 0x55667788);
    good = good && destination[9] == 0x55667788;
    running.store(false); worker.join();
    std::printf("%s branches=2 atomic_old=41 atomic_new=42 worker_ticks=%llu\n",
                good ? "PASS_OWNED_VALUES" : "FAIL", static_cast<unsigned long long>(ticks.load()));
    return good ? 0 : 1;
}
