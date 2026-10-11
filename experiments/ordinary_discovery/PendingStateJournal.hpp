#pragma once
#include "PendingAcquisition.hpp"
#include <cerrno>
#include <cstdio>
#include <fcntl.h>
#include <limits>
#include <sys/stat.h>
#include <unistd.h>

namespace aehl::task_control {
enum class JournalResult { Written, Unchanged, WrongThread, Invalid, Failed };

// Lifecycle thread only; worker never writes this file. No process-control
// authority can be reconstructed from these diagnostic scalars.
class PendingStateJournal final {
public:
    PendingStateJournal(const char* path, ChildBinding binding, std::uint64_t deadline,
                        std::uint32_t numer, std::uint32_t denom)
        : binding_(binding), deadline_(deadline), numer_(numer), denom_(denom),
          owner_(std::this_thread::get_id()) {
        bool digest = false;
        for (auto byte : binding.image_sha256) digest |= byte != 0;
        if (!path || !deadline || !numer || !denom || !binding.episode ||
            binding.pid <= 0 || !binding.birth || !digest) return;
        fd_ = open(path, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC | O_NOFOLLOW, 0600);
        if (fd_ < 0) return;
        struct stat status{};
        if (fstat(fd_, &status) != 0 || !S_ISREG(status.st_mode)) { close(fd_); fd_ = -1; }
    }
    ~PendingStateJournal() { if (fd_ >= 0) close(fd_); }
    PendingStateJournal(const PendingStateJournal&) = delete;
    PendingStateJournal& operator=(const PendingStateJournal&) = delete;
    bool valid() const noexcept { return fd_ >= 0; }
    JournalResult append(const AcquisitionSnapshot& s, std::uint64_t sampled_ticks) {
        if (std::this_thread::get_id() != owner_) return JournalResult::WrongThread;
        if (fd_ < 0 || poisoned_) return JournalResult::Failed;
        if (!valid_snapshot(s)) return JournalResult::Invalid;
        if (recorded_ && s.revision < revision_) return JournalResult::Invalid;
        if (recorded_ && s.revision == revision_) return JournalResult::Unchanged;
        if (sequence_ == std::numeric_limits<std::uint64_t>::max()) return JournalResult::Invalid;
        const char* closure = s.joined && s.final_reap_prerequisite
            ? "READY_FOR_SEPARATE_FINAL_WAIT" : "CLOSURE_UNKNOWN";
        char line[2048]; std::size_t length = 0;
        auto add = [&](const char* format, auto... args) {
            if (length >= sizeof line) return false;
            const int n = snprintf(line + length, sizeof line - length, format, args...);
            if (n < 0 || static_cast<std::size_t>(n) >= sizeof line - length) return false;
            length += static_cast<std::size_t>(n); return true;
        };
        using U = unsigned long long;
        char digest[65];
        for (std::size_t i = 0; i < binding_.image_sha256.size(); ++i)
            snprintf(digest + i * 2, 3, "%02x", static_cast<unsigned>(binding_.image_sha256[i]));
        if (!add("{\"sequence\":%llu,\"episode\":%llu,\"pid\":%d,\"birth\":%llu,"
                 "\"image_sha256\":\"%s\",\"deadline_ticks\":%llu,\"sampled_ticks\":%llu,"
                 "\"ns_per_tick_numer\":%u,\"ns_per_tick_denom\":%u,"
                 "\"revision\":%llu,\"phase\":%u,\"result\":%u,\"reference\":%u,"
                 "\"retired\":%s,\"expired\":%s,\"scope_intact\":%s,"
                 "\"accounted\":%s,\"joined\":%s,\"reap_prerequisite\":%s,"
                 "\"closure\":\"%s\",\"AE_allowed\":false,\"receipts\":[",
                 static_cast<U>(sequence_ + 1), static_cast<U>(binding_.episode), binding_.pid,
                 static_cast<U>(binding_.birth), digest, static_cast<U>(deadline_),
                 static_cast<U>(sampled_ticks), numer_, denom_, static_cast<U>(s.revision),
                 static_cast<unsigned>(s.phase), static_cast<unsigned>(s.result),
                 static_cast<unsigned>(s.reference), boolean(s.retired), boolean(s.expired),
                 boolean(s.scope_intact), boolean(s.result_accounted), boolean(s.joined),
                 boolean(s.final_reap_prerequisite), closure)) return JournalResult::Invalid;
        for (std::size_t i = 0; i < s.receipt_count; ++i) {
            const auto& r = s.receipts[i];
            if (!add("%s{\"action\":%u,\"returned\":%s,\"completion\":%u,"
                     "\"code\":%d,\"name\":%u,\"pid\":%d}", i ? "," : "",
                     static_cast<unsigned>(r.action), boolean(r.returned),
                     static_cast<unsigned>(r.outcome.completion), r.outcome.code,
                     r.outcome.name, r.outcome.pid)) return JournalResult::Invalid;
        }
        if (!add("%s", "]}\n")) return JournalResult::Invalid;
        std::size_t offset = 0;
        while (offset < length) {
            const auto written = write(fd_, line + offset, length - offset);
            if (written < 0 && errno == EINTR) continue;
            if (written <= 0) { poisoned_ = true; return JournalResult::Failed; }
            offset += static_cast<std::size_t>(written);
        }
        recorded_ = true; revision_ = s.revision; ++sequence_;
        return JournalResult::Written;
    }
private:
    static const char* boolean(bool b) { return b ? "true" : "false"; }
    static bool valid_snapshot(const AcquisitionSnapshot& s) {
        if (s.receipt_count > s.receipts.size() ||
            static_cast<unsigned>(s.phase) > static_cast<unsigned>(AcquisitionPhase::Joined) ||
            static_cast<unsigned>(s.result) > static_cast<unsigned>(Result::Unknown) ||
            static_cast<unsigned>(s.reference) > static_cast<unsigned>(Reference::Unknown) ||
            (s.joined && (!s.result_accounted || s.phase != AcquisitionPhase::Joined)) ||
            (s.phase == AcquisitionPhase::Joined && !s.joined) ||
            (s.final_reap_prerequisite && (!s.joined || !s.scope_intact ||
                (s.reference != Reference::Absent && s.reference != Reference::Released)))) return false;
        for (std::size_t i = 0; i < s.receipt_count; ++i) {
            const auto& r = s.receipts[i];
            if (static_cast<unsigned>(r.action) > static_cast<unsigned>(Action::Dispose) ||
                static_cast<unsigned>(r.outcome.completion) > static_cast<unsigned>(Completion::Ambiguous) ||
                r.returned != (r.outcome.completion == Completion::Returned))
                return false;
        }
        return true;
    }
    const ChildBinding binding_;
    const std::uint64_t deadline_;
    const std::uint32_t numer_, denom_;
    const std::thread::id owner_;
    int fd_ = -1;
    bool recorded_ = false, poisoned_ = false;
    std::uint64_t sequence_ = 0, revision_ = 0;
};
} // namespace aehl::task_control
