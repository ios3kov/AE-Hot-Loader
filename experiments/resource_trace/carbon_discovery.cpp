// Own synchronous Carbon chain. No POSIX identity calls or logging in the chain.
#include <CoreFoundation/CoreFoundation.h>
#include <CoreServices/CoreServices.h>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <memory>
#include <stdexcept>

extern "C" __attribute__((naked, noinline, used)) void carbon_probe(
    std::uint64_t, std::uint64_t, std::uint64_t, std::uint64_t) {
    asm volatile(".globl _carbon_probe_site\n_carbon_probe_site:\nnop\nret\n");
}
namespace {
struct Url {
    CFURLRef value;
    explicit Url(const char* path): value(CFURLCreateFromFileSystemRepresentation(
        nullptr, reinterpret_cast<const UInt8*>(path), std::strlen(path), false)) {
        if (!value) throw std::runtime_error("URL_CREATE_FAILED");
    }
    ~Url() { CFRelease(value); }
};
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
struct Fork {
    FSIORefNum value = 0;
    bool active = false;
    ~Fork() { if (active) FSCloseFork(value); }
};
void produce(const char* path, unsigned invocation) {
    Url url(path); FSRef ref{}; HFSUniStr255 name{}; Fork fork;
    SInt64 size = 0; ByteCount actual = 0;
    carbon_probe(invocation, 1, 0, 0);
    const Boolean ready = CFURLGetFSRef(url.value, &ref);
    carbon_probe(invocation, 2, ready, 0);
    if (!ready) throw std::runtime_error("FSREF_FAILED");
    const OSErr named = FSGetDataForkName(&name);
    carbon_probe(invocation, 3, static_cast<std::uint16_t>(named), 0);
    if (named != noErr) throw std::runtime_error("FORK_NAME_FAILED");
    const OSErr opened = FSOpenFork(&ref, name.length, name.unicode, fsRdPerm, &fork.value);
    fork.active = opened == noErr;
    carbon_probe(invocation, 4, static_cast<std::uint16_t>(opened), 0);
    if (!fork.active) throw std::runtime_error("FORK_OPEN_FAILED");
    const OSErr sized = FSGetForkSize(fork.value, &size);
    carbon_probe(invocation, 5, static_cast<std::uint16_t>(sized), 0);
    if (sized != noErr || size != 1024) throw std::runtime_error("FORK_SIZE_FAILED");
    auto buffer = std::make_unique<unsigned char[]>(static_cast<std::size_t>(size));
    carbon_probe(invocation, 6, 0, 0);
    const OSErr read = FSReadFork(fork.value, fsFromStart, 0, size, buffer.get(), &actual);
    carbon_probe(invocation, 7, static_cast<std::uint16_t>(read), actual);
    if (read != noErr || actual != 1024) throw std::runtime_error("FORK_READ_FAILED");
    for (ByteCount i = 0; i < actual; ++i)
        if (buffer[i] != static_cast<unsigned char>(i % 251)) throw std::runtime_error("PAYLOAD_DIFFERS");
    const OSErr closed = FSCloseFork(fork.value);
    if (closed == noErr) fork.active = false;
    carbon_probe(invocation, 8, static_cast<std::uint16_t>(closed), 0);
    if (closed != noErr) throw std::runtime_error("FORK_CLOSE_FAILED");
}
#pragma clang diagnostic pop
}
int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("ARGUMENTS");
        produce(argv[1], 1); produce(argv[2], 2);
        carbon_probe(0, 9, 0, 0);
        std::cout << "{\"status\":\"OWNED_CARBON_COMPLETE\",\"invocations\":2,\"bytes_each\":1024}\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 2; }
}
