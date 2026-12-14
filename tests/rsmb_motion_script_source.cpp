#include "../experiments/startup_calibration/RsmbMotion.hpp"
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 7 && argc != 8) return 2;
    try {
        if (argc == 8) {
            std::cout << motion_scene::Script("Motion fixture", "/owned/control", std::stoull(argv[1]),
                std::stoll(argv[2]), argv[3], argv[4], argv[5], argv[6], "Smart Motion Blur 3.x", std::stoi(argv[7]));
            return 0;
        }
        std::cout << rsmb_motion::Script("Motion fixture", "/owned/control", std::stoull(argv[1]),
            std::stoll(argv[2]), argv[3], argv[4], argv[5], argv[6]);
        return 0;
    } catch (const std::exception&) { return 1; }
}
