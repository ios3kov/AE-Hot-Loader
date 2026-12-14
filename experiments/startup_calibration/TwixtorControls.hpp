#pragma once
#include "SceneControls.hpp"

namespace twixtor_controls {
// Twixtor 8 AE, regular edition. Only the names documented in
// TwixtorUsersManual.htm identify controls. Actual matchNames are evidence,
// never constructed lookup keys. Do not set an unverified menu index.
inline std::string Script() {
    return std::string(scene_controls::Script())+R"JS(
    var speed=100;
    if(state==='B' || state==='C' || edit || verify) speed=50;
    function timing(fx,init,change) {
        var found=[],labels=[/^(input|in)fpsisoutfps$/,/^timeremapmode$/,/^frameinterp$/,/^speed%$/];
        var issue=collect(fx,labels,found);
        if(issue) return issue;
        var rate=found[0],mode=found[1],interp=found[2],percent=found[3];
        // Twixtor 8 AE manual, Output characteristics: Nearest, Blend,
        // Motion Weighted Blend. AE popup values start at 1.
        if(interp.enabled===false || interp.value<1 || interp.value>3 ||
           interp.value!==Math.floor(interp.value)) return 'interpolation-menu';
        if(mode.value!==1 || percent.enabled===false) return 'time-remap-mode';
        if(percent.value!==speed) return 'speed-readback';
        if(init) {
            if(!scope()) return 'project';
            if(rate.value===0) rate.setValue(1);
            interp.setValue(2);
        }
        if(interp.value!==2) return 'blend-readback';
        if(rate.value!==1 || source.frameRate!==24 || c.frameRate!==24) return 'fps-readback';
        if(change) {
            if(speed!==100 || !scope()) return 'speed-transition';
            percent.setValue(50);
            speed=50;
        }
        if(percent.value!==speed || mode.value!==1 || rate.value!==1 || interp.value!==2) return 'controls-readback';
        var snapshot=describe(rate)+':'+rate.value+';'+describe(mode)+':'+mode.value+';'+
            describe(interp)+':'+interp.value+';'+describe(percent)+':'+percent.value;
        if(snapshot.length>700 || (controls!=='NA' && !change && snapshot!==controls)) return 'controls-changed';
        controls=snapshot;
        diagnostic='';
        return '';
    }
)JS";
}
} // namespace twixtor_controls
