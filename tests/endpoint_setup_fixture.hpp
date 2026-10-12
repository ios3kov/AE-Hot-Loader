#pragma once
#include "../experiments/ordinary_discovery/EndpointSetupSession.hpp"
#include <stdexcept>
#include <chrono>
namespace aehl::fixture {
struct KnownEndpointApi final : collector::EndpointSetupApi {
    bool setup_admitted() const noexcept override { return true; }
    bool registration_admitted() const noexcept override { return true; }
    bool cleanup_admitted() const noexcept override { return true; }
    collector::EndpointEffect allocate(mach_port_t& output) override {
        output = 60; return {{task_control::Completion::Returned, 0}, collector::EndpointReference::Owned, false};
    }
    collector::EndpointEffect make_send(mach_port_t) override {
        return {{task_control::Completion::Returned, 0}, collector::EndpointReference::Owned, false};
    }
    collector::RegistrationEffect register_selected(collector::SelectedThreadBinding, mach_port_t,
        exception_mask_t, exception_behavior_t, thread_state_flavor_t, collector::SavedHandlerBlock& saved) override {
        saved.accounting_complete = true;
        return {{task_control::Completion::Returned, 0}, collector::RegistrationRoute::Installed};
    }
};
template<class Session, class... Args>
collector::EndpointSetupSession<Session>& prepared(std::shared_ptr<task_control::TerminalChildWait> wait,
    std::unique_ptr<task_control::TerminalApi> task, std::unique_ptr<collector::ReceiveApi> receive,
    std::shared_ptr<task_control::Clock> clock, task_control::OriginalChildIdentity child, Args&&... args) {
    auto* p = collector::EndpointSetupSession<Session>::create(std::make_unique<KnownEndpointApi>(),
        std::move(wait), std::move(task), std::move(receive), std::move(clock), child, std::forward<Args>(args)...);
    if (!p || p->allocate_endpoint() != task_control::Result::Accepted ||
        p->create_send() != task_control::Result::Accepted || p->adopt() != task_control::Result::Accepted)
        throw std::runtime_error("injected endpoint preparation failed");
    return *p;
}
template<class Session>
void registered(collector::EndpointSetupSession<Session>& session) {
    using namespace task_control;
    if (session.start_registration({789,456,999,1234}) != Result::Accepted)
        throw std::runtime_error("injected route reservation failed");
    // Completion inspected under the production mutex; no sleep-based pairing.
    collector::EndpointSetupSnapshot s;
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(10);
    while (true) {
        if (session.inspect_setup(s) != Result::Accepted) throw std::runtime_error("inspection failed");
        if (s.registration_done) break;
        if (std::chrono::steady_clock::now() >= deadline) throw std::runtime_error("route completion deadline");
        std::this_thread::yield();
    }
    if (session.join_registration() != Result::Accepted) throw std::runtime_error("route join failed");
}
} // namespace aehl::fixture
