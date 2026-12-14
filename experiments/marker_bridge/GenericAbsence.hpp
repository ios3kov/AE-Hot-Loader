#pragma once
#include "../startup_calibration/SimplestAbsence.hpp"
#include "GenericCapabilities.hpp"
#include <algorithm>
#include <chrono>
#include <set>
#include <sstream>
#include <stdexcept>

namespace generic_effect {
// The probe names the excluded image, never an entry point to invoke.
struct Absence {
    using Clock = std::chrono::steady_clock;
    std::uint64_t deadline = 0;
    std::uint32_t flags = 0, flags2 = 0;
    int slot = -1;
    Clock::time_point stop;
    std::string observer, match, basename, uuid, source_sha256;
    std::string request, proof, registry;
    std::int32_t count = 0;
    std::int64_t revision = 0;
    simplest_absence::UUID bytes{};

    static void Need(bool ok) {
        if (!ok) throw std::invalid_argument("guest absence not established");
    }
    static bool Hex(const std::string& s, std::size_t length) {
        return s.size() == length && s.find_first_not_of("0123456789abcdef") == s.npos;
    }
    static unsigned char Byte(char c) {
        return static_cast<unsigned char>(c <= '9' ? c - '0' : c - 'a' + 10);
    }
    static std::string Decode(const std::string& text, std::size_t size) {
        Need(!text.empty() && text.size() <= size * 2 && !(text.size() % 2) && Hex(text, text.size()));
        std::string result;
        for (std::size_t i = 0; i < text.size(); i += 2) {
            const auto ch = 16 * Byte(text[i]) + Byte(text[i + 1]);
            Need(ch >= 32 && ch <= 126);
            result += static_cast<char>(ch);
        }
        return result;
    }
    static std::string Hash(const std::string& text) {
        const auto hash = resident_binding::Hash({text.begin(), text.end()});
        std::string result;
        for (const unsigned char b : hash) {
            result += "0123456789abcdef"[b >> 4];
            result += "0123456789abcdef"[b & 15];
        }
        return result;
    }
    Absence(const std::string& raw, const std::string& token, std::uint64_t pid,
            std::uint64_t birth, std::uint64_t now, bool choose = false) : request(raw) {
        Need(pid && birth && now && !token.empty() && raw.size() <= 2048);
        std::istringstream in(raw);
        std::string ignored, m, b;
        Need(bool(in >> ignored >> ignored >> ignored >> ignored >> deadline >> ignored >>
                  observer >> m >> b >> uuid >> source_sha256));
        Need(deadline > now && deadline - now <= 600 && Hex(observer, 64) && Hex(uuid, 32) &&
             Hex(source_sha256, 64) && uuid.find_first_not_of('0') != uuid.npos &&
             observer.find_first_not_of('0') != observer.npos && source_sha256.find_first_not_of('0') != source_sha256.npos);
        std::string profile;
        if (choose) {
            Need(bool(in >> flags >> flags2));
            slot = SlotIndex(flags, flags2);
            Need(slot >= 0);
            profile = " " + std::to_string(flags) + " " + std::to_string(flags2);
        }
        Need(raw == "AEHL-CAL-REQUEST-2 " + token + " " + std::to_string(pid) + " " +
             std::to_string(birth) + " " + std::to_string(deadline) + " OWNED-GENERIC-ABSENCE " +
             observer + " " + m + " " + b + " " + uuid + " " + source_sha256 + profile + "\n");
        match = Decode(m, 127);
        basename = Decode(b, 255);
        Need(basename.front() != '.' && basename.find_first_of("/\\%") == basename.npos);
        for (std::size_t i = 0; i < bytes.size(); ++i)
            bytes[i] = static_cast<unsigned char>(Byte(uuid[2*i]) * 16 + Byte(uuid[2*i+1]));
        stop = Clock::now() + std::chrono::seconds(deadline - now);
    }
    void Image() const {
        const auto before = resident_binding::Snapshot();
        for (const auto& item : before) {
            Need(std::filesystem::path(item.path).filename() != basename);
            simplest_absence::CheckUUID(item.header, bytes);
        }
        Need(before == resident_binding::Snapshot());
    }
    template<class Backend>
    std::string Registry(Backend& backend) {
        Need(backend.ObservationAllowed());
        const auto size = backend.Count();
        Need(size > 0 && size <= 8192 && (!count || count == size));
        std::set<std::int32_t> seen;
        std::int32_t cursor = 0;
        std::string list;
        for (int i = 0; i < size; ++i) {
            Need(backend.ObservationAllowed());
            cursor = backend.Next(cursor);
            Need(cursor && seen.insert(cursor).second);
            const auto entry = backend.Match(cursor);
            Need(entry != match);
            list += std::to_string(cursor) + "=" + entry + '\0';
        }
        const char* terminal = nullptr;
        Need(backend.ObservationAllowed() && backend.ExplicitEnd(cursor, &terminal) && terminal &&
             !std::strcmp(terminal, "EXPLICIT_NONE") && backend.Count() == size && backend.ObservationAllowed());
        const auto digest = Hash(list);
        Need(registry.empty() || registry == digest);
        count = size;
        registry = digest;
        return digest;
    }
};
} // namespace generic_effect
