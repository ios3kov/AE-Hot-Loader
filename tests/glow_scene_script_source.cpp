#include "../experiments/startup_calibration/IsolatedGlow.hpp"
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 8 && (argc != 9 || std::string(argv[8]) != "isolated")) return 2;
    const auto render = argc == 9 ? generic_motion::IsolatedGlow : generic_motion::Glow;
    try {
        std::cout << render("Glow fixture", "/owned/control", std::stoull(argv[1]),
            std::stoll(argv[2]), argv[3], argv[4], argv[5], argv[6], "Test slot", std::stoi(argv[7]));
        return 0;
    } catch (const std::exception&) { return 1; }
}
