/* Syntax only: this file has no main and performs no operation. */
#include <mach/mach.h>
#include <sys/wait.h>
#include <sys/types.h>
_Static_assert(__builtin_types_compatible_p(__typeof__(&task_terminate),
    kern_return_t (*)(task_t)), "task_terminate signature");
_Static_assert(__builtin_types_compatible_p(__typeof__(&mach_port_mod_refs),
    kern_return_t (*)(ipc_space_t, mach_port_name_t, mach_port_right_t,
                      mach_port_delta_t)), "receive contribution disposal");
_Static_assert(__builtin_types_compatible_p(__typeof__(&mach_port_deallocate),
    kern_return_t (*)(ipc_space_t, mach_port_name_t)), "single reference disposal");
_Static_assert(__builtin_types_compatible_p(__typeof__(&waitpid),
    pid_t (*)(pid_t, int *, int)), "exact child wait");
_Static_assert(MACH_PORT_RIGHT_RECEIVE == 1, "receive right selector");
_Static_assert(WNOHANG == 1, "nonblocking wait flag");
