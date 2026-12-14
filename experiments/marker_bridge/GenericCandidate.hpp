#pragma once
#include "GenericState.hpp"
#include "GenericCapabilities.hpp"
#include "../ordinary_discovery/ResidentImageBinding.hpp"
#include <charconv>
#include <filesystem>
#include <stdexcept>
#include <vector>

namespace generic_effect {
// The descriptor is data, never a path to execute. Derive the only permitted
// destination from the observer's own control directory. Hold all strings
// until after the synchronous Connect call and final inventory checks.
class Candidate {
    std::string root_, original_, bundle_, entry_, sha_, uuid_, version_, match_, name_, digest_;
    std::uint32_t flags_, flags2_, version_code_;
    std::vector<std::pair<std::string, std::string>> files_;
    std::vector<File> views_;

    static void Need(bool ok) {
        if (!ok) throw std::invalid_argument("invalid runtime effect descriptor");
    }
    static bool Hex(const std::string& s, std::size_t length) {
        return s.size() == length && s.find_first_not_of("0123456789abcdef") == s.npos;
    }
    static std::string Decode(const std::string& s, std::size_t limit) {
        Need(!s.empty() && s.size() % 2 == 0 && s.size() <= limit*2 && Hex(s, s.size()));
        std::string result;
        const auto digit = [](char c) { return c <= '9' ? c-'0' : c-'a'+10; };
        for (std::size_t i=0; i<s.size(); i+=2) {
            const int c = digit(s[i])*16 + digit(s[i+1]);
            Need(c >= 32 && c <= 126);
            result.push_back(static_cast<char>(c));
        }
        return result;
    }
    static std::uint32_t Number(const std::string& text) {
        std::uint32_t value = 0;
        const auto result = std::from_chars(text.data(), text.data()+text.size(), value);
        Need(result.ec == std::errc{} && text == std::to_string(value));
        return value;
    }
public:
    static constexpr std::size_t limit = 600 * 1024;
    static constexpr std::size_t catalog_limit = 32 * (2 * 1024 + 1);
    static std::vector<std::string> Catalog(const std::string& text) {
        Need(!text.empty() && text.size() <= catalog_limit);
        std::vector<std::string> paths;
        std::filesystem::path parent;
        for (std::size_t offset = 0; offset < text.size();) {
            const auto end = text.find('\n', offset);
            Need(end != text.npos && paths.size() < 32);
            const auto name = Decode(text.substr(offset, end-offset), 1024);
            const std::filesystem::path path(name);
            if (paths.empty()) parent = path.parent_path();
            Need(resident_binding::Path(name) && path.parent_path() == parent &&
                 path.extension() == ".plugin" && path.filename().string().front() != '.' &&
                 name.find_first_of("%\\") == name.npos &&
                 (paths.empty() || paths.back() < name));
            paths.push_back(name);
            offset = end+1;
        }
        return paths;
    }
    Candidate(const Candidate&) = delete;
    Candidate& operator=(const Candidate&) = delete;
    Candidate(const std::string& text, const std::string& root,
              const std::string& build, const std::string& token,
              std::uint64_t pid, std::uint64_t birth, std::uint64_t deadline,
              std::uint32_t flags, std::uint32_t flags2, bool universal = false, bool slotset = false)
        : root_(root), flags_(flags), flags2_(flags2) {
        Need(text.size() <= limit && resident_binding::Path(root) &&
             std::filesystem::path(root).filename() == "private" && pid && birth && deadline &&
             !build.empty() && !token.empty());
        std::size_t offset = 0;
        const auto line = [&]() {
            const auto start = offset, end = text.find('\n', start);
            Need(end != text.npos && end > start);
            offset = end+1;
            return text.substr(start, end-start);
        };
        Need(line() == "AEHL-GENERIC-SELECTION-1" && line() == build && line() == token &&
             line() == std::to_string(pid) && line() == std::to_string(birth) &&
             line() == std::to_string(deadline));
        original_ = Decode(line(), 1024);
        bundle_ = Decode(line(), 255);
        const std::filesystem::path path(original_);
        Need(resident_binding::Path(original_) && path.extension() == ".plugin" &&
             path.filename() == bundle_ && bundle_[0] != '.' &&
             original_.find_first_of("%\\") == original_.npos);
        entry_ = line();
        sha_ = line();
        uuid_ = line();
        Need(entry_.size() <= 128 && entry_.find_first_not_of(
             "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_") == entry_.npos &&
             Hex(sha_, 64) && Hex(uuid_, 32));
        version_ = Decode(line(), 64);
        match_ = Decode(line(), 127);
        name_ = Decode(line(), 128);
        flags_ = Number(line());
        flags2_ = Number(line());
        if (slotset) Need(universal && SlotFits(flags, flags2, flags_, flags2_));
        else if (universal)
            Need(flags == shell_flags && flags2 == shell_flags2 && Supports(flags_, flags2_));
        else Need(flags_ == flags && flags2_ == flags2);
        version_code_ = Number(line());
        const auto count = Number(line());
        Need(count && count <= 256);
        for (unsigned i=0; i<count; ++i) {
            const auto row = line();
            const auto split = row.find(':');
            Need(split != row.npos);
            const auto file = Decode(row.substr(0,split), 1024);
            const auto sha = row.substr(split+1);
            Need(file.rfind("Contents/",0) == 0 && resident_binding::Path("/"+file) &&
                 Hex(sha,64) && (files_.empty() || files_.back().first < file));
            files_.emplace_back(file, sha);
        }
        Need(offset == text.size());
        for (const auto& item : files_) views_.push_back({item.first.c_str(), item.second.c_str()});
        for (const auto byte : resident_binding::Hash({text.begin(), text.end()})) {
            digest_ += "0123456789abcdef"[byte >> 4];
            digest_ += "0123456789abcdef"[byte & 15];
        }
    }
    Selection View() const {
        return {root_.c_str(), bundle_.c_str(), entry_.c_str(), sha_.c_str(), uuid_.c_str(),
                version_.c_str(), match_.c_str(), name_.c_str(), flags_, flags2_, version_code_,
                views_.data(), static_cast<std::uint32_t>(views_.size())};
    }
    const std::string& Original() const { return original_; }
    const std::string& Digest() const { return digest_; }
};
} // namespace generic_effect
