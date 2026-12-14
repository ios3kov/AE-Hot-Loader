#pragma once
#include "QueueControl.hpp"

namespace simplest_project {
// Only the authenticated observer chooses the state. The dialog cannot supply
// a path, match name, command, project or layer. A refusal ends the request.
inline std::string Script(const std::string& fixture, const std::string& match,
                          const std::string& control, std::uint64_t deadline,
                          std::int64_t revision, const std::string& state,
                          const std::string& expected_ids = {}) {
    constexpr const char* states[] = {"BEFORE","AFTER","A","OFF","B","RESTART","CHECK","FINAL","NEGATIVES"};
    unsigned step = 0;
    for (auto name : states) { ++step; if (state == name) break; }
    if (state != states[step-1] || !deadline || deadline > 9007199254740991ULL ||
        revision < 1 || revision > 9007199254740991LL || fixture.empty() ||
        match.size()!=31 || match.compare(0,7,"AEHL.O.") ||
        match.find_first_not_of("0123456789abcdef",7)!=match.npos ||
        control.empty() || control.front()!='/' || control.back()=='/' ||
        control.find("//")!=control.npos || control.find("/.")!=control.npos ||
        control.find('%')!=control.npos)
        throw std::invalid_argument("invalid project scope");
    return std::string(R"JS((function () {
    var n=)JS")+startup_queue::Quote(fixture)+",m="+startup_queue::Quote(match)+
        ",root="+startup_queue::Quote(control)+",state="+startup_queue::Quote(state)+
        ",pinned="+startup_queue::Quote(expected_ids)+
        ",step="+std::to_string(step)+",deadline="+std::to_string(deadline)+
        ",revision="+std::to_string(revision)+R"JS(;
    var p=app.project,c=null,q=null,om=null,phase='scope',observed=revision;
    var input=root+'/Input.aep',copy=root+'/Project.aep',out=root+'/queue-'+state;
    var path=(step===6 || step===8)?copy:input;
    var span=1,frame=step,policy=step===4?'All Off':'All On',simplest=true;
    var inventory='',inventoryComplete=false,selected='',selectedChannels='';
    // Avoid chained conditionals. ExtendScript can associate them differently from Node.
    var opacity=null;
    if(step===4 || step===5) opacity=20;
    if(step===6 || step===8) opacity=60;
    var enabled=step!==5,ids=pinned.split('|').join('\n'),reason;
    function fail(reason) {
        return 'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage='+phase+'\nreason='+reason+'\n';
    }
    function evidence() {
        return 'inventory_complete='+(inventoryComplete?'YES':'NO')+'\ntemplates='+inventory+
            '\nselected_template='+encodeURIComponent(selected)+'\n';
    }
    function valid(v) {return typeof v==='number' && v>=1 && v<=9007199254740991 && Math.floor(v)===v;}
    function timeOK() {var now=new Date().getTime();return now>0 && now/1000<deadline;}
    function scope() {
        return timeOK() && p && p===app.project && valid(p.revision) && p.renderQueue.rendering===false;
    }
    function solid(l,name,x,red) {
        var f=l.source,t=l.property('ADBE Transform Group');
        if(!(f instanceof FootageItem) || f.name!==name || l.name!==name || l.enabled!==true ||
           f.width!==64 || f.height!==48 || f.pixelAspect!==1 || f.hasVideo!==true ||
           f.useProxy || l.solo || l.threeDLayer || l.adjustmentLayer || l.blendingMode!==BlendingMode.NORMAL ||
           !valid(l.id) || l.inPoint!==0 || l.outPoint!==1 || l.property('ADBE Mask Parade').numProperties!==0)
            return false;
        var color=f.mainSource.color;
        function check(key,a,b) {
            var prop=t.property(key),v=prop.value;
            return !prop.expressionEnabled && prop.numKeys===0 &&
                (b===undefined?v===a:v[0]===a && v[1]===b);
        }
        return color.length===3 && color[0]===red && color[1]===0 && color[2]===0 &&
            !t.property('ADBE Position').dimensionsSeparated && check('ADBE Position',x,24) &&
            check('ADBE Anchor Point',32,24) && check('ADBE Scale',100,100) &&
            check('ADBE Rotate Z',0) && check('ADBE Opacity',100);
    }
    function guard(queued) {
        if(!scope() || !p.file || p.file.alias || p.file.fsName!==new File(path).fsName ||
           p.bitsPerChannel!==8 || (p.workingSpace!=='' && p.workingSpace!=='None') ||
           p.linearBlending!==false || p.linearizeWorkingSpace!==false || p.revision<observed) return 'project';
        observed=p.revision;
        if(p.renderQueue.numItems!==(queued?1:0) ||
           (queued && (p.renderQueue.item(1)!==q || q.comp!==c || q.numOutputModules!==1))) return 'queue';
        var comp=null,folders=0,footage=0;
        for(var i=1;i<=p.numItems;i++) {
            var item=p.item(i);
            if(item instanceof CompItem && !comp && item.name===n) comp=item;
            else if(item instanceof FootageItem) footage++;
            else if(item instanceof FolderItem && item.numItems===2 && item.parentFolder===p.rootFolder) folders++;
            else return 'items';
        }
        if(!comp || (c && c!==comp) || folders>1 || footage!==2 || !valid(comp.id) ||
           comp.width!==64 || comp.height!==48 || comp.pixelAspect!==1 || comp.frameRate!==24 ||
           comp.duration!==1 || comp.numLayers!==2 || comp.resolutionFactor[0]!==1 ||
           comp.resolutionFactor[1]!==1 || comp.useProxy) return 'fixture';
        c=comp;
        var target=c.layer(1),bg=c.layer(2),e=target.property('ADBE Effect Parade');
        if(!solid(target,n,48,0) || !solid(bg,n+' Red',32,1) || target.id===bg.id ||
           bg.property('ADBE Effect Parade').numProperties!==0) return 'layers';
        var current='comp_id='+c.id+'\ntarget_id='+target.id+'\nbackground_id='+bg.id+'\n';
        if(ids && ids!==current) return 'identity';
        ids=current;
        if(e.numProperties!==(opacity===null?0:1)) return 'count';
        if(opacity!==null) {
            var fx=e.property(1),a=fx.property(1);
            if(fx.matchName!==m || fx.enabled!==enabled || !target.effectsActive ||
               !a || a.name!=='Opacity' || a.propertyValueType!==PropertyValueType.OneD ||
               a.numKeys!==0 || a.expressionEnabled || a.value!==opacity) return 'effect';
        }
        return '';
    }
    function choose(probe) {
        var w=new Window('dialog','AE Hot Loader'),decision='REFUSED',busy=false,closed=false;
        w.add('statictext',undefined,'Apply Simplest to the black layer?');
        w.add('statictext',undefined,'Confirm within 180 seconds. The test changes Opacity and saves a copy.');
        var row=w.add('group'),cancel=row.add('button',undefined,'Cancel',{name:'cancel'});
        var apply=row.add('button',undefined,'Apply');
        w.cancelElement=cancel;
        var start=new Date().getTime(),expiry=start+180000;
        if(probe==='TIMEOUT') expiry=start+50;
        w.onClose=function () {closed=true;};
        cancel.onClick=function () {decision='CANCEL';w.close(2);};
        apply.onClick=function () {
            if(busy || closed) return;
            busy=true;
            apply.enabled=false;
            try {
                if(probe==='CLOSE') {
                    w.close(2);
                    if(closed) decision='CLOSE';
                    return;
                }
                var now=new Date().getTime();
                if(closed) return;
                if(now<start || now>=expiry || !timeOK()) decision='TIMEOUT';
                else if(!guard(false) && observed===revision && !closed) decision='APPLY';
            } catch (_) {decision='REFUSED';}
            if(!closed) w.close(decision==='APPLY'?1:2);
        };
        if(probe) w.onShow=function () {
            if(probe==='TIMEOUT') $.sleep(60);
            if(probe==='CANCEL') cancel.notify('onClick');
            else apply.notify('onClick');
        };
        var result=w.show();
        if(decision==='APPLY' && (result!==1 || new Date().getTime()>=expiry)) return 'REFUSED';
        if(probe && result!==2) return 'REFUSED';
        return decision;
    }
    try {
        if(!timeOK()) return fail('deadline');
        var base=new Folder(root);
        if(!base.exists || base.alias || !scope() || p.revision!==revision) return fail('scope');
        if(step===1 || step===6) {
            if(p.file!==null || p.numItems!==0 || p.renderQueue.numItems!==0) return fail('blank');
            var file=new File(path);
            if(step===1) {
                phase='create';
                if(file.exists || file.alias || new File(copy).exists) return fail('exists');
                c=p.items.addComp(n,64,48,1,1,24);
                c.layers.addSolid([1,0,0],n+' Red',64,48,1,1);
                c.layers.addSolid([0,0,0],n,64,48,1,1).property('ADBE Transform Group')
                    .property('ADBE Position').setValue([48,24]);
                if(!scope() || file.exists || file.alias) return fail('create');
                p.save(file);
                if(guard(false) || p.dirty!==false) return fail('save-input');
                // Force a real reopen even on hosts that reuse an already open file.
                if(!p.close(CloseOptions.PROMPT_TO_SAVE_CHANGES)) return fail('close-input');
                p=app.project;
                if(!scope() || p.file!==null || p.numItems!==0 || p.renderQueue.numItems!==0)
                    return fail('after-close');
                c=null;
            }
            phase='open';
            if(!scope() || !file.exists || file.alias || !file.length) return fail('input');
            p=app.open(file);
            observed=1;
        }
        reason=guard(false);
        if(reason || (step!==1 && step!==6 && observed!==revision)) return fail(reason || 'revision');
        if(step===7 || step===8) return 'OK';
        if(step===9) {
            var answers=choose('CANCEL')+'|'+choose('CLOSE')+'|'+choose('TIMEOUT');
            if(guard(false) || observed!==revision) return fail('changed');
            return answers;
        }
        var folder=new Folder(out);
        if(!folder.exists || folder.alias || folder.getFiles().length) return fail('output');
        if(step===3) {
            phase='apply';
            var answer=choose('');
            if(answer!=='APPLY') return fail(answer);
            if(guard(false) || observed!==revision) return fail('changed');
            var effects=c.layer(1).property('ADBE Effect Parade');
            if(!effects.canAddProperty(m) || !timeOK()) return fail('unavailable');
            var added=effects.addProperty(m);
            if(!added || added.matchName!==m || added.property(1).name!=='Opacity') return fail('apply');
            opacity=20;
            added.property(1).setValue(opacity);
        } else if(step===4 || step===5) {
            phase='toggle';
            var effect=c.layer(1).property('ADBE Effect Parade').property(1);
            enabled=step===5;
            effect.enabled=enabled;
            if(enabled) {
                opacity=60;
                effect.property(1).setValue(opacity);
            }
        }
        reason=guard(false);if(reason) return fail(reason);
)JS"+startup_queue::RenderJob()+R"JS(        }
        if(step===5) {
            phase='save-copy';
            var dest=new File(copy);
            if(dest.exists || dest.alias || guard(false)) return fail('copy');
            p.save(dest);
            path=copy;
            if(guard(false) || p.dirty!==false || !dest.exists || !dest.length) return fail('saved');
        }
        var effectState='NONE',opacityState='NA';
        if(opacity!==null) {
            effectState=enabled?'ON':'OFF';
            opacityState=String(opacity);
        }
        return 'AEHL-CAL-QUEUE-1\nstatus=DONE\nstage=after-render\nformat=PNG Sequence\nchannels='+
            settings.Channels+'\nwidth=64\nheight=48\ntime='+frame+'/24\nduration=1/24\nrevision='+observed+
            '\nstate='+state+'\neffect='+effectState+
            '\nopacity='+opacityState+'\nscene=SHIFT16_RED\n'+ids+evidence();
    } catch (_) {return fail('script-exception');}
})())JS";
}
} // namespace simplest_project
