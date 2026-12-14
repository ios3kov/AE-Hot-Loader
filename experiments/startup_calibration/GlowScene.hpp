#pragma once
#include "QueueControl.hpp"
#include "GlowControls.hpp"

namespace glow_scene {
// The observer authenticates the module on disk and its loaded image. The
// script binds its receipt to that exact profile and the existing project.
inline std::string Script(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids,
                          const std::string& effect_match, int parameter_count) {
    if (version.empty() || version.size()>64 || sha256.size()!=64 ||
        sha256.find_first_not_of("0123456789abcdef")!=sha256.npos ||
        effect_match.empty() || effect_match.size()>127 || parameter_count>1024 ||
        (state!="OFF" && state!="CLIPPED" && state!="EXPANDED" && state!="CHECK" && state!="FINAL") ||
        ((state=="OFF" || state=="CLIPPED") ? parameter_count!=-1 : parameter_count<4) ||
        (state=="OFF") != expected_ids.empty() ||
        !deadline || deadline>9007199254740991ULL || revision<1 || revision>9007199254740991LL ||
        fixture.empty() || control.empty() || control.front()!='/' || control.back()=='/' ||
        control.find("//")!=control.npos || control.find("/.")!=control.npos || control.find('%')!=control.npos)
        throw std::invalid_argument("invalid glow scope");
    return std::string(R"JS((function () {
    var n=)JS")+startup_queue::Quote(fixture)+",root="+startup_queue::Quote(control)+
        ",state="+startup_queue::Quote(state)+",pinned="+startup_queue::Quote(expected_ids)+
        ",m="+startup_queue::Quote(effect_match)+",parameterCount="+std::to_string(parameter_count)+
        ",version="+startup_queue::Quote(version)+",sha="+startup_queue::Quote(sha256)+
        ",deadline="+std::to_string(deadline)+",revision="+std::to_string(revision)+R"JS(;
    var p=app.project,c=null,source=null,q=null,om=null,observed=revision;
    var verify=state==='CHECK' || state==='FINAL';
    var enabled=state==='EXPANDED' || verify,ids=pinned.split('|').join('\n'),phase='scope',reason;
    var frame=12,step=1,span=1,simplest=true;
    var out=root+'/queue-'+state,policy='All On';
    var inventory='',inventoryComplete=false,selected='',selectedChannels='';
)JS"+std::string(glow_controls::Script())+R"JS(    function fail(reason) {
        return 'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage='+phase+'\nreason='+reason+'\n'+(diagnostic?'controls_diagnostic='+diagnostic+'\n':'');
    }
    function valid(v) {return typeof v==='number' && v>=1 && v<=9007199254740991 && Math.floor(v)===v;}
    function fileOK() {
        if(state!=='FINAL') return p.file===null;
        var file=p.file;
        return p.dirty===false && file && !file.alias && file.exists && file.length>0 &&
            file.fsName===new File(root+'/Motion.aep').fsName;
    }
    function scope() {
        var now=new Date().getTime();
        return now>0 && now/1000<deadline && p && p===app.project && fileOK() &&
            valid(p.revision) && p.revision>=observed && p.bitsPerChannel===8 &&
            (p.workingSpace==='' || p.workingSpace==='None') && p.linearBlending===false &&
            p.linearizeWorkingSpace===false && p.renderQueue.rendering===false;
    }
    function compOK(comp,width,height) {
        return comp && valid(comp.id) && comp.width===width && comp.height===height && comp.duration===1 &&
            comp.frameRate===24 && comp.pixelAspect===1 && comp.numLayers===1 && !comp.useProxy &&
            !comp.motionBlur && !comp.frameBlending && comp.resolutionFactor[0]===1 && comp.resolutionFactor[1]===1;
    }
    function layerOK(layer,w,h,x,y) {
        var t=layer.property('ADBE Transform Group');
        function fixed(name,a,b) {
            var prop=t.property(name),v=prop.value;
            return !prop.expressionEnabled && !prop.numKeys && (b===undefined?v===a:v[0]===a && v[1]===b);
        }
        return valid(layer.id) && layer.enabled===true && !layer.solo && !layer.threeDLayer &&
            !layer.adjustmentLayer && layer.blendingMode===BlendingMode.NORMAL && !layer.timeRemapEnabled &&
            layer.startTime===0 && layer.inPoint===0 && layer.outPoint===1 && layer.stretch===100 &&
            layer.property('ADBE Mask Parade').numProperties===0 &&
            fixed('ADBE Anchor Point',w/2,h/2) && fixed('ADBE Scale',100,100) &&
            fixed('ADBE Rotate Z',0) && fixed('ADBE Opacity',100) &&
            fixed('ADBE Position',x,y);
    }
    function solid(l,w,h,value) {
        var f=l.source;
        if(!(f instanceof FootageItem) || f.width!==w || f.height!==h || f.pixelAspect!==1 ||
           f.useProxy || !layerOK(l,w,h,3,32) || l.property('ADBE Effect Parade').numProperties!==0) return false;
        var rgb=f.mainSource.color;
        return rgb.length===3 && rgb[0]===value && rgb[1]===value && rgb[2]===value;
    }
    function guard(queued) {
        if(!scope()) return 'project';
        observed=p.revision;
        if(p.renderQueue.numItems!==(queued?1:0) ||
           (queued && (p.renderQueue.item(1)!==q || q.comp!==c || q.numOutputModules!==1))) return 'queue';
        var outer=null,inner=null,folders=0,footage=0;
        for(var i=1;i<=p.numItems;i++) {
            var item=p.item(i);
            if(item instanceof CompItem && !outer && item.name===n) outer=item;
            else if(item instanceof CompItem && !inner && item.name===n+' Glow') inner=item;
            else if(item instanceof FootageItem) footage++;
            else if(item instanceof FolderItem && item.numItems===1 && item.parentFolder===p.rootFolder) folders++;
            else return 'items';
        }
        if(footage!==1 || folders>1 || !compOK(outer,192,128) || !compOK(inner,64,64) ||
           (c && c!==outer) || (source && source!==inner)) return 'scene';
        c=outer;source=inner;
        var target=c.layer(1),square=source.layer(1);
        if(target.source!==source || target.name!==n || target.collapseTransformation ||
           !layerOK(target,64,64,96,64) || !solid(square,6,6,1)) return 'layers';
        var current='comp_id='+c.id+'\ntarget_id='+target.id+'\nsource_id='+source.id+
            '\nsquare_id='+square.id+'\n';
        if(ids && current!==ids) return 'identity';
        ids=current;
        var effects=target.property('ADBE Effect Parade');
        if(effects.numProperties!==(enabled?1:0)) return 'count';
        if(enabled) {
            var fx=effects.property(1);
            if(parameterCount===-1 && fx && valid(fx.numProperties) && fx.numProperties<=1024)
                parameterCount=fx.numProperties;
            if(!target.effectsActive || !fx.enabled || fx.matchName!==m || fx.numProperties!==parameterCount) return 'effect';
            return glow(fx,false);
        }
        return '';
    }
    try {
        var base=new Folder(root);
        if(!scope() || p.revision!==revision || !base.exists || base.alias) return fail('scope');
        var matches=0,registry=app.effects;
        for(var k=0;k<registry.length;k++) if(registry[k].matchName===m) matches++;
        if(matches!==1) return fail('registry');
        if(!verify) {
            var folder=new Folder(out);
            if(!folder.exists || folder.alias || folder.getFiles().length) return fail('output');
        }
        if(state==='OFF') {
            phase='create';
            if(!scope() || p.revision!==revision || p.numItems!==0 || p.renderQueue.numItems!==0)
                return fail('blank');
            source=p.items.addComp(n+' Glow',64,64,1,1,24);
            source.motionBlur=false;source.frameBlending=false;
            var white=source.layers.addSolid([1,1,1],n+' White',6,6,1,1);
            white.property('ADBE Transform Group').property('ADBE Position').setValue([3,32]);
            c=p.items.addComp(n,192,128,1,1,24);
            c.motionBlur=false;c.frameBlending=false;
            var target=c.layers.add(source);
            target.property('ADBE Transform Group').property('ADBE Position').setValue([96,64]);
            target.name=n;
            target.startTime=0;
        }
        phase='verify';
        reason=guard(false);if(reason) return fail(reason);
        if(state!=='OFF' && observed!==revision) return fail('revision');
        if(verify) return 'OK';
        if(state==='EXPANDED') {
            phase='expand';
            reason=glow(c.layer(1).property('ADBE Effect Parade').property(1),true);
            if(reason) return fail(reason);
            reason=guard(false);if(reason) return fail(reason);
            if(observed<=revision) return fail('unchanged');
        }
        if(state==='CLIPPED') {
            phase='apply';
            var group=c.layer(1).property('ADBE Effect Parade');
            if(!group.canAddProperty(m) || !scope() || p.revision!==revision) return fail('unavailable');
            var added=group.addProperty(m);
            if(!added || added.matchName!==m) return fail('apply');
            reason=glow(added,false,true);if(reason) return fail(reason);
            enabled=true;
            reason=guard(false);if(reason) return fail(reason);
        }
)JS"+startup_queue::RenderJob()+R"JS(        }
        var count=0,effect='NONE',border='NA';
        if(enabled) { count=parameterCount; effect='ON'; border=String(expanded); }
        return 'AEHL-CAL-QUEUE-1\nstatus=DONE\nstage=after-render\nformat=PNG Sequence\nchannels='+
            settings.Channels+'\nwidth=192\nheight=128\ntime='+frame+'/24\nduration=1/24\nrevision='+observed+
            '\nstate='+state+'\neffect='+effect+'\nscene=GLOW_EDGE\nexpand='+border+'\ncontrols='+controls+'\nversion='+version+
            '\nsha256='+sha+'\nparameters='+count+'\n'+ids+
            'inventory_complete=YES\ntemplates='+inventory+'\nselected_template='+encodeURIComponent(selected)+'\n';
    } catch (err) {return scriptFailure(err);}
})())JS";
}
} // namespace glow_scene
