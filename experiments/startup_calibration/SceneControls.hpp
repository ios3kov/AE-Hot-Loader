#pragma once
#include <string>

namespace scene_controls {
// Bound the failure receipt to the observer's 4095-byte limit. Capture labels,
// real match names and finite scalar values, never file paths or user text values.
inline const char* Script() {
    return R"JS(
    var diagnostic='',controls='NA';
    function scriptFailure(err) {
        function bounded(value,min,max) {
            return typeof value==='number' && value===Math.floor(value) && value>=min && value<=max ?
                   String(value) : 'NA';
        }
        var line='NA',num='NA';
        try {line=bounded(err.line===undefined?err.lineNumber:err.line,1,9999999);} catch (ignoredLine) {}
        try {num=bounded(err.number,-2147483648,2147483647);} catch (ignoredNum) {}
        return fail('script-exception')+'error_number='+num+'\nerror_line='+line+'\n';
    }
    function describe(a) {
        return encodeURIComponent(a.name)+':'+encodeURIComponent(a.matchName);
    }
    function scalar(a) {
        return a && typeof a.matchName==='string' && a.matchName.length>0 &&
            a.propertyValueType===PropertyValueType.OneD && !a.expressionEnabled &&
            a.numKeys===0 && typeof a.value==='number' && isFinite(a.value);
    }
    function collect(fx,labels,found) {
        var candidates='',other='',duplicate=false,invalid=false;
        diagnostic='';
        for(var i=1;i<=fx.numProperties;i++) {
            var item=i+':',priority=false;
            try {
                var a=fx.property(i);
                if(!a || typeof a.name!=='string') throw Error();
                var label=a.name.toLowerCase().replace(/[\s:]/g,'');
                item+=describe(a);
                priority=/(fps|remap|interp|speed|alpha|border|bright|width)/.test(label);
                for(var j=0;j<labels.length;j++) {
                    if(!labels[j].test(label)) continue;
                    if(found[j]) duplicate=true;
                    found[j]=a;
                    priority=true;
                }
                try {
                    if(a.propertyValueType===PropertyValueType.OneD && typeof a.value==='number' &&
                       isFinite(a.value)) item+=':'+a.value;
                } catch (unreadable) {item+=':unreadable';}
            } catch (propertyError) {
                item+='unavailable';
                invalid=true;
            }
            item+=';';
            if(priority && candidates.length+item.length<=3000) candidates+=item;
            else if(other.length+item.length<=3000) other+=item;
        }
        var remaining=other.slice(0,3000-candidates.length);
        diagnostic=candidates+remaining.slice(0,remaining.lastIndexOf(';')+1);
        if(invalid) return 'control-property';
        if(duplicate) return 'duplicate-control';
        for(var k=0;k<labels.length;k++) {
            if(!found[k]) return 'unknown-control';
            if(!scalar(found[k])) return 'control-type';
            for(var z=0;z<k;z++) if(found[k].matchName===found[z].matchName) return 'control-identity';
        }
        return '';
    }
)JS";
}
} // namespace scene_controls
