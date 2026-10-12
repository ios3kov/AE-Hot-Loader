#include "SingleEnvelopeOwner.hpp"
#include <mach/mach.h>
#include <type_traits>

namespace aehl::collector {
namespace {
static_assert(std::is_same_v<decltype(&mach_msg), mach_msg_return_t (*)(mach_msg_header_t*, mach_msg_option_t,
    mach_msg_size_t, mach_msg_size_t, mach_port_name_t, mach_msg_timeout_t, mach_port_name_t)>);
class PreparedReceiveApi final : public ReceiveApi {
public:
    bool receive_admitted() const noexcept override { return false; }
    bool cleanup_admitted() const noexcept override { return false; }
    ReceiveReturn receive(std::byte* data, std::size_t capacity, mach_port_t endpoint, mach_msg_timeout_t timeout) override {
        if (!receive_admitted() || capacity != receive_capacity) return {};
        const auto raw = mach_msg(reinterpret_cast<mach_msg_header_t*>(data), receive_options, 0,
            static_cast<mach_msg_size_t>(capacity), endpoint, timeout, MACH_PORT_NULL);
        return {Completion::Returned, raw, capacity, true}; // capacity/operation bound, not byte count
    }
    OperationResult deallocate_one(mach_port_t name) override {
        if (!cleanup_admitted()) return {};
        return {Completion::Returned, mach_port_deallocate(mach_task_self(), name), 0, 0};
    }
    OperationResult drop_receive_one(mach_port_t name) override {
        if (!cleanup_admitted()) return {};
        return {Completion::Returned, mach_port_mod_refs(mach_task_self(), name, MACH_PORT_RIGHT_RECEIVE, -1), 0, 0};
    }
};
}
std::unique_ptr<ReceiveApi> make_prepared_receive_api() { return std::make_unique<PreparedReceiveApi>(); }
} // namespace aehl::collector
