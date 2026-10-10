#include "../experiments/match_snapshot/Selection.hpp"
#include <iostream>
#include "../experiments/startup_calibration/NameProjection.hpp"
using match_snapshot::Selection;
template<class F> bool refuses(F f) { try {f();} catch(const match_snapshot::Refusal&) {return true;}return false; }
Selection discovered() {Selection s;s.Begin(1);s.Next(795,796,2);s.Discovery(796,"marker","marker",3);return s;}
struct Backend {
    bool initialized=false, begun=false;
    std::int64_t BlankProjectRevision() {initialized=true;return 1;}
    bool ObservationAllowed() {return initialized;}
    int Count() {return 1;}
    int Next(int previous) {if(!begun) throw 1;return previous?0:796;}
    std::string Match(int) {return "marker";}
    std::string Name(int) {return "own";}
};
int main() {
    Backend b;auto snapshot=startup_names::Observe(b,"own","marker",[&] {
        if(!b.ObservationAllowed()) throw 1; b.begun=true;
    });
    if(!snapshot.complete || snapshot.exact!=1 || !b.begun)return 4;
    auto s=discovered();if(s.armed || s.consumed) return 1;
    s.Arm(796,"marker",true,4);s.Consume(796);
    if(!s.consumed || s.armed || !refuses([&]{s.Arm(796,"marker",true,5);})) return 2;
    int n=0;
    for(int key:{702,33470,797}) {auto x=discovered();if(refuses([&]{x.Arm(key,"marker",true,4);})) ++n;}
    auto x=discovered();if(refuses([&]{x.Arm(796,"marker",false,4);}))++n;
    if(refuses([&]{x.Arm(796,"other",true,4);}))++n;
    if(refuses([&]{x.Arm(796,"marker",true,2);}))++n;
    x.Arm(796,"marker",true,4);if(refuses([&]{x.Consume(797);}))++n;
    if(refuses([&]{x.Next(1,2,5);}))++n;
    Selection y;y.Begin(1);y.Next(1,796,2);
    if(refuses([&]{y.Discovery(797,"marker","marker",3);}))++n;
    if(n!=9)return 3;
    std::cout<<"PASS_SELECTION_AFTER_CONTEXT_ARM_CONSUME_9_REFUSALS\n";
}
