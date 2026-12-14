#pragma once
#include "QueueControl.hpp"
#include "TwixtorControls.hpp"

namespace twixtor_scene {
// The observer authenticates the module on disk and its loaded image. The
// script binds its receipt to that exact profile and the existing project.
inline std::string Script(const std::string& fixture, const std::string& control,
                          std::uint64_t deadline, std::int64_t revision, const std::string& state,
                          const std::string& version, const std::string& sha256,
                          const std::string& expected_ids,
                          const std::string& effect_match, int parameter_count, bool twixtor=false) {
    const bool before_setup = state=="OFF_A" || state=="OFF_B" ||
        (twixtor ? state=="OFF_C" || state=="FULL_A" : state=="A");
    const bool extra = twixtor && (state=="OFF_C" || state=="FULL_A" || state=="FULL_B" ||
                                     state=="FULL_C" || state=="C");
    if (version.empty() || version.size()>64 || sha256.size()!=64 ||
        sha256.find_first_not_of("0123456789abcdef")!=sha256.npos ||
        effect_match.empty() || effect_match.size()>127 || parameter_count < -1 || parameter_count>1024 ||
        (parameter_count == -1 && !before_setup) || (twixtor && parameter_count==0) ||
        (!extra && state!="OFF_A" && state!="OFF_B" && state!="A" && state!="B" &&
         state!="CHANGE" && state!="RESTORE" && state!="CHECK" && state!="FINAL") ||
        (state=="OFF_A") != expected_ids.empty() ||
        !deadline || deadline>9007199254740991ULL || revision<1 || revision>9007199254740991LL ||
        fixture.empty() || control.empty() || control.front()!='/' || control.back()=='/' ||
        control.find("//")!=control.npos || control.find("/.")!=control.npos || control.find('%')!=control.npos)
        throw std::invalid_argument("invalid motion scope");
    return std::string(R"JS((function () {
    var n=)JS")+startup_queue::Quote(fixture)+",root="+startup_queue::Quote(control)+
        ",state="+startup_queue::Quote(state)+",pinned="+startup_queue::Quote(expected_ids)+
        ",m="+startup_queue::Quote(effect_match)+",parameterCount="+std::to_string(parameter_count)+
        ",version="+startup_queue::Quote(version)+",sha="+startup_queue::Quote(sha256)+
        ",retime="+(twixtor?"true":"false")+",deadline="+std::to_string(deadline)+",revision="+std::to_string(revision)+R"JS(;
    var p=app.project,c=null,source=null,q=null,om=null,observed=revision;
    var verify=state==='CHECK' || state==='FINAL';
    var altered=state==='RESTORE',edit=state==='CHANGE' || altered;
    var enabled=state==='B' || edit || verify,ids=pinned.split('|').join('\n'),phase='scope',reason;
    var frame=(state==='OFF_A' || state==='A')?4:12,step=1,span=1,simplest=true;
    var out=root+'/queue-'+state,policy='All On';
    var inventory='',inventoryComplete=false,selected='',selectedChannels='';
    if(retime) {
        frame=13;
        if(state==='A' || state==='OFF_A' || state==='FULL_A') frame=12;
        if(state==='C' || state==='OFF_C' || state==='FULL_C') frame=20;
        enabled=state.indexOf('OFF_')!==0 && state!=='FULL_A';
    }
)JS"+(twixtor?twixtor_controls::Script():"")+R"JS(
    function fail(reason) {
        return 'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage='+phase+'\nreason='+reason+'\n'+
            (retime && diagnostic?'controls_diagnostic='+diagnostic+'\n':'');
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
    function compOK(comp,count) {
        return comp && valid(comp.id) && comp.width===128 && comp.height===96 && comp.duration===1 &&
            comp.frameRate===24 && comp.pixelAspect===1 && comp.numLayers===count && !comp.useProxy &&
            !comp.motionBlur && !comp.frameBlending && comp.resolutionFactor[0]===1 && comp.resolutionFactor[1]===1;
    }
    function layerOK(layer,w,h) {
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
            (w===32 || fixed('ADBE Position',64,48));
    }
    function solid(l,w,h,value) {
        var f=l.source;
        if(!(f instanceof FootageItem) || f.width!==w || f.height!==h || f.pixelAspect!==1 ||
           f.useProxy || !layerOK(l,w,h) || l.property('ADBE Effect Parade').numProperties!==0) return false;
        var rgb=f.mainSource.color;
        return rgb.length===3 && rgb[0]===value && rgb[1]===value && rgb[2]===value;
    }
    // Keep frame 12 fixed. Double the local speed by changing only its neighbours.
    function xAt(i) {
        if(retime) {
            if(altered && i===7) return 60;
            return 24+4*i;
        }
        if(altered && i===11) return 64;
        if(altered && i===13) return 80;
        return 24+4*i;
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
            else if(item instanceof CompItem && !inner && item.name===n+' Motion') inner=item;
            else if(item instanceof FootageItem) footage++;
            else if(item instanceof FolderItem && item.numItems===2 && item.parentFolder===p.rootFolder) folders++;
            else return 'items';
        }
        if(footage!==2 || folders>1 || !compOK(outer,1) || !compOK(inner,2) ||
           (c && c!==outer) || (source && source!==inner)) return 'scene';
        c=outer;source=inner;
        var target=c.layer(1),square=source.layer(1),bg=source.layer(2);
        if(target.source!==source || target.name!==n || target.collapseTransformation ||
           !layerOK(target,128,96) || !solid(square,32,32,1) || !solid(bg,128,96,0)) return 'layers';
        var pos=square.property('ADBE Transform Group').property('ADBE Position');
        if(pos.expressionEnabled || pos.dimensionsSeparated || pos.numKeys!==24) return 'position';
        for(i=0;i<24;i++) {
            var v=pos.keyValue(i+1);
            if(Math.abs(pos.keyTime(i+1)-i/24)>0.000001 || v[0]!==xAt(i) || v[1]!==48) return 'motion';
        }
        var current='comp_id='+c.id+'\ntarget_id='+target.id+'\nsource_id='+source.id+
            '\nsquare_id='+square.id+'\nbackground_id='+bg.id+'\n';
        if(ids && current!==ids) return 'identity';
        ids=current;
        var effects=target.property('ADBE Effect Parade');
        if(effects.numProperties!==(enabled?1:0)) return 'count';
        if(enabled) {
            var fx=effects.property(1);
            if(parameterCount===-1 && fx && valid(fx.numProperties) && fx.numProperties<=1024)
                parameterCount=fx.numProperties;
            if(!target.effectsActive || !fx.enabled || fx.matchName!==m || fx.numProperties!==parameterCount) return 'effect';
            if(retime) {
                var problem=timing(fx,false,false);
                if(problem) return problem;
            }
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
        if(state==='OFF_A') {
            phase='create';
            if(!scope() || p.revision!==revision || p.numItems!==0 || p.renderQueue.numItems!==0)
                return fail('blank');
            // Animate inside a precomp: a transform on the effect layer itself
            // would move after the effect, leaving its temporal input unchanged.
            source=p.items.addComp(n+' Motion',128,96,1,1,24);
            source.motionBlur=false;source.frameBlending=false;
            source.layers.addSolid([0,0,0],n+' Black',128,96,1,1);
            var moving=source.layers.addSolid([1,1,1],n+' White',32,32,1,1);
            var position=moving.property('ADBE Transform Group').property('ADBE Position');
            // Every sampled frame has its own exact position, including both
            // neighbours of each measured frame. No subframe motion is inferred.
            for(var i=0;i<24;i++) position.setValueAtTime(i/24,[24+i*4,48]);
            c=p.items.addComp(n,128,96,1,1,24);
            c.motionBlur=false;c.frameBlending=false;
            var target=c.layers.add(source);
            target.name=n;
            target.startTime=0;
        }
        phase='verify';
        reason=guard(false);if(reason) return fail(reason);
        if(state!=='OFF_A' && observed!==revision) return fail('revision');
        if(verify) return 'OK';
        if(edit) {
            phase='neighbours';
            var pos=source.layer(1).property('ADBE Transform Group').property('ADBE Position');
            altered=state==='CHANGE';
            if(retime) pos.setValueAtKey(8,[xAt(7),48]);
            else {
                pos.setValueAtKey(12,[xAt(11),48]);
                pos.setValueAtKey(14,[xAt(13),48]);
            }
            reason=guard(false);if(reason) return fail(reason);
            if(observed<=revision) return fail('unchanged');
        }
        if((retime && state==='FULL_A') || (!retime && state==='A')) {
            phase='apply';
            var group=c.layer(1).property('ADBE Effect Parade');
            if(!group.canAddProperty(m) || !scope() || p.revision!==revision) return fail('unavailable');
            var added=group.addProperty(m);
            if(!added || added.matchName!==m) return fail('apply');
            enabled=true;
            if(retime) {
                phase='timing';
                if(!scope() || !valid(added.numProperties) || added.numProperties>1024 ||
                   (parameterCount!==-1 && added.numProperties!==parameterCount)) return fail('effect');
                reason=timing(added,true,false);if(reason) return fail(reason);
            }
            reason=guard(false);if(reason) return fail(reason);
        }
        if(retime && state==='A') {
            phase='retime';
            reason=timing(c.layer(1).property('ADBE Effect Parade').property(1),false,true);
            if(reason) return fail(reason);
            reason=guard(false);if(reason) return fail(reason);
        }
)JS"+startup_queue::RenderJob()+R"JS(        }
        var count=0,effect='NONE',scene='SQUARE4';
        if(enabled) { count=parameterCount; effect='ON'; }
        if(altered) scene=retime?'SQUARE7':'SQUARE8';
        var timingFields='';
        if(retime) timingFields='speed='+(enabled?speed:'NA')+'\ncontrols='+controls+'\n';
        return 'AEHL-CAL-QUEUE-1\nstatus=DONE\nstage=after-render\nformat=PNG Sequence\nchannels='+
            settings.Channels+'\nwidth=128\nheight=96\ntime='+frame+'/24\nduration=1/24\nrevision='+observed+
            '\nstate='+state+'\neffect='+effect+'\nscene='+scene+'\nversion='+version+
            '\nsha256='+sha+'\nparameters='+count+'\n'+timingFields+ids+
            'inventory_complete=YES\ntemplates='+inventory+'\nselected_template='+encodeURIComponent(selected)+'\n';
    } catch (err) {return retime ? scriptFailure(err) : fail('script-exception');}
})())JS";
}
} // namespace twixtor_scene
