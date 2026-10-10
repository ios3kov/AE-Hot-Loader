#pragma once
// Opt-in preparation only. AE execution requires the separate observer contract.
#include <array>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <functional>
#include <pthread.h>
#include <stdexcept>

namespace startup_terminal {
using Clock=std::chrono::steady_clock;
using Anchor=std::array<std::uint64_t,9>;
struct Refusal : std::runtime_error { using std::runtime_error::runtime_error; };
enum class State { Preparing, Waiting, Released, Completed, Refused };
struct Context {
    std::uint64_t episode,call;
    Clock::time_point deadline;
    std::function<void(const Anchor*,const Anchor&)> publish;
    std::function<bool()> allowed;
    std::function<int()> stop;
    State state=State::Preparing;
};
inline thread_local Context* active=nullptr; // Producer thread only; never read externally.
struct Scope {
    Context& context;
    explicit Scope(Context& value):context(value) {
        if(active || !value.episode || !value.call || !value.publish || !value.allowed || !value.stop)
            throw Refusal("invalid or nested terminal gate");
        active=&value;
    }
    ~Scope() { active=nullptr; }
    Scope(const Scope&)=delete;
    Scope& operator=(const Scope&)=delete;
};
inline int SignalStop() { return raise(SIGSTOP); }

template<class Function,class Key>
__attribute__((noinline,disable_tail_calls))
auto Invoke(Function function,Key key,char* output)->decltype(function(key,output)) {
#if defined(__APPLE__) && defined(__aarch64__)
    auto* const context=active;
    if(!context) throw Refusal("terminal gate absent");
    try {
        if(context->state!=State::Preparing || !function || !output ||
           Clock::now()>=context->deadline || !context->allowed()) throw Refusal("terminal precondition");
        std::uint64_t thread=0,sp=0;
        if(pthread_threadid_np(nullptr,&thread)!=0 || !thread) throw Refusal("terminal thread");
        asm volatile("mov %0,sp":"=r"(sp));
        const auto fp=reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0));
        const Anchor anchor{1,context->episode,context->call,thread,std::uint64_t(key),
            reinterpret_cast<std::uintptr_t>(function),reinterpret_cast<std::uintptr_t>(output),fp,sp};
        context->state=State::Waiting;
        context->publish(&anchor,anchor); // Frozen stack storage lives through this Invoke.
        if(context->stop()!=0) throw Refusal("terminal stop failed");
        std::uint64_t current_thread=0,current_sp=0;
        if(pthread_threadid_np(nullptr,&current_thread)!=0) throw Refusal("terminal thread recheck");
        asm volatile("mov %0,sp":"=r"(current_sp));
        if(current_thread!=thread || current_sp!=sp ||
           reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0))!=fp ||
           Clock::now()>=context->deadline || !context->allowed()) throw Refusal("terminal resumed context");
        // Returning from SIGSTOP is authorization, not proof of point activation.
        context->state=State::Released;
        const auto status=function(key,output);
        context->state=State::Completed;
        return status;
    } catch(...) { context->state=State::Refused;throw; }
#else
    (void)function;(void)key;(void)output;
    throw Refusal("terminal gate requires Apple arm64");
#endif
}
} // namespace startup_terminal
