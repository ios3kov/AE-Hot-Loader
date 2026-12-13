#include "../experiments/addressed_agent/MfrAgent.hpp"
#include <array>
#include <cassert>
#include <cstring>
#include <iostream>
#include <string_view>
#include <type_traits>

namespace {
enum class Registry { Valid, Missing, Duplicate, Cycle, UnwrittenEnd, ChangingCount, Oversize };

struct Model {
    AEGP_ProjBitDepth depth = AEGP_ProjBitDepth_8;
    const char* initial = "BLANK";
    bool sdk_dirty = false, ocio = false, depth_error = false, setter_error = false;
    bool keep_depth = false, change_project = false, different_revision = false;
    bool foreign_after_set = false, color = false, emit = false, keep_color = false;
    bool owns = true, script_error = false;
    int checks = 0, writes = 0, colors = 0, creates = 0, releases = 0, frees = 0, scripts = 0;
    Registry registry = Registry::Valid;
    int counts = 0, applies = 0, disposes = 0;
    bool wrong_key = false, apply_error = false, no_ref = false, already_applied = false;
} model;

AEGP_ProjectH Project(bool foreign = false) {
    static std::remove_pointer_t<AEGP_ProjectH> owned{}, replacement{};
    return foreign ? &replacement : &owned;
}

AEGP_LayerH Layer() {
    static std::remove_pointer_t<AEGP_LayerH> layer{};
    return &layer;
}

AEGP_EffectRefH EffectRef() {
    static std::remove_pointer_t<AEGP_EffectRefH> effect{};
    return &effect;
}

const AEGP_ProjSuite6 project = [] {
    AEGP_ProjSuite6 suite{};
    suite.AEGP_GetNumProjects = [](A_long* n) -> A_Err {*n = 1; return 0;};
    suite.AEGP_GetProjectByIndex = [](A_long, AEGP_ProjectH* p) -> A_Err {
        *p = Project(model.change_project && model.checks == 2); return 0;
    };
    suite.AEGP_ProjectIsDirty = [](AEGP_ProjectH, A_Boolean* dirty) -> A_Err {
        *dirty = model.sdk_dirty || model.writes || model.colors; return 0;
    };
    suite.AEGP_GetProjectBitDepth = [](AEGP_ProjectH, AEGP_ProjBitDepth* depth) -> A_Err {
        *depth = model.depth; return model.depth_error;
    };
    suite.AEGP_SetProjectBitDepth = [](AEGP_ProjectH p, AEGP_ProjBitDepth depth) -> A_Err {
        assert(p == Project() && depth == AEGP_ProjBitDepth_8 && model.checks >= 2);
        assert(!model.sdk_dirty && !model.ocio && model.writes++ == 0);
        if (!model.keep_depth && !model.setter_error) model.depth = depth;
        return model.setter_error;
    };
    suite.AEGP_GetProjectRootFolder = [](AEGP_ProjectH p, AEGP_ItemH* item) -> A_Err {
        static std::remove_pointer_t<AEGP_ItemH> root{};
        assert(p == Project());
        *item = &root; return 0;
    };
    return suite;
}();

const AEGP_CompSuite12 comp = [] {
    AEGP_CompSuite12 suite{};
    suite.AEGP_CreateComp = [](AEGP_ItemH, const A_UTF16Char*, A_long width, A_long height,
                               const A_Ratio* aspect, const A_Time* duration, const A_Ratio* fps,
                               AEGP_CompH*) -> A_Err {
        assert(width == 64 && height == 48 && aspect->num == 1 && aspect->den == 1);
        assert(duration->value == 1 && duration->scale == 1 && fps->num == 24 && fps->den == 1);
        assert(model.depth == AEGP_ProjBitDepth_8 && !model.ocio && !model.color);
        ++model.creates;
        return 1; // Stop at the first composition change. The rest is tested separately.
    };
    suite.AEGP_CreateSolidInComp = [](const A_UTF16Char*, A_long, A_long, const AEGP_ColorVal*,
                                     AEGP_CompH, const A_Time*, AEGP_LayerH*) -> A_Err {
        assert(false); return 1;
    };
    return suite;
}();

const AEGP_ColorSettingsSuite6 color = [] {
    AEGP_ColorSettingsSuite6 suite{};
    suite.AEGP_IsOCIOColorManagementUsed = [](AEGP_PluginID, A_Boolean* ocio) -> A_Err {
        *ocio = model.ocio; return 0;
    };
    return suite;
}();

const AEGP_EffectSuite5 effect = [] {
    AEGP_EffectSuite5 suite{};
    suite.AEGP_GetLayerNumEffects = [](AEGP_LayerH layer, A_long* size) -> A_Err {
        assert(layer == Layer());
        *size = model.applies || model.already_applied ? 1 : 0;
        return 0;
    };
    suite.AEGP_ApplyEffect = [](AEGP_PluginID, AEGP_LayerH layer, AEGP_InstalledEffectKey key,
                               AEGP_EffectRefH* ref) -> A_Err {
        assert(layer == Layer() && key == 12 && !model.already_applied);
        ++model.applies;
        *ref = model.no_ref ? nullptr : EffectRef();
        return model.apply_error;
    };
    suite.AEGP_GetLayerEffectByIndex = [](AEGP_PluginID, AEGP_LayerH layer, AEGP_EffectIndex index,
                                       AEGP_EffectRefH* ref) -> A_Err {
        assert(layer == Layer() && index == 0);
        *ref = EffectRef();
        return 0;
    };
    suite.AEGP_GetInstalledKeyFromLayerEffect = [](AEGP_EffectRefH ref, AEGP_InstalledEffectKey* key) -> A_Err {
        assert(ref == EffectRef());
        *key = model.wrong_key ? 11 : 12;
        return 0;
    };
    suite.AEGP_GetEffectMatchName = [](AEGP_InstalledEffectKey key, A_char* match) -> A_Err {
        assert(key == 11 || key == 12);
        const bool selected = (key == 12 && model.registry != Registry::Missing) ||
                              (key == 11 && model.registry == Registry::Duplicate);
        std::strcpy(match, selected ? mfr::Match : "another.effect");
        return 0;
    };
    suite.AEGP_GetNumInstalledEffects = [](A_long* count) -> A_Err {
        ++model.counts;
        *count = model.registry == Registry::Oversize ? 8193 :
            model.registry == Registry::ChangingCount && model.counts > 1 ? 3 : 2;
        return 0;
    };
    suite.AEGP_GetNextInstalledEffect = [](AEGP_InstalledEffectKey key, AEGP_InstalledEffectKey* next) -> A_Err {
        assert(key == 0 || key == 11 || key == 12);
        if (key == 0) *next = 11;
        if (key == 11) *next = model.registry == Registry::Cycle ? 11 : 12;
        if (key == 12 && model.registry != Registry::UnwrittenEnd) *next = 0;
        return 0;
    };
    suite.AEGP_EffectCallGeneric = [](AEGP_PluginID, AEGP_EffectRefH, const A_Time*, PF_Cmd,
                                    void*) -> A_Err {assert(false); return 1;};
    suite.AEGP_DisposeEffect = [](AEGP_EffectRefH ref) -> A_Err {
        assert(ref == EffectRef());
        ++model.disposes;
        return 0;
    };
    return suite;
}();

bool MakeAnswer(const char* script, char* answer, std::size_t size) {
    const std::string_view text(script);
    std::string result;
    if (text == startup_color::script) {
        assert(model.depth == AEGP_ProjBitDepth_8 && model.checks >= 2);
        ++model.colors;
        if (!model.keep_color) model.color = false;
        result = "AEHL-CAL-COLOR-1\n";
    } else {
        ++model.checks;
        if (model.emit) {std::cout << text; return false;}
        result = model.initial;
        if (result == "BLANK") {
            if (model.foreign_after_set && model.writes) result = "PROJECT";
            else result = model.color ? "COLOR" : "BLANK";
            if (text.find("p.revision") != text.npos && result != "PROJECT")
                result += model.different_revision && model.checks == 2 ? "|8" : "|7";
        }
    }
    assert(result.size() < size);
    std::memcpy(answer, result.c_str(), result.size() + 1);
    return true;
}

std::array<char, 2048> script_result;
std::remove_pointer_t<AEGP_MemHandle> result_handle{};
const AEGP_UtilitySuite6 utility = [] {
    AEGP_UtilitySuite6 suite{};
    suite.AEGP_IsScriptingAvailable = [](A_Boolean* available) -> A_Err {*available = TRUE; return 0;};
    suite.AEGP_ExecuteScript = [](AEGP_PluginID, const A_char* script, A_Boolean encoding,
                                 AEGP_MemHandle* result, AEGP_MemHandle*) -> A_Err {
        assert(!encoding);
        ++model.scripts;
        script_result.fill('x');
        *result = &result_handle;
        if (model.script_error) return 1;
        return !MakeAnswer(script, script_result.data(), script_result.size());
    };
    return suite;
}();
const AEGP_MemorySuite1 memory = [] {
    AEGP_MemorySuite1 suite{};
    suite.AEGP_GetMemHandleSize = [](AEGP_MemHandle h, AEGP_MemSize* size) -> A_Err {
        assert(h == &result_handle); *size = script_result.size(); return 0;
    };
    suite.AEGP_LockMemHandle = [](AEGP_MemHandle h, void** data) -> A_Err {
        assert(h == &result_handle); *data = script_result.data(); return 0;
    };
    suite.AEGP_UnlockMemHandle = [](AEGP_MemHandle h) -> A_Err {assert(h == &result_handle); return 0;};
    suite.AEGP_FreeMemHandle = [](AEGP_MemHandle h) -> A_Err {assert(h == &result_handle); ++model.frees; return 0;};
    return suite;
}();

SPBasicSuite Basic() {
    SPBasicSuite basic{};
    basic.AcquireSuite = [](const char* name, int32 version, const void** suite) -> SPErr {
        if (!std::strcmp(name, kAEGPProjSuite) && version == kAEGPProjSuiteVersion6) *suite = &project;
        else if (!std::strcmp(name, kAEGPCompSuite) && version == kAEGPCompSuiteVersion12) *suite = &comp;
        else if (!std::strcmp(name, kAEGPEffectSuite) && version == kAEGPEffectSuiteVersion5) *suite = &effect;
        else if (!std::strcmp(name, kAEGPColorSettingsSuite) && version == kAEGPColorSettingsSuiteVersion6)
            *suite = &color;
        else if (!std::strcmp(name, kAEGPUtilitySuite) && version == kAEGPUtilitySuiteVersion6) *suite = &utility;
        else if (!std::strcmp(name, kAEGPMemorySuite) && version == kAEGPMemorySuiteVersion1) *suite = &memory;
        else return 1;
        return 0;
    };
    basic.ReleaseSuite = [](const char*, int32) -> SPErr {++model.releases; return 0;};
    return basic;
}

void Run(const char* reason = nullptr, const char* stage = nullptr) {
    auto basic = Basic();
    bool clean = true;
    try {
        mfr::Host host(&basic, 1, nullptr, [](const void*) {return model.owns;}, clean);
        host.Fixture();
        assert(false);
    } catch (const mfr::Refusal& refusal) {
        if (reason) assert(refusal.reason == reason);
        if (stage) assert(refusal.stage && std::strcmp(refusal.stage, stage) == 0);
    }
    assert(clean && model.frees == model.scripts && model.releases == 4 + 2 * model.scripts);
}

void Discovery() {
    for (auto mode : {Registry::Valid, Registry::Missing, Registry::Duplicate, Registry::Cycle,
                      Registry::UnwrittenEnd, Registry::ChangingCount, Registry::Oversize}) {
        model = {};
        model.registry = mode;
        auto basic = Basic();
        bool clean = true;
        try {
            mfr::Host host(&basic, 1, nullptr, [](const void*) {return model.owns;}, clean);
            assert(host.ResolveKey() == 12 && mode == Registry::Valid);
        } catch (const mfr::Refusal&) {assert(mode != Registry::Valid);}
        assert(clean && model.releases == 4 && !model.writes && !model.colors && !model.creates);
    }
}

void Application() {
    for (const auto* mode : {"valid","wrong-key","sdk-error","no-ref","existing"}) {
        model = {};
        const std::string_view kind(mode);
        model.wrong_key = kind == "wrong-key";
        model.apply_error = kind == "sdk-error";
        model.no_ref = kind == "no-ref";
        model.already_applied = kind == "existing";
        auto basic = Basic();
        bool clean = true;
        try {
            mfr::Host host(&basic, 1, nullptr, [](const void*) {return model.owns;}, clean);
            host.key = host.ResolveKey();
            host.layer = Layer();
            host.Apply();
            assert(kind == "valid");
        } catch (const mfr::Refusal&) {assert(kind != "valid");}
        assert(clean && model.releases == 4 && !model.writes && !model.scripts);
        assert(model.applies == !model.already_applied);
        assert(model.disposes == (!model.already_applied && !model.no_ref));
    }
}
}

