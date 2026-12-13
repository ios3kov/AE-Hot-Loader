#pragma once
// This header is included only by the selected validation Agent.
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "Mfr.hpp"
#include "MfrScript.hpp"
#ifdef AEHL_MFR_RECOVERY
#include "MfrRecovery.hpp"
#ifdef AEHL_MFR_READER_LEASE
#include "MfrReaderLease.hpp"
#endif
#endif
#include "../startup_calibration/ColorPreparation.hpp"
#include "../startup_calibration/QueueControl.hpp"
#include <ctime>
#include <pthread.h>
#include <set>
#include <sstream>
#include <unistd.h>
#include <vector>

namespace mfr {
static_assert(Title.size() <= AEGP_MAX_ITEM_NAME_SIZE && Title.size() <= AEGP_MAX_LAYER_NAME_SIZE);
static_assert(MatchBytes.size() <= AEGP_MAX_EFFECT_MATCH_NAME_SIZE);
static_assert(MatchBytes.size() <= AEGP_MAX_STREAM_MATCH_NAME_SIZE);
using Owns = bool (*)(const void*);

inline std::int64_t Revision(const std::string& text) {
    Need(!text.empty() && text.size() <= 16 && text.front() != '0' &&
         text.find_first_not_of("0123456789") == text.npos, "project-revision");
    const auto value = std::stoll(text);
    Need(value <= 9007199254740991LL, "project-revision");
    return value;
}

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

#ifdef AEHL_MFR_READER_LEASE
// Main-thread only. One reference to the already resident diagnostic reader
// spans both idles. Never hand out an executable pointer to the launcher.
struct ReaderOwner {
    std::unique_ptr<ReaderLease> lease;
    std::uint64_t acquired{}, resumed{};

    void Check(const Exchange& reply) {
        if (!lease) {
            Need(!acquired && reply.action == Action::Identify, "reader-not-held");
            try {
                lease = std::make_unique<ReaderLease>(AEHL_MFR_READER, reply.effect_main, reply.registration);
            } catch (...) { throw Refusal{"reader-acquire"}; }
            acquired = Now();
        }
        Need(lease->Check(reply.effect_main, reply.registration), "reader-anchor");
    }

    bool Release() noexcept {
        if (!lease) return true;
        if (!lease->Idle()) return false; // Only a later idle may retire a live session.
        auto retiring = std::move(lease);
        try { return retiring->Close() == 0; } catch (...) { return false; }
    }

    void Report(std::string& text, bool resume) {
        Need(lease && lease->Idle() && lease->Check() && !text.empty() && text.back() == '}',
             "reader-not-idle");
        const auto checked = Now();
        std::ostringstream proof;
        proof << ",\"reader_lease\":{\"device\":" << lease->Device() << ",\"inode\":" << lease->Inode()
              << ",\"acquired_ns\":" << acquired << ",\"checked_ns\":" << checked;
        if (resume) {
            Need(resumed && Release(), "reader-close");
            proof << ",\"resumed_ns\":" << resumed << ",\"closed_ns\":" << Now() << ",\"close_status\":0";
        }
        proof << "}}";
        text.pop_back();
        text += proof.str();
    }
};

inline ReaderOwner& Reader() {
    static ReaderOwner owner;
    return owner;
}
#endif

struct Host {
    AEGP_PluginID id;
    const void* context;
    Owns owns;
    Suite<AEGP_ProjSuite6> project;
    Suite<AEGP_CompSuite12> comp;
    Suite<AEGP_EffectSuite5> effect;
    Suite<AEGP_ColorSettingsSuite6> color;
    AEGP_ProjectH owned = nullptr;
    AEGP_LayerH layer = nullptr;
    AEGP_InstalledEffectKey key = 0;
    std::uint64_t registered_at = 0;
#ifdef AEHL_MFR_RECOVERY
    bool unbound = false;
#endif
    const std::string name = Title.data();
    const std::uint64_t begin = Now(), end = begin + 120000000000ULL;

