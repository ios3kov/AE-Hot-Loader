#pragma once
// Opt-in preparation only. AE execution requires the separate observer contract.
#include <array>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <functional>
#include <pthread.h>
#include <stdexcept>
#include <limits>
#ifdef __APPLE__
#include <mach/mach_time.h>
#endif

namespace startup_terminal {
#ifdef __APPLE__
struct Clock {
    using duration=std::chrono::nanoseconds;
    using time_point=std::chrono::time_point<Clock,duration>;
    static time_point now() noexcept {
        mach_timebase_info_data_t scale{};
        if(mach_timebase_info(&scale)!=KERN_SUCCESS || !scale.denom) return time_point::max();
        const auto ns=static_cast<__uint128_t>(mach_continuous_time())*scale.numer/scale.denom;
        if(ns>static_cast<__uint128_t>(std::numeric_limits<std::int64_t>::max())) return time_point::max();
        return time_point(duration(static_cast<std::int64_t>(ns)));
    }
};
#else
using Clock=std::chrono::steady_clock;
#endif
using Anchor=std::array<std::uint64_t,9>;
struct Refusal : std::runtime_error { using std::runtime_error::runtime_error; };
enum class State { Preparing, Waiting, Released, Completed, Refused };
struct Context {
    std::uint64_t episode,call;
    Clock::time_point deadline;
    std::function<void(const Anchor*,const Anchor&)> publish;
    std::function<bool()> allowed;
    std::function<int()> stop;
    // Consumes a producer-bound RELEASE; stop return alone never authorizes Match.
    std::function<bool(const Anchor&,Clock::time_point)> release;
    State state=State::Preparing;
};
inline thread_local Context* active=nullptr; // Producer thread only; never read externally.
struct Scope {
    Context& context;
    explicit Scope(Context& value):context(value) {
        if(active || !value.episode || !value.call || !value.publish || !value.allowed || !value.stop || !value.release)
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
    const auto deadline=context->deadline;
    try {
        if(context->state!=State::Preparing || !function || !output ||
           Clock::now()>=deadline || !context->allowed()) throw Refusal("terminal precondition");
        std::uint64_t thread=0,sp=0;
        if(pthread_threadid_np(nullptr,&thread)!=0 || !thread) throw Refusal("terminal thread");
        asm volatile("mov %0,sp":"=r"(sp));
        const auto fp=reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0));
        const Anchor anchor{1,context->episode,context->call,thread,std::uint64_t(key),
            reinterpret_cast<std::uintptr_t>(function),reinterpret_cast<std::uintptr_t>(output),fp,sp};
        context->state=State::Waiting;
        context->publish(&anchor,anchor); // Frozen stack storage lives through this Invoke.
        if(context->stop()!=0) throw Refusal("terminal stop failed");
        if(context->deadline!=deadline || Clock::now()>=deadline || !context->allowed() ||
           !context->release(anchor,deadline)) throw Refusal("terminal RELEASE refused");
        std::uint64_t current_thread=0,current_sp=0;
        if(pthread_threadid_np(nullptr,&current_thread)!=0) throw Refusal("terminal thread recheck");
        asm volatile("mov %0,sp":"=r"(current_sp));
        if(active!=context || context->state!=State::Waiting || context->deadline!=deadline ||
           current_thread!=thread || current_sp!=sp ||
           reinterpret_cast<std::uintptr_t>(__builtin_frame_address(0))!=fp ||
           Clock::now()>=deadline || !context->allowed()) throw Refusal("terminal resumed context");
        // The independent consumed RELEASE authorizes only this call, not activation.
        context->state=State::Released;
        const auto status=function(key,output);
        context->state=State::Completed;
        return status;
    } catch(const Refusal&) { context->state=State::Refused;throw; }
      catch(...) { context->state=State::Refused;throw Refusal("terminal gate exception"); }
#else
    (void)function;(void)key;(void)output;
    throw Refusal("terminal gate requires Apple arm64");
#endif
}
} // namespace startup_terminal
