#include <array>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <memory>
#include <mutex>
#include <thread>
#include <unistd.h>

struct Result { unsigned long long id, outcome; };
struct FixtureException {};
struct Event { const char* kind; unsigned long long id, parent, depth, outcome; };
static std::array<Event, 48> events;
static unsigned count;
static const char* choice_path;
static void log(const char* kind, unsigned long long id, unsigned long long parent,
                unsigned long long depth, unsigned long long outcome = 0) {
    if (count == events.size()) std::_Exit(125);
    events[count++] = {kind, id, parent, depth, outcome};
}
struct Cleanup {
    unsigned long long id, parent, depth;
    ~Cleanup() { log("CLEANUP", id, parent, depth); }
};
static void progress(unsigned long long id, unsigned long long parent, unsigned long long depth) {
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
}
extern "C" Result aehl_outer_wrapper(unsigned long long, unsigned long long, unsigned long long, unsigned long long);
extern "C" Result aehl_child_wrapper(unsigned long long, unsigned long long, unsigned long long, unsigned long long);
extern "C" __attribute__((noinline)) Result aehl_child(
    unsigned long long id, unsigned long long parent, unsigned long long depth, unsigned long long) {
    log("ENTER", id, parent, depth);
    Cleanup cleanup{id, parent, depth};
    auto allocation = std::make_unique<unsigned long long[]>(1024);
    allocation[0] = id;
    progress(id, parent, depth);
    // The supervisor publishes this choice only after the admitted child-entry
    // stop. No outcome argument or receipt is supplied to the collector.
    char choice = 0;
    for (;;) {
        int fd = open(choice_path, O_RDONLY | O_CLOEXEC);
        if (fd < 0) std::_Exit(126);
        const auto bytes = read(fd, &choice, 1);
        close(fd);
        if (bytes == 1) break;
        if (bytes < 0) std::_Exit(126);
        std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
    log("CHOICE", id, parent, depth, choice == 'T');
    if (choice == 'T') {
        log("BEFORE_THROW", id, parent, depth);
        throw FixtureException{};
    }
    if (choice != 'N' || allocation[0] != id) std::_Exit(127);
    log("NORMAL_RETURN", id, parent, depth);
    return {id, 0};
}
extern "C" __attribute__((noinline)) Result aehl_outer(
    unsigned long long id, unsigned long long parent, unsigned long long depth, unsigned long long) {
    log("ENTER", id, parent, depth);
    Cleanup cleanup{id, parent, depth};
    progress(id, parent, depth);
    unsigned long long outcome = 0;
    try {
        const auto child = aehl_child_wrapper(2, id, depth + 1, 0);
        if (child.id != 2 || child.outcome != 0) std::_Exit(127);
        log("CHILD_RETURNED", id, parent, depth);
    } catch (const FixtureException&) {
        outcome = 1;
        log("CHILD_CAUGHT", id, parent, depth, outcome);
    }
    log("OUTER_NORMAL", id, parent, depth, outcome);
    return {id, outcome};
}

// Internal sites have no global labels that could split compact-unwind regions.
#define WRAPPER(NAME, TARGET) \
    ".text\n.p2align 2\n.globl _" NAME "\n_" NAME ":\n.cfi_startproc\n" \
    "stp x29, x30, [sp, #-16]!\n.cfi_def_cfa_offset 16\n" \
    ".cfi_offset w29, -16\n.cfi_offset w30, -8\nmov x29, sp\n.cfi_def_cfa w29, 16\n" \
    "bl _" TARGET "\nldp x29, x30, [sp], #16\n.cfi_def_cfa wsp, 0\nret\n.cfi_endproc\n"
asm(WRAPPER("aehl_outer_wrapper", "aehl_outer") WRAPPER("aehl_child_wrapper", "aehl_child"));

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    choice_path = argv[1];
    std::atomic<bool> finished{false};
    std::thread watchdog([&] {
        const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(12);
        while (!finished.load(std::memory_order_acquire)) {
            if (std::chrono::steady_clock::now() > deadline) std::_Exit(124);
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
    });
    const auto result = aehl_outer_wrapper(1, 0, 1, 0);
    log("DRIVER_RESULT", result.id, 0, 1, result.outcome);
    finished.store(true, std::memory_order_release);
    watchdog.join();
    for (unsigned i = 0; i < count; ++i)
        std::printf("{\"kind\":\"%s\",\"id\":%llu,\"parent\":%llu,\"depth\":%llu,\"outcome\":%llu}\n",
                    events[i].kind, events[i].id, events[i].parent, events[i].depth, events[i].outcome);
    return result.id == 1 && result.outcome <= 1 ? 0 : 3;
}
