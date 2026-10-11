#pragma once
#include "SessionOwner.hpp"
#include <fcntl.h>
#include <poll.h>
#include <unistd.h>

namespace aehl::task_control {
// Takes exclusive ownership of two already-created control read descriptors.
// No child/task operations; failed endpoints are removed permanently from poll.
class SessionChannels final : public SessionControl {
public:
    SessionChannels(int a, int b) noexcept : descriptors_{a, b}, owner_(std::this_thread::get_id()) {
        if (a >= 0 && a == b) { descriptors_[1] = -1; valid_ = false; }
        for (auto& fd : descriptors_) {
            if (fd <= 2) { fd = -1; valid_ = false; continue; }
            const auto flags = fcntl(fd, F_GETFL);
            if (flags < 0 && errno == EBADF) { fd = -1; valid_ = false; continue; }
            const auto descriptor_flags = fcntl(fd, F_GETFD);
            struct stat info{};
            if (flags < 0 || descriptor_flags < 0 || (flags & O_ACCMODE) != O_RDONLY ||
                fstat(fd, &info) < 0 || !S_ISFIFO(info.st_mode) || fcntl(fd, F_SETFL, flags | O_NONBLOCK) < 0 ||
                fcntl(fd, F_SETFD, descriptor_flags | FD_CLOEXEC) < 0) valid_ = false;
        }
    }
    ~SessionChannels() { for (auto fd : descriptors_) if (fd >= 0) close(fd); }
    SessionChannels(const SessionChannels&) = delete;
    SessionChannels& operator=(const SessionChannels&) = delete;
    Result poll_once(SessionOwner& owner) noexcept override {
        if (owner_ != std::this_thread::get_id()) return Result::WrongThread;
        if (!valid_) { owner.channel(0, ChannelEvent::PermanentError); owner.channel(1, ChannelEvent::PermanentError); remove(0); remove(1); return Result::Refused; }
        struct pollfd polls[2]{};
        for (unsigned i = 0; i < 2; ++i) { polls[i].fd = owner.channel_active(i) ? descriptors_[i] : -1; polls[i].events = POLLIN; }
        const auto ready = poll(polls, 2, 0);
        if (ready < 0) {
            if (errno == EINTR) return Result::Busy;
            for (unsigned i = 0; i < 2; ++i) { owner.channel(i, ChannelEvent::PermanentError); remove(i); }
            return Result::Unknown;
        }
        for (unsigned i = 0; i < 2; ++i) {
            if (polls[i].revents & (POLLERR | POLLNVAL)) {
                owner.channel(i, ChannelEvent::PermanentError);
                if (polls[i].revents & POLLNVAL) descriptors_[i] = -1; // lost fd: never close a recycled number
                else remove(i);
                continue;
            }
            if (!(polls[i].revents & (POLLIN | POLLHUP))) continue;
            char command = 0; const auto n = read(descriptors_[i], &command, 1);
            if (n == 0) { owner.channel(i, ChannelEvent::EOFReached); remove(i); }
            else if (n < 0) {
                if (errno != EINTR && errno != EAGAIN) { owner.channel(i, ChannelEvent::PermanentError); remove(i); }
            } else owner.channel(i, command == 'Q' ? ChannelEvent::Shutdown : ChannelEvent::InvalidCommand);
        }
        return Result::Accepted;
    }
private:
    void remove(unsigned i) noexcept { if (descriptors_[i] >= 0) close(descriptors_[i]); descriptors_[i] = -1; }
    std::array<int, 2> descriptors_;
    const std::thread::id owner_;
    bool valid_ = true;
};
} // namespace aehl::task_control
