#pragma once
// This header is included only by the selected validation Agent.
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "Mfr.hpp"
#include "../startup_calibration/ColorPreparation.hpp"
#include "../startup_calibration/QueueControl.hpp"
#include <ctime>
#include <pthread.h>
#include <sstream>
#include <unistd.h>
#include <vector>

namespace mfr {
using Execute = bool (*)(const void*, const char*, char*, std::size_t);
struct Refusal { std::string reason; };
inline void Need(bool ok, const char* reason = "sdk-call") { if (!ok) throw Refusal{reason}; }

inline std::string BlankScript(int bits, bool clean) {
    Need(bits == 8 || bits == 16 || bits == 32, "unsupported-depth");
    return std::string("(function(){var bits=") + std::to_string(bits) +
        ",clean=" + (clean ? "true" : "false") + R"JS(,p=app.project;
        if(!/^25\.6(?:\.0)?x101$/.test(app.version) || app.buildNumber!==101) return 'VERSION';
        if(!p || p.file!==null || (clean && p.dirty!==false) || p.numItems!==0 ||
            p.renderQueue.numItems!==0 || p.renderQueue.rendering!==false) return 'PROJECT';
        if(p.bitsPerChannel!==bits || typeof p.workingSpace!=='string' ||
            typeof p.linearBlending!=='boolean' || typeof p.linearizeWorkingSpace!=='boolean')
            return 'DEPTH';
        if(typeof p.revision!=='number' || p.revision<1 || Math.floor(p.revision)!==p.revision ||
            p.revision>9007199254740991) return 'PROJECT';
        return ((p.workingSpace==='' || p.workingSpace==='None') &&
            p.linearBlending===false && p.linearizeWorkingSpace===false ? 'BLANK|' : 'COLOR|') + p.revision;
    })())JS";
}

template<class T> struct Suite {
    SPBasicSuite* basic;
    const char* name;
    A_long version;
    bool& clean;
    const T* value = nullptr;
    Suite(SPBasicSuite* api, const char* label, A_long v, bool& released)
      : basic(api), name(label), version(v), clean(released) {
        Need(!basic->AcquireSuite(name, version, reinterpret_cast<const void**>(&value)) && value);
    }
    Suite(const Suite&) = delete;
    ~Suite() { if (basic->ReleaseSuite(name, version)) clean = false; }
    const T* operator->() const noexcept { return value; }
};

struct Host {
    AEGP_PluginID id;
    const void* context;
    Execute execute;
    Suite<AEGP_ProjSuite6> project;
    Suite<AEGP_CompSuite12> comp;
    Suite<AEGP_EffectSuite5> effect;
    Suite<AEGP_ColorSettingsSuite6> color;
    AEGP_ProjectH owned = nullptr;
    AEGP_LayerH layer = nullptr;
    AEGP_InstalledEffectKey key = 0;
    std::uint64_t registered_at = 0;
    const std::string name = std::string("AEHL MFR ") + Build;
    const std::uint64_t begin = Now(), end = begin + 120000000000ULL;

    Host(SPBasicSuite* api, AEGP_PluginID plugin, const void* ctx, Execute run, bool& clean)
        : id(plugin), context(ctx), execute(run),
          project(api, kAEGPProjSuite, kAEGPProjSuiteVersion6, clean),
          comp(api, kAEGPCompSuite, kAEGPCompSuiteVersion12, clean),
          effect(api, kAEGPEffectSuite, kAEGPEffectSuiteVersion5, clean),
          color(api, kAEGPColorSettingsSuite, kAEGPColorSettingsSuiteVersion6, clean) {
        Need(project->AEGP_GetNumProjects && project->AEGP_GetProjectByIndex &&
             project->AEGP_GetProjectBitDepth && project->AEGP_ProjectIsDirty &&
             project->AEGP_GetProjectRootFolder && color->AEGP_IsOCIOColorManagementUsed &&
             comp->AEGP_CreateComp && comp->AEGP_CreateSolidInComp &&
             effect->AEGP_GetLayerNumEffects && effect->AEGP_GetLayerEffectByIndex &&
             effect->AEGP_GetInstalledKeyFromLayerEffect && effect->AEGP_GetEffectMatchName &&
             effect->AEGP_GetNumInstalledEffects && effect->AEGP_EffectCallGeneric &&
             effect->AEGP_DisposeEffect);
    }

    int Check(bool clean = false) {
        A_long count = 0;
        AEGP_ProjectH current = nullptr;
        AEGP_ProjBitDepth depth = AEGP_ProjBitDepth_NUM_VALID_DEPTHS;
        A_Boolean ocio = TRUE, dirty = TRUE;
        Need(Now() < end, "deadline");
        Need(!project->AEGP_GetNumProjects(&count) && count == 1 &&
             !project->AEGP_GetProjectByIndex(0, &current) && current && (!owned || current == owned),
             "project-changed");
        Need(!project->AEGP_GetProjectBitDepth(current, &depth), "depth-read");
        const int bits = depth == AEGP_ProjBitDepth_8 ? 8 : depth == AEGP_ProjBitDepth_16 ? 16 :
                         depth == AEGP_ProjBitDepth_32 ? 32 : 0;
        Need(bits != 0, "unsupported-depth");
        Need(clean || bits == 8, "depth-readback");
        Need(!color->AEGP_IsOCIOColorManagementUsed(id, &ocio) && !ocio, "ocio");
        if (clean) Need(!project->AEGP_ProjectIsDirty(current, &dirty) && !dirty, "dirty-project");
        owned = current;
        Need(Now() < end, "deadline");
        return bits;
    }