    Host(SPBasicSuite* api, AEGP_PluginID plugin, const void* ctx, Owns owner, bool& clean)
        : id(plugin), context(ctx), owns(owner),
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
        Need(owns && owns(context), "owner");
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

    std::string Script(const std::string& program, const char* call, int initial_bits = 0) try {
        const auto verify = [&] {
            const int bits = Check(initial_bits != 0);
            Need(!initial_bits || bits == initial_bits, "depth-changed");
        };
        verify();
        const auto answer = ExecuteScript(project.basic, id, program);
        verify();
        return answer;
    } catch (Refusal& failure) {
        failure.stage = call;
        throw;
    }

    std::pair<bool, std::int64_t> BlankState(int bits, bool clean, const char* call) try {
        const auto text = Script(BlankScript(bits, clean), call, clean ? bits : 0);
        Need(text != "VERSION", "host-version");
        Need(text != "DEPTH", "color-properties");
        Need(text != "PROJECT", "nonempty-project");
        const bool color_needed = text.rfind("COLOR|", 0) == 0;
        Need(color_needed || text.rfind("BLANK|", 0) == 0, "blank-receipt");
        return {color_needed, Revision(text.substr(6))};
    } catch (Refusal& failure) {
        failure.stage = call;
        throw;
    }

    void PrepareBlank() {
        const auto bits = Check(true);
        auto state = BlankState(bits, true, "blank-initial");
        Need(state == BlankState(bits, true, "blank-recheck"), "project-changed");
        // Only these project-local writes can make the owned blank project dirty.
        // Keep all other checks, including the native handle and empty queue.
        if (bits != 8) {
            Need(Check(true) == bits, "depth-changed");
            Need(project->AEGP_SetProjectBitDepth &&
                 !project->AEGP_SetProjectBitDepth(owned, AEGP_ProjBitDepth_8), "depth-write");
            const auto adjusted = BlankState(8, false, "depth-confirm");
            Need(adjusted.second >= state.second, "project-revision");
            state = adjusted;
        }
        if (state.first) {
            const auto answer = Script(startup_color::script, "color-prepare");
            if (answer != "AEHL-CAL-COLOR-1\n") {
                // Diagnostic returns only fixed tokens, including for an unknown reply.
                const auto text = startup_color::Diagnostic(answer);
                const auto stage = text.find("stage=") + 6, reason = text.find("reason=") + 7;
                throw Refusal{text.substr(stage, text.find('\n', stage) - stage) + "-" +
                              text.substr(reason, text.find('\n', reason) - reason), "color-prepare"};
            }
            const auto adjusted = BlankState(8, false, "color-confirm");
            Need(!adjusted.first && adjusted.second >= state.second, "color-readback");
        }
        Check();
    }

    void Fixture() {
        PrepareBlank();
        AEGP_ItemH root = nullptr;
        AEGP_CompH fixture = nullptr;
        const A_Ratio aspect{1, 1}, fps{24, 1};
        const A_Time duration{1, 1};
        const AEGP_ColorVal black{1, 0, 0, 0};
        std::vector<A_UTF16Char> title(name.begin(), name.end());
        title.push_back(0);
        Need(!project->AEGP_GetProjectRootFolder(owned, &root) && root, "project-root");
        Need(!comp->AEGP_CreateComp(root, title.data(), 64, 48, &aspect, &duration, &fps, &fixture) &&
             fixture, "create-comp");
        Check();
        Need(!comp->AEGP_CreateSolidInComp(title.data(), 64, 48, &black, fixture, &duration, &layer) &&
             layer, "create-solid");
    }

