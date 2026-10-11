#include "../experiments/startup_calibration/TerminalReaderGate.hpp"
#include <cassert>
#include <cstring>
using namespace startup_terminal;
static int calls=0;
int Match(int key,char* out) { ++calls;std::strcpy(out,"marker");return key; }
int main() {
    for(int mode=0;mode<12;++mode) {
        char output[16]{};calls=0;Anchor observed{};bool permitted=true;
        Context context{5,1,Clock::now()+std::chrono::seconds(1),
          [&](const Anchor* p,const Anchor& a){assert(*p==a);observed=a;},
          [&]{return permitted;},[&]{
            if(mode==1) return -1;
            if(mode==2) permitted=false;
            if(mode==3) context.deadline=Clock::now();
            if(mode==4) throw Refusal("stop exception");
            return 0;
          },[&](const Anchor& a,Clock::time_point deadline){
            assert(a==observed && deadline==context.deadline);
            if(mode==6) return false; // Stop returned, but no independent authorization.
            if(mode==7) context.deadline=Clock::now();
            if(mode==8) throw Refusal("RELEASE exception");
            if(mode==9) context.deadline+=std::chrono::seconds(10); // No renewal.
            if(mode==10) context.state=State::Released; // No callback-forged state.
            if(mode==11) throw std::runtime_error("foreign release exception");
            return true;
          }};
        if(mode==5) context.deadline=Clock::now();
        Scope scope(context);
        bool refused=false;
        try { assert(Invoke(&Match,7,output)==7); } catch(const Refusal&) {refused=true;}
        assert(refused==(mode!=0));assert(calls==(mode==0));
        assert(context.state==(mode==0?State::Completed:State::Refused));
        if(mode==0) { assert(observed[0]==1&&observed[1]==5&&observed[2]==1&&observed[3]!=0&&observed[4]==7);assert(observed[5]==reinterpret_cast<std::uintptr_t>(&Match)); }
        try { Invoke(&Match,7,output);assert(false); } catch(const Refusal&) {}
        assert(calls==(mode==0));
        try { Scope nested(context);assert(false); } catch(const Refusal&) {}
    }
    char out[16]{};
    try {Invoke(&Match,7,out);assert(false);} catch(const Refusal&) {}
}
