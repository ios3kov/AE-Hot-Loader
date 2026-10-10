// Minimal self-only capability probe. No IPC, debugger, memory reads or writes.
// A successful self query does not establish observer access to another task.
#include <mach/mach.h>
#include <mach/arm/thread_status.h>
#include <mach/thread_info.h>
#include <unistd.h>
#include <iostream>

static void state(const arm_debug_state64_t &s) {
    std::cout << "{\"bvr\":[";
    for (unsigned i=0; i<16; ++i) std::cout << (i ? "," : "") << s.__bvr[i];
    std::cout << "],\"bcr\":[";
    for (unsigned i=0; i<16; ++i) std::cout << (i ? "," : "") << s.__bcr[i];
    std::cout << "],\"mdscr_el1\":" << s.__mdscr_el1 << "}";
}

int main(int argc, char **) {
    if (argc != 1) return 2;
    mach_port_t task=MACH_PORT_NULL;
    const auto right=task_get_special_port(mach_task_self(), TASK_READ_PORT, &task);
    std::cout << "{\"pid\":" << getpid() << ",\"scope\":\"SELF_ONLY\",\"right_return\":" << right;
    if (right != KERN_SUCCESS || !MACH_PORT_VALID(task)) {
        if (MACH_PORT_VALID(task)) mach_port_deallocate(mach_task_self(), task);
        std::cout << ",\"status\":\"SELF_RIGHT_BLOCKED\"}\n"; return 0;
    }
    task_audit_token_data_t audit={}; mach_msg_type_number_t ac=TASK_AUDIT_TOKEN_COUNT;
    const auto ar=task_info(task, TASK_AUDIT_TOKEN, reinterpret_cast<task_info_t>(&audit), &ac);
    std::cout << ",\"audit_return\":" << ar << ",\"audit_count\":" << ac;
    if (ar==KERN_SUCCESS && ac==TASK_AUDIT_TOKEN_COUNT) {
        std::cout << ",\"audit_token\":[";
        for (unsigned i=0; i<8; ++i) std::cout << (i ? "," : "") << audit.val[i];
        std::cout << "]";
    }
    arm_debug_state64_t templ={}; mach_msg_type_number_t tc=ARM_DEBUG_STATE64_COUNT;
    const auto tr=task_get_state(task, ARM_DEBUG_STATE64, reinterpret_cast<thread_state_t>(&templ), &tc);
    std::cout << ",\"template\":{\"return\":" << tr << ",\"count\":" << tc;
    if (tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT) { std::cout << ",\"state\":"; state(templ); }
    std::cout << "},\"threads\":[";
    thread_act_array_t threads=nullptr; mach_msg_type_number_t count=0;
    const auto cr=task_threads(task, &threads, &count);
    bool complete=ar==KERN_SUCCESS && ac==TASK_AUDIT_TOKEN_COUNT &&
                  tr==KERN_SUCCESS && tc==ARM_DEBUG_STATE64_COUNT && cr==KERN_SUCCESS && count>0 && count<=64;
    bool cleanup=true;
    if (cr==KERN_SUCCESS) {
        for (mach_msg_type_number_t i=0; i<count; ++i) {
            if (count<=64) {
                thread_identifier_info_data_t id={}; mach_msg_type_number_t ic=THREAD_IDENTIFIER_INFO_COUNT;
                const auto ir=thread_info(threads[i], THREAD_IDENTIFIER_INFO, reinterpret_cast<thread_info_t>(&id), &ic);
                arm_debug_state64_t s={}; mach_msg_type_number_t sc=ARM_DEBUG_STATE64_COUNT;
                const auto sr=thread_get_state(threads[i], ARM_DEBUG_STATE64, reinterpret_cast<thread_state_t>(&s), &sc);
                std::cout << (i ? "," : "") << "{\"id_return\":" << ir << ",\"id_count\":" << ic;
                if (ir==KERN_SUCCESS && ic==THREAD_IDENTIFIER_INFO_COUNT) std::cout << ",\"thread_id\":" << id.thread_id;
                std::cout << ",\"state_return\":" << sr << ",\"state_count\":" << sc;
                if (sr==KERN_SUCCESS && sc==ARM_DEBUG_STATE64_COUNT) { std::cout << ",\"state\":"; state(s); }
                std::cout << "}";
                complete=complete && ir==KERN_SUCCESS && ic==THREAD_IDENTIFIER_INFO_COUNT && sr==KERN_SUCCESS && sc==ARM_DEBUG_STATE64_COUNT;
            }
            cleanup=(mach_port_deallocate(mach_task_self(), threads[i])==KERN_SUCCESS) && cleanup;
        }
        cleanup=(vm_deallocate(mach_task_self(), reinterpret_cast<vm_address_t>(threads), count*sizeof(thread_t))==KERN_SUCCESS) && cleanup;
    }
    cleanup=(mach_port_deallocate(mach_task_self(), task)==KERN_SUCCESS) && cleanup;
    std::cout << "],\"census_return\":" << cr << ",\"census_count\":" << count
              << ",\"cleanup\":" << (cleanup ? "true" : "false") << ",\"status\":\""
              << (complete && cleanup ? "SELF_STATE_CAPTURED" : "SELF_QUERY_INCOMPLETE") << "\"}\n";
    return cleanup ? 0 : 3;
}
