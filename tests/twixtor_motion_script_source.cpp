#include "../experiments/startup_calibration/TwixtorScene.hpp"
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 8) return 2;
    try {
        std::cout << twixtor_scene::Script("Motion fixture", "/owned/control", std::stoull(argv[1]),
            std::stoll(argv[2]), argv[3], argv[4], argv[5], argv[6], "Test slot", std::stoi(argv[7]), true);
        return 0;
    } catch (const std::exception&) { return 1; }
}
