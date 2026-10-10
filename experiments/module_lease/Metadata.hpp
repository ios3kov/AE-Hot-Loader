#pragma once
#include <mach-o/loader.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <array>
#include <cstdint>
#include <cstring>
#include <limits>
#include <stdexcept>
#include <vector>

namespace module_lease {
struct Range { std::uint64_t begin, end; };
struct Metadata { std::array<unsigned char,16> uuid{}; std::vector<Range> executable, readable; };
inline void Check(bool okay) { if (!okay) throw std::runtime_error("metadata refused"); }
inline Metadata Parse(const unsigned char* bytes, std::size_t extent, std::uint64_t base) {
    Check(bytes && extent >= sizeof(mach_header_64));
    mach_header_64 header{}; std::memcpy(&header, bytes, sizeof(header));
    Check(header.magic == MH_MAGIC_64 && header.cputype == CPU_TYPE_ARM64 &&
          header.ncmds > 0 && header.ncmds <= 256 && header.sizeofcmds <= 65536 &&
          header.sizeofcmds == extent-sizeof(header));
    std::size_t pos = sizeof(header); bool have_uuid = false, have_text = false;
    Metadata out;
    struct Segment { std::uint64_t address, size; int protection; };
    std::vector<Segment> segments;
    std::uint64_t preferred = 0;
    for (unsigned i=0; i<header.ncmds; ++i) {
        Check(extent-pos >= sizeof(load_command));
        load_command command{}; std::memcpy(&command, bytes+pos, sizeof(command));
        Check(command.cmdsize >= sizeof(command) && command.cmdsize % 8 == 0 && command.cmdsize <= extent-pos);
        if (command.cmd == LC_UUID) {
            Check(!have_uuid && command.cmdsize == sizeof(uuid_command));
            uuid_command value{}; std::memcpy(&value,bytes+pos,sizeof(value));
            std::memcpy(out.uuid.data(),value.uuid,16); have_uuid=true;
        } else if (command.cmd == LC_SEGMENT_64) {
            Check(command.cmdsize >= sizeof(segment_command_64));
            segment_command_64 value{}; std::memcpy(&value,bytes+pos,sizeof(value));
            Check(value.nsects <= 256 && command.cmdsize == sizeof(value)+value.nsects*sizeof(section_64) &&
                  value.vmaddr <= UINT64_MAX-value.vmsize);
            if (!std::memcmp(value.segname,"__TEXT\0",7) && value.fileoff == 0 && value.filesize >= extent &&
                value.vmsize >= extent && (value.initprot & VM_PROT_READ)) {
                Check(!have_text); preferred=value.vmaddr; have_text=true;
            }
            segments.push_back({value.vmaddr,value.vmsize,value.initprot});
        }
        pos += command.cmdsize;
    }
    Check(pos == extent && have_uuid && have_text && base >= preferred);
    const auto slide = base-preferred;
    for (const auto& segment:segments) if (segment.protection & (VM_PROT_EXECUTE | VM_PROT_READ)) {
        Check(segment.address <= UINT64_MAX-slide &&
              segment.size <= UINT64_MAX-(segment.address+slide));
        const Range range{segment.address+slide,segment.address+slide+segment.size};
        if (segment.protection & VM_PROT_EXECUTE) out.executable.push_back(range);
        if (segment.protection & VM_PROT_READ) out.readable.push_back(range);
    }
    Check(!out.executable.empty()); return out;
}
inline bool Contains(const Metadata& data, std::uint64_t address) {
    for (const auto& range:data.executable) if (address >= range.begin && address < range.end) return true;
    return false;
}
// Exact pinned provider extent. Query current readable mapping before copying public
// Mach-O metadata. Residency is separately established by the caller's module lease.
inline std::array<unsigned char,4920> CopyPinnedHeader(std::uintptr_t base) {
    Check(base && base <= UINT64_MAX-4920);
    mach_vm_address_t start=base; mach_vm_size_t size=0;
    vm_region_basic_info_data_64_t info{};
    mach_msg_type_number_t count=VM_REGION_BASIC_INFO_COUNT_64;
    mach_port_t object=MACH_PORT_NULL;
    const auto result=mach_vm_region(mach_task_self(),&start,&size,VM_REGION_BASIC_INFO_64,
        reinterpret_cast<vm_region_info_t>(&info),&count,&object);
    if (object != MACH_PORT_NULL) mach_port_deallocate(mach_task_self(),object);
    Check(result == KERN_SUCCESS && count == VM_REGION_BASIC_INFO_COUNT_64 &&
          start <= base && size >= base-start && size-(base-start) >= 4920 &&
          (info.protection & VM_PROT_READ));
    std::array<unsigned char,4920> bytes{};
    mach_header_64 header{}; std::memcpy(&header,reinterpret_cast<const void*>(base),sizeof(header));
    Check(header.magic == MH_MAGIC_64 && header.cputype == CPU_TYPE_ARM64 &&
          header.ncmds == 57 && header.sizeofcmds == 4888);
    std::memcpy(bytes.data(),reinterpret_cast<const void*>(base),bytes.size());
    return bytes;
}
}
