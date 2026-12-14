// Offline 7666 ownership only. No initial load, registration or AE calls.
#pragma once
#include "MarkerImage.hpp"
#include <atomic>
#include <cstring>
#include <dispatch/dispatch.h>
#include <optional>
#include <pthread.h>

namespace selected {
class Executable {
    struct Image : MarkerImage {
        using MarkerImage::MarkerImage;
        std::atomic<unsigned> readers{0};
    };

    // Normal callers explicitly Close on main. If an owner is abandoned
    // during a read, even the fallback destructor must never unload on a worker.
    static void Dispose(Image* image) noexcept {
        if (pthread_main_np()) delete image;
        else dispatch_async_f(dispatch_get_main_queue(), image,
                              [](void* value) { delete static_cast<Image*>(value); });
    }
    std::mutex mutex_;
    std::shared_ptr<Image> image_;
    bool attempted_ = false;
    bool cancelled_ = false;

public:
    class Reader {
        friend class Executable;
        std::shared_ptr<Image> image_;
        explicit Reader(const std::shared_ptr<Image>& image) : image_(image) {
            image_->readers.fetch_add(1, std::memory_order_relaxed);
        }
    public:
        Reader(Reader&&) noexcept = default;
        ~Reader() { if (image_) image_->readers.fetch_sub(1, std::memory_order_release); }
        bool Verify() const noexcept { return image_ && image_->Verify(); }
    };

    bool Acquire(std::shared_ptr<const Snapshot> snapshot, Publication::Clock::time_point deadline) {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (attempted_ || cancelled_) return false;
            attempted_ = true;
        }
        if (!pthread_main_np() || !snapshot || Publication::Clock::now() >= deadline ||
            !snapshot->RecheckHeld() || Publication::Clock::now() >= deadline) return false;
        try {
            std::shared_ptr<Image> candidate(new Image(std::move(snapshot)), Dispose);
            if (Publication::Clock::now() >= deadline || !candidate->Verify()) return false;
            std::lock_guard<std::mutex> lock(mutex_);
            if (cancelled_ || Publication::Clock::now() >= deadline) return false;
            image_ = std::move(candidate);
            return true;
        } catch (...) { return false; }
    }

    std::optional<Reader> Read() {
        std::lock_guard<std::mutex> lock(mutex_);
        if (cancelled_ || !image_) return {};
        return Reader(image_);
    }

    bool Cancel() {
        std::lock_guard<std::mutex> lock(mutex_);
        if (cancelled_) return false;
        cancelled_ = true;
        return true;
    }

    bool Close() {
        if (!pthread_main_np()) return false;
        std::shared_ptr<Image> retiring;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (!cancelled_ || !image_ || image_->readers.load(std::memory_order_acquire)) return false;
            retiring = std::move(image_);
        }
        return retiring->pin.Close() == 0;
    }
};
}  // namespace selected
