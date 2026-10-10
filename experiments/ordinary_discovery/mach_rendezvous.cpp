// Controller-loaded library: all registration occurs in that same task.
// No target memory/state writes, suspend/resume, bootstrap service or privilege changes.
#include "mach_rendezvous.hpp"
#include <mach/arm/thread_status.h>
#include <mach/thread_info.h>
#include <libproc.h>
#include <sys/proc_info.h>
#include <unistd.h>
#include <array>
#include <sstream>
#include <string>

namespace {
using namespace aehl_channel;
struct Context {
    mach_port_array_t saved=nullptr;mach_msg_type_number_t saved_count=0;
    mach_port_t inbox=MACH_PORT_NULL,name=MACH_PORT_NULL,read=MACH_PORT_NULL;
    audit_token_t expected={},sender={},received={};bool inbox_send=false,bound=false,changed=false,accepted=false,closed=false,cleanup=true;
    unsigned slot=3;std::string nonce,path,output;pid_t pid=0;uint64_t birth_sec=0,birth_usec=0;
    std::string emit(const char *status,int code=0) {
        std::ostringstream s;s<<"{\"status\":\""<<status<<"\",\"return\":"<<code<<",\"slot\":"<<slot
          <<",\"controller_pid\":"<<getpid()<<",\"registered\":"<<(changed?"true":"false")
          <<",\"bound\":"<<(bound?"true":"false")<<",\"accepted\":"<<(accepted?"true":"false")
          <<",\"cleanup\":"<<(cleanup?"true":"false");
        if(bound) {
            s<<",\"launch_audit\":[";for(unsigned i=0;i<8;++i)s<<(i?",":"")<<expected.val[i];s<<"]";
        }
        if(accepted) {
            s<<",\"sender_audit\":[";for(unsigned i=0;i<8;++i)s<<(i?",":"")<<sender.val[i];s<<"]";
            s<<",\"received_audit\":[";for(unsigned i=0;i<8;++i)s<<(i?",":"")<<received.val[i];s<<"]";
        }
        s<<"}";return s.str();
    }
    bool restore() {
        if (changed) {
            const auto r=mach_ports_register(mach_task_self(),saved,saved_count);
            if (r!=KERN_SUCCESS) return false;
            changed=false;
            mach_port_array_t check=nullptr;mach_msg_type_number_t count=0;
            const auto q=mach_ports_lookup(mach_task_self(),&check,&count);
            if(q!=KERN_SUCCESS) return false;
            bool matches=count==saved_count;
            if(matches) for(unsigned i=0;i<count;++i) matches=matches&&check[i]==saved[i];
            cleanup=release_array(check,count)&&cleanup;
            return matches&&cleanup;
        }
        return true;
    }
    bool close() {
        if (closed) return cleanup;
        cleanup=restore() && cleanup;
        // If restore failed, preserve saved references for retry until task exit.
        if (changed) return false;
        for (auto *p:{&read,&name}) if (MACH_PORT_VALID(*p)) {
            cleanup=(mach_port_deallocate(mach_task_self(),*p)==KERN_SUCCESS)&&cleanup;*p=MACH_PORT_NULL;
        }
        if (MACH_PORT_VALID(inbox)) {cleanup=(mach_port_mod_refs(mach_task_self(),inbox,MACH_PORT_RIGHT_RECEIVE,-1)==KERN_SUCCESS)&&cleanup; if(inbox_send) cleanup=(mach_port_deallocate(mach_task_self(),inbox)==KERN_SUCCESS)&&cleanup; inbox=MACH_PORT_NULL;}
        cleanup=release_array(saved,saved_count)&&cleanup;saved=nullptr;saved_count=0;closed=true;
        return cleanup;
    }
    ~Context() {close();}
} ctx;

bool identity() {
    char path[PROC_PIDPATHINFO_MAXSIZE]={};proc_bsdinfo info={};
    return proc_pidpath(ctx.pid,path,sizeof path)>0 && ctx.path==path &&
           proc_pidinfo(ctx.pid,PROC_PIDTBSDINFO,0,&info,sizeof info)==sizeof info &&
           info.pbi_uid==static_cast<uint32_t>(getuid()) && info.pbi_start_tvsec==ctx.birth_sec && info.pbi_start_tvusec==ctx.birth_usec;
}
bool token(mach_port_t task,audit_token_t &value) {
    mach_msg_type_number_t count=TASK_AUDIT_TOKEN_COUNT;
    return task_info(task,TASK_AUDIT_TOKEN,reinterpret_cast<task_info_t>(&value),&count)==KERN_SUCCESS && count==TASK_AUDIT_TOKEN_COUNT;
}
bool token_equal(const audit_token_t &a,const audit_token_t &b) {return std::memcmp(&a,&b,sizeof a)==0;}
std::string init(const char *mode,const char *nonce,const char *path) {
    if (!nonce_valid(nonce) || !path || !mode || ctx.inbox!=MACH_PORT_NULL || ctx.closed) return ctx.emit("INIT_REFUSED");
    const std::string m=mode; if (m!="positive" && m!="omitted" && m!="wrong-nonce") return ctx.emit("MODE_REFUSED");
    ctx.nonce=nonce;ctx.path=path;
    const auto lookup=mach_ports_lookup(mach_task_self(),&ctx.saved,&ctx.saved_count);
    if (lookup!=KERN_SUCCESS) return ctx.emit("LOOKUP_REFUSED",lookup);
    if (ctx.saved_count>3) return ctx.emit("STASH_BOUNDS_REFUSED");
    std::array<mach_port_t,3> ports={};
    for (unsigned i=0;i<ctx.saved_count;++i) ports[i]=ctx.saved[i];
    for (unsigned i=0;i<3;++i) if (ports[i]==MACH_PORT_NULL) {ctx.slot=i;break;}
    if (ctx.slot==3) return ctx.emit("NO_UNUSED_SLOT");
    auto r=mach_port_allocate(mach_task_self(),MACH_PORT_RIGHT_RECEIVE,&ctx.inbox);
    if (r!=KERN_SUCCESS) return ctx.emit("INBOX_REFUSED",r);
    r=mach_port_insert_right(mach_task_self(),ctx.inbox,ctx.inbox,MACH_MSG_TYPE_MAKE_SEND);
    if (r!=KERN_SUCCESS) return ctx.emit("SEND_RIGHT_REFUSED",r);
    ctx.inbox_send=true;
    if (m!="omitted") {
        ports[ctx.slot]=ctx.inbox;r=mach_ports_register(mach_task_self(),ports.data(),3);
        if (r!=KERN_SUCCESS) return ctx.emit("REGISTER_REFUSED",r);
        ctx.changed=true;
    }
    mach_port_array_t check=nullptr;mach_msg_type_number_t count=0;
    r=mach_ports_lookup(mach_task_self(),&check,&count);
    if (r!=KERN_SUCCESS) return ctx.emit("REGISTER_READBACK_REFUSED",r);
    bool matches=count==3;
    if (matches) for (unsigned i=0;i<3;++i) matches=matches && check[i]==ports[i];
    ctx.cleanup=release_array(check,count)&&ctx.cleanup;
    return ctx.emit(matches&&ctx.cleanup?"CHANNEL_READY":"REGISTER_READBACK_MISMATCH");
}
std::string bind(pid_t pid) {
    if (ctx.bound || ctx.closed || pid<=0 || !MACH_PORT_VALID(ctx.inbox)) return ctx.emit("BIND_REFUSED");
    ctx.pid=pid;char executable[PROC_PIDPATHINFO_MAXSIZE]={};proc_bsdinfo info={};
    if (proc_pidpath(pid,executable,sizeof executable)<=0 || ctx.path!=executable ||
        ctx.path.find("/scalar-step-")==std::string::npos ||
        proc_pidinfo(pid,PROC_PIDTBSDINFO,0,&info,sizeof info)!=sizeof info || info.pbi_uid!=static_cast<uint32_t>(getuid()))
        return ctx.emit("LAUNCH_IDENTITY_REFUSED");
    ctx.birth_sec=info.pbi_start_tvsec;ctx.birth_usec=info.pbi_start_tvusec;
    auto r=task_name_for_pid(mach_task_self(),pid,&ctx.name);
    if (r!=KERN_SUCCESS || !MACH_PORT_VALID(ctx.name)) return ctx.emit("NAME_RIGHT_BLOCKED",r);
    if (!token(ctx.name,ctx.expected) || !identity()) return ctx.emit("NAME_TOKEN_BLOCKED");
    ctx.bound=true;return ctx.emit("LAUNCH_TOKEN_BOUND");
}
std::string receive() {
    if (ctx.closed || ctx.accepted) return ctx.emit("RECEIVE_REFUSED");
    alignas(8) std::array<unsigned char,4096> storage={};
    auto *header=reinterpret_cast<mach_msg_header_t*>(storage.data());
    const auto r=mach_msg(header,MACH_RCV_MSG|MACH_RCV_TIMEOUT|MACH_RCV_TRAILER_TYPE(MACH_MSG_TRAILER_FORMAT_0)|
                         MACH_RCV_TRAILER_ELEMENTS(MACH_RCV_TRAILER_AUDIT),0,storage.size(),ctx.inbox,0,MACH_PORT_NULL);
    if (r==MACH_RCV_TIMED_OUT) return ctx.emit("QUEUE_EMPTY",r);
    if (r!=KERN_SUCCESS) {
        if ((r & ~MACH_MSG_MASK)==MACH_RCV_BODY_ERROR) mach_msg_destroy(header);
        return ctx.emit("RECEIVE_FAILED",r);
    }
    const char *refuse=nullptr;
    auto *message=reinterpret_cast<Message*>(storage.data());
    const size_t trailer_offset=(static_cast<size_t>(header->msgh_size)+3U)&~size_t(3U);
    if (header->msgh_size!=sizeof(Message) || header->msgh_id!=message_id || header->msgh_local_port!=ctx.inbox ||
        !(header->msgh_bits&MACH_MSGH_BITS_COMPLEX) || MACH_PORT_VALID(header->msgh_remote_port) ||
        header->msgh_voucher_port!=MACH_PORT_NULL || message->body.msgh_descriptor_count!=1 ||
        message->capability.type!=MACH_MSG_PORT_DESCRIPTOR || message->capability.disposition!=MACH_MSG_TYPE_PORT_SEND ||
        !MACH_PORT_VALID(message->capability.name) || message->protocol!=version || message->phase!=natural_init)
        refuse="MESSAGE_REFUSED";
    else if (std::memcmp(message->nonce,ctx.nonce.data(),64)!=0) refuse="NONCE_REJECTED";
    else if (trailer_offset>storage.size()-sizeof(mach_msg_audit_trailer_t)) refuse="TRAILER_BOUNDS_REFUSED";
    else {
        const auto *trailer=reinterpret_cast<const mach_msg_audit_trailer_t*>(storage.data()+trailer_offset);
        audit_token_t current={},received={};
        if (trailer->msgh_trailer_type!=MACH_MSG_TRAILER_FORMAT_0 ||
            trailer->msgh_trailer_size<sizeof(*trailer) || trailer->msgh_trailer_size>storage.size()-trailer_offset)
            refuse="TRAILER_REFUSED";
        else if (!ctx.bound || !identity() || !token(ctx.name,current) || !token_equal(current,ctx.expected) ||
                 !token_equal(trailer->msgh_audit,ctx.expected) || !token(message->capability.name,received) ||
                 !token_equal(received,ctx.expected)) refuse="AUDIT_IDENTITY_REFUSED";
        else {ctx.sender=trailer->msgh_audit;ctx.received=received;ctx.read=message->capability.name;message->capability.name=MACH_PORT_NULL;ctx.accepted=true;}
    }
    mach_msg_destroy(header);
    return ctx.emit(refuse?refuse:"CAPABILITY_ACCEPTED");
}
std::string topology(pid_t server,const char *expected_path) {
    proc_bsdinfo target={},helper={};char executable[PROC_PIDPATHINFO_MAXSIZE]={};
    const bool ok=ctx.bound && identity() && server>0 && expected_path &&
        proc_pidinfo(ctx.pid,PROC_PIDTBSDINFO,0,&target,sizeof target)==sizeof target &&
        proc_pidinfo(server,PROC_PIDTBSDINFO,0,&helper,sizeof helper)==sizeof helper &&
        proc_pidpath(server,executable,sizeof executable)>0 && std::string(expected_path)==executable &&
        target.pbi_ppid==static_cast<uint32_t>(server) && helper.pbi_ppid==static_cast<uint32_t>(getpid());
    std::ostringstream s;s<<"{\"status\":\""<<(ok?"EXACT_PARENT_TOPOLOGY":"TOPOLOGY_UNVERIFIED")
      <<"\",\"controller_pid\":"<<getpid()<<",\"server_pid\":"<<server<<",\"server_parent\":"<<helper.pbi_ppid
      <<",\"fixture_pid\":"<<ctx.pid<<",\"fixture_parent\":"<<target.pbi_ppid<<"}";return s.str();
}
void state(std::ostringstream &s,const arm_debug_state64_t &v) {
    s<<"{\"bvr\":[";for(unsigned i=0;i<16;++i)s<<(i?",":"")<<v.__bvr[i];
    s<<"],\"bcr\":[";for(unsigned i=0;i<16;++i)s<<(i?",":"")<<v.__bcr[i];
    s<<"],\"mdscr_el1\":"<<v.__mdscr_el1<<"}";
}
std::string read_state() {
    audit_token_t current={};
    if (!ctx.accepted || ctx.closed || !identity() || !token(ctx.read,current) || !token_equal(current,ctx.expected))
        return ctx.emit("READ_IDENTITY_REFUSED");
    arm_debug_state64_t templ={};mach_msg_type_number_t tc=ARM_DEBUG_STATE64_COUNT;
    const auto tr=task_get_state(ctx.read,ARM_DEBUG_STATE64,reinterpret_cast<thread_state_t>(&templ),&tc);
    thread_act_array_t threads=nullptr;mach_msg_type_number_t count=0;const auto cr=task_threads(ctx.read,&threads,&count);
    bool complete=tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT && cr==KERN_SUCCESS && count>0 && count<=64;
    std::ostringstream s;s<<"{\"template\":{\"return\":"<<tr<<",\"count\":"<<tc;
    if(tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT){s<<",\"state\":";state(s,templ);}s<<"},\"threads\":[";
    if(cr==KERN_SUCCESS) {
        for(mach_msg_type_number_t i=0;i<count;++i) {
            if(count<=64) {
                thread_identifier_info_data_t id={};mach_msg_type_number_t ic=THREAD_IDENTIFIER_INFO_COUNT;
                auto ir=thread_info(threads[i],THREAD_IDENTIFIER_INFO,reinterpret_cast<thread_info_t>(&id),&ic);
                arm_debug_state64_t v={};mach_msg_type_number_t vc=ARM_DEBUG_STATE64_COUNT;
                auto vr=thread_get_state(threads[i],ARM_DEBUG_STATE64,reinterpret_cast<thread_state_t>(&v),&vc);
                s<<(i?",":"")<<"{\"id_return\":"<<ir<<",\"id_count\":"<<ic;
                if(ir==KERN_SUCCESS&&ic==THREAD_IDENTIFIER_INFO_COUNT)s<<",\"thread_id\":"<<id.thread_id;
                s<<",\"state_return\":"<<vr<<",\"state_count\":"<<vc;
                if(vr==KERN_SUCCESS&&vc==ARM_DEBUG_STATE64_COUNT){s<<",\"state\":";state(s,v);}s<<"}";
                complete=complete&&ir==KERN_SUCCESS&&ic==THREAD_IDENTIFIER_INFO_COUNT&&vr==KERN_SUCCESS&&vc==ARM_DEBUG_STATE64_COUNT;
            }
            ctx.cleanup=(mach_port_deallocate(mach_task_self(),threads[i])==KERN_SUCCESS)&&ctx.cleanup;
        }
        ctx.cleanup=(vm_deallocate(mach_task_self(),reinterpret_cast<vm_address_t>(threads),count*sizeof(thread_t))==KERN_SUCCESS)&&ctx.cleanup;
    }
    s<<"],\"census_return\":"<<cr<<",\"census_count\":"<<count<<",\"cleanup\":"<<(ctx.cleanup?"true":"false")
     <<",\"status\":\""<<(complete&&ctx.cleanup?"TRANSFERRED_STATE_CAPTURED":"TRANSFERRED_READ_BLOCKED")<<"\"}";
    return s.str();
}
}
// All exported functions return bounded JSON, never exceptions across the C ABI.
#define CHANNEL_RETURN(expr) try {ctx.output=(expr);return ctx.output.c_str();} catch(...) {return "{\"status\":\"NATIVE_EXCEPTION_REFUSED\"}";}
extern "C" const char *aehl_channel_init(const char *m,const char *n,const char *p){CHANNEL_RETURN(init(m,n,p))}
extern "C" const char *aehl_channel_bind(int pid){CHANNEL_RETURN(bind(pid))}
extern "C" const char *aehl_channel_restore(){CHANNEL_RETURN(ctx.emit(ctx.restore()?"REGISTRATION_RESTORED":"RESTORE_FAILED"))}
extern "C" const char *aehl_channel_receive(){CHANNEL_RETURN(receive())}
extern "C" const char *aehl_channel_read(){CHANNEL_RETURN(read_state())}
extern "C" const char *aehl_channel_close(){CHANNEL_RETURN(ctx.emit(ctx.close()?"CHANNEL_CLOSED":"CLEANUP_FAILED"))}

extern "C" const char *aehl_channel_topology(int pid,const char *path){CHANNEL_RETURN(topology(pid,path))}
