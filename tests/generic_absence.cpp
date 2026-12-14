// Exercise native absence checks without launching a host or loading a guest.
#include "../experiments/marker_bridge/GenericSource.hpp"
#include "../experiments/marker_bridge/GenericAbsence.hpp"
#include <array>
#include <iostream>

namespace {
using generic_effect::Absence;
const std::string token(32, 'a'), observer(64, 'b'), uuid(32, 'c'), source(64, 'd');
const std::string request = "AEHL-CAL-REQUEST-2 " + token + " 42 100000015 1100 OWNED-GENERIC-ABSENCE " +
                            observer + " 535f476c6f77 535f476c6f77 " + uuid + " " + source + "\n";
void Check(bool value, const char* reason) {
    if (!value) throw std::runtime_error(reason);
}
template<class Operation>
void Refuses(Operation operation, const char* reason) {
    try { operation(); } catch (const std::invalid_argument&) { return; }
    throw std::runtime_error(reason);
}
std::string Substitute(const std::string& from, const std::string& to) {
    auto changed = request;
    const auto at = changed.find(from);
    Check(at != changed.npos, "missing mutation field");
    return changed.replace(at, from.size(), to);
}
struct Registry {
    std::array<std::int32_t, 3> keys{7, 99, 23};
    std::array<std::string, 3> matches{"AEHL.Slot.Motion", "AEHL.Slot.Glow", "Test.Other"};
    unsigned round = 0, scanned = 0, permitted = 100;
    bool countDrift = false, terminal = true;
    const char* reason = "EXPLICIT_NONE";

    bool ObservationAllowed() { return permitted && --permitted; }
    std::int32_t Count() { return static_cast<std::int32_t>(keys.size()) + (round++ && countDrift); }
    std::int32_t Next(std::int32_t) { return scanned < keys.size() ? keys[scanned++] : 0; }
    std::string Match(std::int32_t key) {
        for (std::size_t i = 0; i < keys.size(); ++i)
            if (keys[i] == key) return matches[i];
        throw std::runtime_error("unknown key");
    }
    bool ExplicitEnd(std::int32_t last, const char** out) {
        Check(last == keys.back(), "wrong terminal cursor");
        *out = reason;
        return terminal;
    }
};
}

int main() {
    try {
        Absence absence(request, token, 42, 100000015, 1000);
        Check(absence.deadline == 1100 && absence.observer == observer && absence.match == "S_Glow" &&
              absence.basename == "S_Glow" && absence.uuid == uuid && absence.source_sha256 == source,
              "canonical absence identity was not preserved");
        absence.Image();
        for (const auto& invalid : {
                Substitute(" 42 ", " 43 "), Substitute(" 100000015 ", " 100000016 "),
                Substitute(" 1100 ", " 1000 "), Substitute(" 1100 ", " 1601 "),
                Substitute(" 42 ", " 042 "), Substitute(token, std::string(32, 'e')),
                Substitute(uuid, std::string(32, '0')), Substitute(" 535f476c6f77 " + uuid, " 2f " + uuid),
                request.substr(0, request.size() - 1), request + "extra\n"}) {
            Refuses([&] { Absence ignored(invalid, token, 42, 100000015, 1000); }, "invalid request accepted");
        }
        const auto choose = request.substr(0, request.size() - 1);
        struct Route { std::uint32_t flags, flags2; int slot; };
        for (auto route : std::array<Route, 4>{{
                {0x06400013, 0x08ba1489, 0}, {0x06400013, 0x08b21489, 0},
                {0x06400013, 0x08b01489, 1}, {0x02008254, 0x08f0148f, 2}}}) {
            auto raw = choose + " " + std::to_string(route.flags) + " " + std::to_string(route.flags2) + "\n";
            Absence selected(raw, token, 42, 100000015, 1000, true);
            Check(selected.slot == route.slot && selected.flags == route.flags && selected.flags2 == route.flags2,
                  "selected route lost original PiPL words or chose an incorrect slot");
            Refuses([&] { Absence ignored(raw, token, 42, 100000015, 1000); }, "route accepted in legacy request");
        }
        for (const auto* invalid : {"\n", " 0 0\n", " 104857619 149951631\n",
                                    " 0104857619 146445449\n", " 4294967296 146445449\n"}) {
            Refuses([&] { Absence ignored(choose + invalid, token, 42, 100000015, 1000, true); },
                    "missing or unsupported route accepted");
        }
        Registry good;
        const auto digest = absence.Registry(good);
        Check(digest.size() == 64 && digest.find_first_not_of("0123456789abcdef") == digest.npos,
              "no exact registry digest");
        Registry repeated;
        Check(absence.Registry(repeated) == digest, "same registry produced another digest");
        for (unsigned scenario = 0; scenario < 7; ++scenario) {
            Registry bad;
            if (scenario == 0) bad.matches[1] = "S_Glow";
            if (scenario == 1) bad.keys[1] = bad.keys[0];
            if (scenario == 2) bad.countDrift = true;
            if (scenario == 3) bad.terminal = false;
            if (scenario == 4) bad.reason = "ASSUMED_NONE";
            if (scenario == 5) bad.permitted = 2;
            if (scenario == 6) bad.matches[0] += ".Changed";
            Refuses([&] { absence.Registry(bad); }, "presence, mutation or expiry accepted as absence");
        }
        std::cout << "GENERIC_ABSENCE=PASS\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
