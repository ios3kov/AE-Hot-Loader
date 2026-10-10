#include "Lease.hpp"
#include <cstdio>
#include <cstring>
#include <stdexcept>

static void require(bool value, const char* reason) {
    if (!value) throw std::runtime_error(reason);
}
int main(int argc, char** argv) {
    try {
        require(argc == 3, "arguments");
        if (!std::strcmp(argv[1], "absent")) {
            try { module_lease::Lease lease(argv[2]); }
            catch (const std::runtime_error&) { std::puts("ABSENT_REFUSED"); return 0; }
            throw std::runtime_error("absent image unexpectedly acquired");
        }
        require(!std::strcmp(argv[1], "retain"), "mode");
        std::setbuf(stdout, nullptr);
        // Normal loading is permitted only for this freshly compiled owned fixture.
        void* initial = dlopen(argv[2], RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST);
        require(initial != nullptr, "owned load");
        module_lease::Lease lease(argv[2]);
        auto* anchor = lease.Symbol("AEHL_LeaseAnchor");
        Dl_info info{};
        require(dladdr(anchor, &info) != 0 && info.dli_fbase && info.dli_fname &&
                !std::strcmp(info.dli_fname, argv[2]), "fixture attribution");
        require(*static_cast<const int*>(anchor) == 73, "owned value");
        bool missing = false;
        try { lease.Symbol("AEHL_MissingAnchor"); }
        catch (const std::runtime_error&) { missing = true; }
        require(missing, "missing symbol was accepted");
        require(dlclose(initial) == 0, "release initial");
        std::puts("INITIAL_RELEASED");
        require(lease.Symbol("AEHL_LeaseAnchor") == anchor &&
                *static_cast<const int*>(anchor) == 73, "lease did not preserve owned storage");
        std::puts("LEASE_STILL_VALID");
        require(lease.Close() == 0, "release lease");
        // Do not touch anchor/info metadata after Close.
        std::puts("LEASE_RELEASED");
        bool closed = false;
        try { lease.Symbol("AEHL_LeaseAnchor"); }
        catch (const std::runtime_error&) { closed = true; }
        require(closed, "closed lease reused");
        bool absent = false;
        try { module_lease::Lease again(argv[2]); }
        catch (const std::runtime_error&) { absent = true; }
        require(absent, "owned fixture remains loaded unexpectedly");
        std::puts("POST_CLOSE_NOLOAD_REFUSED");
        return 0;
    } catch (const std::exception& error) {
        std::fprintf(stderr, "REFUSE: %s\n", error.what());
        return 1;
    }
}
