// Exact observer callback, owned journal and protocol; no Adobe SDK call.
#include "../experiments/startup_calibration/CalibrationObserver.cpp"
#include <cassert>
#include <iostream>
int main(int argc,char** argv) {
    assert(argc==2);calibration_control=argv[1];
    std::uint64_t thread=0;assert(pthread_threadid_np(nullptr,&thread)==0 && thread);
    idle_protocol=std::make_unique<idle_completion::Protocol>(42,thread);
    idle_completion::Receipt receipt;
    assert(idle_protocol->Enter(thread,receipt)==idle_completion::Entry::ObserveOnly);
    const auto selected=idle_protocol->active();assert(idle_protocol->SelectCurrent(selected,1,101));
    assert(idle_protocol->MatchReturned(selected,1,0));assert(idle_protocol->ReadyForReturn(selected,true));
    assert(idle_protocol->FinalLeave(selected));idle_completion_deadline=startup_terminal::Clock::now()+std::chrono::seconds(10);
    assert(Idle(nullptr,nullptr,nullptr)==0 && !idle_protocol->failed() && idle_protocol->active()==0);
    assert(Exists("idle-completed"));
    assert(!consumed && !names && !pending && !match_call_active); // No fallthrough to normal dispatch.
    assert(Idle(nullptr,nullptr,nullptr)==0 && !idle_protocol->failed()); // No second witness/write/Match.
    idle_protocol=std::make_unique<idle_completion::Protocol>(42,thread);
    assert(idle_protocol->Enter(thread,receipt)==idle_completion::Entry::ObserveOnly);
    const auto outer=idle_protocol->active();assert(Idle(nullptr,nullptr,nullptr)==0);
    assert(idle_protocol->reentry() && idle_protocol->active()==outer); // Nested rejection cannot clear outer.
    idle_protocol=std::make_unique<idle_completion::Protocol>(42,thread);
    assert(idle_protocol->Enter(thread,receipt)==idle_completion::Entry::ObserveOnly);const auto id=idle_protocol->active();
    assert(idle_protocol->SelectCurrent(id,1,101));assert(idle_protocol->MatchReturned(id,1,0));
    assert(idle_protocol->ReadyForReturn(id,true));assert(idle_protocol->FinalLeave(id));
    assert(Idle(nullptr,nullptr,nullptr)==0 && idle_protocol->failed()); // Existing receipt causes O_EXCL refusal.
    assert(idle_protocol->active()==0);
    std::cout<<"PASS: guarded witness-only callback, consumed branch, nested token preservation, journal failure; Adobe_calls=0\n";
}
