#include "../experiments/startup_calibration/SimplestProject.hpp"

#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) {
    try {
        if (argc < 2 || argc > 4) return 2;
        const auto deadline = argc >= 3 ? std::stoull(argv[2]) : 4000000000ULL;
        const auto revision = argc == 4 ? std::stoll(argv[3]) : 7;
        std::cout << simplest_project::Script("own fixture", "AEHL.O.0123456789abcdef01234567",
                                              "/owned/control", deadline, revision, argv[1]);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
