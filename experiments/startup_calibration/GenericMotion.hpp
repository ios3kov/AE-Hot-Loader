#pragma once
#include "MotionScene.hpp"

// Instrument the universal slot and new scene probes. Keep the
// native reference script unchanged. Never emit filenames, messages or stacks.
namespace generic_motion {
inline std::string DiagnoseRender(std::string script) {
    const std::string target = "phase='render';p.renderQueue.render();";
    const auto at = script.find(target);
    if (at == std::string::npos || script.find(target, at + target.size()) != std::string::npos)
        throw std::logic_error("ambiguous motion render site");
    script.replace(at, target.size(), R"JS(phase='render';
        try {
            p.renderQueue.render();
        } catch (err) {
            var errNumber='NA',errLine='NA',errName='NA',errReason='UNKNOWN',aeCode='NA';
            try {
                var num=err.number;
                if(typeof num==='number' && num===Math.floor(num) && num>=-2147483648 && num<=2147483647)
                    errNumber=String(num);
            } catch (ignoredNumber) {}
            try {
                var line=err.line;
                if(line===undefined) line=err.lineNumber;
                if(typeof line==='number' && line===Math.floor(line) && line>0 && line<=9999999)
                    errLine=String(line);
            } catch (ignoredLine) {}
            try {
                var kind=err.name;
                if(kind==='Error' || kind==='TypeError' || kind==='RangeError' ||
                   kind==='ReferenceError' || kind==='SyntaxError') errName=kind;
            } catch (ignoredKind) {}
            try {
                var detail=err.message;
                if(typeof detail==='string' && detail.length<=4096) {
                    var code=/\(\s*([0-9]{1,5})\s*::\s*([0-9]{1,5})\s*\)\s*$/.exec(detail);
                    if(code) aeCode=code[1]+'::'+code[2];
                    if(/cancel(l)?ed|aborted/i.test(detail)) errReason='CANCELLED';
                    else if(/out of memory|not enough memory/i.test(detail)) errReason='MEMORY';
                    else if(/output module|output file|disk full/i.test(detail)) errReason='OUTPUT';
                    else if(/render settings/i.test(detail)) errReason='SETTINGS';
                    else if(/render/i.test(detail)) errReason='RENDER';
                }
            } catch (ignoredMessage) {}
            return fail('queue-render-exception')+'error_number='+errNumber+'\nerror_line='+errLine+
                '\nerror_name='+errName+'\nerror_reason='+errReason+'\nerror_ae_code='+aeCode+'\n';
        })JS");
    return script;
}

inline std::string Script(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids, const std::string& effect_match,
                          int parameter_count) {
    return DiagnoseRender(motion_scene::Script(fixture, control, deadline, revision, state, version,
                                               sha256, expected_ids, effect_match, parameter_count));
}
} // namespace generic_motion
