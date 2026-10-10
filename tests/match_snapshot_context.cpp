#include "../experiments/match_snapshot/Context.hpp"
#include <iostream>
int main() {
    const auto fields=match_snapshot::ContextFields("AEHL-CAL-MATCH-CALL-1\nbuild=owned\nkey=703\n");
    if (fields!="build=owned\nkey=703\n") return 1;
    unsigned refusals=0;
    for (const char* bad:{"build=owned\n","AEHL-CAL-MATCH-CALL-1\nbuild=owned",
        "AEHL-CAL-MATCH-CALL-1\nAEHL-CAL-MATCH-CALL-1\n"})
        try { match_snapshot::ContextFields(bad); } catch (const match_snapshot::Refusal&) { ++refusals; }
    if (refusals!=3) return 2;
    std::cout<<"PASS_SNAPSHOT_CONTEXT_3_REFUSALS\n";
}
