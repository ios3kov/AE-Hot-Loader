#include "../experiments/addressed_agent/MfrScript.hpp"
#include <cassert>
#include <cstring>
#include <string_view>
#include <type_traits>
#include <vector>

namespace {
struct MockHandle {
    std::vector<char> bytes;
    bool fail_size = false, fail_lock = false, null_data = false, fail_unlock = false, fail_free = false;
    int sizes = 0, locks = 0, unlocks = 0, frees = 0;
    std::remove_pointer_t<AEGP_MemHandle> slot{};
};

struct Model {
    MockHandle result{{'O','K',0}}, error{{0}};
    bool missing = false, no_error = false, alias = false, disabled = false, query_error = false;
    bool execution_error = false, utility_acquire = false, memory_acquire = false;
    bool memory_release = false, utility_release = false;
    int executions = 0, released_utility = 0, released_memory = 0;
} model;

MockHandle& State(AEGP_MemHandle handle) {
    if (handle == &model.result.slot) return model.result;
    assert(handle == &model.error.slot);
    return model.error;
}

const AEGP_UtilitySuite6 utility = []{
    AEGP_UtilitySuite6 suite{};
    suite.AEGP_IsScriptingAvailable = [](A_Boolean* available) -> A_Err {
        *available = !model.disabled;
        return model.query_error;
    };
    suite.AEGP_ExecuteScript = [](AEGP_PluginID id, const A_char* script,
                                 A_Boolean platform, AEGP_MemHandle* result, AEGP_MemHandle* error) -> A_Err {
        assert(id == 19 && std::strcmp(script,"probe") == 0 && !platform);
        ++model.executions;
        *result = model.missing ? nullptr : &model.result.slot;
        *error = model.no_error ? nullptr : model.alias ? *result : &model.error.slot;
        return model.execution_error;
    };
    return suite;
}();

const AEGP_MemorySuite1 memory = []{
    AEGP_MemorySuite1 suite{};
    suite.AEGP_GetMemHandleSize = [](AEGP_MemHandle h, AEGP_MemSize* size) -> A_Err {
        auto& state = State(h);
        ++state.sizes;
        *size = state.bytes.size();
        return state.fail_size;
    };
    suite.AEGP_LockMemHandle = [](AEGP_MemHandle h, void** data) -> A_Err {
        auto& state = State(h);
        ++state.locks;
        *data = state.null_data ? nullptr : state.bytes.data();
        return state.fail_lock;
    };
    suite.AEGP_UnlockMemHandle = [](AEGP_MemHandle h) -> A_Err {
        auto& state = State(h);
        ++state.unlocks;
        return state.fail_unlock;
    };
    suite.AEGP_FreeMemHandle = [](AEGP_MemHandle h) -> A_Err {
        auto& state = State(h);
        ++state.frees;
        return state.fail_free;
    };
    return suite;
}();

SPBasicSuite Basic() {
    SPBasicSuite basic{};
    basic.AcquireSuite = [](const char* name, int32 version, const void** suite) -> SPErr {
        if (!std::strcmp(name,kAEGPUtilitySuite) && version == kAEGPUtilitySuiteVersion6) {
            if (model.utility_acquire) return 1;
            *suite = &utility;
        } else if (!std::strcmp(name,kAEGPMemorySuite) && version == kAEGPMemorySuiteVersion1) {
            if (model.memory_acquire) return 1;
            *suite = &memory;
        } else return 1;
        return 0;
    };
    basic.ReleaseSuite = [](const char* name, int32 version) -> SPErr {
        if (!std::strcmp(name,kAEGPUtilitySuite) && version == kAEGPUtilitySuiteVersion6) {
            assert(model.memory_acquire || model.released_memory == 1);
            ++model.released_utility;
            return model.utility_release;
        }
        assert(!std::strcmp(name,kAEGPMemorySuite) && version == kAEGPMemorySuiteVersion1);
        ++model.released_memory;
        return model.memory_release;
    };
    return basic;
}

void Check(std::string_view error = {}) {
    auto basic = Basic();
    try {
        const auto text = mfr::ExecuteScript(&basic,19,"probe");
        assert(error.empty() && text == "OK");
    } catch (const mfr::Refusal& refusal) {
        assert(!error.empty() && refusal.reason == error);
    }
    assert(model.result.frees == (model.executions && !model.missing));
    assert(model.error.frees == (model.executions && !model.no_error && !model.alias));
    for (auto* handle : {&model.result,&model.error})
        assert(handle->unlocks == (handle->locks && !handle->fail_lock));
    assert(model.released_utility == !model.utility_acquire);
    assert(model.released_memory == (!model.utility_acquire && !model.memory_acquire));
}
}

int main() {
    for (const std::string& invalid : {std::string{}, std::string("a\0b",3), std::string(32769,'x')}) {
        auto basic = Basic();
        try {
            mfr::ExecuteScript(&basic,19,invalid);
            assert(false);
        } catch (const mfr::Refusal& refusal) {assert(refusal.reason == "script-api");}
        assert(!model.executions && !model.released_utility && !model.released_memory);
    }
    for (auto size : {64,2048,4096}) {
        model = {};
        model.result.bytes.resize(size, 'x');
        model.error.bytes.resize(size, 'x');
        Check();
    }
    model = {}; model.no_error = true; Check();
    model = {}; model.utility_acquire = true; Check("utility-acquire");
    model = {}; model.memory_acquire = true; Check("memory-acquire");
    model = {}; model.disabled = true; Check("scripting-disabled");
    model = {}; model.query_error = true; Check("scripting-query");
    model = {}; model.execution_error = true; Check("execute-failed");
    assert(!model.result.sizes && !model.error.sizes);
    model = {}; model.missing = true; Check("missing-result");
    model = {}; model.alias = true; Check("alias-handles");
    model = {}; model.error.bytes = {'s','e','c','r','e','t',0}; Check("script-error");
    for (const bool error : {false,true}) {
        const std::string prefix = error ? "error-" : "result-";
        const auto h = [&]() -> MockHandle& {return error ? model.error : model.result;};
        model = {}; h().fail_size = true; Check(prefix+"size-read");
        model = {}; h().bytes.clear(); Check(prefix+"size");
        model = {}; h().bytes.resize(4097); Check(prefix+"size"); assert(!h().locks);
        model = {}; h().fail_lock = true; Check(prefix+"lock");
        model = {}; h().null_data = true; Check(prefix+"data");
        model = {}; h().bytes = {'x'}; Check(prefix+"unterminated");
        model = {}; h().fail_unlock = true; Check(prefix+"unlock");
        model = {}; h().fail_free = true; Check(prefix+"free");
    }
    model = {}; model.memory_release = true; Check("memory-release");
    model = {}; model.utility_release = true; Check("utility-release");
    model = {}; model.execution_error = model.result.fail_free = model.memory_release = true;
    Check("execute-failed");
}
