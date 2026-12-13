#include "../experiments/binding_probe/Protocol.hpp"

#include <cassert>
#include <iostream>
#include <stdexcept>
#include <string>

using binding_probe::Probe;

const std::string build(32, 'a');
const std::string reply(32, 'b');
const std::string challenge = build + ":1234:1710000000000001:" +
    std::string(32, 'c') + ":" + std::string(32, 'd');
const std::string response = "seen:" + challenge + ":" + reply;

int main(int argc, char** argv) {
    Probe probe;
    unsigned executions = 0;
    const auto answer = [&](const std::string&) {
        ++executions;
        return response;
    };
    if (argc == 2 && std::string(argv[1]) == "script") {
        assert(probe.run(true, false, false, challenge, reply, [](const std::string& script) {
            std::cout << script;
            return response;
        }));
        return 0;
    }

    for (int idle = 0; idle < 2; ++idle) {
        assert(!probe.run(false, false, false, challenge, reply, answer));
        assert(!probe.done());
    }
    assert(executions == 0);
    assert(probe.run(true, false, false, challenge, reply, answer));
    assert(probe.done());
    assert(!probe.run(true, false, false, challenge, reply, answer));
    assert(executions == 1);

    Probe conflict;
    assert(!conflict.run(true, true, false, challenge, reply, answer));
    assert(conflict.done());
    assert(!conflict.run(true, false, false, challenge, reply, answer));
    Probe expired;
    assert(!expired.run(false, false, true, challenge, reply, answer));
    assert(expired.done());
    assert(!expired.run(true, false, false, challenge, reply, answer));
    assert(executions == 1);

    for (const auto& wrong : {std::string{}, std::string{"refused"}, response + "\n"}) {
        Probe rejected;
        assert(!rejected.run(true, false, false, challenge, reply, [&](const std::string&) {
            ++executions;
            return wrong;
        }));
        assert(rejected.done());
        assert(!rejected.run(true, false, false, challenge, reply, answer));
    }
    assert(executions == 4);

    Probe failed;
    assert(!failed.run(true, false, false, challenge, reply, [&](const std::string&) -> std::string {
        ++executions;
        throw std::runtime_error("scripting unavailable");
    }));
    assert(failed.done());
    assert(!failed.run(true, false, false, challenge, reply, answer));
    assert(executions == 5);

    Probe reentered;
    reentered.run(true, false, false, challenge, reply, [&](const std::string&) {
        ++executions;
        assert(!reentered.run(true, false, false, challenge, reply, answer));
        return response;
    });
    assert(reentered.done());
    assert(executions == 6);
}
