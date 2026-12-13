// Ordinary startup-only control effect. The private 7666 marker stays data.
#include "AEConfig.h"
#include "AE_Effect.h"
#include "AE_PluginData.h"
#include "Mfr.hpp"
#include <dlfcn.h>
#include <mutex>
#include <pthread.h>
#include <string_view>
#ifdef AEHL_MFR_NAME
// The package builder passes the exact PiPL strings to the compiler.
static_assert(std::string_view(AEHL_MFR_NAME) == mfr::Title.data());
static_assert(std::string_view(AEHL_MFR_MATCH) == mfr::Match);
#endif

#ifdef AEHL_MFR_READER_LEASE
extern "C" PF_Err EffectMain(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*) noexcept;
extern "C" PF_Err PluginDataEntryFunction2(PF_PluginDataPtr, PF_PluginDataCB2, struct SPBasicSuite*,
                                           const char*, const char*) noexcept;
#endif

namespace {
using namespace mfr;
std::atomic<std::uint64_t> started{0}, completed{0}, registered_at{0};
std::atomic<bool> failed{false};
std::mutex binding;
std::weak_ptr<Session> current;
void* agent_image = nullptr;
bool used = false;
#ifdef AEHL_MFR_RECOVERY
bool reserved = false, cancelled = false;
#endif

bool RegisterView(Exchange* message) {
    if (!message || message->magic != 0x414d4652 || message->size != sizeof(Exchange) ||
        message->version != 1 || message->accepted || std::memcmp(message->build, Build, sizeof(Build)) ||
        !pthread_main_np()) return false;
    std::lock_guard<std::mutex> guard(binding);
    const auto registrations = completed.load();
    message->registrations = registrations;
    if (!registrations || started.load() != registrations || failed.load()) return false;
    const bool reserve = message->action == Action::Reserve;
    if (message->action == Action::Arm || reserve) {
        const auto session = message->session.lock();
#ifdef AEHL_MFR_RECOVERY
        if (reserved || reserve == cancelled || !session || session->reserved || session->fault) return false;
#else
        if (reserve) return false;
#endif
        Dl_info image{};
        if (used || agent_image || !session || !session->files || session->open || session->active ||
            !message->agent_anchor || !dladdr(message->agent_anchor, &image) || !image.dli_fname ||
            std::strcmp(image.dli_fname, AEHL_MFR_AGENT) != 0) return false;
        // Pin only the already loaded, exact Agent. A failed host call may
        // prevent Disarm. Keep the pin through the last possible weak release.
        agent_image = dlopen(AEHL_MFR_AGENT, RTLD_NOLOAD | RTLD_LAZY | RTLD_LOCAL | RTLD_FIRST);
        if (!agent_image) return false;
        used = !reserve;
#ifdef AEHL_MFR_RECOVERY
        session->reserved = reserved = reserve;
#endif
        current = message->session;
    } else if (message->action == Action::Disarm || message->action == Action::Cancel) {
        auto session = current.lock();
        if (!session || session != message->session.lock() || session->open || session->active) return false;
#ifdef AEHL_MFR_RECOVERY
        if ((message->action == Action::Cancel) != reserved) return false;
#else
        if (message->action != Action::Disarm) return false;
#endif
        current.reset();
#ifdef AEHL_MFR_RECOVERY
        if (reserved) {
            // Reserve never admits render callbacks. Release all weak/strong
            // references held here before dropping this temporary image pin.
            session.reset();
            void* pin = agent_image;
            agent_image = nullptr;
            if (!pin || dlclose(pin)) return false;
            reserved = false;
            cancelled = true;
            message->unbound = current.expired() && !agent_image;
        }
#endif
    } else if (message->action != Action::Identify) {
        return false;
    }
#ifdef AEHL_MFR_READER_LEASE
    message->effect_main = reinterpret_cast<const void*>(&EffectMain);
    message->registration = reinterpret_cast<const void*>(&PluginDataEntryFunction2);
#endif
    message->registered_at = registered_at.load();
    message->accepted = true;
    return true;
}

PF_Err Render(PF_InData* in, PF_ParamDef* params[], PF_LayerDef* output) {
    const auto begin = Now();
    if (!in || !output || !output->data || (output->world_flags & PF_WorldFlag_DEEP))
        return PF_Err_BAD_CALLBACK_PARAM;
    std::shared_ptr<Session> session;
    {
        std::lock_guard<std::mutex> guard(binding);
#ifdef AEHL_MFR_RECOVERY
        if (!reserved)
#endif
            session = current.lock();
        if (session && session->open) {
            // A preview must not borrow the snapshot or trigger an AE error dialog.
            if (in->current_time == 0) {
                session->fault = true;
                session.reset();
            } else ++session->active;
        } else session.reset();
    }
    const auto passthrough = [&]() -> PF_Err {
        // No preview, unrelated invocation or late callback may read the snapshot.
        if (!params || !params[0]) return PF_Err_BAD_CALLBACK_PARAM;
        const auto& src = params[0]->u.ld;
        if (!src.data || (src.world_flags & PF_WorldFlag_DEEP) ||
            src.width != output->width || src.height != output->height ||
            src.width < 1 || src.width > 4096 || src.height < 1 || src.height > 4096 ||
            src.rowbytes < src.width * 4 || output->rowbytes < src.width * 4)
            return PF_Err_BAD_CALLBACK_PARAM;
        for (int y = 0; y < src.height; ++y)
            std::memmove(reinterpret_cast<char*>(output->data) + std::size_t(y) * output->rowbytes,
                         reinterpret_cast<const char*>(src.data) + std::size_t(y) * src.rowbytes, src.width * 4);
        return PF_Err_NONE;
    };
    if (!session) return passthrough();
    struct Leave { Session& s; ~Leave() { --s.active; } } leave{*session};
    const auto refuse = [&] { session->fault = true; return passthrough(); };
    if (in->time_scale <= 0 || in->current_time < 0 || output->width != 64 || output->height != 48)
        return refuse();
    const std::int64_t tick = 24LL * in->current_time;
    if (tick % in->time_scale || tick < in->time_scale || tick / in->time_scale > Count) return refuse();
    const int frame = static_cast<int>(tick / in->time_scale);
    auto& slot = session->slots[frame-1];
    if (slot.claimed.exchange(true)) return refuse();
    slot.render_start = begin;
    auto retained = session->files;
    slot.read_start = Now();
    if (!retained || !Texture(*retained, frame, output->data, output->rowbytes, slot.seed)) return refuse();
    slot.read_end = Now();
    retained.reset();
    if (pthread_threadid_np(nullptr, &slot.thread) || !slot.thread) return refuse();
    slot.render_end = Now();
    slot.done = true;
    return PF_Err_NONE;
}
} // namespace

