#pragma once

namespace twixtor_controls {
// Twixtor 8 AE, regular edition. Only the names documented in
// TwixtorUsersManual.htm identify controls. Actual matchNames are evidence,
// never constructed lookup keys. Do not set an unverified menu index.
inline const char* Script() {
    return R"JS(
    var controls='NA',diagnostic='',speed=100;
    if(state==='B' || state==='C' || edit || verify) speed=50;
    function timing(fx,init,change) {
        var rate=null,mode=null,percent=null,duplicate=false,inventory='',snapshot='';
        function key(k) {return k.toLowerCase().replace(/[\s:]/g,'');}
        function describe(a) {
            return encodeURIComponent(a.name)+':'+encodeURIComponent(a.matchName);
        }
        function scalar(a) {
            return a && typeof a.matchName==='string' && a.matchName.length &&
                a.propertyValueType===PropertyValueType.OneD && !a.expressionEnabled &&
                a.numKeys===0 && typeof a.value==='number' && isFinite(a.value);
        }
        diagnostic='';
        for(var i=1;i<=fx.numProperties;i++) {
            var a=fx.property(i);
            if(!a || typeof a.name!=='string') return 'control-property';
            var label=key(a.name);
            var item=i+':'+describe(a);
            try {
                if(a.propertyValueType===PropertyValueType.OneD) item+=':'+a.value;
            } catch (ignored) {item+=':unreadable';}
            if(inventory.length+item.length<3000) inventory+=item+';';
            else if(inventory.length<3005) inventory+='...;';
            if(label==='inputfpsisoutfps' || label==='infpsisoutfps') {
                if(rate) duplicate=true;
                rate=a;
            } else if(label==='timeremapmode') {
                if(mode) duplicate=true;
                mode=a;
            } else if(label==='speed%') {
                if(percent) duplicate=true;
                percent=a;
            }
        }
        diagnostic=inventory;
        if(duplicate) return 'duplicate-control';
        if(!rate || !mode || !percent) return 'unknown-control';
        if(!scalar(rate) || !scalar(mode) || !scalar(percent)) return 'control-type';
        if(rate.matchName===mode.matchName || rate.matchName===percent.matchName ||
           mode.matchName===percent.matchName) return 'control-identity';
        // Require the Speed mode listed first in the regular AE manual
        // and an active speed slider. Never guess a replacement popup value.
        if(mode.value!==1 || percent.enabled===false) return 'time-remap-mode';
        if(percent.value!==speed) return 'speed-readback';
        if(init && rate.value===0) rate.setValue(1);
        if(rate.value!==1 || source.frameRate!==24 || c.frameRate!==24) return 'fps-readback';
        if(change) {
            if(speed!==100 || !scope()) return 'speed-transition';
            percent.setValue(50);
            speed=50;
        }
        if(percent.value!==speed || mode.value!==1 || rate.value!==1) return 'controls-readback';
        snapshot=describe(rate)+':'+rate.value+';'+describe(mode)+':'+mode.value+';'+describe(percent)+':'+percent.value;
        if(snapshot.length>700 || (controls!=='NA' && !change && snapshot!==controls)) return 'controls-changed';
        controls=snapshot;
        diagnostic='';
        return '';
    }
)JS";
}
} // namespace twixtor_controls
