// Drive the native panel gate without starting AE.
#include "../experiments/startup_calibration/GenericProjectHost.hpp"
#include <array>
#include <deque>
#include <iostream>
#include <stdexcept>

namespace {
using generic_project::Catalog;
using generic_project::Host;
using generic_project::Row;
using generic_project::Target;
const std::string Session = "123456789abcdef0123456789abcdef0";
const std::string SHA(64, 'a');
constexpr std::int64_t Revision = 41;

void Check(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}

template<class Operation>
void Refuses(Operation operation, const char* reason) {
    try { operation(); } catch (const std::exception&) { return; }
    throw std::runtime_error(reason);
}

struct Backend {
    Catalog rows{{"Safe Effect", "1.0", "Effect.Match", "/owned/safe.plugin", SHA}};
    std::deque<std::string> queue;
    bool hostAlive = true, panelAlive = true, beforeDeadline = true, projectUnchanged = true, catalogReady = true;
    bool connectReady = true, connected = true, resultCertain = true, applyOK = true, allow = true;
    unsigned opens = 0, reloads = 0, selects = 0, applies = 0, confirmations = 0, auths = 0;
    Target observed{29, 47};
    std::string wrongAcknowledgement;

    bool Guard() { return hostAlive && panelAlive && beforeDeadline && projectUnchanged; }
    std::string OpenPanel(const std::string& session, std::int64_t revision) {
        Check(session == Session && revision == Revision, "wrong opening scope");
        ++opens;
        return "OPEN";
    }
    std::string Dispatch(const std::string& session, const std::string& op,
                         std::uint32_t seq, const std::string& payload) {
        Check(session == Session, "session changed");
        if (op == "POLL") {
            if (queue.empty()) return "WAIT";
            auto next = queue.front();
            queue.pop_front();
            return next;
        }
        if (op == "CATALOG") {
            Check(seq == 1 && payload.find("/owned/safe.plugin") != payload.npos, "wrong catalog receipt");
        } else if (op == "CONNECTED") {
            Check(seq == 2 && payload.find(SHA) != payload.npos, "wrong connection receipt");
        } else if (op == "APPLIED") {
            Check(seq == 3 && payload.empty(), "wrong apply receipt");
            ++confirmations;
        } else if (op == "CANCEL" || op == "FAILED") {
            return "CANCEL";
        } else {
            throw std::runtime_error("unexpected panel operation");
        }
        return op == wrongAcknowledgement ? "REFUSED" : op == "APPLIED" ? "APPLIED" : "OK";
    }
    void Reload(std::uint32_t seq) {
        Check(seq == 1, "wrong reload sequence");
        ++reloads;
    }
    bool CatalogReady(std::uint32_t seq, Catalog& answer) {
        Check(seq == 1, "wrong catalog sequence");
        if (!catalogReady) return false;
        answer = rows;
        return true;
    }
    void Select(std::uint32_t seq, std::uint32_t generation, std::uint32_t index, const Row& row) {
        Check(seq == 2 && generation == 1 && index == 0 && row.source == rows[0].source &&
              row.sha256 == SHA, "connection not bound to catalog");
        ++selects;
    }
    bool ConnectReady(std::uint32_t seq, const Row& row) {
        Check(seq == 2 && row.match == rows[0].match, "wrong selected effect");
        return connectReady;
    }
    bool Bound(const Row& row) { return connected && row.sha256 == rows[0].sha256; }
    bool Selected(Target target) { return target.comp == observed.comp && target.layer == observed.layer; }
    void Authorize(std::uint32_t seq, Target target) {
        Check(seq == 3 && Selected(target), "wrong requested layer");
        ++auths;
    }
    bool Approved(std::uint32_t seq) {
        Check(seq == 3, "wrong approval sequence");
        return allow;
    }
    bool Apply(Target target) {
        Check(Selected(target), "target was not rechecked");
        ++applies;
        return applyOK;
    }
    bool Applied(Target target) { return resultCertain && Selected(target); }
};

const std::string Reload = "RELOAD|1|0|41";
const std::string Connect = "CONNECT|2|1|41|0|" + SHA;
const std::string Apply = "APPLY|3|1|41|0|" + SHA + "|29|47";

void Pump(Host& host, Backend& backend) {
    for (unsigned i = 0; i < 4; ++i) Check(host.Poll(backend), "unexpected terminal success");
}
void Browse(Host& host, Backend& backend) {
    host.Open(backend);
    backend.queue.push_back(Reload);
    Pump(host, backend);
    Check(backend.opens == 1 && backend.reloads == 1, "reload was lost or repeated");
}
void ConnectTarget(Host& host, Backend& backend) {
    Browse(host, backend);
    backend.queue.push_back(Connect);
    Pump(host, backend);
    Check(backend.selects == 1 && backend.applies == 0, "connection unexpectedly applied an effect");
}
} // namespace

