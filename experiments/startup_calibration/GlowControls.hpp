#pragma once
#include "SceneControls.hpp"

namespace glow_controls {
// Display names from https://borisfx.com/documentation/sapphire/ae/glow/
// Read the actual parameter match names. A bridge can have its own namespace.
inline std::string Script() {
    return std::string(scene_controls::Script())+R"JS(
    var expanded=0;
    if(verify) expanded=1;
    function glow(fx,change,init) {
        var labels=[/^brightness$/,/^glowwidth$/,/^affectalpha$/,/^expandborders$/],found=[];
        var issue=collect(fx,labels,found);
        if(issue) return issue;
        var border=found[3];
        if(border.enabled===false) return 'expand-disabled';
        // Keep the 6x6 source and its halo well inside the 192x128 output.
        var width=found[1];
        if(init && width.value!==12) {
            if(!scope() || width.enabled===false || width.value<=0) return 'width-disabled';
            width.setValue(12);
        }
        if(width.value!==12) return 'width-readback';
        if(init && border.value===1) {
            if(!scope()) return 'project';
            border.setValue(0);
            return glow(fx,false,false);
        }
        var snapshot='';
        for(var i=0;i<labels.length;i++) {
            if(i<3 && found[i].value<=0) return 'inactive-glow';
            if(i) snapshot+=';';
            snapshot+=describe(found[i])+':'+found[i].value;
        }
        if(border.value!==expanded) return 'expand-readback';
        if(snapshot.length>700 || (controls!=='NA' && snapshot!==controls)) return 'controls-changed';
        if(change) {
            if(expanded!==0 || !scope() || p.revision!==observed) return 'expand-transition';
            border.setValue(1);
            expanded=1;
            controls=snapshot.slice(0,-1)+'1';
            return glow(fx,false);
        }
        controls=snapshot;
        diagnostic='';
        return '';
    }
)JS";
}
} // namespace glow_controls
