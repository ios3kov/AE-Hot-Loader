#pragma once
#include "TerminalSessionOwner.hpp"
#include <mach/message.h>
#include <mach/ndr.h>
#include <mach/exception_types.h>
#include <array>
#include <cstddef>
#include <cstring>

namespace aehl::collector {
using namespace aehl::task_control;
constexpr std::size_t receive_capacity = 256;
constexpr mach_msg_option_t receive_options = MACH_RCV_MSG | MACH_RCV_LARGE |
    MACH_RCV_TIMEOUT | MACH_RCV_INTERRUPT |
    MACH_RCV_TRAILER_TYPE(MACH_MSG_TRAILER_FORMAT_0) |
    MACH_RCV_TRAILER_ELEMENTS(MACH_RCV_TRAILER_AUDIT);
static_assert((receive_options & MACH_SEND_MSG) == 0);
static_assert(sizeof(mach_msg_header_t) == 24 && sizeof(mach_msg_port_descriptor_t) == 12);
static_assert(sizeof(mach_msg_audit_trailer_t) == 52 && sizeof(NDR_record_t) == 8);

enum class ReceiveKind { NotCalled, RetryNoMessage, FinalNoMessage, Delivered,
    PartialBody, KernelDestroyed, QueuedUnreceived, AccountingUnknown };
struct ReceiveReturn {
    Completion completion = Completion::Unavailable;
    mach_msg_return_t raw = KERN_FAILURE;
    // This is the declared safe storage bound, NOT invented bytes_received.
    // Synthetic calls supply their real synthetic extent. Prepared native
    // provider would use operation/capacity guarantees, still unadmitted.
    std::size_t storage_bound = 0;
    bool bound_established = false;
};
struct ReceiveOutcome {
    ReceiveKind kind = ReceiveKind::NotCalled;
    mach_msg_return_t raw = KERN_FAILURE, base = KERN_FAILURE;
    unsigned shortage_bits = 0;
};
inline ReceiveOutcome classify_receive(ReceiveReturn r) noexcept {
    ReceiveOutcome o; o.raw = r.raw;
    if (r.completion == Completion::Unavailable) return o;
    o.kind = ReceiveKind::AccountingUnknown;
    if (r.completion != Completion::Returned) return o;
    const auto raw = static_cast<unsigned>(r.raw);
    o.base = static_cast<mach_msg_return_t>(raw & ~static_cast<unsigned>(MACH_MSG_MASK));
    o.shortage_bits = raw & MACH_MSG_MASK;
    constexpr unsigned shortages = MACH_MSG_IPC_SPACE | MACH_MSG_VM_SPACE | MACH_MSG_IPC_KERNEL | MACH_MSG_VM_KERNEL;
    if (o.shortage_bits && ((o.shortage_bits & ~shortages) ||
        (o.base != MACH_RCV_BODY_ERROR && o.base != MACH_RCV_HEADER_ERROR))) return o;
    switch (o.base) {
        case MACH_MSG_SUCCESS: o.kind = ReceiveKind::Delivered; break;
        case MACH_RCV_BODY_ERROR: o.kind = ReceiveKind::PartialBody; break;
        case MACH_RCV_HEADER_ERROR: case MACH_RCV_INVALID_DATA: case MACH_RCV_INVALID_NOTIFY:
            o.kind = ReceiveKind::KernelDestroyed; break;
        case MACH_RCV_TOO_LARGE: o.kind = ReceiveKind::QueuedUnreceived; break; // fixed LARGE policy
        case MACH_RCV_TIMED_OUT: case MACH_RCV_INTERRUPTED: o.kind = ReceiveKind::RetryNoMessage; break;
        case MACH_RCV_INVALID_NAME: case MACH_RCV_INVALID_TRAILER: case MACH_RCV_PORT_DIED:
            o.kind = ReceiveKind::FinalNoMessage; break;
        default: break; // No extrapolation to new/legacy codes or unknown copyout.
    }
    return o;
}
enum class ContributionRole { Reply, Voucher, Thread, Task };
enum class ContributionState { Owned, Released, Unknown };
struct EnvelopeContribution {
    ContributionRole role = ContributionRole::Reply;
    mach_port_t name = MACH_PORT_NULL;
    mach_msg_type_name_t right = 0;
    ContributionState state = ContributionState::Owned;
    OperationResult disposal{};
};
struct EnvelopeLedger {
    std::array<EnvelopeContribution, 4> contributions{};
    std::size_t count = 0;
    bool accounting_complete = true, selected_shape = false, audit_complete = false;
    audit_token_t audit{}; // structure only, never authentication
    std::array<std::int64_t, 2> codes{};
    mach_msg_type_number_t code_count = 0;
};
template<class T> inline bool copy_field(const std::byte* data, std::size_t bound,
                                        std::size_t offset, T& out) noexcept {
    if (offset > bound || sizeof(T) > bound - offset) return false;
    std::memcpy(&out, data + offset, sizeof(T)); return true;
}
inline bool add_port(EnvelopeLedger& l, ContributionRole role, mach_port_t name,
                     mach_msg_type_name_t right) noexcept {
    if (right != MACH_MSG_TYPE_PORT_SEND && right != MACH_MSG_TYPE_PORT_SEND_ONCE) {
        l.accounting_complete = false; return false;
    }
    // Null/dead values transferred by kernel have no imported live contribution.
    // A later conversion of an OWNED right to a dead name is a different event.
    if (name == MACH_PORT_NULL || name == MACH_PORT_DEAD) return true;
    if (l.count == l.contributions.size()) { l.accounting_complete = false; return false; }
    l.contributions[l.count++] = {role, name, right, ContributionState::Owned, {}};
    return true;
}
inline EnvelopeLedger decode_envelope(const std::byte* data, std::size_t capacity,
                                      ReceiveReturn r, ReceiveOutcome o,
                                      mach_port_t endpoint) noexcept {
    EnvelopeLedger l;
    if (o.kind != ReceiveKind::Delivered && o.kind != ReceiveKind::PartialBody) {
        l.accounting_complete = o.kind != ReceiveKind::AccountingUnknown;
        return l; // Never interpret stale header numbers after no-message/destruction.
    }
    if (!data || !r.bound_established || r.storage_bound > capacity) {
        l.accounting_complete = false; return l;
    }
    const auto bound = r.storage_bound;
    mach_msg_header_t h{};
    if (!copy_field(data, bound, 0, h)) { l.accounting_complete = false; return l; }
    const auto remote = MACH_MSGH_BITS_REMOTE(h.msgh_bits);
    if (remote != 0) add_port(l, ContributionRole::Reply, h.msgh_remote_port, remote);
    else if (h.msgh_remote_port != MACH_PORT_NULL) l.accounting_complete = false;
    const auto voucher = MACH_MSGH_BITS_VOUCHER(h.msgh_bits);
    if (voucher != 0) add_port(l, ContributionRole::Voucher, h.msgh_voucher_port, voucher);
    else if (h.msgh_voucher_port != MACH_PORT_NULL) l.accounting_complete = false;
    if (h.msgh_size < sizeof(h) || h.msgh_size > bound) { l.accounting_complete = false; return l; }
    const auto message_bound = static_cast<std::size_t>(h.msgh_size);
    std::size_t offset = sizeof(h);
    mach_msg_body_t body{};
    bool expected = (h.msgh_bits & MACH_MSGH_BITS_COMPLEX) != 0;
    if (expected) {
        if (!copy_field(data, message_bound, offset, body)) { l.accounting_complete = false; return l; }
        offset += sizeof(body);
        if (body.msgh_descriptor_count > 2) { l.accounting_complete = false; return l; }
        for (unsigned i = 0; i < body.msgh_descriptor_count; ++i) {
            mach_msg_port_descriptor_t p{};
            if (!copy_field(data, message_bound, offset, p) || p.type != MACH_MSG_PORT_DESCRIPTOR) {
                l.accounting_complete = false; return l; // Never stride over unsupported OOL/guarded data.
            }
            if (!add_port(l, i ? ContributionRole::Task : ContributionRole::Thread, p.name, p.disposition)) return l;
            expected = expected && p.disposition == MACH_MSG_TYPE_PORT_SEND && p.name != MACH_PORT_NULL && p.name != MACH_PORT_DEAD;
            offset += sizeof(p);
        }
        expected = expected && body.msgh_descriptor_count == 2;
    }
    // Resource accounting already completed; semantic/trailer failure cannot erase it.
    if (!l.accounting_complete || !expected || voucher || h.msgh_id != 2405 ||
        remote != MACH_MSG_TYPE_PORT_SEND_ONCE || h.msgh_remote_port == MACH_PORT_NULL ||
        h.msgh_remote_port == MACH_PORT_DEAD || h.msgh_local_port != endpoint) return l;
    NDR_record_t ndr{}; exception_type_t exception = 0; mach_msg_type_number_t count = 0;
    if (!copy_field(data, message_bound, offset, ndr)) return l;
    offset += sizeof(ndr);
    if (!copy_field(data, message_bound, offset, exception)) return l;
    offset += sizeof(exception);
    if (!copy_field(data, message_bound, offset, count)) return l;
    offset += sizeof(count);
    if (std::memcmp(&ndr, &NDR_record, sizeof(ndr)) || exception != EXC_BREAKPOINT || count > 2 ||
        message_bound - offset != count * sizeof(std::int64_t)) return l;
    for (unsigned i = 0; i < count; ++i)
        if (!copy_field(data, message_bound, offset + i * sizeof(std::int64_t), l.codes[i])) return l;
    l.code_count = count;
    const auto trailer_offset = (message_bound + 3u) & ~std::size_t(3u); // bounded by fixed capacity
    mach_msg_audit_trailer_t trailer{};
    if (!copy_field(data, bound, trailer_offset, trailer) || trailer.msgh_trailer_type != MACH_MSG_TRAILER_FORMAT_0 ||
        trailer.msgh_trailer_size < sizeof(trailer) || trailer_offset > bound ||
        trailer.msgh_trailer_size > bound - trailer_offset) return l;
    l.audit = trailer.msgh_audit; l.audit_complete = true;
    l.selected_shape = o.kind == ReceiveKind::Delivered;
    return l;
}
} // namespace aehl::collector
