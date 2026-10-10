// Normal startup cooperation on our owned fixture, never injected into AE.
#include "mach_rendezvous.hpp"
#include <cerrno>
#include <cstdlib>
#include <cstdio>
#include <string>
#define main scalar_main
#include "scalar_fixture.cpp"
#undef main

static bool handoff(unsigned slot,const char *nonce,const std::string &mode) {
    using namespace aehl_channel;
    mach_port_array_t ports=nullptr;mach_msg_type_number_t count=0;
    auto result=mach_ports_lookup(mach_task_self(),&ports,&count);
    const char *status="LOOKUP_FAILED";mach_port_t read=MACH_PORT_NULL;
    bool cleanup=true;
    if (result==KERN_SUCCESS) {
        if (slot>=count || !MACH_PORT_VALID(ports[slot])) status="SLOT_ABSENT";
        else if (mode=="omitted") status="UNEXPECTED_SLOT_REFUSE";
        else {
            mach_port_type_t type=0;
            result=mach_port_type(mach_task_self(),ports[slot],&type);
            if (result!=KERN_SUCCESS || !(type&MACH_PORT_TYPE_SEND)) status="SLOT_NOT_SEND";
            else {
                result=task_get_special_port(mach_task_self(),TASK_READ_PORT,&read);
                if (result!=KERN_SUCCESS || !MACH_PORT_VALID(read)) status="SELF_READ_FAILED";
                else {
                    Message message={};
                    message.header.msgh_bits=MACH_MSGH_BITS(MACH_MSG_TYPE_COPY_SEND,0)|MACH_MSGH_BITS_COMPLEX;
                    message.header.msgh_size=sizeof message;message.header.msgh_remote_port=ports[slot];
                    message.header.msgh_id=message_id;message.body.msgh_descriptor_count=1;
                    message.capability.name=read;message.capability.disposition=MACH_MSG_TYPE_COPY_SEND;
                    message.capability.type=MACH_MSG_PORT_DESCRIPTOR;
                    message.protocol=version;message.phase=natural_init;std::memcpy(message.nonce,nonce,64);
                    if (mode=="wrong-nonce") message.nonce[0]=(message.nonce[0]=='a'?'b':'a');
                    result=mach_msg(&message.header,MACH_SEND_MSG|MACH_SEND_TIMEOUT,sizeof message,0,MACH_PORT_NULL,0,MACH_PORT_NULL);
                    status=result==KERN_SUCCESS?"SENT":"SEND_FAILED";
                }
            }
        }
        cleanup=release_array(ports,count);
    }
    if (MACH_PORT_VALID(read)) cleanup=(mach_port_deallocate(mach_task_self(),read)==KERN_SUCCESS)&&cleanup;
    std::fprintf(stderr,"CHANNEL_INIT status=%s return=%d lookup_count=%u slot=%u cleanup=%d\n",status,result,count,slot,cleanup);
    std::fflush(stderr);
    return cleanup;
}
int main(int argc,char **argv) {
    if (argc==1) return scalar_main();
    if (argc!=5 || std::string(argv[1])!="--channel" || !aehl_channel::nonce_valid(argv[3])) return 2;
    errno=0;char *end=nullptr;const auto slot=std::strtoul(argv[2],&end,10);
    if (errno || *end || slot>=3) return 2;
    const std::string mode=argv[4];
    if (mode!="positive" && mode!="omitted" && mode!="wrong-nonce") return 2;
    if (!handoff(static_cast<unsigned>(slot),argv[3],mode)) return 3;
    return scalar_main();
}
