#pragma once
#include "SessionOwner.hpp"
#include <array>
#include <string>

namespace aehl::task_control {
// Only the separately built cooperative control child. Not an AE launcher.
inline constexpr std::uint64_t control_build_token = 0x4354524c32303236ULL;
struct ControlHello { std::uint64_t magic, token, episode; std::int32_t pid, ppid; std::uint64_t mode; };
static_assert(sizeof(ControlHello) == 40);
struct ChildEvent { const char* event; int code, error, pid, status; std::uint64_t value; int peer_pid, peer_ppid; };
class NativeSessionChild final : public SessionChild {
public:
    enum class Mode { Normal, EarlyExit, Delayed, Reexec, SpawnFailure };
    NativeSessionChild(std::string absolute_control_path, std::array<std::uint8_t,32> expected_digest, int owned_diagnostic_fd, Mode, std::uint64_t episode, bool automatic_shutdown = true);
    ~NativeSessionChild(); // Requires retained owner until terminal wait/no child.
    BindResult bind(ChildBinding&) noexcept override;
    BindResult progress_binding(ChildBinding&) noexcept override;
    int owned_pid() const noexcept override;
    bool authority_intact() const noexcept override { return false; } // never acquisition eligible
    bool wait_authority_intact() const noexcept override;
    bool cooperative_exit_on_retire() const noexcept override { return automatic_shutdown_; }
    bool request_exit() noexcept override;
    void retire_commands() noexcept override;
    WaitReceipt wait_exact_nonblocking(int) noexcept override;
    const std::array<ChildEvent,128>& events() const noexcept { return events_; }
    std::size_t event_count() const noexcept { return event_count_; }
    unsigned waits() const noexcept { return waits_; }
    unsigned running_waits() const noexcept { return running_waits_; }
    unsigned metadata_queries() const noexcept { return metadata_queries_; }
    bool reaped() const noexcept { return reaped_; }
    bool overflowed() const noexcept { return overflow_; }
    static bool prepare_supervisor_signals() noexcept;
private:
    void note(const char*, int = 0, int = 0, int = 0, std::uint64_t = 0, int = 0, int = 0) noexcept;
    bool on_owner() const noexcept;
    void close_fd(int&) noexcept;
    bool setup() noexcept;
    const std::string path_;
    const std::array<std::uint8_t,32> expected_digest_;
    const bool automatic_shutdown_;
    const Mode mode_;
    const std::uint64_t episode_;
    const std::thread::id owner_;
    std::array<std::uint8_t,32> digest_{};
    std::array<char,40> bytes_{};
    std::array<ChildEvent,128> events_{};
    std::size_t have_=0, event_count_=0;
    int command_read_=-1, command_write_=-1, reply_read_=-1, reply_write_=-1, artifact_=-1, diagnostic_=-1;
    unsigned waits_=0, running_waits_=0, metadata_queries_=0;
    bool exit_observed_=false;
    int pid_=0;
    std::uint64_t birth_=0;
    bool prepared_=false, attempted_=false, no_child_=false, uncertain_=false, reaped_=false;
    bool exit_attempted_=false, retired_=false, overflow_=false, pre_exec_=false;
    BindResult binding_result_=BindResult::Pending;
};
} // namespace aehl::task_control