int main(int argc, char**) {
    if (argc > 1) {
        model.emit = true;
        Run();
        assert(model.checks == 1);
        return 0;
    }
    model.depth = AEGP_ProjBitDepth_16;
    Run();
    assert(model.writes == 1 && model.creates == 1);
    model = {};
    model.depth = AEGP_ProjBitDepth_32;
    model.color = true;
    Run();
    assert(model.writes == 1 && model.colors == 1 && model.creates == 1);
    for (auto mode : {"dirty", "ocio", "sdk-depth-error", "foreign-project", "change-project", "revision"}) {
        model = {};
        model.depth = AEGP_ProjBitDepth_16;
        model.sdk_dirty = std::string_view(mode) == "dirty";
        model.ocio = std::string_view(mode) == "ocio";
        model.depth_error = std::string_view(mode) == "sdk-depth-error";
        model.change_project = std::string_view(mode) == "change-project";
        model.different_revision = std::string_view(mode) == "revision";
        if (std::string_view(mode) == "foreign-project") model.initial = "PROJECT";
        Run();
        assert(!model.writes && !model.colors && !model.creates);
    }
    for (auto mode : {"setter-error", "wrong-readback", "foreign-after-set"}) {
        model = {};
        model.depth = AEGP_ProjBitDepth_16;
        model.setter_error = std::string_view(mode) == "setter-error";
        model.keep_depth = std::string_view(mode) == "wrong-readback";
        model.foreign_after_set = std::string_view(mode) == "foreign-after-set";
        Run();
        assert(model.writes == 1 && !model.colors && !model.creates);
    }
    model = {};
    Run();
    assert(!model.writes && !model.colors && model.creates == 1);
    model = {};
    model.depth = AEGP_ProjBitDepth_NUM_VALID_DEPTHS;
    Run();
    assert(!model.writes && !model.colors && !model.creates);
    model = {};
    model.color = model.keep_color = true;
    Run();
    assert(!model.writes && model.colors == 1 && !model.creates);
    model = {};
    model.owns = false;
    Run();
    assert(!model.scripts && !model.writes && !model.creates);
    model = {};
    model.script_error = true;
    Run("execute-failed", "blank-initial");
    assert(model.scripts == 1 && !model.writes && !model.creates);
    Discovery();
    Application();
}