    std::int64_t SceneRevision(bool applied = true) {
        const auto revision = Script(std::string("(function(){var n=") + startup_queue::Quote(name) +
            ",applied=" + (applied ? "true" : "false") +
            ",m=" + startup_queue::Quote(Match) + R"JS(,p=app.project,c=null,f=null;
            if(!p || p.file!==null || p.renderQueue.numItems!==0 || p.renderQueue.rendering!==false ||
               p.numItems>3) return 'PROJECT';
            for(var i=1;i<=p.numItems;i++){
                var x=p.item(i);
                if(x instanceof CompItem && x.name===n && !c && x.numLayers===1) c=x;
                else if(x instanceof FootageItem && x.name===n && !f) f=x;
                else if(!(x instanceof FolderItem && x.parentFolder===p.rootFolder && x.numItems===1 &&
                        x.item(1) instanceof FootageItem && x.item(1).name===n)) return 'ITEMS';
            }
            if(!c || !f || c.duration!==1 || c.frameRate!==24 || c.width!==64 || c.height!==48 ||
               c.layer(1).source!==f || c.layer(1).name!==n) return 'SCENE';
            var e=c.layer(1).property('ADBE Effect Parade');
            if(!e || e.numProperties!==(applied?1:0)) return 'COUNT';
            if(applied && (e.property(1).matchName!==m || e.property(1).enabled!==true)) return 'EFFECT';
            return String(p.revision);
        })())JS", applied ? "scene-check" : "scene-before");
        Need(revision != "PROJECT", "project-changed");
        Need(revision != "ITEMS", "scene-items");
        Need(revision != "SCENE", "scene-shape");
        Need(revision != "COUNT", "effect-count");
        Need(revision != "EFFECT", "effect-match");
        return Revision(revision);
    }

    A_long CountInstalled() {
        A_long count = 0;
        Need(Now() < end, "deadline");
        Need(!effect->AEGP_GetNumInstalledEffects(&count), "installed-read");
        Need(count > 0 && count <= 8192, "installed-count");
        return count;
    }

    bool Matches(AEGP_InstalledEffectKey candidate) {
        A_char text[AEGP_MAX_EFFECT_MATCH_NAME_SIZE];
        std::memset(text, 0xff, sizeof(text));
        Need(Now() < end, "deadline");
        Need(!effect->AEGP_GetEffectMatchName(candidate, text), "match-read");
        const auto n = strnlen(text, sizeof(text));
        Need(n > 0 && n < sizeof(text), "match-length");
        return n + 1 == MatchBytes.size() && !std::memcmp(text, Match, n + 1);
    }

    // The same bounded installed-effect iteration as calibration 7666. Never
    // search the filesystem or register anything. Retain only the unique key.
    AEGP_InstalledEffectKey ResolveKey() {
        Need(owns && owns(context), "owner");
        Need(effect->AEGP_GetNextInstalledEffect, "next-api");
        const auto count = CountInstalled();
        std::set<AEGP_InstalledEffectKey> seen;
        AEGP_InstalledEffectKey cursor = AEGP_InstalledEffectKey_NONE, target = 0;
        for (A_long i = 0; i < count; ++i) {
            AEGP_InstalledEffectKey next = 0;
            Need(Now() < end, "deadline");
            Need(!effect->AEGP_GetNextInstalledEffect(cursor, &next), "next-read");
            Need(next > 0 && seen.insert(next).second, "invalid-key");
            cursor = next;
            if (Matches(cursor)) {
                Need(!target, "duplicate-match");
                target = cursor;
            }
        }
        AEGP_InstalledEffectKey tail = -1;
        Need(Now() < end, "deadline");
        Need(!effect->AEGP_GetNextInstalledEffect(cursor, &tail) &&
             tail == AEGP_InstalledEffectKey_NONE, "missing-end");
        Need(CountInstalled() == count, "installed-changed");
        Need(Now() < end, "deadline");
        Need(target > 0, "missing-match");
        return target;
    }

    void Apply() {
        Check();
        Need(layer && key > 0 && effect->AEGP_ApplyEffect, "apply-api");
        A_long count = -1;
        Need(!effect->AEGP_GetLayerNumEffects(layer, &count) && count == 0, "existing-effects");
        Need(Matches(key), "match-changed");
        Need(Now() < end, "deadline");
        AEGP_EffectRefH ref = nullptr;
        const auto error = effect->AEGP_ApplyEffect(id, layer, key, &ref);
        AEGP_InstalledEffectKey actual = 0;
        const bool valid = !error && ref && !effect->AEGP_GetInstalledKeyFromLayerEffect(ref, &actual);
        if (ref) Need(!effect->AEGP_DisposeEffect(ref), "dispose-effect");
        Need(!error, "apply-failed");
        Need(valid && actual == key, "apply-key");
        Check();
        Need(!effect->AEGP_GetLayerNumEffects(layer, &count) && count == 1, "applied-count");
    }

    std::uint64_t ExchangeWithEffect(Action action, const std::shared_ptr<Session>& session,
                                     const void* anchor) {
        Check();
        A_long count = 0;
        AEGP_EffectRefH ref = nullptr;
        Need(layer && key > 0 && Matches(key), "match-changed");
        Need(!effect->AEGP_GetLayerNumEffects(layer, &count) && count == 1, "effect-count");
        Exchange message;
        message.action = action;
        // RegisterView writes the count even when it refuses a cached image
        // with no registration callback. Separate that case from no delivery.
        message.registrations = UINT64_MAX;
#ifdef AEHL_MFR_READER_LEASE
        if (action == Action::Reserve || action == Action::Arm) {
            auto& held = Reader().lease;
            Need(held && held->Idle() && held->Check(), "reader-not-held");
            held->Watch(session);
        }
#endif
        message.agent_anchor = anchor;
        if (action != Action::Identify) message.session = session;
        AEGP_InstalledEffectKey actual = 0;
        const A_Time time{1, 24};
        const auto error = effect->AEGP_GetLayerEffectByIndex(id, layer, 0, &ref);
        const bool acquired = !error && ref;
        const bool valid = acquired && !effect->AEGP_GetInstalledKeyFromLayerEffect(ref, &actual) &&
                           actual == key;
        const bool called = valid && !effect->AEGP_EffectCallGeneric(id, ref, &time,
                                                                     PF_Cmd_COMPLETELY_GENERAL, &message);
        if (ref) Need(!effect->AEGP_DisposeEffect(ref), "dispose-effect");
        Need(acquired, "effect-reference");
        Need(valid, "effect-key");
        Need(message.registrations != UINT64_MAX, "generic-undelivered");
        Need(message.registrations > 0, "no-startup-registration");
        Need(called, "generic-call");
        Need(message.accepted, "effect-binding");
#ifdef AEHL_MFR_READER_LEASE
        Reader().Check(message);
#endif
        Need(message.registered_at && (!registered_at || registered_at == message.registered_at),
             "registration-changed");
#ifdef AEHL_MFR_RECOVERY
        if (action == Action::Cancel) {
            unbound = message.unbound;
            Need(unbound, "cancel-bound");
        }
#endif
        registered_at = message.registered_at;
        return message.registrations;
    }
};

