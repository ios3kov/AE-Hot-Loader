#include "../experiments/module_lease/Metadata.hpp"
#include <fstream>
#include <iterator>
#include <iostream>
int main(int argc, char** argv) {
    if (argc != 2) return 1;
    std::ifstream input(argv[1],std::ios::binary);
    std::vector<unsigned char> bytes{std::istreambuf_iterator<char>(input),{}};
    auto valid=module_lease::Parse(bytes.data(),bytes.size(),0x100000000);
    if (!module_lease::Contains(valid,0x100042554) || module_lease::Contains(valid,0x1000b4000)) return 2;
    unsigned refusals=0;
    auto reject=[&](std::vector<unsigned char> value) {
        try { module_lease::Parse(value.data(),value.size(),0x100000000); }
        catch (const std::runtime_error&) { ++refusals; return; }
        throw std::runtime_error("malformed accepted");
    };
    auto broken=bytes; broken.resize(31); reject(broken);
    broken=bytes; broken[0]=0; reject(broken);
    broken=bytes; broken[16]=0; broken[17]=0; broken[18]=0; broken[19]=0; reject(broken);
    broken=bytes; broken[36]=0; broken[37]=0; broken[38]=0; broken[39]=0; reject(broken);
    broken=bytes; broken.pop_back(); reject(broken);
    if (refusals != 5) return 3;
    std::cout << "PASS_METADATA_FILE_5_REFUSALS\n";
}
