#pragma once
#include "ReadSelf.hpp"
#include <string>
namespace match_snapshot {
inline std::string ContextFields(const std::string& receipt) {
    const std::string schema="AEHL-CAL-MATCH-CALL-1\n";
    Require(receipt.compare(0,schema.size(),schema)==0 && receipt.size()>schema.size() &&
            receipt.back()=='\n',"snapshot context schema refused");
    const auto fields=receipt.substr(schema.size());
    Require(fields.find("AEHL-CAL-")==std::string::npos,"snapshot nested schema refused");
    return fields;
}
}