struct FixtureState {
    A_long installed{};
    std::int64_t revision{};
    std::uint64_t registrations{};
};

inline FixtureState PrepareFixture(Host& host, const void* anchor, const char*& stage) {
    stage = "effect-key";
    const auto installed = host.CountInstalled();
    host.key = host.ResolveKey();
    Need(host.CountInstalled() == installed, "installed-changed");
    stage = "fixture";
    host.Fixture();
    stage = "scene-before";
    const auto initial = host.SceneRevision(false);
    stage = "apply";
    host.Apply();
    stage = "scene-check";
    const auto revision = host.SceneRevision();
    Need(revision >= initial, "project-revision");
    stage = "identity";
    const auto registrations = host.ExchangeWithEffect(Action::Identify, {}, anchor);
    return {installed, revision, registrations};
}

inline std::string Run(Host& host, const std::shared_ptr<const Files>& files, const void* anchor,
                       const char* request, std::uint64_t birth, const char*& stage,
                       const FixtureState& prepared, const std::string& recovery = {}) {
    const auto [installed, revision, registrations] = prepared;
    const auto session = std::make_shared<Session>(files);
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
        done = host.Script(program, "queue");
    }
    const auto queue_end = Now();
    // QueueControl returns this only after removing its own DONE job and
    // rechecking the entire one-layer scene. Never act on a replacement scene.
    const std::string prefix = "AEHL-MFR-DONE|";
    const std::string refusal = "AEHL-MFR-REFUSED|";
    if (done.rfind(refusal, 0) == 0) {
        const auto code = done.substr(refusal.size());
        for (const auto* phase : {"scope", "queue-add", "settings", "templates", "before-render",
                                  "render", "after-render", "remove", "after-remove"})
            for (const auto* reason : {"deadline", "project", "revision", "queue", "items", "fixture", "effect",
                                       "solid", "transform", "output-not-empty", "template-count", "template-name",
                                       "template-settings", "template-budget", "png-template-unavailable",
                                       "settings-readback", "output-changed", "not-done", "queue-changed",
                                       "script-exception"})
                if (code == std::string(phase) + "-" + reason) throw Refusal{code};
    }
    Need(done.rfind(prefix, 0) == 0, "queue-receipt");
    const auto after = Revision(done.substr(prefix.size()));
    Need(after >= revision, "project-revision");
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
        << ",\"registration_ns\":" << host.registered_at << recovery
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

