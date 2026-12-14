#pragma once

namespace glow_controls {
// Display names from https://borisfx.com/documentation/sapphire/ae/glow/
// Read the actual parameter match names. A bridge can have its own namespace.
inline const char* Script() {
    return R"JS(
    var diagnostic='',controls='NA',expanded=0;
    if(verify) expanded=1;
    function glow(fx,change) {
        var labels=['brightness','glow width','affect alpha','expand borders'];
        var found=[],duplicate=false,inventory='',i,j;
        function desc(a) { return encodeURIComponent(a.name)+':'+encodeURIComponent(a.matchName); }
        function scalar(a) {
            return typeof a.matchName==='string' && a.matchName.length>0 &&
                a.propertyValueType===PropertyValueType.OneD && !a.expressionEnabled &&
                a.numKeys===0 && typeof a.value==='number' && isFinite(a.value);
        }
        diagnostic='';
        for(i=1;i<=fx.numProperties;i++) {
            var a=fx.property(i);
            if(!a || typeof a.name!=='string') return 'control-property';
            var label=a.name.toLowerCase().replace(/\s+/g,' ').replace(/^ |[: ]+$/g,'');
            var item=i+':'+desc(a);
            try {
                if(a.propertyValueType===PropertyValueType.OneD) item+=':'+a.value;
            } catch (ignored) { item+=':unreadable'; }
            if(inventory.length+item.length<=3000) inventory+=item+';';
            else if(inventory.length<3005) inventory+='...;';
            diagnostic=inventory;
            for(j=0;j<labels.length;j++) if(label===labels[j]) {
                if(found[j]) duplicate=true;
                found[j]=a;
            }
        }
        if(duplicate) return 'duplicate-control';
        var snapshot='';
        for(i=0;i<labels.length;i++) {
            if(!found[i]) return 'unknown-control';
            if(!scalar(found[i])) return 'control-type';
            for(j=0;j<i;j++) if(found[j].matchName===found[i].matchName) return 'control-identity';
            if(i<3 && found[i].value<=0) return 'inactive-glow';
            if(i) snapshot+=';';
            snapshot+=desc(found[i])+':'+found[i].value;
        }
        var border=found[3];
        if(border.value!==expanded || border.enabled===false) return 'expand-readback';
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
