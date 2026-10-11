// Owned native process fixture only. No AE path, debugger or Mach task APIs.
#include "PendingAcquisition.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <mach-o/dyld.h>
#include <atomic>
#include <cerrno>
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <libproc.h>
#include <poll.h>
#include <signal.h>
#include <spawn.h>
#include <string>
#include <sys/stat.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

using namespace aehl::task_control;
static bool write_all(int fd, const void* bytes, std::size_t size) {
    auto p = static_cast<const unsigned char*>(bytes);
    while (size) {
        const auto n = write(fd, p, size);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) return false;
        p += n; size -= static_cast<std::size_t>(n);
    }
    return true;
}
class Fd final {
public:
    explicit Fd(int fd = -1) : fd_(fd) {}
    ~Fd() { if (fd_ >= 0) ::close(fd_); }
    Fd(const Fd&) = delete;
    Fd& operator=(const Fd&) = delete;
    int get() const { return fd_; }
    void reset(int fd = -1) { if (fd_ >= 0) ::close(fd_); fd_ = fd; }
private: int fd_;
};
static int high_fd(int fd) { return fcntl(fd, F_DUPFD_CLOEXEC, 32); }
static bool pipe_owned(Fd& reader, Fd& writer) {
    int pair[2]; if (pipe(pair)) return false;
    Fd low_read(pair[0]), low_write(pair[1]);
    reader.reset(high_fd(pair[0])); writer.reset(high_fd(pair[1]));
    return reader.get() >= 0 && writer.get() >= 0;
}
static bool nonblocking(int fd) {
    const int flags = fcntl(fd, F_GETFL);
    return flags >= 0 && fcntl(fd, F_SETFL, flags | O_NONBLOCK) == 0;
}
class Journal final {
public:
    explicit Journal(const char* path) {
        Fd low(open(path, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC | O_NOFOLLOW, 0600));
        if (low.get() >= 0) fd_.reset(high_fd(low.get()));
    }
    bool valid() const { return fd_.get() >= 0; }
    int descriptor() const { return fd_.get(); }
    void event(const char* event, long a = 0, long b = 0, long c = 0) {
        char line[256];
        const int n = snprintf(line, sizeof line,
            "{\"sequence\":%llu,\"event\":\"%s\",\"a\":%ld,\"b\":%ld,\"c\":%ld}\n",
            static_cast<unsigned long long>(++sequence_), event, a, b, c);
        if (n < 0 || static_cast<std::size_t>(n) >= sizeof line ||
            !write_all(fd_.get(), line, static_cast<std::size_t>(n))) failed_ = true;
    }
    bool failed() const { return failed_; }
private: Fd fd_; std::uint64_t sequence_ = 0; bool failed_ = false;
};
static bool supervisor_signals(Journal& journal) {
    struct sigaction action{}; action.sa_handler = SIG_DFL; sigemptyset(&action.sa_mask);
    if (sigaction(SIGCHLD, &action, nullptr)) return false;
    action.sa_handler = SIG_IGN; // pipe EOF/errors retire the episode, never SIGPIPE-exit
    if (sigaction(SIGPIPE, &action, nullptr)) return false;
    sigset_t mask; sigemptyset(&mask); sigaddset(&mask, SIGCHLD);
    if (pthread_sigmask(SIG_BLOCK, &mask, nullptr)) return false;
    struct sigaction actual{}; sigset_t inherited;
    if (sigaction(SIGCHLD, nullptr, &actual) || pthread_sigmask(SIG_SETMASK, nullptr, &inherited))
        return false;
    const bool ok = actual.sa_handler == SIG_DFL && !(actual.sa_flags & SA_NOCLDWAIT) &&
                    sigismember(&inherited, SIGCHLD) == 1;
    journal.event("SIGNAL_POLICY", ok);
    return ok;
}
static bool self_image(char (&path)[PATH_MAX], std::array<std::uint8_t, 32>& digest) {
    char buffer[PATH_MAX]; std::uint32_t size = sizeof buffer;
    if (_NSGetExecutablePath(buffer, &size) || !realpath(buffer, path)) return false;
    Fd file(open(path, O_RDONLY | O_CLOEXEC | O_NOFOLLOW)); if (file.get() < 0) return false;
    CC_SHA256_CTX context; if (CC_SHA256_Init(&context) != 1) return false;
    char bytes[4096]; std::size_t total = 0;
    for (;;) {
        const auto n = read(file.get(), bytes, sizeof bytes);
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return false;
        if (n == 0) break;
        total += static_cast<std::size_t>(n); if (total > 16 * 1024 * 1024) return false;
        if (CC_SHA256_Update(&context, bytes, static_cast<CC_LONG>(n)) != 1) return false;
    }
    return total != 0 && CC_SHA256_Final(digest.data(), &context) == 1;
}
class FixtureChild final {
public:
    explicit FixtureChild(Journal& journal) : journal_(journal), owner_(std::this_thread::get_id()) {}
    int spawn(const char* self, bool immediate, bool failure, int sentinel, int diagnostic) {
        if (std::this_thread::get_id() != owner_ || pid_ != 0) return EINVAL;
        if (!pipe_owned(command_read_, command_write_) || !pipe_owned(reply_read_, reply_write_))
            return errno ? errno : EIO;
        if (!nonblocking(reply_read_.get())) return errno ? errno : EIO;
        posix_spawnattr_t attributes; posix_spawn_file_actions_t actions;
        int code = posix_spawnattr_init(&attributes);
        if (code) return code;
        code = posix_spawn_file_actions_init(&actions);
        if (code) { posix_spawnattr_destroy(&attributes); return code; }
        sigset_t mask, defaults; sigemptyset(&mask); sigemptyset(&defaults);
        sigaddset(&defaults, SIGCHLD); sigaddset(&defaults, SIGPIPE);
        auto keep = [&](int result) { if (!code) code = result; };
        keep(posix_spawnattr_setsigmask(&attributes, &mask));
        keep(posix_spawnattr_setsigdefault(&attributes, &defaults));
        keep(posix_spawnattr_setflags(&attributes, POSIX_SPAWN_SETSIGMASK |
             POSIX_SPAWN_SETSIGDEF | POSIX_SPAWN_CLOEXEC_DEFAULT));
        keep(posix_spawn_file_actions_addopen(&actions, 0, "/dev/null", O_RDONLY, 0));
        keep(posix_spawn_file_actions_addopen(&actions, 1, "/dev/null", O_WRONLY, 0));
        keep(posix_spawn_file_actions_adddup2(&actions, diagnostic, 2));
        keep(posix_spawn_file_actions_adddup2(&actions, command_read_.get(), 3));
        keep(posix_spawn_file_actions_adddup2(&actions, reply_write_.get(), 4));
        char sentinel_arg[24], parent_arg[24];
        snprintf(sentinel_arg, sizeof sentinel_arg, "%d", sentinel);
        snprintf(parent_arg, sizeof parent_arg, "%d", getpid());
        char child_role[] = "--child", mode[2] = {immediate ? '1' : '0', '\0'};
        char* argv[] = {const_cast<char*>(self), child_role, sentinel_arg, parent_arg, mode, nullptr};
        char environment[] = "AEHL_OWNED_CHILD_FIXTURE=1", path[] = "PATH=/usr/bin:/bin";
        char* env[] = {environment, path, nullptr};
        pid_t candidate = -1;
        journal_.event("SPAWN_REQUEST", failure, immediate);
        if (!code) code = posix_spawn(&candidate, failure ? "/dev/null" : self, &actions,
                                      &attributes, argv, env);
        posix_spawn_file_actions_destroy(&actions); posix_spawnattr_destroy(&attributes);
        // Output PID is undefined on failure: never read it as a child identity.
        if (!code) pid_ = candidate;
        journal_.event("SPAWN_RETURN", code, code ? 0 : pid_);
        command_read_.reset(); reply_write_.reset();
        return code;
    }
    int pid() const { return pid_; }
    std::uint64_t birth() const { return birth_; }
    bool metadata(bool& exited) {
        if (std::this_thread::get_id() != owner_ || pid_ <= 0 || reaped_) return false;
        struct rusage_info_v0 info{};
        journal_.event("METADATA_CALL", pid_, sizeof info);
        // Public installed libproc.h explicitly supports live and zombie targets.
        // Its buffer ABI is rusage_info_t*, with storage selected by this flavor.
        const int code = proc_pid_rusage(pid_, RUSAGE_INFO_V0, reinterpret_cast<rusage_info_t*>(&info));
        journal_.event("METADATA_RETURN", code, code ? errno : 0,
                       code == 0 && info.ri_proc_exit_abstime <= static_cast<std::uint64_t>(LONG_MAX)
                           ? static_cast<long>(info.ri_proc_exit_abstime) : 0);
        if (code != 0 || info.ri_proc_start_abstime == 0 ||
            info.ri_proc_start_abstime > static_cast<std::uint64_t>(LONG_MAX) ||
            info.ri_proc_exit_abstime > static_cast<std::uint64_t>(LONG_MAX)) return false;
        const auto birth = info.ri_proc_start_abstime;
        if (birth_ && birth_ != birth) return false;
        if (!birth_) { birth_ = birth; journal_.event("START_TIME_BOUND", pid_, getpid(), birth_); }
        exited = info.ri_proc_exit_abstime != 0;
        return true;
    }
    int reply() const { return reply_read_.get(); }
    bool request_exit() {
        if (std::this_thread::get_id() != owner_ || pid_ <= 0 || exit_requested_) return false;
        exit_requested_ = true;
        const char command = 'E'; const bool ok = write_all(command_write_.get(), &command, 1);
        journal_.event("CHILD_EXIT_REQUEST", ok); command_write_.reset(); return ok;
    }
    bool wait_terminal(bool allowed, bool fixture_only = false) {
        if (std::this_thread::get_id() != owner_ || pid_ <= 0 || reaped_ || !allowed) {
            journal_.event("WAIT_REFUSED", pid_, allowed); return false;
        }
        // Sole selected-child consuming wait in the entire native executable.
        // No WNOHANG call occurs before this authorization gate.
        journal_.event(fixture_only ? "FIXTURE_ONLY_DRAIN" : "FINAL_WAIT_GATE", pid_);
        int status = 0;
        for (;;) {
            journal_.event("WAIT_CALL", pid_);
            const auto result = waitpid(pid_, &status, 0); const int error = result < 0 ? errno : 0;
            journal_.event("WAIT_RETURN", result, error, status);
            if (result < 0 && error == EINTR) continue;
            if (result != pid_ || (!WIFEXITED(status) && !WIFSIGNALED(status))) return false;
            reaped_ = true; // retire child authority in the same lifecycle transition
            journal_.event("CHILD_RETIRED", pid_, WIFEXITED(status) ? WEXITSTATUS(status) : -1);
            return WIFEXITED(status) && WEXITSTATUS(status) == 37;
        }
    }
private:
    Journal& journal_; const std::thread::id owner_;
    Fd command_read_, command_write_, reply_read_, reply_write_;
    int pid_ = 0; std::uint64_t birth_ = 0; bool reaped_ = false, exit_requested_ = false;
};
struct FixtureClock final : Clock {
    std::atomic<std::uint64_t> now{1};
    std::uint64_t ticks() noexcept override { return now.load(); }
};
struct BlockedResult {
    std::mutex mutex; std::condition_variable condition;
    bool released = false; char choice = 'R';
    std::atomic<bool> entered{false};
    std::atomic<bool> sigchld_blocked{false};
    std::atomic<int> acquired{0}, checked{0}, disposed{0};
};
class FixtureOperations final : public Operations {
public:
    explicit FixtureOperations(std::shared_ptr<BlockedResult> result) : result_(std::move(result)) {}
    bool admitted() const noexcept override { return true; } // injected only
    OperationResult acquire(int) override {
        ++result_->acquired;
        sigset_t mask; const bool blocked = pthread_sigmask(SIG_SETMASK, nullptr, &mask) == 0 &&
            sigismember(&mask, SIGCHLD) == 1;
        result_->sigchld_blocked = blocked; result_->entered = true;
        std::unique_lock<std::mutex> lock(result_->mutex);
        result_->condition.wait(lock, [&] { return result_->released; });
        if (!blocked) return {Completion::Ambiguous, -1, 0, 0};
        if (result_->choice == 'N') return {Completion::Returned, 5, 0, 0};
        if (result_->choice == 'A') return {Completion::Ambiguous, -1, 42, 0};
        return {Completion::Returned, 0, 42, 0}; // never an actual Mach right
    }
    OperationResult corroborate(std::uint32_t) override { ++result_->checked; return {}; }
    OperationResult dispose(std::uint32_t name) override {
        ++result_->disposed; return {Completion::Returned, name == 42 ? 0 : -1, 0, 0};
    }
    OperationResult terminate(std::uint32_t) override { return {}; }
private: const std::shared_ptr<BlockedResult> result_;
};
static int child(int sentinel, int parent, bool immediate) {
    const char* marker = getenv("AEHL_OWNED_CHILD_FIXTURE");
    if (!marker || strcmp(marker, "1")) return 64;
    sigset_t mask; struct sigaction action{};
    const bool queried = pthread_sigmask(SIG_SETMASK, nullptr, &mask) == 0 &&
                         sigaction(SIGCHLD, nullptr, &action) == 0;
    errno = 0; const bool sentinel_closed = fcntl(sentinel, F_GETFD) == -1 && errno == EBADF;
    const std::array<std::int32_t, 7> packet{
        0x4145484c, getpid(), getppid(), queried ? sigismember(&mask, SIGCHLD) : -1,
        queried && action.sa_handler == SIG_DFL, queried && !(action.sa_flags & SA_NOCLDWAIT),
        sentinel_closed};
    const bool ok = getppid() == parent && packet[3] == 0 && packet[4] && packet[5] && packet[6];
    if (!write_all(4, packet.data(), sizeof packet) || !ok) return 65;
    if (!immediate) {
        char command = 0; ssize_t size;
        do { size = read(3, &command, 1); } while (size < 0 && errno == EINTR);
        if (size != 1 || command != 'E') return 66;
    }
    const char bye = 'B'; if (!write_all(4, &bye, 1)) return 67;
    _exit(37); // solely this spawned control child
}
static int supervisor(const char* ledger_path, int recovery_fd, const char* mode) {
    Journal journal(ledger_path); if (!journal.valid()) return 70;
    Fd primary(high_fd(STDIN_FILENO)), recovery(high_fd(recovery_fd));
    close(STDIN_FILENO); close(recovery_fd);
    if (primary.get() < 0 || recovery.get() < 0 || !nonblocking(primary.get()) ||
        !nonblocking(recovery.get()) || !supervisor_signals(journal)) return 71;
    Fd sentinel_low(open("/dev/null", O_RDONLY));
    Fd sentinel(sentinel_low.get() < 0 ? -1 : high_fd(sentinel_low.get()));
    sentinel_low.reset();
    // Deliberately leave one sentinel inheritable to test CLOEXEC_DEFAULT.
    if (sentinel.get() < 0 || fcntl(sentinel.get(), F_SETFD, 0)) return 72;
    char image[PATH_MAX]; std::array<std::uint8_t, 32> digest{};
    if (!self_image(image, digest)) return 73;
    journal.event("SUPERVISOR_READY", getpid(), getppid(), sentinel.get());
    // Allocate fake dependencies before acquiring a real child relationship.
    auto clock = std::make_shared<FixtureClock>();
    auto blocked = std::make_shared<BlockedResult>();
    auto operations = std::make_unique<FixtureOperations>(blocked);
    const auto diagnostic_path = std::string(ledger_path) + ".child-stderr";
    Fd diagnostic_low(open(diagnostic_path.c_str(), O_WRONLY | O_CREAT | O_EXCL |
                          O_CLOEXEC | O_NOFOLLOW, 0600));
    Fd diagnostic(diagnostic_low.get() < 0 ? -1 : high_fd(diagnostic_low.get()));
    diagnostic_low.reset();
    if (diagnostic.get() < 0) return 79;
    FixtureChild owned(journal);
    const bool immediate = strcmp(mode, "immediate") == 0;
    const bool failure = strcmp(mode, "spawn_failure") == 0;
    const int spawned = owned.spawn(image, immediate, failure, sentinel.get(), diagnostic.get());
    if (spawned) { journal.event("NO_CHILD_RECORD", spawned, owned.pid()); return failure ? 0 : 74; }
    if (failure) return 75;
    bool initial_zombie = false;
    if (!owned.metadata(initial_zombie)) {
        journal.event("INITIAL_IDENTITY_REFUSED");
        owned.request_exit(); owned.wait_terminal(true); // no acquisition was started
        return 78;
    }
    ChildBinding binding;
    binding.pid = owned.pid(); binding.birth = owned.birth(); binding.episode = 1;
    binding.image_sha256 = digest;
    binding.direct_child = binding.exclusive_unreaped = binding.image_continuous = binding.owned_disposable = true;
    PendingAcquisition acquisition(std::move(operations), clock, binding, 100);
    if (acquisition.start() != Result::Accepted) {
        AcquisitionSnapshot refused; acquisition.inspect(refused);
        // start() creates no surviving worker on its refusal/creation-error path.
        // If it accounted a creation error, finish that state before the drain.
        if (refused.result_accounted) acquisition.join_accounted();
        journal.event("WORKER_START_REFUSED_NO_EFFECTS");
        owned.request_exit(); owned.wait_terminal(true);
        return 76;
    }
    bool ready = false, eof = false, bye = false, child_notification = false, pending = false;
    bool joined = false, unknown = false, drain = false, failed = false, identity_failed = false;
    std::array<unsigned char, 29> child_bytes{}; std::size_t count = 0;
    for (;;) {
        AcquisitionSnapshot snapshot; acquisition.inspect(snapshot);
        if (blocked->entered && !pending) {
            pending = true; journal.event("ACQUISITION_PENDING", blocked->sigchld_blocked);
        }
        if (snapshot.result_accounted && !joined) {
            acquisition.join_accounted(); joined = true; acquisition.inspect(snapshot);
            journal.event("WORKER_JOINED", static_cast<long>(snapshot.reference), blocked->disposed, blocked->checked);
            for (std::size_t i = 0; i < snapshot.receipt_count; ++i)
                journal.event("EFFECT_RECEIPT", static_cast<long>(snapshot.receipts[i].action),
                              snapshot.receipts[i].returned, snapshot.receipts[i].outcome.code);
        }
        if (joined && !snapshot.final_reap_prerequisite && !unknown) {
            unknown = true; journal.event("REFERENCE_ACCOUNTING_UNKNOWN");
        }
        if (!child_notification && !identity_failed) {
            bool zombie = false;
            if (!owned.metadata(zombie)) {
                identity_failed = failed = true;
                acquisition.invalidate_scope(); journal.event("IDENTITY_REFUSED");
            } else if (zombie) {
                child_notification = true;
                journal.event("CHILD_EXIT_TIME_PENDING", snapshot.result_accounted, blocked->entered);
            }
        }
        if (joined && bye && eof && (snapshot.final_reap_prerequisite || drain)) {
            const bool result = owned.wait_terminal(true, !snapshot.final_reap_prerequisite);
            journal.event("FIXTURE_COMPLETE", result, unknown, failed || journal.failed());
            return result && !failed && !journal.failed() ? 0 : 77;
        }
        struct pollfd fds[] = {{primary.get(), POLLIN, 0}, {recovery.get(), POLLIN, 0},
                               {eof ? -1 : owned.reply(), POLLIN, 0}};
        const int polled = poll(fds, 3, 20);
        if (polled < 0 && errno != EINTR) { failed = true; acquisition.close(); }
        if (fds[2].revents & (POLLIN | POLLHUP)) {
            unsigned char buffer[64]; const auto n = read(owned.reply(), buffer, sizeof buffer);
            if (n == 0) { eof = true; journal.event("CHILD_CHANNEL_EOF"); }
            else if (n > 0) {
                for (ssize_t i = 0; i < n; ++i) {
                    if (count == child_bytes.size()) { failed = true; break; }
                    child_bytes[count++] = buffer[i];
                }
                if (count >= 28 && !ready) {
                    std::array<std::int32_t, 7> packet{}; memcpy(packet.data(), child_bytes.data(), 28);
                    ready = packet[0] == 0x4145484c && packet[1] == owned.pid() && packet[2] == getpid() &&
                            packet[3] == 0 && packet[4] == 1 && packet[5] == 1 && packet[6] == 1;
                    journal.event("CHILD_READY", ready, packet[1], packet[2]);
                    if (!ready) { failed = true; acquisition.close(); }
                }
                if (count == 29 && !bye) { bye = child_bytes[28] == 'B'; journal.event("CHILD_EXIT_COMMIT", bye); }
            } else if (errno != EAGAIN && errno != EINTR) { failed = true; acquisition.close(); }
        }
        for (int channel = 0; channel < 2; ++channel) {
            if (!(fds[channel].revents & (POLLIN | POLLHUP))) continue;
            Fd& descriptor = channel == 0 ? primary : recovery;
            char command; const auto n = read(descriptor.get(), &command, 1);
            if (n == 0) {
                descriptor.reset(); acquisition.close();
                journal.event(channel == 0 ? "CLIENT_EOF_RETIRED" : "RECOVERY_EOF_RETIRED");
                continue; // never exits a process with pending acquisition
            }
            if (n != 1) continue;
            journal.event("CONTROL_COMMAND", command, channel);
            if (command == 'E') { if (!immediate && !owned.request_exit()) failed = true; }
            else if (command == 'X') { clock->now = 100; acquisition.inspect(snapshot); journal.event("EXPIRY", snapshot.expired); }
            else if (command == 'Q') {
                acquisition.close(); journal.event("SHUTDOWN_REFUSED_PENDING", !snapshot.result_accounted);
            } else if (command == 'P') { owned.wait_terminal(false); }
            else if (command == 'C') { journal.event("CHECKPOINT", snapshot.result_accounted, snapshot.expired, snapshot.final_reap_prerequisite); }
            else if (command == 'R' || command == 'N' || command == 'A') {
                std::lock_guard<std::mutex> lock(blocked->mutex);
                if (blocked->released) journal.event("REPLAY_REFUSED");
                else {
                    blocked->choice = command; blocked->released = true; blocked->condition.notify_all();
                    journal.event("INJECTED_RESULT_RELEASE", command);
                }
            } else if (command == 'D' && joined && unknown && blocked->acquired == 1) {
                // Fixture-only administrative drain: no native rights ever existed.
                // Does NOT change the core's Unknown reference or production gate.
                drain = true; journal.event("FIXTURE_ONLY_NO_MACH_RIGHTS", snapshot.final_reap_prerequisite);
            } else { acquisition.close(); journal.event("COMMAND_REFUSED", command); }
        }
    }
}
static bool integer(const char* text, int& value) {
    char* end = nullptr; errno = 0; const long n = strtol(text, &end, 10);
    if (errno || end == text || *end || n < 0 || n > INT_MAX) return false;
    value = static_cast<int>(n); return true;
}
int main(int argc, char** argv) {
    if (argc == 5 && strcmp(argv[1], "--child") == 0) {
        int sentinel = 0, parent = 0;
        if (integer(argv[2], sentinel) && integer(argv[3], parent) &&
            (strcmp(argv[4], "0") == 0 || strcmp(argv[4], "1") == 0))
            return child(sentinel, parent, argv[4][0] == '1');
    }
    if (argc == 5 && strcmp(argv[1], "--supervisor") == 0) {
        int fd = 0; struct stat status{};
        const bool mode = strcmp(argv[4], "normal") == 0 || strcmp(argv[4], "immediate") == 0 ||
            strcmp(argv[4], "spawn_failure") == 0;
        if (integer(argv[3], fd) && fd > 2 && fstat(fd, &status) == 0 && S_ISFIFO(status.st_mode) && mode)
            return supervisor(argv[2], fd, argv[4]);
    }
    fputs("{\"status\":\"FIXTURE_ONLY_REFUSED\",\"AE_allowed\":false}\n", stderr);
    return 64;
}