#ifdef AEHL_MFR_RECOVERY
// Only value identities survive the idle boundary. Never reuse a host handle,
// an SDK suite, a weak pointer or a render slot from the cancelled attempt.
struct Ticket {
    FixtureState fixture;
    std::uintptr_t project{};
    AEGP_LayerIDVal layer{};
    AEGP_InstalledEffectKey key{};
    std::uint64_t registered_at{}, released_ns{}, birth{};
    char request[65]{};
};

inline AEGP_LayerIDVal SceneLayer(Host& host) {
    Suite<AEGP_ItemSuite9> items(host.project.basic, kAEGPItemSuite, kAEGPItemSuiteVersion9, host.project.clean);
    Suite<AEGP_LayerSuite9> layers(host.project.basic, kAEGPLayerSuite, kAEGPLayerSuiteVersion9, host.project.clean);
    Need(items->AEGP_GetFirstProjItem && items->AEGP_GetNextProjItem && items->AEGP_GetItemType &&
         host.comp->AEGP_GetCompFromItem && layers->AEGP_GetCompLayerByIndex && layers->AEGP_GetLayerID,
         "scene-api");
    // SceneRevision has already required exactly one owned composition.
    AEGP_ItemH item = nullptr;
    Need(!items->AEGP_GetFirstProjItem(host.owned, &item), "scene-items");
    for (unsigned n = 0; item && n < 4; ++n) {
        AEGP_ItemType type{};
        Need(!items->AEGP_GetItemType(item, &type), "scene-type");
        if (type == AEGP_ItemType_COMP) {
            AEGP_CompH comp = nullptr;
            AEGP_LayerH layer = nullptr;
            AEGP_LayerIDVal id = AEGP_LayerIDVal_NONE;
            Need(!host.comp->AEGP_GetCompFromItem(item, &comp) && comp &&
                 !layers->AEGP_GetCompLayerByIndex(comp, 0, &layer) && layer &&
                 !layers->AEGP_GetLayerID(layer, &id) && id > 0, "scene-layer");
            if (host.layer) {
                AEGP_LayerIDVal prior = AEGP_LayerIDVal_NONE;
                Need(!layers->AEGP_GetLayerID(host.layer, &prior) && prior == id, "layer-changed");
            }
            host.layer = layer;
            return id;
        }
        AEGP_ItemH next = nullptr;
        Need(!items->AEGP_GetNextProjItem(host.owned, item, &next), "scene-next");
        item = next;
    }
    throw Refusal{"scene-comp"};
}

