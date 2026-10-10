#pragma once
#include <mach/mach.h>
#include <cstdint>
#include <cstring>

namespace aehl_channel {
constexpr mach_msg_id_t message_id=0x4145484c;
constexpr uint32_t version=1, natural_init=1, transport_probe=2;
struct Message {
    mach_msg_header_t header;
    mach_msg_body_t body;
    mach_msg_port_descriptor_t capability;
    uint32_t protocol, phase;
    char nonce[64];
};
static_assert(sizeof(Message)==112, "review the installed message ABI");
inline bool nonce_valid(const char *s) {
    if (!s || std::strlen(s)!=64) return false;
    for (unsigned i=0;i<64;++i) if (!((s[i]>='0' && s[i]<='9') || (s[i]>='a' && s[i]<='f'))) return false;
    return true;
}
inline bool release_array(mach_port_array_t ports, mach_msg_type_number_t count) {
    bool good=true;
    for (mach_msg_type_number_t i=0;i<count;++i)
        if (MACH_PORT_VALID(ports[i])) good=(mach_port_deallocate(mach_task_self(),ports[i])==KERN_SUCCESS) && good;
    if (ports) good=(vm_deallocate(mach_task_self(),reinterpret_cast<vm_address_t>(ports),count*sizeof(mach_port_t))==KERN_SUCCESS) && good;
    return good;
}
}
