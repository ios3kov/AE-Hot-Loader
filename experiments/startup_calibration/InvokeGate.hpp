#pragma once
// Owned-fixture only. This transport is NOT an AE observer admission mechanism.
#include <array>
#include <chrono>
#include <cerrno>
#include <cstdint>
#include <poll.h>
#include <pthread.h>
#include <stdexcept>
#include <sys/socket.h>

namespace invoke_gate {
using Clock = std::chrono::steady_clock;
using Anchor = std::array<std::uint64_t, 9>;
enum class State { Preparing, Ready, Released, Completed, Refused };
struct Refusal : std::runtime_error { using std::runtime_error::runtime_error; };

template<std::size_t N>
std::array<unsigned char, N * 8> Encode(const std::array<std::uint64_t, N>& words) {
    std::array<unsigned char, N * 8> bytes{};
    for (std::size_t i = 0; i < N; ++i)
        for (unsigned j = 0; j < 8; ++j) bytes[i * 8 + j] = (words[i] >> (j * 8)) & 255;
    return bytes;
}
template<std::size_t N>
std::array<std::uint64_t, N> Decode(const std::array<unsigned char, N * 8>& bytes) {
    std::array<std::uint64_t, N> words{};
    for (std::size_t i = 0; i < N; ++i)
        for (unsigned j = 0; j < 8; ++j) words[i] |= std::uint64_t(bytes[i * 8 + j]) << (j * 8);
    return words;
}

class Gate {
    int channel_; // Borrowed private connected SOCK_DGRAM, nonblocking operations only.
    std::uint64_t episode_, call_;
    Clock::time_point deadline_;
    State state_ = State::Preparing;
    Anchor anchor_{}; // Written once, retained by Gate until controller/observer closure.
    [[noreturn]] void Fail(const char* reason) {
        state_ = State::Refused;
        throw Refusal(reason);
    }
public:
    Gate(int channel, std::uint64_t episode, std::uint64_t call, Clock::time_point deadline)
        : channel_(channel), episode_(episode), call_(call), deadline_(deadline) {}
    Gate(const Gate&) = delete;
    Gate& operator=(const Gate&) = delete;
    State state() const { return state_; } // Producer-thread access only; not a shared flag.
    const Anchor& anchor() const { return anchor_; }
    void ReadyAndWait(Anchor value) {
        if (state_ != State::Preparing) Fail("consumed gate");
        if (!episode_ || !call_ || value[0] != 1 || value[1] != episode_ || value[2] != call_)
            Fail("invalid context");
        anchor_ = value;
        state_ = State::Ready;
        if (Clock::now() >= deadline_) Fail("expired before READY");
        // Pointer is an opaque location receipt, never permission to read memory.
        std::array<std::uint64_t, 10> ready_words{};
        ready_words[0] = reinterpret_cast<std::uintptr_t>(&anchor_);
        for (std::size_t i = 0; i < anchor_.size(); ++i) ready_words[i + 1] = anchor_[i];
        const auto ready = Encode(ready_words);
        if (send(channel_, ready.data(), ready.size(), MSG_DONTWAIT) != ssize_t(ready.size()))
            Fail("READY channel failure");
        for (;;) {
            const auto now = Clock::now();
            if (now >= deadline_) Fail("RELEASE timeout");
            const auto remaining = std::chrono::duration_cast<std::chrono::milliseconds>(deadline_ - now);
            const int ms = int(remaining.count() > 1000 ? 1000 : remaining.count() + 1);
            pollfd event{channel_, POLLIN, 0};
            const int result = poll(&event, 1, ms);
            if (result < 0 && errno == EINTR) continue;
            if (result < 0 || (event.revents & (POLLERR | POLLHUP | POLLNVAL))) Fail("RELEASE channel failure");
            if (result == 0) continue;
            // Extra byte detects oversized datagrams without accepting a truncated token.
            std::array<unsigned char, 25> input{};
            const auto size = recv(channel_, input.data(), input.size(), MSG_DONTWAIT);
            if (size < 0 && (errno == EAGAIN || errno == EINTR)) continue;
            if (size != 24 || Clock::now() >= deadline_) Fail("invalid or expired RELEASE");
            std::array<unsigned char, 24> wire{};
            for (std::size_t i = 0; i < wire.size(); ++i) wire[i] = input[i];
            const auto release = Decode<3>(wire);
            // 1 means fixture RELEASE; it does not assert hardware activation.
            if (release != std::array<std::uint64_t, 3>{1, episode_, call_}) Fail("foreign or cancelled RELEASE");
            unsigned char extra = 0;
            const auto duplicate = recv(channel_, &extra, 1, MSG_DONTWAIT);
            if (duplicate >= 0 || (errno != EAGAIN && errno != EWOULDBLOCK)) Fail("queued duplicate RELEASE");
            state_ = State::Released;
            return;
        }
    }
    void Complete() {
        if (state_ != State::Released) Fail("invalid completion");
        state_ = State::Completed;
    }
    void BeforeCall(std::uint64_t thread, std::uint64_t fp, std::uint64_t sp) {
        if (state_ != State::Released || Clock::now() >= deadline_ ||
            thread != anchor_[3] || fp != anchor_[7] || sp != anchor_[8])
            Fail("expired or changed Invoke context");
    }
    void Refuse() { state_ = State::Refused; }
};

template<class Function, class Key>
__attribute__((noinline, disable_tail_calls))
auto Invoke(Gate& gate, std::uint64_t episode, std::uint64_t call,
            Function function, Key key, char* output) -> decltype(function(key, output)) {
#if defined(__APPLE__) && defined(__aarch64__)
    if (!function || !output) { gate.Refuse(); throw Refusal("null call context"); }
    std::uint64_t thread = 0, sp = 0;
    if (pthread_threadid_np(nullptr, &thread) != 0 || !thread) {
        gate.Refuse(); throw Refusal("thread identity unavailable");
    }
    asm volatile("mov %0, sp" : "=r"(sp));
    const auto fp = reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0));
    const Anchor anchor{1, episode, call, thread, std::uint64_t(key),
        reinterpret_cast<std::uintptr_t>(function), reinterpret_cast<std::uintptr_t>(output), fp, sp};
    try {
        gate.ReadyAndWait(anchor); // No callback pumping; exact Invoke activation is live.
        std::uint64_t current_thread = 0, current_sp = 0;
        if (pthread_threadid_np(nullptr, &current_thread) != 0) throw Refusal("thread recheck failed");
        asm volatile("mov %0, sp" : "=r"(current_sp));
        gate.BeforeCall(current_thread, reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0)), current_sp);
        const auto status = function(key, output);
        gate.Complete();
        return status;
    } catch (...) { gate.Refuse(); throw; }
#else
    gate.Refuse(); throw Refusal("fixture requires Apple arm64");
#endif
}
} // namespace invoke_gate