inline std::string CancelFirst(Host& host, const std::shared_ptr<const Files>& files, const void* anchor,
                               const char* request, std::uint64_t birth, const char*& stage,
                               Ticket& ticket, CopyReference copy) {
    ticket.fixture = PrepareFixture(host, anchor, stage);
    stage = "reserve";
    ticket.layer = SceneLayer(host);
    ticket.project = reinterpret_cast<std::uintptr_t>(host.owned);
    ticket.key = host.key;
    ticket.registered_at = host.registered_at;
    ticket.birth = birth;
    std::memcpy(ticket.request, request, std::strlen(request) + 1);
    // Exactly the startup snapshot and this call's alias. The probe adds a
    // session and a short-lived reader. Neither may survive cancellation.
    const auto before = files.use_count();
    Need(before == 2 && host.project.clean, "owners-before");
    auto session = std::make_shared<Session>(files);
    std::weak_ptr<Session> witness = session;
    const auto bound = host.ExchangeWithEffect(Action::Reserve, session, anchor);
    Probe probe;
    try {
        stage = "probe";
        Need(bound == ticket.fixture.registrations, "registration-changed");
        probe = ProbeFailure(session, copy);
    } catch (...) {
        host.ExchangeWithEffect(Action::Cancel, session, anchor);
        throw;
    }
    stage = "cancel";
    const auto active = session->active.load();
    Need(!active && !session->open && !session->fault, "reader-still-active");
    Need(host.ExchangeWithEffect(Action::Cancel, session, anchor) == bound, "registration-changed");
    session.reset();
    const auto after = files.use_count();
    const bool expired = witness.expired();
    Need(expired && before == after, "retained-reader");
    witness.reset();
    ticket.released_ns = Now();
    Need(ticket.released_ns > probe.failure_ns && host.CountInstalled() == ticket.fixture.installed &&
         host.SceneRevision() == ticket.fixture.revision && SceneLayer(host) == ticket.layer &&
         host.ExchangeWithEffect(Action::Identify, {}, anchor) == bound, "scene-changed");
    std::ostringstream out;
    out << std::boolalpha << "{\"status\":\"CANCELLED\",\"attempt\":1,\"build\":\"" << Build
        << "\",\"request\":\"" << request << "\",\"pid\":" << getpid() << ",\"birth\":" << birth
        << ",\"key\":" << host.key << ",\"revision\":" << ticket.fixture.revision
        << ",\"layer_id\":" << ticket.layer << ",\"installed\":" << ticket.fixture.installed
        << ",\"registrations\":" << bound << ",\"registration_ns\":" << host.registered_at
        << ",\"seed\":" << probe.seed << ",\"copy_status\":" << probe.code
        << ",\"output_cleared\":" << probe.output_cleared << ",\"active_during\":" << probe.active
        << ",\"active_after\":" << active << ",\"owners_before\":" << before << ",\"owners_after\":" << after
        << ",\"expired\":" << expired << ",\"unbound\":" << host.unbound
        << ",\"read_start\":" << probe.read_start << ",\"failure_ns\":" << probe.failure_ns
        << ",\"released_ns\":" << ticket.released_ns << "}";
    return out.str();
}

inline std::string Resume(Host& host, const std::shared_ptr<const Files>& files, const void* anchor,
                          const char* request, std::uint64_t birth, const char*& stage, const Ticket& ticket) {
    stage = "resume";
#ifdef AEHL_MFR_READER_LEASE
    auto& reader = Reader();
    Need(reader.lease && reader.lease->Idle() && reader.lease->Check() && !reader.resumed, "reader-resume");
    reader.resumed = Now();
#endif
    Need(ticket.released_ns && ticket.birth == birth && !std::strcmp(request, ticket.request) &&
         files.use_count() == 2 && Now() - ticket.released_ns < 60000000000ULL, "expired-cancellation");
    host.Check();
    Need(reinterpret_cast<std::uintptr_t>(host.owned) == ticket.project &&
         host.SceneRevision() == ticket.fixture.revision && SceneLayer(host) == ticket.layer &&
         host.project.clean, "scene-changed");
    host.key = host.ResolveKey();
    host.registered_at = ticket.registered_at;
    Need(host.key == ticket.key && host.CountInstalled() == ticket.fixture.installed &&
         host.ExchangeWithEffect(Action::Identify, {}, anchor) == ticket.fixture.registrations,
         "registration-changed");
    std::ostringstream proof;
    proof << ",\"recovery\":{\"attempt\":2,\"layer_id\":" << ticket.layer
          << ",\"revision_before\":" << ticket.fixture.revision << ",\"released_ns\":" << ticket.released_ns << "}";
    return Run(host, files, anchor, request, birth, stage, ticket.fixture, proof.str());
}
#endif
} // namespace mfr
