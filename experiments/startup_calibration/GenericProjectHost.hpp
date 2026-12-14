#pragma once
#include "QueueControl.hpp"
#include <charconv>
#include <set>
#include <utility>
#include <vector>

namespace generic_project {
struct Row { std::string name, version, match, source, sha256; };
using Catalog = std::vector<Row>;
struct Target { std::int32_t comp = 0, layer = 0; };

// The palette supplies intent only. The backend checks the project, inventory,
// selection and effect independently before every irreversible operation.
class Host {
    enum class Phase { New, Browse, Reload, Connect, Bound, Approval, Done, Failed };
    Phase phase_ = Phase::New;
    const std::string session_;
    const std::int64_t revision_;
    std::uint32_t seq_ = 0, generation_ = 0, index_ = 0;
    bool unknown_ = false;
    Catalog rows_;
    Target target_;

    static void Need(bool ok) {
        if (!ok) throw std::runtime_error("project panel refused");
    }
    static bool Hex(const std::string& s, std::size_t n) {
        return s.size() == n && s.find_first_not_of("0123456789abcdef") == s.npos;
    }
    template<class T> static T Number(const std::string& field) {
        T value{};
        const auto parsed = std::from_chars(field.data(), field.data()+field.size(), value);
        Need(parsed.ec == std::errc{} && std::to_string(value) == field);
        return value;
    }
    static std::vector<std::string> Fields(const std::string& text) {
        Need(!text.empty() && text.size() <= 192);
        std::vector<std::string> fields;
        for (std::size_t start = 0;;) {
            const auto end = text.find('|', start);
            Need(start != text.size() && end != start && fields.size() < 8);
            fields.push_back(text.substr(start, end - start));
            if (end == text.npos) return fields;
            start = end + 1;
        }
    }
    static std::string Payload(const Catalog& rows) {
        Need(rows.size() <= 32);
        std::set<std::string> sources;
        std::string array = "[";
        for (const auto& row : rows) {
            const auto& path = row.source;
            Need(!row.name.empty() && row.name.size() <= 128 && !row.version.empty() &&
                 row.version.size() <= 64 && !row.match.empty() && row.match.size() <= 127 &&
                 path.size() > 8 && path.size() <= 1024 && path.front() == '/' &&
                 path.compare(path.size()-7, 7, ".plugin") == 0 && path.find("//") == path.npos &&
                 path.find("/.") == path.npos && path.find_first_of("%\\") == path.npos &&
                 sources.insert(path).second && Hex(row.sha256, 64));
            using startup_queue::Quote;
            if (array.size() > 1) array += ",";
            array += "{name:" + Quote(row.name) + ",version:" + Quote(row.version) +
                     ",match:" + Quote(row.match) + ",source:" + Quote(path) +
                     ",sha256:" + Quote(row.sha256) + "}";
        }
        return array + "]";
    }
public:
    Host(std::string session, std::int64_t revision) : session_(std::move(session)), revision_(revision) {
        Need(Hex(session_,32) && session_.find_first_not_of('0') != session_.npos &&
             revision_ > 0 && revision_ < 9007199254740992LL);
    }
    Host(const Host&) = delete;
    Host& operator=(const Host&) = delete;
    bool Unknown() const { return unknown_; }

    template<class Backend> void Open(Backend& b) {
        Need(phase_ == Phase::New);
        phase_ = Phase::Failed;
        Need(b.Guard() && b.OpenPanel(session_, revision_) == "OPEN" && b.Guard());
        phase_ = Phase::Browse;
    }
    template<class Backend> bool Poll(Backend& b) {
        const auto current = phase_;
        phase_ = Phase::Failed;
        Need(current != Phase::Failed && current != Phase::Done && current != Phase::New && b.Guard());
        if (current == Phase::Reload) {
            Catalog rows;
            if (!b.CatalogReady(seq_, rows)) { phase_ = current; return true; }
            const auto data = Payload(rows);
            Need(b.Guard() && b.Dispatch(session_, "CATALOG", seq_, data) == "OK" && b.Guard());
            generation_ = seq_;
            rows_ = std::move(rows);
            phase_ = Phase::Browse;
            return true;
        }
        if (current == Phase::Connect) {
            const auto& row = rows_.at(index_);
            if (!b.ConnectReady(seq_, row)) { phase_ = current; return true; }
            Need(b.Guard() && b.Bound(row) &&
                 b.Dispatch(session_, "CONNECTED", seq_, startup_queue::Quote(row.sha256)) == "OK" &&
                 b.Guard());
            phase_ = Phase::Bound;
            unknown_ = false;
            return true;
        }
        if (current == Phase::Approval) {
            Need(b.Selected(target_));
            if (!b.Approved(seq_)) { phase_ = current; return true; }
            Need(b.Guard() && b.Bound(rows_.at(index_)) && b.Selected(target_) &&
                 b.Apply(target_) && b.Applied(target_));
            Need(b.Dispatch(session_, "APPLIED", seq_, "") == "APPLIED");
            phase_ = Phase::Done;
            unknown_ = false;
            return false;
        }
        const auto text = b.Dispatch(session_, "POLL", 0, "");
        if (text == "WAIT") { phase_ = current; return true; }
        unknown_ = text.rfind("CONNECT|",0) == 0 || text.rfind("APPLY|",0) == 0;
        const auto f = Fields(text);
        Need(f.size() >= 4 && seq_ < 32 && Number<std::uint32_t>(f[1]) == seq_ + 1 &&
             Number<std::uint32_t>(f[2]) == generation_ && Number<std::int64_t>(f[3]) == revision_ &&
             b.Guard());
        ++seq_;
        if (f[0] == "RELOAD") {
            Need(current == Phase::Browse && f.size() == 4);
            rows_.clear();
            b.Reload(seq_);
            phase_ = Phase::Reload;
        } else {
            Need(generation_ && f.size() >= 6);
            const auto index = Number<std::uint32_t>(f[4]);
            Need(index < rows_.size() && f[5] == rows_[index].sha256);
            if (f[0] == "CONNECT") {
                Need(current == Phase::Browse && f.size() == 6);
                index_ = index;
                b.Select(seq_, generation_, index_, rows_[index_]);
                phase_ = Phase::Connect;
            } else {
                Need(f[0] == "APPLY" && current == Phase::Bound && f.size() == 8 && index == index_);
                target_ = {Number<std::int32_t>(f[6]), Number<std::int32_t>(f[7])};
                Need(target_.comp > 0 && target_.layer > 0 && b.Bound(rows_[index_]) && b.Selected(target_));
                b.Authorize(seq_, target_);
                phase_ = Phase::Approval;
            }
        }
        return true;
    }
};
} // namespace generic_project
