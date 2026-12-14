#include "GenericCandidate.hpp"
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>

void Check(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

int main(int argc, char** argv) {
    try {
        Check(argc == 5, "expected descriptor path, private root, original bundle, digest");
        std::ifstream file(argv[1], std::ios::binary);
        Check(bool(file), "cannot open fixture descriptor");
        const std::string text{std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
        const std::string build = std::string(40, 'a') + ":" + std::string(32, 'b');
        const std::string token(32, 'c');
        generic_effect::Candidate owner(text, argv[2], build, token, 73, 55000221, 1200000000, 0x02000440, 0x08800000);
        const auto entry = owner.View();
        Check(owner.Original() == argv[3], "original path disagrees");
        Check(owner.Digest() == argv[4], "descriptor digest disagrees");
        Check(std::string(entry.root) == argv[2] && std::string(entry.bundle) == "Resume.plugin", "bundle disagrees");
        Check(std::string(entry.name) == "Test Resume" && std::string(entry.match) == "AEHL.Test" &&
              std::string(entry.entry) == "EffectMain" && std::string(entry.version) == "7.1", "identity disagrees");
        Check(std::string(entry.uuid) == std::string(32, 'd') && std::string(entry.sha256) == std::string(64, 'e') &&
              entry.effect_version == 32769 && entry.flags == 0x02000440 && entry.flags2 == 0x08800000,
              "binary identity disagrees");
        Check(entry.count == 4 && std::string(entry.files[0].relative) == "Contents/Info.plist" &&
              std::string(entry.files[1].relative) == "Contents/MacOS/Resume" &&
              std::string(entry.files[1].sha256) == entry.sha256, "file inventory disagrees");
        std::cout << "GENERIC_DESCRIPTOR=PASS\n";
        return 0;
    } catch (const std::invalid_argument& error) {
        std::cerr << error.what() << '\n';
        return 2;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
