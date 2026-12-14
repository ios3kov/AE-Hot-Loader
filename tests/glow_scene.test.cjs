'use strict';

const {test} = require('node:test');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const vm = require('node:vm');

const sha = 'a'.repeat(64);
const matchName = 'Test slot';
function script(state, {ids = '', version = '1.2.3', digest = sha, revision = 1, deadline = 4000000000, params, isolated = false} = {}) {
    return execFileSync(process.env.GLOW_SCENE_SCRIPT,
        [String(deadline), String(revision), state, version, digest, ids, String(params===undefined?-1:params), ...(isolated?["isolated"]:[])], {encoding: 'utf8'});
}
function host({templates = ['_HIDDEN X-Factor 8'], settings = () =>
    ({Channels: 'RGB + Alpha', Format: 'PNG Sequence'})} = {}) {
    class File {constructor(name) { this.fsName = name; }}
    class Folder {constructor() { this.exists = true; } getFiles() { return []; }}
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    const items = [], frames = [], appliedTemplates = [];
    const queue = {
        rendering: false, current: null, get numItems() { return this.current ? 1 : 0; },
        item() { return this.current; },
    };
    const p = {
        file: null, revision: 1, renderQueue: queue, bitsPerChannel: 8, workingSpace: 'None',
        linearBlending: false, linearizeWorkingSpace: false,
        item(i) { return items[i-1]; }, get numItems() { return items.length; },
    };
    function scalar(name,value,index) {
        return {name, value, matchName:'test-'+index, propertyValueType:1, numKeys:0,
            setValue(n){this.value=n;p.revision++;}};
    }
    const controls=[scalar('Expand Borders',0,1),scalar('Brightness',2,2),
        scalar('Affect Alpha',1,3),scalar('Glow Width',96,4),scalar('Unrelated',4,5)];
    let id = 1;
    function layer(source) {
        const position = {value:[0,0], numKeys:0, setValue(v){this.value=v;p.revision++;}};
        const fx = [], group = {
            numProperties: 0, canAddProperty: name => name===matchName,
            addProperty(name) {
                p.revision++;
                this.numProperties++;
                fx.push({matchName: name, enabled: true, numProperties: controls.length,property:i=>controls[i-1]});
                return fx[0];
            },
            property(i) { return fx[i-1]; },
        };
        const transform = {
            'ADBE Position': position, 'ADBE Anchor Point': {value: [source.width/2,source.height/2]},
            'ADBE Scale': {value: [100,100]}, 'ADBE Rotate Z': {value: 0}, 'ADBE Opacity': {value: 100},
        };
        const props = {
            'ADBE Effect Parade': group, 'ADBE Mask Parade': {numProperties: 0},
            'ADBE Transform Group': {property: key => transform[key]},
        };
        return {source, id: id++, enabled: true, effectsActive: true, startTime: 0, inPoint: 0,
            outPoint: 1, stretch: 100, blendingMode: 1, property: key => props[key], position, group};
    }
    p.items = {addComp(name,width,height,pixelAspect,duration,frameRate) {
        const children = [];
        const comp = Object.assign(new CompItem(), {name,width,height,pixelAspect,duration,frameRate,
            id: id++, resolutionFactor: [1,1], layer: i => children[i-1], layers: {
                add(source) { p.revision++; children.unshift(layer(source)); return children[0]; },
                addSolid(color,label,w,h,aspect) {
                    const source = Object.assign(new FootageItem(), {width:w,height:h,pixelAspect:aspect,
                        name:label,mainSource:{color}});
                    items.push(source);
                    return this.add(source);
                },
            }});
        Object.defineProperty(comp,'numLayers',{get:()=>children.length});
        p.revision++;
        items.push(comp);
        return comp;
    }};
    queue.items = {add(comp) {
        let current, applications = 0;
        const om = {templates, applyTemplate(name) {
            appliedTemplates.push(name);
            current = name;
            applications++;
        }, getSettings: () => settings(current, applications)};
        p.revision++;
        return queue.current = {comp, render:true, numOutputModules:1, outputModule:()=>om,
            setSettings(v) { this.settings = v; }, getSettings() { return this.settings; },
            remove() { queue.current=null; p.revision++; }};
    }};
    queue.render = () => {
        const q = queue.current, target = q.comp.layer(1), frame = q.timeSpanStart*24;
        frames.push([frame, controls[0].value,
            target.group.numProperties, q.outputModule().file.fsName]);
        q.status=1;
    };
    const app = {project:p, effects:[{matchName}]};
    const context = {app, CompItem, FootageItem, FolderItem, File, Folder, BlendingMode:{NORMAL:1},
        PropertyValueType:{OneD:1},GetSettingsFormat:{STRING:1}, RQItemStatus:{DONE:1}, PostRenderAction:{NONE:1}};
    const run = (state, options) => vm.runInNewContext(script(state,{revision:p.revision,...options}),
        context,{timeout:1000});
    return {app,p,frames,run,controls,appliedTemplates};
}
function sequence(h,states) {
    let ids='',params=-1;
    for(const state of states) {
        const raw=h.run(state,{ids,params});
        assert.match(raw,/status=DONE/,state+' '+raw);
        const d=Object.fromEntries(raw.trim().split('\n').slice(1).map(line=>line.split('=')));
        assert.equal(d.state,state);
        assert.equal(d.version,'1.2.3');
        assert.equal(d.sha256,sha);
        assert.equal(d.parameters,state==='OFF'?'0':'5');
        assert.equal(d.effect,state==='OFF'?'NONE':'ON');
        const border=state==='OFF'?'NA':state==='CLIPPED'?'0':'1';
        assert.equal(d.expand,border);
        assert.equal(d.controls,border==='NA'?'NA':
            'Brightness:test-2:2;Glow%20Width:test-4:12;Affect%20Alpha:test-3:1;Expand%20Borders:test-1:'+border);
        assert.equal(d.scene,'GLOW_EDGE');
        assert.deepEqual([d.width,d.height,d.time],['192','128','12/24']);
        assert.equal(h.p.renderQueue.numItems,0);
        if(state==='CLIPPED') params=5;
        ids=raw.match(/^(?:comp|target|source|square)_id=\d+$/gm).join('|')+'|';
        assert.equal(ids.split('|').length,5);
    }
    return {ids,params};
}
test('transparent precomp at [64,32] with a six pixel source against its left edge',()=>{
    const h=host(),opts=sequence(h,['OFF','CLIPPED','EXPANDED']);
    assert.deepEqual(h.frames.map(f=>f.slice(0,3)),[[12,0,0],[12,0,1],[12,1,1]]);
    const pre=h.p.item(1),outer=h.p.item(3),solid=pre.layer(1);
    assert.deepEqual([pre.width,pre.height,pre.numLayers],[64,64,1]);
    assert.deepEqual([solid.source.width,solid.source.height,...solid.position.value],[6,6,3,32]);
    assert.deepEqual([...outer.layer(1).position.value],[96,64]);
    assert.equal(h.run('CHECK',opts),'OK');
    assert.match(h.run('FINAL',opts),/status=REFUSED/);
    h.p.file={fsName:'/owned/control/Motion.aep',exists:true,length:123};h.p.dirty=false;
    assert.equal(h.run('FINAL',opts),'OK');
    solid.position.value[0]=4;
    assert.match(h.run('FINAL',opts),/reason=layers/);
});
test('duplicate, missing, animated and mistaken controls fail closed with actual property diagnostics',()=>{
    for(const mutation of [c=>c[4].name='Expand Borders',c=>c[0].name='Expand',c=>c[0].numKeys=1,
            c=>c[0].matchName=c[1].matchName,c=>c[2].value=0,c=>c[3].value=0,c=>c[0].enabled=false,
            c=>c[0].value=2,c=>c[0].expressionEnabled=true,c=>c[1].propertyValueType=2]) {
        const h=host(),opts=sequence(h,['OFF']);
        mutation(h.controls);
        const result=h.run('CLIPPED',opts);
        assert.match(result,/status=REFUSED/);
        assert.match(result,/controls_diagnostic=.*test-2/);
        assert.equal(h.frames.length,1);
    }
});
test('refuses stale controls, identities, expired projects and ineffective expansion',()=>{
    const h=host(),opts=sequence(h,['OFF','CLIPPED']);
    for(const change of [{ids:'bad'},{params:6},{deadline:1}])
        assert.match(h.run('EXPANDED',{...opts,...change}),/status=REFUSED/);
    h.controls[0].setValue=()=>{};
    assert.match(h.run('EXPANDED',opts),/reason=expand-readback/);
    assert.equal(h.frames.length,2);
    assert.throws(()=>script('EXPANDED',{...opts,params:-1}));
    assert.throws(()=>script('UNKNOWN',opts));
});

