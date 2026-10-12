#pragma once
#include <mach/mach_types.h>
#include <cstdint>
#include <memory>
#include <utility>

namespace aehl::collector {
template<class Session> class EndpointSetupSession;
class SingleEnvelopeOwner;
enum class EndpointReference { Absent, Owned, Unknown, Released };
enum class EndpointHolder { Setup, Envelope };
// Diagnostic state has no port name and conveys no disposal authority.
struct EndpointGrantView {
    std::uint64_t instance = 0;
    EndpointReference receive = EndpointReference::Absent, send = EndpointReference::Absent;
    EndpointHolder holder = EndpointHolder::Setup;
    bool present = false;
};
class EndpointGrant final {
public:
    EndpointGrant() noexcept = default;
    EndpointGrant(EndpointGrant&& other) noexcept : record_(std::move(other.record_)) {}
    EndpointGrant(const EndpointGrant&) = delete;
    EndpointGrant& operator=(const EndpointGrant&) = delete;
    EndpointGrant& operator=(EndpointGrant&&) = delete;
    ~EndpointGrant() = default; // no Mach effects; unresolved enclosing owner must remain retained
private:
    template<class> friend class EndpointSetupSession;
    friend class SingleEnvelopeOwner;
    struct Record {
        std::uint64_t instance = 0;
        mach_port_t name = 0;
        EndpointReference receive = EndpointReference::Absent, send = EndpointReference::Absent;
        EndpointHolder holder = EndpointHolder::Setup;
    };
    bool ready() const noexcept {
        return record_ && record_->name && record_->name != static_cast<mach_port_t>(-1) &&
            record_->receive == EndpointReference::Owned && record_->send == EndpointReference::Owned &&
            record_->holder == EndpointHolder::Setup;
    }
    bool closed() const noexcept {
        return !record_ || ((record_->receive == EndpointReference::Absent || record_->receive == EndpointReference::Released) &&
                           (record_->send == EndpointReference::Absent || record_->send == EndpointReference::Released));
    }
    EndpointGrantView view() const noexcept {
        if (!record_) return {};
        return {record_->instance, record_->receive, record_->send, record_->holder, true};
    }
    std::unique_ptr<Record> record_;
};
} // namespace aehl::collector
