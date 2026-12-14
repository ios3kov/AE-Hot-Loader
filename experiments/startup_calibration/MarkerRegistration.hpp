// Shared startup metadata for our two diagnostic effects. No rendering.
#pragma once
#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_PluginData.h"
#include "MarkerIdentity.hpp"
#include "MarkerStartupState.hpp"
#include <cstring>
#include <cstddef>
#include <atomic>
#include <pthread.h>
#ifndef AEHL_MARKER_SEED
#define AEHL_MARKER_SEED 0x345678u
#endif
#ifndef AEHL_BUILD_ID
#define AEHL_BUILD_ID "offline-test-only"
#endif
#ifndef AEHL_MARKER_NAME
#define AEHL_MARKER_NAME "AEHL Offline Marker"
#endif
#ifndef AEHL_MARKER_MATCH
#define AEHL_MARKER_MATCH "AEHL.Offline.Marker"
#endif
static std::atomic<std::uint64_t> registration_started{0}, registration_completed{0};
static std::atomic<std::int32_t> last_callback_result{0};
static std::atomic<std::uint64_t> global_setup_calls{0}, parameter_setup_calls{0};
static std::atomic<std::uint64_t> callback_address{0};
static std::atomic<std::uint32_t> registration_on_main{0};
#ifndef AEHL_RESOURCE_ONLY_MARKER
static std::atomic_flag context_claimed = ATOMIC_FLAG_INIT;
#endif
static std::atomic<bool> context_ready{false};
static char host_name_copy[96]{}, host_version_copy[96]{};
static std::uint32_t host_name_status = 0, host_version_status = 0;
// The exact same immutable byte arrays are passed to the host callback and
// exposed by the own diagnostic getter. Counter observations remain separate.
static constexpr char registration_name[] = AEHL_MARKER_NAME;
static constexpr char registration_match[] = AEHL_MARKER_MATCH;
static_assert(sizeof(registration_name) <= 64 && sizeof(registration_match) <= 64,
              "bounded registration metadata");

extern "C" __attribute__((visibility("default")))
bool AEHL_MarkerStartupState(startup_marker::StartupState* state) noexcept {
    if (!state || state->magic != 0x41454853 || state->version != 4 || state->reserved != 0 || state->reserved2 != 0) return false;
    state->registration_completed = registration_completed.load(std::memory_order_acquire);
    state->last_callback_result = last_callback_result.load(std::memory_order_acquire);
    state->registration_started = registration_started.load(std::memory_order_acquire);
    state->global_setup_calls = global_setup_calls.load(std::memory_order_acquire);
    state->parameter_setup_calls = parameter_setup_calls.load(std::memory_order_acquire);
    state->callback_address = callback_address.load(std::memory_order_acquire);
    state->registration_on_main = registration_on_main.load(std::memory_order_acquire);
    std::memset(state->registration_name, 0, sizeof(state->registration_name));
    std::memset(state->registration_match, 0, sizeof(state->registration_match));
    std::memcpy(state->registration_name, registration_name, sizeof(registration_name));
    std::memcpy(state->registration_match, registration_match, sizeof(registration_match));
#ifdef AEHL_RESOURCE_ONLY_MARKER
    state->metadata_entry_present = 0;
#else
    state->metadata_entry_present = 1;
#endif
    state->context_ready = context_ready.load(std::memory_order_acquire) ? 1u : 0u;
    state->host_name_status = state->host_version_status = 0;
    std::memset(state->host_name, 0, sizeof(state->host_name));
    std::memset(state->host_version, 0, sizeof(state->host_version));
    // One writer publishes immutable copies; later entries cannot overwrite them.
    if (state->context_ready) {
        state->host_name_status = host_name_status; state->host_version_status = host_version_status;
        std::memcpy(state->host_name, host_name_copy, sizeof(state->host_name));
        std::memcpy(state->host_version, host_version_copy, sizeof(state->host_version));
    }
    return true;
}

#ifdef AEHL_TRACE_IDENTITY
// Only the own host-driven entry calls this inert, register-only observation site.
// The debugger does not call it. No object is borrowed beyond the entry lifetime.
extern "C" __attribute__((visibility("default"), noinline))
void AEHL_TraceMarkerBoundary(unsigned stage, PF_PluginDataPtr context,
    PF_PluginDataCB2 callback, unsigned status, unsigned main_thread) noexcept {
    asm volatile("" : : "r"(stage), "r"(context), "r"(callback), "r"(status), "r"(main_thread) : "memory");
}
#endif

// Standard SDK host-invoked startup callback only. Never called by the observer.
#ifndef AEHL_RESOURCE_ONLY_MARKER
extern "C" __attribute__((visibility("default")))
PF_Err PluginDataEntryFunction2(PF_PluginDataPtr data, PF_PluginDataCB2 callback,
                              struct SPBasicSuite*, const char* host_name, const char* host_version) noexcept {
    if (!context_claimed.test_and_set(std::memory_order_relaxed)) {
        host_name_status = startup_marker::CopyContext(host_name_copy, host_name);
        host_version_status = startup_marker::CopyContext(host_version_copy, host_version);
        context_ready.store(true, std::memory_order_release);
    }
    registration_started.fetch_add(1, std::memory_order_release);
    callback_address.store(reinterpret_cast<std::uintptr_t>(callback), std::memory_order_release);
    registration_on_main.store(pthread_main_np() == 1 ? 1u : 0u, std::memory_order_release);
#ifdef AEHL_TRACE_IDENTITY
    AEHL_TraceMarkerBoundary(1, data, callback, 0, registration_on_main.load(std::memory_order_acquire));
#endif
    const auto result = callback ? callback(data, reinterpret_cast<const A_u_char*>(registration_name),
        reinterpret_cast<const A_u_char*>(registration_match),
        reinterpret_cast<const A_u_char*>("AE Hot Loader Diagnostic"),
        reinterpret_cast<const A_u_char*>("EffectMain"), 0x65464b54,
        PF_AE_PLUG_IN_VERSION, PF_AE_PLUG_IN_SUBVERS, 0,
        reinterpret_cast<const A_u_char*>("https://github.com/ios3kov/AE-Hot-Loader")) : PF_Err_INVALID_CALLBACK;
#ifdef AEHL_TRACE_IDENTITY
    AEHL_TraceMarkerBoundary(2, data, callback, static_cast<unsigned>(result),
        registration_on_main.load(std::memory_order_acquire));
#endif
    last_callback_result.store(result, std::memory_order_release);
    registration_completed.fetch_add(1, std::memory_order_release);
    return result;
}
#endif

extern "C" __attribute__((visibility("default")))
const char* AEHL_MarkerBuildIdentity() noexcept { return AEHL_BUILD_ID; }
