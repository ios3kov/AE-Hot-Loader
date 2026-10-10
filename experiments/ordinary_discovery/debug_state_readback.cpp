// Observer-side metadata/register query for the exact owned scalar fixture only.
// No task-memory read, target call, state write, suspend, resume or security change.
#include <mach/mach.h>
#include <mach/arm/thread_status.h>
#include <mach/thread_info.h>
#include <libproc.h>
#include <sys/proc_info.h>
#include <unistd.h>
#include <cerrno>
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>

static bool identity(pid_t pid, const std::string &birth, const std::string &path) {
    char executable[PROC_PIDPATHINFO_MAXSIZE] = {};
    proc_bsdinfo info = {};
    if (proc_pidpath(pid, executable, sizeof executable) <= 0 || path != executable ||
        proc_pidinfo(pid, PROC_PIDTBSDINFO, 0, &info, sizeof info) != sizeof info) return false;
    char start[64];
    std::snprintf(start, sizeof start, "%llu.%06llu", static_cast<unsigned long long>(info.pbi_start_tvsec),
                  static_cast<unsigned long long>(info.pbi_start_tvusec));
    return birth == start && info.pbi_uid == static_cast<uint32_t>(getuid());
}

static void state(const arm_debug_state64_t &value) {
    std::cout << "{\"bvr\":[";
    for (unsigned i=0; i<16; ++i) std::cout << (i ? "," : "") << value.__bvr[i];
    std::cout << "],\"bcr\":[";
    for (unsigned i=0; i<16; ++i) std::cout << (i ? "," : "") << value.__bcr[i];
    std::cout << "],\"mdscr_el1\":" << value.__mdscr_el1 << "}";
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    errno=0; char *end=nullptr; long parsed=std::strtol(argv[1], &end, 10);
    if (errno || *end || parsed<=0 || parsed>INT_MAX) return 2;
    const auto pid=static_cast<pid_t>(parsed);
    const std::string path=argv[3], birth=argv[2];
    const std::string suffix="/aehl-scalar-step";
    if (path.find("/scalar-step-") == std::string::npos ||
        path.size()<suffix.size() || path.substr(path.size()-suffix.size()) != suffix ||
        !identity(pid,birth,path)) return 3;
    mach_port_t task=MACH_PORT_NULL;
    const auto right=task_for_pid(mach_task_self(),pid,&task);
    std::cout << "{\"pid\":" << pid << ",\"task_for_pid\":" << right;
    if (right != KERN_SUCCESS) {
        std::cout << ",\"status\":\"READBACK_BLOCKED\"}\n"; return 0;
    }
    if (!identity(pid,birth,path)) { mach_port_deallocate(mach_task_self(),task); return 3; }
    arm_debug_state64_t templ={}; mach_msg_type_number_t tc=ARM_DEBUG_STATE64_COUNT;
    const auto tr=task_get_state(task,ARM_DEBUG_STATE64,reinterpret_cast<thread_state_t>(&templ),&tc);
    std::cout << ",\"task_template\":{\"return\":" << tr << ",\"count\":" << tc;
    if (tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT) { std::cout << ",\"state\":"; state(templ); }
    std::cout << "},\"threads\":[";
    thread_act_array_t threads=nullptr; mach_msg_type_number_t count=0;
    const auto census=task_threads(task,&threads,&count);
    bool complete=tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT && census==KERN_SUCCESS && count>0 && count<=64;
    if (census==KERN_SUCCESS) {
        for (mach_msg_type_number_t i=0; i<count; ++i) {
            if (count<=64) {
                thread_identifier_info_data_t id={}; mach_msg_type_number_t ic=THREAD_IDENTIFIER_INFO_COUNT;
                const auto ir=thread_info(threads[i],THREAD_IDENTIFIER_INFO,reinterpret_cast<thread_info_t>(&id),&ic);
                arm_debug_state64_t value={}; mach_msg_type_number_t vc=ARM_DEBUG_STATE64_COUNT;
                const auto vr=thread_get_state(threads[i],ARM_DEBUG_STATE64,reinterpret_cast<thread_state_t>(&value),&vc);
                std::cout << (i ? "," : "") << "{\"id_return\":" << ir << ",\"id_count\":" << ic;
                if (ir==KERN_SUCCESS && ic==THREAD_IDENTIFIER_INFO_COUNT) std::cout << ",\"thread_id\":" << id.thread_id;
                std::cout << ",\"state_return\":" << vr << ",\"state_count\":" << vc;
                if (vr==KERN_SUCCESS && vc==ARM_DEBUG_STATE64_COUNT) { std::cout << ",\"state\":"; state(value); }
                std::cout << "}";
                complete=complete && ir==KERN_SUCCESS && ic==THREAD_IDENTIFIER_INFO_COUNT && vr==KERN_SUCCESS && vc==ARM_DEBUG_STATE64_COUNT;
            }
            mach_port_deallocate(mach_task_self(),threads[i]);
        }
        vm_deallocate(mach_task_self(),reinterpret_cast<vm_address_t>(threads),count*sizeof(thread_t));
    }
    std::cout << "],\"census_return\":" << census << ",\"census_count\":" << count
              << ",\"status\":\"" << (complete ? "CAPTURED_RAW_DEBUG_STATE" : "READBACK_BLOCKED") << "\"}\n";
    mach_port_deallocate(mach_task_self(),task);
    return identity(pid,birth,path) ? 0 : 3;
}