    std::string Script(const std::string& program, int initial_bits = 0) {
        const auto verify = [&] {
            const int bits = Check(initial_bits != 0);
            Need(!initial_bits || bits == initial_bits, "depth-changed");
        };
        verify();
        char answer[1024]{};
        Need(execute(context, program.c_str(), answer, sizeof(answer)), "script-failed");
        verify();
        return answer;
    }

    std::pair<bool, std::int64_t> BlankState(int bits, bool clean) {
        const auto text = Script(BlankScript(bits, clean), clean ? bits : 0);
        Need(text != "VERSION", "host-version");
        Need(text != "DEPTH", "color-properties");
        const bool color_needed = text.rfind("COLOR|", 0) == 0;
        Need(color_needed || text.rfind("BLANK|", 0) == 0, "nonempty-project");
        const auto revision = text.substr(6);
        Need(!revision.empty() && revision.size() <= 16 && revision.front() != '0' &&
             revision.find_first_not_of("0123456789") == revision.npos &&
             std::stoll(revision) <= 9007199254740991LL, "project-revision");
        return {color_needed, std::stoll(revision)};
    }

    void PrepareBlank() {
        const auto bits = Check(true);
        auto state = BlankState(bits, true);
        Need(state == BlankState(bits, true), "project-changed");
        // Only these project-local writes can make the owned blank project dirty.
        // Keep all other checks, including the native handle and empty queue.
        if (bits != 8) {
            Need(Check(true) == bits, "depth-changed");
            Need(project->AEGP_SetProjectBitDepth &&
                 !project->AEGP_SetProjectBitDepth(owned, AEGP_ProjBitDepth_8), "depth-write");
            const auto adjusted = BlankState(8, false);
            Need(adjusted.second >= state.second, "project-revision");
            state = adjusted;
        }
        if (state.first) {
            Need(Script(startup_color::script) == "AEHL-CAL-COLOR-1\n", "working-space");
            const auto adjusted = BlankState(8, false);
            Need(!adjusted.first && adjusted.second >= state.second, "color-readback");
        }
        Check();
    }

    std::int64_t Fixture() {
        PrepareBlank();
        AEGP_ItemH root = nullptr;
        AEGP_CompH fixture = nullptr;
        const A_Ratio aspect{1, 1}, fps{24, 1};
        const A_Time duration{1, 1};
        const AEGP_ColorVal black{1, 0, 0, 0};
        std::vector<A_UTF16Char> title(name.begin(), name.end());
        title.push_back(0);
        Need(!project->AEGP_GetProjectRootFolder(owned, &root) && root &&
             !comp->AEGP_CreateComp(root, title.data(), 64, 48, &aspect, &duration, &fps, &fixture) && fixture);
        Check();
        Need(!comp->AEGP_CreateSolidInComp(title.data(), 64, 48, &black, fixture, &duration, &layer) && layer);
        const auto revision = Script(std::string("(function(){var n=") + startup_queue::Quote(name) +
            ",m=" + startup_queue::Quote(Match) + R"JS(,p=app.project,c=null,f=null;
            if(!p || p.file!==null || p.renderQueue.numItems!==0 || p.renderQueue.rendering!==false ||
               p.numItems>3) return 'REFUSED';
            for(var i=1;i<=p.numItems;i++){
                var x=p.item(i);
                if(x instanceof CompItem && x.name===n && !c && x.numLayers===1) c=x;
                else if(x instanceof FootageItem && x.name===n && !f) f=x;
                else if(!(x instanceof FolderItem && x.numItems===1 && x.item(1).name===n)) return 'REFUSED';
            }
            if(!c || !f || c.duration!==1 || c.frameRate!==24 || c.width!==64 || c.height!==48 ||
               c.layer(1).source!==f || c.layer(1).name!==n) return 'REFUSED';
            var e=c.layer(1).property('ADBE Effect Parade');
            if(e.numProperties!==0 || !e.canAddProperty(m)) return 'REFUSED';
            var fx=e.addProperty(m);
            return fx && fx.matchName===m ? String(p.revision) : 'REFUSED';
        })())JS");
        Need(!revision.empty() && revision.size() <= 16 &&
             revision.find_first_not_of("0123456789") == revision.npos, "application");
        return std::stoll(revision);
    }

    A_long CountInstalled() {
        A_long count = 0;
        Need(!effect->AEGP_GetNumInstalledEffects(&count) && count > 0);
        return count;
    }

    std::uint64_t ExchangeWithEffect(Action action, const std::shared_ptr<Session>& session,
                                     const void* anchor) {
        Check();
        A_long count = 0;
        AEGP_EffectRefH ref = nullptr;
        Need(!effect->AEGP_GetLayerNumEffects(layer, &count) && count == 1 &&
             !effect->AEGP_GetLayerEffectByIndex(id, layer, 0, &ref) && ref);
        Exchange message;
        message.action = action;
        message.agent_anchor = anchor;
        if (action != Action::Identify) message.session = session;
        AEGP_InstalledEffectKey actual = 0;
        A_char match[AEGP_MAX_EFFECT_MATCH_NAME_SIZE]{};
        const A_Time time{1, 24};
        const bool accepted =
            !effect->AEGP_GetInstalledKeyFromLayerEffect(ref, &actual) && actual > 0 && (!key || key == actual) &&
            !effect->AEGP_GetEffectMatchName(actual, match) && !std::memcmp(match, Match, sizeof(Match)) &&
            !effect->AEGP_EffectCallGeneric(id, ref, &time, PF_Cmd_COMPLETELY_GENERAL, &message) &&
            message.accepted;
        Need(!effect->AEGP_DisposeEffect(ref), "dispose-effect");
        Need(message.registrations > 0, "no-startup-registration");
        Need(accepted, "effect-binding");
        Need(message.registered_at && (!registered_at || registered_at == message.registered_at),
             "registration-changed");
        registered_at = message.registered_at;
        key = actual;
        return message.registrations;
    }
};

