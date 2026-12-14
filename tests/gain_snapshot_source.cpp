#include "../experiments/startup_calibration/GainSnapshot.hpp"
#include <iostream>
#include <iterator>
#include <string_view>

int main(int argc, char** argv) {
    if (argc < 2) return 1;
    const std::string_view stage = argv[1];
    if (stage == "queue" && argc == 3) {
        const int step = std::stoi(argv[2]);
        const auto script = startup_queue::Script("own fixture", "own.gain", "/private/owned/output",
            4000000000ULL, 36, step, false, true, step >= 3 ? "/private/owned/Gain.aep" : "");
        for (const auto& invalid : {std::string(), script + script}) {
            try { gain_snapshot::QueueScript(invalid); return 1; }
            catch (const std::invalid_argument&) {}
        }
        std::cout << gain_snapshot::QueueScript(script);
        return 0;
    }
    if (stage == "parse" && argc == 3) {
        const std::string text(std::istreambuf_iterator<char>(std::cin), {});
        try {
            const auto snapshot = gain_snapshot::Parse(text, argv[2]);
            std::cout << snapshot.revision << '\n' << snapshot.ids << '\n';
            return 0;
        } catch (const std::invalid_argument&) {
            return 2;
        }
    }
    if (argc != 2 || (stage != "unsaved" && stage != "saved")) return 1;
    std::cout << gain_snapshot::Script("own fixture", "own.gain",
        stage == "saved" ? "/private/owned/Gain.aep" : "");
}