test('an enabled Expand Borders default is reset and read back before CLIPPED',()=>{
    const h=host();
    h.controls[0].value=1;
    sequence(h,['OFF','CLIPPED','EXPANDED']);
    assert.equal(h.frames[1][1],0);
    const stuck=host(),opts=sequence(stuck,['OFF']);
    stuck.controls[0].value=1;
    stuck.controls[0].setValue=()=>{};
    assert.match(stuck.run('CLIPPED',opts),/reason=expand-readback/);
    assert.equal(stuck.frames.length,1);
});
test('parameter setter errors report only bounded diagnostics',()=>{
    const h=host(),opts=sequence(h,['OFF','CLIPPED']);
    h.controls[0].setValue=()=>{throw {number:99,line:12,message:'private filename'};};
    const result=h.run('EXPANDED',opts);
    assert.match(result,/reason=script-exception/);
    assert.match(result,/error_number=99\nerror_line=12/);
    assert.doesNotMatch(result,/private filename/);
    assert.equal(h.frames.length,2);
});
test('the narrower halo is mandatory and checked after setting Glow Width',()=>{
    const h=host(),opts=sequence(h,['OFF']);
    h.controls[3].setValue=()=>{};
    assert.match(h.run('CLIPPED',opts),/reason=width-readback/);
    assert.equal(h.frames.length,1);
});

