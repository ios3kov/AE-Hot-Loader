#pragma once
#include "SlotMotion.hpp"

// The isolated single-slot check must never activate another exporter.
// Keep the proven scene and its pre/post-render guards byte-for-byte intact.
namespace generic_motion {
inline std::string SelectGlowPng(std::string script) {
    const std::string begin = "phase='templates';om=q.outputModule(1);";
    const std::string end = "inventoryComplete=true;";
    const std::string fields = "'inventory_complete=YES";
    const auto unique = [&script](const std::string& part) {
        const auto at = script.find(part);
        if (at == script.npos || script.find(part, at + part.size()) != script.npos)
            throw std::logic_error("ambiguous glow template site");
        return at;
    };
    const auto first = unique(begin), last = unique(end), receipt = unique(fields);
    if (!(first < last && last < receipt)) throw std::logic_error("invalid glow template order");
    script.insert(receipt, R"JS('inventory_scope=PINNED_PNG\ntemplate_names='+templateNames+'\n'+
            )JS");
    script.replace(first, last - first, R"JS(phase='templates';
        var names=q.outputModule(1).templates.slice(0),seen={},templateNames='',targetName='_HIDDEN X-Factor 8';
        if(!names.length || names.length>64) return fail('template-count');
        for(var j=0;j<names.length;j++) {
            var name=names[j];
            if(typeof name!=='string' || !name.length || name.length>128 || seen['$'+name])
                return fail('template-name');
            seen['$'+name]=true;
            templateNames+=encodeURIComponent(name)+';';
            if(templateNames.length>1800) return fail('template-budget');
        }
        if(!seen['$'+targetName]) return fail('png-template-unavailable');
        reason=guard(true);if(reason) return fail(reason);
        phase='png-probe';
        q.outputModule(1).applyTemplate(targetName);
        q.outputModule(1).postRenderAction=PostRenderAction.NONE;
        reason=guard(true);if(reason) return fail(reason);
        var probe=q.outputModule(1).getSettings(GetSettingsFormat.STRING);
        if(!probe || probe.Format!=='PNG Sequence' || probe.Channels!=='RGB + Alpha')
            return fail('png-template-settings');
        selected=targetName;selectedChannels=probe.Channels;
        inventory=encodeURIComponent(selected)+':'+encodeURIComponent(probe.Format)+':'+
            encodeURIComponent(selectedChannels)+';';
        )JS");
    return script;
}

inline std::string IsolatedGlow(const std::string& fixture, const std::string& control,
                                std::uint64_t deadline, std::int64_t revision, const std::string& state,
                                const std::string& version, const std::string& sha256,
                                const std::string& expected_ids, const std::string& effect_match,
                                int parameter_count) {
    return SelectGlowPng(Glow(fixture, control, deadline, revision, state, version, sha256,
                              expected_ids, effect_match, parameter_count));
}
} // namespace generic_motion