inline std::string Run(Host& host, const std::shared_ptr<const Files>& files, const void* anchor,
                       const char* request, std::uint64_t birth, const char*& stage) {
    const auto session = std::make_shared<Session>(files);
    stage = "fixture";
    const auto installed = host.CountInstalled();
    const auto revision = host.Fixture();
    stage = "identity";
    const auto registrations = host.ExchangeWithEffect(Action::Identify, session, anchor);
    const auto program = startup_queue::Script(host.name, Match, AEHL_MFR_OUT,
                                                std::time(nullptr) + 120, revision, 1, true);
    stage = "arm";
    Need(host.ExchangeWithEffect(Action::Arm, session, anchor) == registrations);
    stage = "queue";
    std::string done;
    const auto queue_start = Now();
    Need(host.registered_at < queue_start, "registration-time");
    {
        struct Close { Session& s; ~Close() { s.open = false; } } close{*session};
        session->open = true;
        done = host.Script(program);
    }
    const auto queue_end = Now();
    // QueueControl returns this only after removing its own DONE job and
    // rechecking the entire one-layer scene. Never act on a replacement scene.
    const std::string prefix = "AEHL-MFR-DONE|";
    const std::string refusal = "AEHL-MFR-REFUSED|";
    if (done.rfind(refusal, 0) == 0) {
        const auto code = done.substr(refusal.size());
        if (!code.empty() && code.size() <= 64 && code.find_first_not_of("abcdefghijklmnopqrstuvwxyz-") == code.npos)
            throw Refusal{code};
    }
    Need(done.rfind(prefix, 0) == 0, "queue-receipt");
    const auto after = done.substr(prefix.size());
    Need(!after.empty() && after.size() <= 16 && after.find_first_not_of("0123456789") == after.npos &&
         std::stoll(after) >= revision);
    stage = "disarm";
    const auto final_registrations = host.ExchangeWithEffect(Action::Disarm, session, anchor);
    const auto final_installed = host.CountInstalled();
    Need(final_registrations == registrations && final_installed == installed, "registration-changed");
    Need(!session->active && !session->open, "reader-still-active");
    Need(!session->fault, "unexpected-render");
    stage = "frames";
    std::ostringstream out;
    out << "{\"status\":\"DONE\",\"key\":" << host.key << ",\"revision\":" << after
        << ",\"registrations_before\":" << registrations << ",\"registrations_after\":" << final_registrations
        << ",\"installed_before\":" << installed << ",\"installed_after\":" << final_installed
        << ",\"queue_start\":" << queue_start << ",\"queue_end\":" << queue_end
        << ",\"registration_ns\":" << host.registered_at
        << ",\"records\":[";
    for (unsigned i = 0; i != Count; ++i) {
        const auto& slot = session->slots[i];
        Need(slot.claimed && slot.done, "missing-frame");
        out << (i ? "," : "") << "{\"build\":\"" << Build << "\",\"request\":\"" << request
            << "\",\"pid\":" << getpid() << ",\"birth\":" << birth << ",\"frame\":" << i+1
            << ",\"thread\":" << slot.thread << ",\"render_start\":" << slot.render_start
            << ",\"read_start\":" << slot.read_start << ",\"read_end\":" << slot.read_end
            << ",\"render_end\":" << slot.render_end << ",\"seed\":" << slot.seed << "}";
    }
    out << "]}";
    return out.str();
}
} // namespace mfr
