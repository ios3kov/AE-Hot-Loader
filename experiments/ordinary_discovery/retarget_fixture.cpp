#include <array>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>

// No observer acknowledgements or logging locks in the selected episode.
struct Event { const char* kind; unsigned id, parent, depth; };
static std::array<Event, 64> events;
static unsigned count;
static void log(const char* kind, unsigned id, unsigned parent, unsigned depth) {
    if (count == events.size()) std::_Exit(125);
    events[count++] = {kind, id, parent, depth};
}
extern "C" void aehl_invoke(unsigned, unsigned, unsigned, unsigned);
extern "C" __attribute__((noinline)) void aehl_caught(unsigned id) {
    log("CAUGHT", id, 0, 1);
}
struct Cleanup {
    unsigned id, parent, depth;
    ~Cleanup() { log("CLEANUP", id, parent, depth); }
};
extern "C" __attribute__((noinline)) void aehl_episode(
    unsigned id, unsigned parent, unsigned depth, unsigned mode) {
    log("ENTER", id, parent, depth);
    Cleanup cleanup{id, parent, depth};
    auto storage = std::make_unique<unsigned[]>(1024);
    storage[0] = id;
    std::mutex gate;
    std::atomic<bool> ready{false}, requested{false};
    std::thread worker([&] {
        std::unique_lock<std::mutex> hold(gate);
        ready.store(true, std::memory_order_release);
        while (!requested.load(std::memory_order_acquire)) std::this_thread::yield();
    });
    while (!ready.load(std::memory_order_acquire)) std::this_thread::yield();
    requested.store(true, std::memory_order_release);
    { std::lock_guard<std::mutex> hold(gate); }
    worker.join();
    log("WORKER_PROGRESS", id, parent, depth);
    if (mode == 1 || mode == 2) {
        log("CHILD_CALL", id, parent, depth);
        aehl_invoke(2, id, depth + 1, mode == 2 ? 3 : 0);
        log("CHILD_RETURN", id, parent, depth);
    }
    if (mode == 3) {
        log("BEFORE_THROW", id, parent, depth);
        throw std::runtime_error("owned planned unwind");
    }
    if (storage[0] != id) std::_Exit(126);
    log("NORMAL_RETURN", id, parent, depth);
}

// Explicit BL and continuation, with unwind information through the wrapper.
asm(".text\n.p2align 2\n.globl _aehl_invoke\n_aehl_invoke:\n"
    ".cfi_startproc\nstp x29, x30, [sp, #-16]!\n.cfi_def_cfa_offset 16\n"
    ".cfi_offset w29, -16\n.cfi_offset w30, -8\nmov x29, sp\n.cfi_def_cfa w29, 16\n"
    "Laehl_call:\nbl _aehl_episode\nLaehl_continuation:\n"
    "ldp x29, x30, [sp], #16\n.cfi_def_cfa wsp, 0\nret\n.cfi_endproc\n");

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const std::string mode(argv[1]);
    if (mode != "normal" && mode != "reentry" && mode != "unwind") return 2;
    std::atomic<bool> finished{false};
    std::thread watchdog([&] {
        const auto limit = std::chrono::steady_clock::now() + std::chrono::seconds(12);
        while (!finished.load(std::memory_order_acquire)) {
            if (std::chrono::steady_clock::now() > limit) std::_Exit(124);
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
    });
    try { aehl_invoke(1, 0, 1, mode == "normal" ? 0 : mode == "reentry" ? 1 : 2); }
    catch (const std::runtime_error&) { aehl_caught(1); }
    aehl_invoke(3, 0, 1, 0);
    finished.store(true, std::memory_order_release);
    watchdog.join();
    for (unsigned i = 0; i < count; ++i)
        std::printf("{\"kind\":\"%s\",\"id\":%u,\"parent\":%u,\"depth\":%u}\n",
                    events[i].kind, events[i].id, events[i].parent, events[i].depth);
    return 0;
}
