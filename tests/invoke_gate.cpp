#include "../experiments/startup_calibration/InvokeGate.hpp"
#include <cassert>
#include <algorithm>
#include <cstring>
#include <iostream>
#include <thread>
#include <unistd.h>

int calls = 0;
int Match(int key, char* output) {
    assert(key == 796); ++calls; std::strcpy(output, "owned"); return 0;
}
int Throws(int, char*) { ++calls; throw std::runtime_error("fixture exception"); }
struct Channel {
    int fd[2];
    Channel() { assert(socketpair(AF_UNIX, SOCK_DGRAM, 0, fd) == 0); }
    ~Channel() { close(fd[0]); close(fd[1]); }
    void Release(std::uint64_t kind = 1, std::uint64_t episode = 17, std::uint64_t call = 23) {
        auto bytes = invoke_gate::Encode<3>({kind, episode, call});
        assert(send(fd[1], bytes.data(), bytes.size(), MSG_DONTWAIT) == ssize_t(bytes.size()));
    }
    invoke_gate::Anchor Ready(std::uint64_t* location) {
        pollfd p{fd[1], POLLIN, 0};
        assert(poll(&p, 1, 1000) == 1);
        std::array<unsigned char, 81> buffer{};
        assert(recv(fd[1], buffer.data(), buffer.size(), MSG_DONTWAIT) == 80);
        std::array<unsigned char, 80> bytes{};
        std::copy_n(buffer.begin(), 80, bytes.begin());
        const auto words = invoke_gate::Decode<10>(bytes);
        *location = words[0];
        invoke_gate::Anchor anchor{};
        std::copy_n(words.begin() + 1, 9, anchor.begin());
        return anchor;
    }
};
int main() {
    using namespace invoke_gate;
    unsigned checks = 0;
    { // Real private transport; READY is received before controller sends RELEASE.
        Channel c;
        Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::seconds(2));
        char output[32]{};
        Anchor ready{};
        std::uint64_t location = 0;
        std::thread controller([&] {
            ready = c.Ready(&location);
            assert(ready[0] == 1 && ready[1] == 17 && ready[2] == 23 && ready[3]);
            assert(ready[4] == 796 && ready[5] == reinterpret_cast<std::uintptr_t>(&Match));
            assert(ready[6] == reinterpret_cast<std::uintptr_t>(output));
            assert(ready[7] >= ready[8] && ready[8] % 16 == 0);
            c.Release();
        });
        assert(Invoke(gate, 17, 23, &Match, 796, output) == 0);
        controller.join();
        assert(gate.state() == State::Completed && gate.anchor() == ready);
        assert(location == reinterpret_cast<std::uintptr_t>(&gate.anchor()));
        assert(calls == 1 && std::strcmp(output, "owned") == 0); ++checks;
        c.Release(); // Late replay must never authorize a second call.
        try { Invoke(gate, 17, 23, &Match, 796, output); assert(false); } catch (const Refusal&) {}
        assert(calls == 1 && gate.anchor() == ready); ++checks;
    }
    // Deterministically preload invalid messages. No scheduling-dependent duplicate test.
    for (int mode = 0; mode < 8; ++mode) {
        Channel c;
        Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::milliseconds(30));
        if (mode == 1) c.Release(1, 18, 23);
        if (mode == 2) c.Release(1, 17, 24);
        if (mode == 3) c.Release(2);
        if (mode == 4) { c.Release(); c.Release(); }
        if (mode == 5) { unsigned char short_message = 1; assert(send(c.fd[1], &short_message, 1, 0) == 1); }
        if (mode == 6) { unsigned char large[32]{}; assert(send(c.fd[1], large, 32, 0) == 32); }
        if (mode == 7) { close(c.fd[0]); c.fd[0] = -1; }
        char output[32]{};
        const auto before = calls;
        const auto start = Clock::now();
        try { Invoke(gate, 17, 23, &Match, 796, output); assert(false); } catch (const Refusal&) {}
        assert(gate.state() == State::Refused && calls == before && output[0] == 0);
        assert(Clock::now() - start < std::chrono::seconds(1)); ++checks;
    }
    { // Deadline already expired: no READY and no call.
        Channel c; Gate gate(c.fd[0], 17, 23, Clock::now()); char output[32]{};
        try { Invoke(gate, 17, 23, &Match, 796, output); assert(false); } catch (const Refusal&) {}
        unsigned char byte; assert(recv(c.fd[1], &byte, 1, MSG_DONTWAIT) < 0 && errno == EAGAIN);
        assert(calls == 1); ++checks;
    }
    { // Wrong anchor token: refusal before publication.
        Channel c; Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::seconds(1)); char output[32]{};
        try { Invoke(gate, 18, 23, &Match, 796, output); assert(false); } catch (const Refusal&) {}
        assert(calls == 1 && gate.state() == State::Refused); ++checks;
    }
    { // An exception is not a normal-completion receipt.
        Channel c; Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::seconds(1)); char output[32]{};
        c.Release();
        try { Invoke(gate, 17, 23, &Throws, 796, output); assert(false); }
        catch (const Refusal&) { assert(false); } catch (const std::runtime_error&) {}
        assert(calls == 2 && gate.state() == State::Refused); ++checks;
    }
    for (unsigned field : {3u, 7u, 8u}) { // Changed thread, FP or SP after RELEASE.
        Channel c; Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::seconds(1));
        Anchor anchor{1, 17, 23, 31, 796, 101, 102, 160, 128}; c.Release();
        gate.ReadyAndWait(anchor);
        auto changed = anchor; ++changed[field];
        try { gate.BeforeCall(changed[3], changed[7], changed[8]); assert(false); } catch (const Refusal&) {}
        assert(gate.state() == State::Refused && calls == 2); ++checks;
    }
    { // RELEASE received in time, but call admission happens after the deadline.
        Channel c; Gate gate(c.fd[0], 17, 23, Clock::now() + std::chrono::milliseconds(20));
        Anchor anchor{1, 17, 23, 31, 796, 101, 102, 160, 128}; c.Release();
        gate.ReadyAndWait(anchor);
        assert(poll(nullptr, 0, 40) == 0);
        try { gate.BeforeCall(31, 160, 128); assert(false); } catch (const Refusal&) {}
        assert(gate.state() == State::Refused && calls == 2); ++checks;
    }
    assert(checks == 17);
    std::cout << "PASS_OWNED_INVOKE_GATE_17_CASES\n";
}
