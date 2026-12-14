#pragma once
#include <cstdint>
#include <stdexcept>
#include <string>

// Separate public scripting Render Queue control. No async receipt fallback.
namespace startup_queue {
// Revision is one bounded field; additional capability lines are allowed.
inline std::string RevisionLine(const std::string& response) {
    const std::string key="\nrevision=";
    const auto position=response.find(key);
    if(response.size()>4095 || position==std::string::npos ||
        response.find(key,position+key.size())!=std::string::npos)
        throw std::invalid_argument("missing or duplicate queue revision");
    const auto start=position+key.size(), end=response.find('\n',start);
    if(end==std::string::npos) throw std::invalid_argument("unterminated queue revision");
    const auto value=response.substr(start,end-start);
    if(value.empty() || value.size()>16 || value.front()=='0' ||
        value.find_first_not_of("0123456789")!=std::string::npos ||
        (value.size()==16 && value>"9007199254740991"))
        throw std::invalid_argument("invalid queue revision");
    return value+'\n';
}
// Render Queue jobs can leave the project revision unchanged. The marker's
// independent counter and pixel oracle establish fresh rendering.
inline std::string ReferenceRevisionLine(const std::string& response, std::int64_t before) {
    const auto line = RevisionLine(response);
    if (before < 1 || std::stoll(line) < before)
        throw std::invalid_argument("invalid reference revision history");
    return line;
}
inline std::string Quote(const std::string& value) {
    std::string text="\"";
    for (unsigned char c : value) {
        if (c<32 || c>126) throw std::invalid_argument("queue control requires ASCII");
        if (c=='\\' || c=='\"') text+='\\';
        text+=static_cast<char>(c);
    }
    return text+'\"';
}
// Shared queue operation. Callers provide their own scene guard and receipt.
// The reference-mode block remains open so the caller can append its evidence.
inline const char* RenderJob() {
    return R"JS(        phase='queue-add';q=p.renderQueue.items.add(c);
        reason=guard(true);if(reason) return fail(reason);
        phase='settings';q.timeSpanStart=frame/24;q.timeSpanDuration=span/24;
        q.setSettings({'Quality':'Best','Resolution':'Full','Effects':policy});
        reason=guard(true);if(reason) return fail(reason);
        phase='templates';om=q.outputModule(1);
        var names=om.templates.slice(0),seen={},settings=null;
        if(names.length>64) return fail('template-count');
        // Only the owned queue item changes; never save or alter global templates.
        for(var j=0;j<names.length;j++) {
            var name=names[j];
            if(typeof name!=='string' || name.length<1 || name.length>128 || seen['$'+name])
                return fail('template-name');
            seen['$'+name]=true;
            reason=guard(true);if(reason) return fail(reason);
            om=q.outputModule(1);om.applyTemplate(name);
            om=q.outputModule(1);om.postRenderAction=PostRenderAction.NONE;
            reason=guard(true);if(reason) return fail(reason);
            settings=om.getSettings(GetSettingsFormat.STRING);
            var channels=typeof settings.Channels==='string' && settings.Channels.length ? settings.Channels:'UNAVAILABLE';
            if(typeof settings.Format!=='string' || !settings.Format.length ||
                settings.Format.length>128 || channels.length>128) return fail('template-settings');
            var entry=encodeURIComponent(name)+':'+encodeURIComponent(settings.Format)+':'+
                encodeURIComponent(channels)+';';
            var candidate=!selected && settings.Format==='PNG Sequence' &&
                (simplest ? (name==='_HIDDEN X-Factor 8' && channels==='RGB + Alpha') :
                    (channels==='RGB' || (!step && channels==='RGB + Alpha')));
            if(inventory.length+entry.length>2600 || inventory.length+entry.length+
                encodeURIComponent(candidate?name:selected).length>3300) return fail('template-budget');
            inventory+=entry;
            if(candidate) {selected=name;selectedChannels=channels;}
        }
        inventoryComplete=true;
        if(!selected) return fail('png-template-unavailable');
        reason=guard(true);if(reason) return fail(reason);
        phase='settings';om=q.outputModule(1);om.applyTemplate(selected);
        // Reacquire after every application; host may invalidate the old OM.
        om=q.outputModule(1);om.postRenderAction=PostRenderAction.NONE;
        om.file=new File(out+'/control[#####].png');
        var settings=om.getSettings(GetSettingsFormat.STRING),rs=q.getSettings(GetSettingsFormat.STRING);
        if(settings.Channels!==selectedChannels || settings.Format!=='PNG Sequence' || (settings.Channels!=='RGB' && settings.Channels!=='RGB + Alpha') ||
            rs.Quality!=='Best' || rs.Resolution!=='Full' || rs.Effects!==policy ||
            q.timeSpanStart!==frame/24 || q.timeSpanDuration!==span/24 || q.render!==true ||
            om.postRenderAction!==PostRenderAction.NONE || om.file.fsName!==new File(out+'/control[#####].png').fsName)
            return fail('settings-readback');
        if(step) phase='before-render';
        reason=guard(true);if(reason) return fail(reason);
        if(folder.getFiles().length!==0) return fail('output-changed');
        phase='render';p.renderQueue.render();
        phase='after-render';reason=guard(true);if(reason) return fail(reason);
        if(q.status!==RQItemStatus.DONE) return fail('not-done');
        // Reference mode uses a new item for every single-frame job.
        var receipt='';
        if(step) {
            if(q.timeSpanStart!==frame/24 || q.timeSpanDuration!==span/24 ||
               q.outputModule(1).file.fsName!==new File(out+'/control[#####].png').fsName)
                return fail('queue-changed');
            phase='remove';q.remove();
            phase='after-remove';
            reason=guard(false);if(reason) return fail(reason);
)JS";
}
inline std::string Script(const std::string& fixture, const std::string& match,
                          const std::string& output, std::uint64_t deadline,
                          std::int64_t revision, int step=0, bool sequence=false,
                          bool gain=false, const std::string& saved_project={}, bool simplest=false) {
#if defined(AEHL_GENERIC_BRIDGE) && defined(AEHL_SIMPLEST)
    if (!simplest || step<1 || step>3 || sequence || gain || !saved_project.empty() ||
        match.size()!=31 || match.compare(0,7,"AEHL.G.") ||
        match.find_first_not_of("0123456789abcdef",7)!=match.npos)
        throw std::invalid_argument("invalid opacity slot scope");
#elif defined(AEHL_SIMPLEST_BRIDGE)
    // The isolated bridge owns a distinct shell identity. Never turn a native
    // Simplest job into a bridge job based on a caller-supplied flag alone.
    if (!simplest || sequence || gain || step < 1 || step > 4 ||
        match.size() != 31 || match.compare(0, 7, "AEHL.O.") ||
        match.find_first_not_of("0123456789abcdef", 7) != match.npos ||
        (step < 3) != saved_project.empty() ||
        (step >= 3 && saved_project != output.substr(0, output.rfind('/')) + "/Simplest.aep"))
        throw std::invalid_argument("invalid Simplest bridge scope");
#else
    if (simplest != (match == "ADBE Simplest") ||
        (simplest && (step < 1 || step > 3 || sequence || gain || !saved_project.empty())))
        throw std::invalid_argument("invalid Simplest reference scope");
    if ((gain && (!step || sequence)) || (!saved_project.empty() && (!gain || step<3)) ||
        (step==4 && saved_project.empty())) throw std::invalid_argument("invalid gain scope");
#endif
    if (step<0 || step>4) throw std::invalid_argument("invalid reference step");
    if (sequence && step!=1) throw std::invalid_argument("invalid sequence scope");
    if (revision<1 || (step && revision>9007199254740991LL) || deadline==0)
        throw std::invalid_argument("invalid queue scope");
    return std::string(R"JS((function () {
    var n=)JS")+Quote(fixture)+",m="+Quote(match)+",out="+Quote(output)+
        ",step="+std::to_string(step)+",span="+(sequence?"23":"1")+
        ",gainTest="+(gain?"true":"false")+",saved="+Quote(saved_project)+
        ",simplest="+(simplest?"true":"false")+
        ",deadline="+std::to_string(deadline)+",revision="+std::to_string(revision)+R"JS(;
    var p=app.project,c=null,f=null,q=null,om=null,phase='scope';
    var gain=step===1?20:60, checkGain=step>=3;
    var positionX=32, expectedOpacity=null;
    if(simplest && step===2) expectedOpacity=20;
    if(simplest && step>=3) {positionX=48;expectedOpacity=60;}
    var frame=step===4?3:step>=2?2:1, enabled=true, policy=step===3?'All Off':'All On';
    var inventory='',inventoryComplete=false,selected='',selectedChannels='';
    function evidence() {return 'inventory_complete='+(inventoryComplete?'YES':'NO')+
        '\ntemplates='+inventory+'\nselected_template='+encodeURIComponent(selected)+'\n';}
    var previous=revision,observed='NOT_READ',preRender='NOT_READ',postRender='NOT_READ',postRemove='NOT_READ';
    function fail(reason) {
        if(span===23) return 'AEHL-MFR-REFUSED|'+phase+'-'+reason;
        var trace=step && reason==='revision' ?
            'revision_before='+revision+'\nrevision_pre_render='+preRender+
            '\nrevision_post_render='+postRender+'\nrevision_post_remove='+postRemove+'\n':'';
        return 'AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage='+phase+'\nreason='+reason+'\n'+trace+evidence();
    }
    function guard(queued) {
        if (Math.floor((new Date()).getTime()/1000)>=deadline) return 'deadline';
        if (!p || p!==app.project ||
            (saved ? (!p.file || p.file.fsName!==new File(saved).fsName) : p.file!==null) || p.bitsPerChannel!==8 ||
            (p.workingSpace!=='' && p.workingSpace!=='None') || p.linearBlending!==false ||
            p.linearizeWorkingSpace!==false || p.renderQueue.rendering!==false) return 'project';
        // Record the same bounded value used for the decision, never raw host data.
        var value=p.revision;
        observed=typeof value==='number' && value>=1 && value<=9007199254740991 &&
            Math.floor(value)===value ? value:'INVALID';
        if(phase==='before-render') preRender=observed;
        if(phase==='after-render') postRender=observed;
        if(phase==='after-remove') postRemove=observed;
        if(observed==='INVALID' || (step && observed<previous)) return 'revision';
        previous=observed;
        if (p.renderQueue.numItems!==(queued?1:0) ||
            (queued && (p.renderQueue.item(1)!==q || q.comp!==c || q.numOutputModules!==1))) return 'queue';
        var folders=0,cc=null,ff=null;
        for(var i=1;i<=p.numItems;i++) {
            var x=p.item(i);
            if(x instanceof CompItem && x.name===n && !cc && x.width===64 && x.height===48 &&
                x.frameRate===24 && x.duration===1 && x.pixelAspect===1 && x.numLayers===1) cc=x;
            else if(x instanceof FootageItem && x.name===n && !ff && x.width===64 && x.height===48) ff=x;
            else if(x instanceof FolderItem && x.parentFolder===p.rootFolder && x.numItems===1 &&
                x.item(1) instanceof FootageItem && x.item(1).name===n) folders++;
            else return 'items';
        }
        if(!cc || !ff || folders>1 || (c && c!==cc) || (f && f!==ff)) return 'fixture';
        c=cc;f=ff;
        var l=c.layer(1),e=l.property('ADBE Effect Parade');
        if(l.source!==f || l.name!==n || l.enabled!==true || e.numProperties!==1 ||
            e.property(1).matchName!==m || e.property(1).enabled!==enabled ||
            c.resolutionFactor[0]!==1 || c.resolutionFactor[1]!==1) return 'effect';
        if(gainTest) {
            var g=e.property(1).property(1);
            if(!g || g.propertyValueType!==PropertyValueType.OneD || g.numKeys!==0 ||
                g.expressionEnabled || (checkGain && g.value!==gain)) return 'gain';
        }
        if(simplest) {
            var opacity=e.property(1).property(1);
            if(!opacity || opacity.name!=='Opacity' || opacity.propertyValueType!==PropertyValueType.OneD ||
                opacity.numKeys!==0 || opacity.expressionEnabled ||
                (expectedOpacity!==null && opacity.value!==expectedOpacity)) return 'opacity';
        }
        if(step) {
            var color=f.mainSource.color;
            if(!color || color.length!==3 || color[0]!==0 || color[1]!==0 || color[2]!==0) return 'solid';
        }
        var t=l.property('ADBE Transform Group');
        function pair(key,a,b) {var v=t.property(key).value;return v[0]===a && v[1]===b;}
        if(simplest) {
            var position=t.property('ADBE Position');
            if(position.numKeys!==0 || position.expressionEnabled || position.dimensionsSeparated) return 'transform';
        }
        if(!pair('ADBE Anchor Point',32,24) || !pair('ADBE Position',positionX,24) ||
            !pair('ADBE Scale',100,100) || t.property('ADBE Rotate Z').value!==0 ||
            t.property('ADBE Opacity').value!==100) return 'transform';
        return '';
    }
    try {
        var reason=guard(false);if(reason) return fail(reason);
        if(observed!==revision) return fail('revision');
        var folder=new Folder(out);
        if(!folder.exists || folder.getFiles().length!==0) return fail('output-not-empty');
        if(simplest && step===2) {
            // Move the same owned solid by 16 whole pixels, keeping its Y coordinate.
            phase='scene';
            var pos=c.layer(1).property('ADBE Transform Group').property('ADBE Position');
            var point=pos.value;
            positionX=48;point[0]=positionX;pos.setValue(point);
            reason=guard(false);if(reason) return fail(reason);
        }
        if(simplest && step<3) {
            phase='opacity';
            expectedOpacity=step===1?20:60;
            c.layer(1).property('ADBE Effect Parade').property(1).property(1).setValue(expectedOpacity);
            reason=guard(false);if(reason) return fail(reason);
        }
        if(gainTest && step<3) {
            phase='gain';
            c.layer(1).property('ADBE Effect Parade').property(1).property(1).setValue(gain);
            checkGain=true;
            reason=guard(false);if(reason) return fail(reason);
        }
        if(step===3) {
            phase='disable';
            c.layer(1).property('ADBE Effect Parade').property(1).enabled=false;
            enabled=false;
            reason=guard(false);if(reason) return fail(reason);
        }
)JS" + RenderJob() + R"JS(            if(span===23) return 'AEHL-MFR-DONE|'+observed;
            receipt='state='+['','A','B','OFF','REOPEN'][step]+'\neffect='+(enabled?'ON':'OFF')+'\n';
        }
        if(gainTest) receipt+='gain='+gain+'\n';
        if(simplest) receipt+='opacity='+expectedOpacity+'\nscene='+(positionX===32?'FULL':'SHIFT16')+'\n';
        return 'AEHL-CAL-QUEUE-1\nstatus=DONE\nstage=after-render\nformat=PNG Sequence\nchannels='+
            settings.Channels+'\nwidth=64\nheight=48\ntime='+frame+'/24\nduration=1/24\nrevision='+observed+'\n'+receipt+evidence();
)JS"
#ifdef AEHL_SIMPLEST_BRIDGE
    R"JS(    } catch (error) {
        // Never persist an exception message, object or path from the host.
        var refused=fail('script-exception');
        var code=function(value) {
            if(typeof value==='number' && value>=-2147483648 && value<=2147483647 &&
               Math.floor(value)===value) return String(value);
            return 'UNAVAILABLE';
        };
        try {
            return refused+'script_error='+code(error.number)+'\nscript_line='+code(error.line)+'\n';
        } catch (_) {return refused;}
    }
)JS"
#else
    R"JS(    } catch (_) {return fail('script-exception');}
)JS"
#endif
    R"JS(})())JS";
}
} // namespace startup_queue
