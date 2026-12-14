#include "GenericBridge.hpp"
#include "GenericSource.hpp"
#include <atomic>
#ifdef AEHL_GENERIC_UNIVERSAL
#include "GenericDispatch.hpp"
#endif

namespace generic_effect {
namespace {
enum Phase : unsigned { Empty, Connecting, Ready, Closed };
std::atomic<unsigned> phase{Empty};
std::atomic<std::uint64_t> globals{}, parameters{}, sequences{}, renders{}, pre{}, smart{}, failures{};
std::atomic<std::uint32_t> flags{}, flags2{}, version{}, count{};
std::atomic<std::int32_t> error{}, last{};
#ifdef AEHL_GENERIC_UNIVERSAL
// Entry/exit totals cover the actual dispatch, including guest refusals.
// Keep the stage and the corresponding result together, even under MFR.
// Never acquire a lock across a callback or a nested temporal checkout.
std::atomic<std::uint64_t> dispatch{};
struct Counts {
    std::atomic<std::uint64_t> enter{}, exit{};
    std::atomic<std::int32_t> first_error{};
    void Begin(State::Stage stage) noexcept {
        ++enter;
        dispatch.store(static_cast<std::uint64_t>(stage) << 32);
    }
    void End(State::Stage stage, PF_Err result) noexcept {
        std::int32_t clear = 0;
        if (result) first_error.compare_exchange_strong(clear, result);
        ++exit;
        dispatch.store((static_cast<std::uint64_t>(stage) << 32) | static_cast<std::uint32_t>(result));
    }
} query_counts, pre_counts;
Profile profile{}; // Published together with the immutable function pointer.
#endif
PF_FilterProc effect = nullptr; // Immutable after publication. Never unload or replace.
}

bool Attach(const Selection* selection) noexcept {
    unsigned expected = Empty;
    if (!selection || !pthread_main_np() || !phase.compare_exchange_strong(expected, Connecting))
        return false;
    struct CloseOnExit {
        ~CloseOnExit() { unsigned loading = Connecting; phase.compare_exchange_strong(loading, Closed); }
    } close;
    try {
        using Clock = std::chrono::steady_clock;
        const auto deadline = Clock::now() + std::chrono::seconds(5);
#ifdef AEHL_GENERIC_UNIVERSAL
        if (!SupportedGuest(selection->flags, selection->flags2)) return false;
        profile = {selection->flags, selection->flags2, selection->effect_version};
#endif
        Source source;
        if (!source.Capture(*selection) || !source.Image(false)) return false;
        std::unique_ptr<void, decltype(&dlclose)> existing(
            dlopen(source.binary.c_str(), RTLD_NOLOAD | RTLD_LOCAL | RTLD_FIRST | RTLD_LAZY), dlclose);
        if (existing || !source.Check() || phase.load() != Connecting || Clock::now() >= deadline)
            return false;
        // Initializers may already have run. Retain also on a post-load refusal.
        void* image = dlopen(source.binary.c_str(), RTLD_NOW | RTLD_LOCAL | RTLD_FIRST);
        if (!image) return false;
        auto* address = dlsym(image, source.entry.c_str());
        if (!source.Bound(address) || Clock::now() >= deadline) return false;
        effect = reinterpret_cast<PF_FilterProc>(address);
        expected = Connecting;
        return phase.compare_exchange_strong(expected, Ready);
    } catch (...) { return false; }
}

PF_Err Forward(PF_Cmd cmd, PF_InData* in, PF_OutData* out, PF_ParamDef* params[],
               PF_LayerDef* output, void* extra) noexcept {
    // Serialize only publication, never the SDK's interdependent frame requests.
    // A nested checkout may enter other effect instances on different threads.
    unsigned status = phase.load();
    while (status != Ready) {
        if (status == Closed) return PF_Err_INVALID_CALLBACK;
        if (phase.compare_exchange_weak(status, Closed)) {
            last.store(cmd);
            error.store(PF_Err_INVALID_CALLBACK);
            ++failures;
            return PF_Err_INVALID_CALLBACK;
        }
    }
    if (cmd == PF_Cmd_GLOBAL_SETDOWN && !phase.compare_exchange_strong(status, Closed))
        return PF_Err_INVALID_CALLBACK;
    // AE owns all lifetimes, including global/sequence data, parameters, smart
    // pre-render state and checkout/checkin. No synthesized setup or services.
    PF_Err result = PF_Err_INTERNAL_STRUCT_DAMAGED;
    try {
#ifdef AEHL_GENERIC_UNIVERSAL
        if (cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS) query_counts.Begin(State::QueryEnter);
        if (cmd == PF_Cmd_SMART_PRE_RENDER) pre_counts.Begin(State::PreEnter);
        result = Dispatch(effect, profile, cmd, in, out, params, output, extra);
#else
        result = effect(cmd, in, out, params, output, extra);
#endif
    }
    catch (...) { phase.store(Closed); }
#ifdef AEHL_GENERIC_UNIVERSAL
    if (cmd == PF_Cmd_QUERY_DYNAMIC_FLAGS) query_counts.End(State::QueryExit, result);
    if (cmd == PF_Cmd_SMART_PRE_RENDER) pre_counts.End(State::PreExit, result);
#endif
    if (result) {
        error.store(result);
        last.store(cmd);
        ++failures;
        return result;
    }
    switch (cmd) {
    case PF_Cmd_GLOBAL_SETUP:
#ifdef AEHL_GENERIC_UNIVERSAL
        // Dispatch validates these values against the guest's actual global
        // setup before publishing the shell's flags to the host.
        flags.store(profile.flags); flags2.store(profile.flags2); version.store(profile.version);
#else
        if (out) { flags.store(out->out_flags); flags2.store(out->out_flags2); version.store(out->my_version); }
#endif
        ++globals;
        break;
    case PF_Cmd_PARAMS_SETUP:
        if (out) count.store(out->num_params);
        ++parameters;
        break;
    case PF_Cmd_SEQUENCE_SETUP: case PF_Cmd_SEQUENCE_RESETUP: ++sequences; break;
    case PF_Cmd_RENDER: ++renders; break;
    case PF_Cmd_SMART_PRE_RENDER: ++pre; break;
#ifdef AEHL_CLASS_CATALOG
    case PF_Cmd_SMART_RENDER_GPU:
#endif
    case PF_Cmd_SMART_RENDER: ++smart; break;
    default: break;
    }
    return result;
}

extern "C" __attribute__((visibility("default")))
bool AEHL_GenericState(State* out) noexcept {
    if (!out || out->magic != State{}.magic || out->version != State{}.version) return false;
#ifdef AEHL_GENERIC_UNIVERSAL
    const auto event = dispatch.load();
    out->stage = static_cast<State::Stage>(event >> 32);
    out->dispatch_error = static_cast<std::int32_t>(event);
    out->query_enter = query_counts.enter.load();
    out->query_exit = query_counts.exit.load();
    out->query_error = query_counts.first_error.load();
    out->pre_enter = pre_counts.enter.load();
    out->pre_exit = pre_counts.exit.load();
    out->pre_error = pre_counts.first_error.load();
#endif
    out->phase = phase.load();
    out->flags = flags.load(); out->flags2 = flags2.load();
    out->effect_version = version.load(); out->params = count.load();
    out->global = globals.load(); out->parameters = parameters.load(); out->sequences = sequences.load();
    out->renders = renders.load(); out->pre_renders = pre.load(); out->smart_renders = smart.load();
    out->failures = failures.load(); out->error = error.load(); out->command = last.load();
    return true;
}
} // namespace generic_effect
