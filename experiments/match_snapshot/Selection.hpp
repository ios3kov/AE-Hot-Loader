#pragma once
#include "ReadSelf.hpp"
#include <string>
namespace match_snapshot {
// Own discovery metadata only. Never dereferences a registry/descriptor.
class Selection {
public:
    std::uint64_t enumeration=0, event=0, next_event=0, next_time=0;
    std::int32_t previous=0, returned=0;
    std::uint64_t candidate_next=0, candidate_call=0, candidate_time=0, candidate_next_time=0;
    std::int32_t candidate_previous=0, candidate_key=0;
    std::string identity;
    bool armed=false, consumed=false;
    std::uint64_t capture_episode=0;
    void Begin(std::uint64_t id) {
        Require(id && !armed,"selection discovery state");
        enumeration=id; event=next_event=0; identity.clear(); candidate_key=0;
    }
    void Next(std::int32_t input,std::int32_t output,std::uint64_t now) {
        Require(enumeration && !armed,"selection Next context");
        previous=input;returned=output;next_event=++event;next_time=now;
    }
    void Discovery(std::int32_t key,const std::string& actual,const std::string& expected,std::uint64_t now) {
        Require(enumeration && !armed && key==returned && key!=0,"selection discovery pairing");
        const auto call=++event;
        if(actual==expected) {candidate_next=next_event;candidate_call=call;candidate_time=now;
            candidate_next_time=next_time;candidate_previous=previous;candidate_key=key;identity=actual;}
    }
    void Arm(std::int32_t key,const std::string& expected,bool unique,std::uint64_t episode) {
        Require(!armed && !consumed && unique && key==candidate_key && key>702 && key<=33469 &&
            identity==expected && !expected.empty() && candidate_next<candidate_call &&
            candidate_next_time<=candidate_time && candidate_time<=episode,"selection arm refused");
        capture_episode=episode;armed=true;
    }
    void Consume(std::int32_t key) {
        Require(armed && !consumed && key==candidate_key,"selection capture refused");
        consumed=true;armed=false; // Before any fallible PRE or host call; no repair/retry.
    }
};
}
