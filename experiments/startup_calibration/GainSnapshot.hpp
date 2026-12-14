#pragma once
#include "QueueControl.hpp"
#include <string_view>

// Read only the already-verified sample fixture. Persist decimal project object
// identifiers, never SDK handles, across the explicit new/open boundary.
namespace gain_snapshot {
// ExtendScript groups nested ?: from the left, selecting frame 2 for REOPEN.
// Keep the native reference script unchanged. Require a unique whole declaration
// prefix, including a newline that startup_queue::Quote forbids in all inputs.
inline std::string QueueScript(std::string program) {
    constexpr std::string_view selector = "\n    var frame=step===4?3:step>=2?2:1,";
    const auto start = program.find(selector);
    if (start == program.npos || program.find(selector, start + 1) != program.npos)
        throw std::invalid_argument("unexpected queue frame selector");
    program.replace(start, selector.size(), "\n    var frame=[0,1,2,2,3][step],");
    return program;
}

inline std::string Script(const std::string& fixture, const std::string& match,
                          const std::string& saved_project) {
    return std::string("(function () {var n=") + startup_queue::Quote(fixture) +
        ",m=" + startup_queue::Quote(match) + ",saved=" + startup_queue::Quote(saved_project) + R"JS(;
    var p=app.project, c=null, f=null, folders=0;
    if (!p || (saved ? (!p.file || p.file.fsName!==new File(saved).fsName) : p.file!==null))
        return 'REFUSED:project-changed';
    if (p.renderQueue.numItems!==0 || p.renderQueue.rendering!==false) return 'REFUSED:queue';
    if (p.bitsPerChannel!==8 || (p.workingSpace!=='' && p.workingSpace!=='None') ||
        p.linearBlending!==false || p.linearizeWorkingSpace!==false || p.numItems>3) return 'REFUSED:snapshot';
    for (var i=1;i<=p.numItems;i++) {
        var x=p.item(i);
        if (x instanceof CompItem && x.name===n && !c && x.width===64 && x.height===48 &&
            x.frameRate===24 && x.duration===1 && x.pixelAspect===1 && x.numLayers===1) c=x;
        else if (x instanceof FootageItem && x.name===n && !f && x.width===64 && x.height===48) f=x;
        else if (x instanceof FolderItem && x.parentFolder===p.rootFolder && x.numItems===1 &&
            x.item(1) instanceof FootageItem && x.item(1).name===n) folders++;
        else return 'REFUSED:objects';
    }
    if (!c || !f || folders>1) return 'REFUSED:objects';
    var l=c.layer(1), effects=l.property('ADBE Effect Parade');
    if (l.source!==f || l.name!==n || l.enabled!==true || effects.numProperties!==1 ||
        effects.property(1).matchName!==m || effects.property(1).enabled!==true) return 'REFUSED:objects';
    var g=effects.property(1).property(1);
)JS"
#ifdef AEHL_SIMPLEST_BRIDGE
    R"JS(    if (!g || g.name!=='Opacity' || g.propertyValueType!==PropertyValueType.OneD ||
        g.numKeys!==0 || g.expressionEnabled || g.value!==60) return 'REFUSED:opacity';
    var t=l.property('ADBE Transform Group'), pos=t.property('ADBE Position'), rgb=f.mainSource.color;
    function pair(key,x,y) {var v=t.property(key).value;return v[0]===x && v[1]===y;}
    if (!pos || pos.numKeys!==0 || pos.expressionEnabled || pos.dimensionsSeparated ||
        !pair('ADBE Position',48,24) || !pair('ADBE Anchor Point',32,24) || !pair('ADBE Scale',100,100) ||
        t.property('ADBE Rotate Z').value!==0 || t.property('ADBE Opacity').value!==100 ||
        c.resolutionFactor[0]!==1 || c.resolutionFactor[1]!==1) return 'REFUSED:transform';
    if (!rgb || rgb.length!==3 || rgb[0]!==0 || rgb[1]!==0 || rgb[2]!==0) return 'REFUSED:solid';
)JS"
#else
    R"JS(    if (!g || g.propertyValueType!==PropertyValueType.OneD || g.numKeys!==0 ||
        g.expressionEnabled || g.value!==60) return 'REFUSED:gain';
)JS"
#endif
    R"JS(    function valid(id) {return typeof id==='number' && id>0 && id<=2147483647 && Math.floor(id)===id;}
    var a=c.id, b=f.id, d=l.id, revision=p.revision;
    if (!valid(a) || !valid(b) || !valid(d) || a===b) return 'REFUSED:objects';
    if (app.project!==p) return 'REFUSED:project-changed';
    return 'AEHL-CAL-OWNED-1\n'+revision+'\n'+a+'/'+b+'/'+d+'\n';
})())JS";
}

struct Snapshot { std::string revision, ids; };
inline Snapshot Parse(const std::string& text, const std::string& expected_ids = {}) {
    constexpr std::string_view header = "AEHL-CAL-OWNED-1\n";
    auto number = [](std::string_view value, std::string_view limit) {
        return !value.empty() && value.front() != '0' &&
               value.find_first_not_of("0123456789") == value.npos &&
               (value.size() < limit.size() || (value.size() == limit.size() && value <= limit));
    };
    if (text.compare(0, header.size(), header) != 0 || text.back() != '\n')
        throw std::invalid_argument("snapshot");
    const auto end = text.find('\n', header.size());
    if (end == text.size()-1 || !number(std::string_view(text).substr(header.size(), end-header.size()), "9007199254740991"))
        throw std::invalid_argument("revision");
    Snapshot result{text.substr(header.size(), end-header.size()), text.substr(end+1, text.size()-end-2)};
    std::string_view ids(result.ids);
    auto a = ids.find('/'), b = ids.rfind('/');
    if (a == b || !number(ids.substr(0,a), "2147483647") || !number(ids.substr(a+1,b-a-1), "2147483647") ||
        !number(ids.substr(b+1), "2147483647") || ids.substr(0,a) == ids.substr(a+1,b-a-1) ||
        (!expected_ids.empty() && result.ids != expected_ids))
        throw std::invalid_argument("objects");
    return result;
}
} // namespace gain_snapshot
