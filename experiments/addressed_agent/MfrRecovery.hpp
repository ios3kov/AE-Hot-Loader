#pragma once
#include "Mfr.hpp"
#include "MfrScript.hpp"

namespace mfr {
struct Probe {
    int code{};
    std::uint32_t seed{};
    unsigned active{};
    std::uint64_t read_start{}, failure_ns{};
    bool output_cleared{};
};

using CopyReference = int (*)(char*, std::size_t) noexcept;

inline Probe ProbeFailure(const std::shared_ptr<Session>& session, CopyReference copy) {
    Need(copy && session && session->reserved && session->files && !session->open &&
         !session->active && !session->fault, "probe-session");
    ++session->active;
    struct Leave { Session& session; ~Leave() { --session.active; } } leave{*session};
    auto retained = session->files;
    Probe result;
    result.read_start = Now();
    std::uint8_t prefix[35]{};
    Need(Challenge(*retained, 1, prefix, result.seed), "probe-read");
    std::array<char, 18> output;
    output.fill(0x5a);
    result.active = session->active;
    result.code = copy(output.data() + 1, 16);
    result.failure_ns = Now();
    result.output_cleared = output[1] == 0;
    for (std::size_t i = 0; i < output.size(); ++i)
        if (i != 1 && output[i] != 0x5a) result.output_cleared = false;
    Need(result.code == -2 && result.active == 1 && session->active == 1 &&
         result.failure_ns > result.read_start && result.output_cleared, "unexpected-copy-result");
    return result;
}
} // namespace mfr
