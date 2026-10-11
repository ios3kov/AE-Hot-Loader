#pragma once
#include "PendingStateJournal.hpp"
#include <atomic>
#include <chrono>
#include <memory>
#include <string>

namespace aehl::task_control {
struct JournalSink {
    virtual ~JournalSink() = default;
    virtual bool valid() const noexcept = 0;
    virtual JournalResult append(const AcquisitionSnapshot&, std::uint64_t) = 0;
};
struct JournalFactory {
    virtual ~JournalFactory() = default;
    // Executed only on the I/O worker. No task/child operations in this factory.
    virtual std::unique_ptr<JournalSink> open(ChildBinding, std::uint64_t,
                                            std::uint32_t, std::uint32_t) = 0;
};
class FileJournalFactory final : public JournalFactory {
    class Sink final : public JournalSink {
    public:
        Sink(const char* p, ChildBinding b, std::uint64_t d, std::uint32_t n, std::uint32_t q)
            : file_(p, b, d, n, q) {}
        bool valid() const noexcept override { return file_.valid(); }
        JournalResult append(const AcquisitionSnapshot& s, std::uint64_t t) override { return file_.append(s, t); }
    private: PendingStateJournal file_;
    };
public:
    explicit FileJournalFactory(std::string path) : path_(std::move(path)) {}
    std::unique_ptr<JournalSink> open(ChildBinding b, std::uint64_t d, std::uint32_t n, std::uint32_t q) override {
        return std::make_unique<Sink>(path_.c_str(), b, d, n, q);
    }
private: const std::string path_;
};

// One producer (lifecycle), one consumer (I/O). No producer mutex, allocation,
// disk write or wait. Sixteen cells cover the selected normal core's bounded
// phase/receipt/retirement burst. A smaller frozen limit is usable for pressure
// checks; exhaustion always refuses publication rather than overwriting evidence.
class AsyncStateJournal final {
public:
    static constexpr std::size_t capacity = 16;
    explicit AsyncStateJournal(std::unique_ptr<JournalFactory> factory, std::size_t limit = capacity)
        : factory_(std::move(factory)), owner_(std::this_thread::get_id()), limit_(limit) {}
    AsyncStateJournal(const AsyncStateJournal&) = delete;
    AsyncStateJournal& operator=(const AsyncStateJournal&) = delete;
    // As with the acquisition worker, callers must retain this object until join.
    bool start(ChildBinding b, std::uint64_t d, std::uint32_t n, std::uint32_t q) noexcept {
        if (!on_owner() || attempted_ || !factory_ || !limit_ || limit_ > capacity) return false;
        attempted_ = true; binding_ = b; deadline_ = d; numer_ = n; denom_ = q;
        try { worker_ = std::thread([this] { run(); }); created_ = true; }
        catch (...) { failed_ = true; finished_ = true; }
        return created_;
    }
    JournalResult publish(const AcquisitionSnapshot& s, std::uint64_t t) noexcept {
        if (!on_owner()) return JournalResult::WrongThread;
        if (!attempted_ || closed_ || failed()) return JournalResult::Failed;
        if (have_revision_ && s.revision < revision_) return JournalResult::Invalid;
        if (have_revision_ && s.revision == revision_) return JournalResult::Unchanged;
        const auto h = head_.load(std::memory_order_relaxed);
        const auto r = tail_.load(std::memory_order_acquire);
        if (h == UINT64_MAX || h - r >= limit_) return JournalResult::Failed;
        cells_[h % capacity] = {s, t};
        head_.store(h + 1, std::memory_order_release);
        have_revision_ = true; revision_ = s.revision;
        return JournalResult::Written; // accepted into queue, not a disk receipt
    }
    bool outstanding(std::uint64_t now, std::uint64_t budget) const noexcept {
        if (!on_owner()) return true;
        const auto r = tail_.load(std::memory_order_acquire);
        if (r == head_.load(std::memory_order_acquire)) return false;
        const auto began = cells_[r % capacity].ticks;
        return now < began || now - began >= budget;
    }
    bool full() const noexcept {
        return head_.load(std::memory_order_acquire) - tail_.load(std::memory_order_acquire) >= limit_;
    }
    void close() noexcept { if (on_owner()) { closed_ = true; closing_.store(true); } }
    Result join_finished() noexcept {
        if (!on_owner()) return Result::WrongThread;
        if (joined_) return Result::Refused;
        if (!finished_.load()) return Result::Busy;
        try { if (worker_.joinable()) worker_.join(); }
        catch (...) { return Result::Unknown; }
        joined_ = true; return Result::Accepted;
    }
    bool ready() const noexcept { return ready_.load(); }
    bool failed() const noexcept { return failed_.load(); }
    bool finished() const noexcept { return finished_.load(); }
    bool created() const noexcept { return created_; }
    bool joined() const noexcept { return joined_; }
private:
    struct Cell { AcquisitionSnapshot snapshot{}; std::uint64_t ticks = 0; };
    bool on_owner() const noexcept { return owner_ == std::this_thread::get_id(); }
    void run() noexcept {
        try {
            auto sink = factory_->open(binding_, deadline_, numer_, denom_);
            if (!sink || !sink->valid()) { failed_ = true; finished_ = true; return; }
            ready_ = true;
            for (;;) {
                const auto r = tail_.load(std::memory_order_relaxed);
                const auto h = head_.load(std::memory_order_acquire);
                if (r == h) {
                    if (closing_.load()) break;
                    std::this_thread::sleep_for(std::chrono::milliseconds(1));
                    continue;
                }
                const auto item = cells_[r % capacity];
                const auto result = sink->append(item.snapshot, item.ticks);
                if (result != JournalResult::Written && result != JournalResult::Unchanged) {
                    failed_ = true; break; // no retry, including partial/ambiguous write
                }
                tail_.store(r + 1, std::memory_order_release);
            }
        } catch (...) { failed_ = true; }
        // This flag is processing completion. Only actual join proves worker exit.
        finished_ = true;
    }
    static_assert(std::atomic<std::uint64_t>::is_always_lock_free);
    static_assert(std::atomic<bool>::is_always_lock_free);
    const std::unique_ptr<JournalFactory> factory_;
    const std::thread::id owner_;
    const std::size_t limit_;
    std::array<Cell, capacity> cells_{};
    std::atomic<std::uint64_t> head_{0}, tail_{0};
    std::atomic<bool> ready_{false}, failed_{false}, finished_{false}, closing_{false};
    ChildBinding binding_{};
    std::uint64_t deadline_ = 0, revision_ = 0;
    std::uint32_t numer_ = 0, denom_ = 0;
    bool attempted_ = false, created_ = false, closed_ = false, joined_ = false, have_revision_ = false;
    std::thread worker_;
};
} // namespace aehl::task_control
