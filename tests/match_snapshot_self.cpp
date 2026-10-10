#include "../experiments/match_snapshot/ReadSelf.hpp"
#include <sys/mman.h>
#include <unistd.h>
#include <cstring>
#include <iostream>
#include <limits>

int main() {
    using namespace match_snapshot;
    const auto page = static_cast<std::size_t>(sysconf(_SC_PAGESIZE));
    Require(page && page <= per_range_limit, "page profile");
    auto* memory = static_cast<unsigned char*>(mmap(nullptr, page*2,
        PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0));
    Require(memory != MAP_FAILED, "owned mmap");
    const auto begin = reinterpret_cast<std::uint64_t>(memory);
    Envelope envelope{begin, begin+page*2};
    for (unsigned i=0; i<32; ++i) memory[i] = static_cast<unsigned char>(i+1);
    auto first = ReadDiagnosticSelf(envelope, begin, 32);
    Require(std::memcmp(first.bytes.data(), memory, 32) == 0, "copy mismatch");
    Require(std::strcmp(Sample::claim,"UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE") == 0,
            "claim changed");
    memory[7] = 99;
    auto second = ReadDiagnosticSelf(envelope, begin, 32);
    Require(first.bytes != second.bytes && first.bytes[7] == 8,
            "changed sample or owned-copy lifetime lost");
    unsigned refused = 0;
    auto reject = [&](Envelope range, std::uint64_t address, std::uint64_t extent) {
        try { (void)ReadDiagnosticSelf(range,address,extent); }
        catch (const std::runtime_error&) { ++refused; return; }
        throw std::runtime_error("invalid sample accepted");
    };
    reject(envelope,begin,0);
    reject({begin,begin+per_range_limit+1},begin,per_range_limit+1);
    reject(envelope,begin-1,8);
    reject(envelope,begin+page*2-4,8);
    reject({UINT64_MAX-8,UINT64_MAX},UINT64_MAX-4,8);
    Require(mprotect(memory+page,page,PROT_NONE) == 0,"owned protection");
    reject(envelope,begin+page,8);
    reject(envelope,begin+page-4,8);
    Require(munmap(memory,page*2) == 0,"owned unmap");
    reject(envelope,begin,8);
    Require(refused == 8,"refusal count");
    std::cout << "PASS_SELF_COPY_AND_CHANGE_8_REFUSALS\n";
}
