#include "../experiments/match_snapshot/ReadSelf.hpp"
#include <dlfcn.h>
#include <iostream>
int main() {
    const auto pointer=dlsym(RTLD_DEFAULT,"__gxx_personality_v0");
    if(!pointer) return 1;
    const auto address=reinterpret_cast<std::uintptr_t>(pointer);
    const auto basic=match_snapshot::Query(address);
    const auto leaf=match_snapshot::QueryLeaf(address);
    if(!match_snapshot::Covers(leaf.mapping,address,1) || !(leaf.mapping.protection&VM_PROT_EXECUTE)) return 2;
    bool refused=false;
    try { match_snapshot::QueryLeaf(0); } catch(const match_snapshot::Refusal&) { refused=true; }
    if(!refused) return 3;
    std::cout<<"PASS_OWNED_SYSTEM_FUNCTION_LEAF_AND_GAP_REFUSAL; basic_protection="<<basic.protection
        <<"; leaf_protection="<<leaf.mapping.protection<<"; depth="<<leaf.depth<<'\n';
}