int main() {
    try {
        {
            Backend backend;
            Host host(Session, Revision);
            ConnectTarget(host, backend);
            backend.allow = false;
            backend.queue.push_back(Apply);
            Pump(host, backend);
            Check(backend.auths == 1 && backend.applies == 0, "apply happened without authorization");
            backend.allow = true;
            bool ended = false;
            for (unsigned i = 0; i < 4 && !ended; ++i) ended = !host.Poll(backend);
            Check(ended && backend.applies == 1 && backend.confirmations == 1 && !host.Unknown(),
                  "successful Apply was not observed exactly once");
            backend.queue.push_back(Apply);
            try { (void)host.Poll(backend); } catch (const std::exception&) {}
            Check(backend.applies == 1, "replayed Apply called the mutation again");
        }
        for (const auto& duplicate : std::array<std::string, 3>{Reload, "RELOAD|3|1|41", "CONNECT|2|2|41|0|" + SHA}) {
            Backend backend;
            Host host(Session, Revision);
            Browse(host, backend);
            backend.queue.push_back(duplicate);
            Refuses([&] { Pump(host, backend); }, "stale or noncontiguous command was accepted");
            Check(backend.reloads == 1 && backend.selects == 0 && backend.applies == 0,
                  "stale command repeated a side effect");
        }
        {
            Backend backend;
            Host host(Session, Revision);
            ConnectTarget(host, backend);
            backend.queue.push_back(Connect);
            Refuses([&] { Pump(host, backend); }, "repeated CONNECT was accepted");
            Check(backend.selects == 1 && backend.applies == 0, "repeated CONNECT selected twice");
        }
        for (const auto& packet : {
                "APPLY|3|1|41|0|" + SHA + "|29|48",
                "APPLY|3|1|41|0|" + SHA + "|30|47",
                "APPLY|3|1|42|0|" + SHA + "|29|47",
                "APPLY|3|1|41|0|" + std::string(64, 'b') + "|29|47",
                "APPLY|3|1|41|0|" + SHA + "|29|47|extra"}) {
            Backend backend;
            Host host(Session, Revision);
            ConnectTarget(host, backend);
            backend.queue.push_back(packet);
            Refuses([&] { Pump(host, backend); }, "wrong layer, project, digest or shape accepted");
            Check(!backend.applies, "wrong target reached Apply");
        }
        for (unsigned change = 0; change < 6; ++change) {
            Backend backend;
            Host host(Session, Revision);
            ConnectTarget(host, backend);
            backend.allow = false;
            backend.queue.push_back(Apply);
            Pump(host, backend);
            Check(backend.auths == 1 && !backend.applies, "mutation happened during waiting state");
            if (change == 0) ++backend.observed.layer;
            else if (change == 1) backend.projectUnchanged = false;
            else if (change == 2) backend.beforeDeadline = false;
            else if (change == 3) backend.connected = false;
            else if (change == 4) backend.panelAlive = false;
            else backend.hostAlive = false;
            backend.allow = true;
            Refuses([&] { Pump(host, backend); }, "changed scope reached Apply after approval");
            Check(!backend.applies, "changed scope mutated the project");
        }
        for (const bool loseResult : {false, true}) {
            Backend backend;
            Host host(Session, Revision);
            ConnectTarget(host, backend);
            if (loseResult) backend.resultCertain = false;
            else backend.wrongAcknowledgement = "APPLIED";
            backend.queue.push_back(Apply);
            Refuses([&] { Pump(host, backend); }, "unknown outcome passed");
            Check(backend.applies == 1 && host.Unknown(), "possible mutation lost its UNKNOWN state");
            backend.queue.push_back(Apply);
            try { (void)host.Poll(backend); } catch (const std::exception&) {}
            Check(backend.applies == 1, "unknown outcome retried the mutation");
        }
        std::cout << "GENERIC_PROJECT_HOST=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
