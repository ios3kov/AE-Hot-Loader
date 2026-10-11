#include "../experiments/startup_calibration/IdleCompletion.hpp"
#include <cassert>
using namespace idle_completion;
int main() {
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);auto id=p.active();
      assert(p.SelectCurrent(id,99,101));assert(!p.MatchReturned(id,100,0));assert(p.failed()); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);auto id=p.active();
      assert(p.SelectCurrent(id,99,101));assert(p.MatchReturned(id,99,0));assert(p.ReadyForReturn(id,true));assert(p.FinalLeave(id));
      assert(p.Enter(7,r)==Entry::Witness);assert(r.call==99 && r.episode==101); }

    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.FinalLeave(p.active()));
      assert(p.Enter(7,r)==Entry::ObserveOnly);auto selected=p.active();assert(selected==2);assert(p.SelectCurrent(selected));
      assert(p.MatchReturned(selected,99,0));assert(p.ReadyForReturn(selected,true));assert(p.FinalLeave(selected));
      assert(p.Enter(7,r)==Entry::Witness);assert(r.previous==2 && r.current==3); }

    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      assert(p.MatchReturned(first,99,0));assert(p.ReadyForReturn(first,true));assert(p.FinalLeave(first));
      assert(p.Enter(7,r)==Entry::Witness);assert(r.episode==42 && r.previous==first && r.current>first && r.thread==7 && r.call==99 && r.status==0);
      assert(!p.MatchReturned(p.active(),100,0));assert(p.failed()); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      assert(p.MatchReturned(first,99,0));assert(p.ReadyForReturn(first,true));
      assert(p.Enter(7,r)==Entry::Refused && p.reentry());assert(!p.FinalLeave(first));assert(p.Enter(7,r)==Entry::Refused); }
    for(int failure=0;failure<5;++failure) { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      if(failure==0)assert(!p.ReadyForReturn(first,true));
      if(failure==1){assert(p.MatchReturned(first,99,2));assert(!p.ReadyForReturn(first,true));}
      if(failure==2){assert(p.MatchReturned(first,99,0));assert(!p.ReadyForReturn(first,false));}
      if(failure==3)p.Fail();
      if(failure==4)assert(!p.MatchReturned(first+1,99,0));
      assert(!p.FinalLeave(first));assert(p.Enter(7,r)==Entry::Refused); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(8,r)==Entry::Refused); }
    { Protocol p(0,7);Receipt r;assert(p.Enter(7,r)==Entry::Refused); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));
      assert(!p.FinalLeave(p.active()));assert(p.failed());assert(p.Enter(7,r)==Entry::Refused); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      assert(p.MatchReturned(first,99,0));assert(!p.MatchReturned(first,99,0));assert(p.failed()); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      assert(p.MatchReturned(first,99,0));assert(p.ReadyForReturn(first,true));assert(!p.FinalLeave(first+1));assert(p.active()==first); }
    { Protocol p(42,7);Receipt r;assert(p.Enter(7,r)==Entry::ObserveOnly);assert(p.SelectCurrent(p.active()));auto first=p.active();
      assert(p.MatchReturned(first,99,0));assert(p.ReadyForReturn(first,true));assert(p.FinalLeave(first));
      assert(p.Enter(7,r)==Entry::Witness);assert(p.FinalLeave(p.active()));assert(p.Enter(7,r)==Entry::ObserveOnly); }
}
