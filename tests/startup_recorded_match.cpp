#include "../experiments/startup_calibration/RecordedMatch.hpp"
#include <cassert>
#include <cstring>
#include <stdexcept>

int calls = 0, other_calls = 0;
int Match(int key, char* out) { ++calls; assert(key == 796); std::strcpy(out, "owned"); return 0; }
int Other(int, char*) { ++other_calls; return 9; }

int main() {
    auto slot = &Match;
    char output[32]{};
    int begin = 0, end = 0;
    const int status = startup_match::Once(slot, 796, output,
        [&](auto captured) { ++begin; assert(captured == &Match); slot = &Other; },
        [&](int err) { ++end; assert(err == 0 && std::strcmp(output, "owned") == 0); });
    assert(status == 0 && calls == 1 && other_calls == 0 && begin == 1 && end == 1);
    try {
        startup_match::Once(&Match, 796, output,
            [](auto) { throw std::runtime_error("refusal"); }, [](int) { assert(false); });
        assert(false);
    } catch (const std::runtime_error&) {}
    assert(calls == 1); // Begin refusal did not invoke or invent a return.
    startup_match::Once(&Other, 796, output, [](auto) {}, [](int err) { assert(err == 9); });
    assert(other_calls == 1);
}
