#include "../experiments/addressed_agent/MfrAgent.hpp"
#include <cassert>
#include <cstring>
#include <iostream>
#include <string_view>
#include <type_traits>

namespace {
struct Model {
    AEGP_ProjBitDepth depth = AEGP_ProjBitDepth_8;
    const char* initial = "BLANK";
    bool sdk_dirty = false, ocio = false, depth_error = false, setter_error = false;
    bool keep_depth = false, change_project = false, different_revision = false;
    bool foreign_after_set = false, color = false, emit = false, keep_color = false;
    int checks = 0, writes = 0, colors = 0, creates = 0, releases = 0;
} model;

AEGP_ProjectH Project(bool foreign = false) {
    static std::remove_pointer_t<AEGP_ProjectH> owned{}, replacement{};
    return foreign ? &replacement : &owned;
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
    suite.AEGP_GetLayerNumEffects = [](AEGP_LayerH, A_long*) -> A_Err {assert(false); return 1;};
    suite.AEGP_GetLayerEffectByIndex = [](AEGP_PluginID, AEGP_LayerH, AEGP_EffectIndex,
                                       AEGP_EffectRefH*) -> A_Err {assert(false); return 1;};
    suite.AEGP_GetInstalledKeyFromLayerEffect = [](AEGP_EffectRefH, AEGP_InstalledEffectKey*) -> A_Err {
        assert(false); return 1;
    };
    suite.AEGP_GetEffectMatchName = [](AEGP_InstalledEffectKey, A_char*) -> A_Err {assert(false); return 1;};
    suite.AEGP_GetNumInstalledEffects = [](A_long*) -> A_Err {assert(false); return 1;};
    suite.AEGP_EffectCallGeneric = [](AEGP_PluginID, AEGP_EffectRefH, const A_Time*, PF_Cmd,
                                    void*) -> A_Err {assert(false); return 1;};
    suite.AEGP_DisposeEffect = [](AEGP_EffectRefH) -> A_Err {assert(false); return 1;};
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
        else return 1;
        return 0;
    };
    basic.ReleaseSuite = [](const char*, int32) -> SPErr {++model.releases; return 0;};
    return basic;
}

bool Execute(const void*, const char* script, char* answer, std::size_t size) {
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

void Run() {
    auto basic = Basic();
    bool clean = true;
    try {
        mfr::Host host(&basic, 1, nullptr, Execute, clean);
        host.Fixture();
        assert(false);
    } catch (const mfr::Refusal&) {}
    assert(clean && model.releases == 4);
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
}
