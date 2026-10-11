#pragma once
// Prepared owned protocol, NOT integrated/admitted in AE. Producer main-thread only.
// No asynchronous reentry/concurrency or fabricated control-flow is admitted.
#include <cstdint>
#include <limits>
namespace idle_completion {
enum class Entry { Witness, ObserveOnly, Refused };
struct Receipt {
    std::uint64_t episode=0, previous=0, current=0, thread=0, call=0;
    int status=-1;
};
class Protocol {
    std::uint64_t episode_,thread_,sequence_=0,active_=0,selected_=0,call_=0;
    int status_=-1;
    bool matched_=false,ready_=false,witnessed_=false,failed_=false,reentry_=false;
public:
    Protocol(std::uint64_t episode,std::uint64_t thread) noexcept:episode_(episode),thread_(thread) {}
    Protocol(const Protocol&)=delete;
    Protocol& operator=(const Protocol&)=delete;
    bool failed() const noexcept { return failed_; }
    bool reentry() const noexcept { return reentry_; }
    std::uint64_t active() const noexcept { return active_; }
    std::uint64_t selected() const noexcept { return selected_; }
    Entry Enter(std::uint64_t thread,Receipt& out) noexcept {
        out={};
        if(!episode_ || !thread_ || thread!=thread_ || failed_) { failed_=true;return Entry::Refused; }
        if(active_) { failed_=true;reentry_=true;return Entry::Refused; }
        if(sequence_==std::numeric_limits<std::uint64_t>::max()) { failed_=true;return Entry::Refused; }
        active_=++sequence_;
        if(!selected_) return Entry::ObserveOnly;
        if(ready_ && matched_ && status_==0 && !witnessed_) {
            witnessed_=true;
            out={episode_,selected_,active_,thread_,call_,status_};
            return Entry::Witness;
        }
        return Entry::ObserveOnly;
    }
    // Select inside the guarded invocation immediately before the actual
    // one-shot Match, not at the first unrelated startup Idle entry.
    bool SelectCurrent(std::uint64_t invocation,std::uint64_t call=0,std::uint64_t episode=0) noexcept {
        if(failed_ || !active_ || invocation!=active_ || selected_) { failed_=true;return false; }
        selected_=invocation;call_=call;if(episode) episode_=episode;return true;
    }
    bool MatchReturned(std::uint64_t invocation,std::uint64_t call,int status) noexcept {
        if(failed_ || invocation!=active_ || invocation!=selected_ || !call || matched_ || (call_ && call_!=call)) { failed_=true;return false; }
        matched_=true;call_=call;status_=status;return true;
    }
    bool ReadyForReturn(std::uint64_t invocation,bool cleanup_ok) noexcept {
        if(failed_ || invocation!=active_ || invocation!=selected_ || !matched_ || status_!=0 || !cleanup_ok || ready_) { failed_=true;return false; }
        ready_=true;return true;
    }
    void Fail() noexcept { failed_=true; }
    // Must be the last owned operation on the compiled final path: no later
    // destructor, logging, SDK call, journal write or callback-pumping operation.
    bool FinalLeave(std::uint64_t invocation) noexcept {
        if(!active_ || active_!=invocation) { failed_=true;return false; }
        if(invocation==selected_ && !ready_) failed_=true;
        active_=0;return !failed_;
    }
};
} // namespace idle_completion
