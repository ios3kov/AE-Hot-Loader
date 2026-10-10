#pragma once
#include <dlfcn.h>
#include <stdexcept>

namespace module_lease {
// The path belongs to the caller. NOLOAD has no fallback to loading a missing image.
class Lease {
    void* handle_ = nullptr;
public:
    explicit Lease(const char* path) {
        if (!path || path[0] != '/') throw std::runtime_error("absolute path required");
        handle_ = dlopen(path, RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST);
        if (!handle_) throw std::runtime_error("NOLOAD acquisition refused");
    }
    Lease(const Lease&) = delete;
    Lease& operator=(const Lease&) = delete;
    ~Lease() { if (handle_) dlclose(handle_); } // Fallback only; accepted episodes use Close.
    void* Symbol(const char* name) const {
        if (!handle_ || !name || !*name) throw std::runtime_error("invalid lease/symbol");
        dlerror();
        void* result = dlsym(handle_, name);
        if (dlerror() || !result) throw std::runtime_error("symbol refused");
        return result; // Never invoke a provider entry point as an identity probe.
    }
    int Close() {
        if (!handle_) throw std::runtime_error("lease already closed");
        void* old = handle_;
        handle_ = nullptr; // No retry with an indeterminate loader state.
        return dlclose(old);
    }
};
}