test('isolated glow applies only its pinned PNG exporter',()=>{
    const pinned='_HIDDEN X-Factor 8';
    const h=host({templates:['HAP',pinned,pinned+' Premul'], settings:name=>
        name===pinned?{Format:'PNG Sequence',Channels:'RGB + Alpha'}:{Channels:'RGB'}});
    const raw=h.run('OFF',{isolated:true});
    assert.match(raw,/status=DONE/);
    assert.match(raw,/inventory_scope=PINNED_PNG/);
    assert.match(raw,/template_names=HAP;_HIDDEN%20X-Factor%208;_HIDDEN%20X-Factor%208%20Premul;/);
    assert.match(raw,/^templates=_HIDDEN%20X-Factor%208:PNG%20Sequence:RGB%20%2B%20Alpha;$/m);
    assert.deepEqual(h.appliedTemplates,[pinned,pinned]);
    assert.equal(h.frames.length,1);
    const normal=host({templates:['HAP',pinned],settings:()=>({Channels:'RGB'})});
    assert.match(normal.run('OFF'),/reason=template-settings/);
    assert.deepEqual(normal.appliedTemplates,['HAP']);
    assert.equal(normal.frames.length,0);
});
test('isolated glow refuses substitutes, duplicate names, malformed settings and failed readback',()=>{
    const pinned='_HIDDEN X-Factor 8';
    for(const [options, reason] of [
        [{templates:[pinned+' Premul']},'png-template-unavailable'],
        [{templates:[pinned,pinned]},'template-name'],
        [{settings:()=>({Format:'PNG Sequence',Channels:'RGB'})},'png-template-settings'],
        [{settings:()=>({Channels:'RGB + Alpha'})},'png-template-settings'],
        [{settings:(name,n)=>({Format:n===1?'PNG Sequence':'QuickTime',Channels:'RGB + Alpha'})},'settings-readback'],
    ]) {
        const h=host(options);
        const raw=h.run('OFF',{isolated:true});
        assert.match(raw,/status=REFUSED/);
        assert.match(raw,new RegExp('reason='+reason+'\\n'));
        assert.equal(h.frames.length,0,reason);
    }
});