extern "C" __attribute__((visibility("default")))
PF_Err PluginDataEntryFunction2(PF_PluginDataPtr data, PF_PluginDataCB2 callback,
                              struct SPBasicSuite*, const char*, const char*) noexcept {
    ++started;
    const auto err = callback ? callback(data, reinterpret_cast<const A_u_char*>(mfr::Title.data()),
        reinterpret_cast<const A_u_char*>(mfr::Match), reinterpret_cast<const A_u_char*>("AE Hot Loader Diagnostic"),
        reinterpret_cast<const A_u_char*>("EffectMain"), 0x65464b54,
        PF_AE_PLUG_IN_VERSION, PF_AE_PLUG_IN_SUBVERS, 0,
        reinterpret_cast<const A_u_char*>("https://github.com/ios3kov/AE-Hot-Loader")) : PF_Err_INVALID_CALLBACK;
    if (err) failed = true;
    registered_at = mfr::Now();
    ++completed;
    return err;
}

extern "C" __attribute__((visibility("default")))
PF_Err EffectMain(PF_Cmd command, PF_InData* in, PF_OutData* out,
                  PF_ParamDef* params[], PF_LayerDef* output, void* extra) noexcept {
    try {
        switch (command) {
        case PF_Cmd_GLOBAL_SETUP:
            if (!out) return PF_Err_BAD_CALLBACK_PARAM;
            static_assert(PF_OutFlag_NON_PARAM_VARY == 4 && PF_OutFlag2_SUPPORTS_THREADED_RENDERING == (1L << 27));
            out->my_version = 0x8001;
            out->out_flags = PF_OutFlag_NON_PARAM_VARY;
            out->out_flags2 = PF_OutFlag2_SUPPORTS_THREADED_RENDERING;
            return PF_Err_NONE;
        case PF_Cmd_PARAMS_SETUP:
            if (!out) return PF_Err_BAD_CALLBACK_PARAM;
            out->num_params = 1;
            return PF_Err_NONE;
        case PF_Cmd_COMPLETELY_GENERAL:
            return RegisterView(static_cast<mfr::Exchange*>(extra)) ? PF_Err_NONE : PF_Err_BAD_CALLBACK_PARAM;
        case PF_Cmd_RENDER:
            return Render(in, params, output);
        case PF_Cmd_GLOBAL_SETDOWN:
            // The SDK excludes concurrent selectors during global setdown.
            // Agent-defined control blocks must be gone before dropping its pin.
            current.reset();
            if (agent_image && dlclose(agent_image)) return PF_Err_INTERNAL_STRUCT_DAMAGED;
            agent_image = nullptr;
            return PF_Err_NONE;
        default:
            return PF_Err_NONE;
        }
    } catch (...) { return PF_Err_INTERNAL_STRUCT_DAMAGED; }
}
