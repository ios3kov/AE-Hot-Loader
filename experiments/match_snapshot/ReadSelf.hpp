#pragma once
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace match_snapshot {
class Refusal : public std::runtime_error {
public:
    const char* const reason; // Only fixed messages from this owned implementation.
    explicit Refusal(const char* text):std::runtime_error(text),reason(text) {}
};
constexpr std::uint64_t per_range_limit = 16384;
struct Envelope { std::uint64_t begin, end; };
struct Mapping { std::uint64_t begin, size; vm_prot_t protection; };
struct Sample {
    std::vector<unsigned char> bytes;
    Mapping before{}, after{};
    // A successful sample is not synchronized with a target-memory writer.
    static constexpr const char* claim = "UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE";
};
inline void Require(bool okay, const char* reason) {
    if (!okay) throw Refusal(reason);
}
inline Mapping Query(std::uint64_t address) {
    mach_vm_address_t start = address;
    mach_vm_size_t size = 0;
    vm_region_basic_info_data_64_t info{};
    mach_msg_type_number_t count = VM_REGION_BASIC_INFO_COUNT_64;
    mach_port_t object = MACH_PORT_NULL;
    const auto error = mach_vm_region(mach_task_self(), &start, &size,
        VM_REGION_BASIC_INFO_64, reinterpret_cast<vm_region_info_t>(&info), &count, &object);
    if (object != MACH_PORT_NULL)
        Require(mach_port_deallocate(mach_task_self(), object) == KERN_SUCCESS,
                "region-right release failed");
    Require(error == KERN_SUCCESS && count == VM_REGION_BASIC_INFO_COUNT_64,
            "mapping query failed");
    return {start, size, info.protection};
}
struct LeafMapping { Mapping mapping; natural_t depth; };
// A basic region may describe a read-only shared-cache submap, not the leaf.
// Public VM metadata only; bounded descent, no target payload access.
inline LeafMapping QueryLeaf(std::uint64_t address) {
    natural_t depth=0;
    for (unsigned step=0;step<8;++step) {
        mach_vm_address_t start=address; mach_vm_size_t size=0;
        vm_region_submap_info_data_64_t info{};
        // Request the oldest documented prefix: only protection/is_submap are used.
        // SDK latest (V2) may exceed the installed kernel's returned version.
        mach_msg_type_number_t count=VM_REGION_SUBMAP_INFO_V0_COUNT_64;
        const auto error=mach_vm_region_recurse(mach_task_self(),&start,&size,&depth,
            reinterpret_cast<vm_region_recurse_info_t>(&info),&count);
        Require(error==KERN_SUCCESS && count==VM_REGION_SUBMAP_INFO_V0_COUNT_64,
            "leaf mapping query refused");
        Require(start<=address && address-start<size && depth<8,"leaf mapping bounds refused");
        if (!info.is_submap) return {{start,size,info.protection},depth};
        ++depth;
    }
    throw Refusal("leaf mapping depth exhausted");
}
inline bool Covers(const Mapping& mapping, std::uint64_t address, std::uint64_t extent) {
    return mapping.begin <= address && address - mapping.begin <= mapping.size &&
           extent <= mapping.size - (address - mapping.begin) &&
           (mapping.protection & VM_PROT_READ);
}
// Caller supplies an independently validated manifest envelope. Image identity,
// leases and code/binding stability are separate obligations, never inferred here.
// Only this process can be read; no task-port/remote-process input is accepted.
inline Sample ReadDiagnosticSelf(Envelope allowed, std::uint64_t address,
                                 std::uint64_t extent) {
    Require(allowed.begin < allowed.end && address >= allowed.begin &&
            address < allowed.end && extent && extent <= per_range_limit &&
            extent <= allowed.end - address, "manifest bounds refused");
    Sample out;
    out.before = Query(address);
    Require(Covers(out.before, address, extent), "unreadable mapping refused");
    out.bytes.resize(static_cast<std::size_t>(extent));
    mach_vm_size_t copied = 0;
    const auto error = mach_vm_read_overwrite(mach_task_self(), address, extent,
        reinterpret_cast<mach_vm_address_t>(out.bytes.data()), &copied);
    Require(error == KERN_SUCCESS && copied == extent, "failed or short self-copy");
    out.after = Query(address);
    Require(Covers(out.after, address, extent) && out.before.begin == out.after.begin &&
            out.before.size == out.after.size && out.before.protection == out.after.protection,
            "mapping sample changed");
    return out;
}
}
