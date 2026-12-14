'use strict';

const {test} = require('node:test');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const vm = require('node:vm');

const sha = 'a'.repeat(64);
const matchName = 'Test slot';
function script(state, {ids = '', version = '8.1.1', digest = sha, revision = 1, deadline = 4000000000, params} = {}) {
    return execFileSync(process.env.TWIXTOR_MOTION_SCRIPT,
        [String(deadline), String(revision), state, version, digest, ids, String(params===undefined?-1:params)], {encoding: 'utf8'});
}
function host() {
    class File {constructor(name) { this.fsName = name; }}
    class Folder {constructor() { this.exists = true; } getFiles() { return []; }}
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    const items = [], frames = [];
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
    const controls=[scalar('Time Remap Mode',1,0),scalar('Speed %',100,1),
        scalar('Input FPS is Out FPS',0,2),scalar('Frame Interp',1,3)];
    let id = 1;
    function layer(source) {
        const keys = [];
        const position = {
            value: [64,48], get numKeys() { return keys.length; },
            keyValue(i) { return keys[i-1][1]; }, keyTime(i) { return keys[i-1][0]; },
            setValueAtKey(i,v) { keys[i-1][1]=v; p.revision++; },
            setValueAtTime(t,v) { keys.push([t,v]); p.revision++; },
        };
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
        const om = {templates: ['_HIDDEN X-Factor 8'], applyTemplate() {},
            getSettings: () => ({Channels: 'RGB + Alpha', Format: 'PNG Sequence'})};
        p.revision++;
        return queue.current = {comp, render:true, numOutputModules:1, outputModule:()=>om,
            setSettings(v) { this.settings = v; }, getSettings() { return this.settings; },
            remove() { queue.current=null; p.revision++; }};
    }};
    queue.render = () => {
        const q = queue.current, target = q.comp.layer(1), frame = q.timeSpanStart*24;
        frames.push([frame, target.source.layer(1).position.keyValue(frame+1)[0]-16,
            target.group.numProperties, q.outputModule().file.fsName]);
        q.status=1;
    };
    const app = {project:p, effects:[{matchName}]};
    const context = {app, CompItem, FootageItem, FolderItem, File, Folder, BlendingMode:{NORMAL:1},
        PropertyValueType:{OneD:1},GetSettingsFormat:{STRING:1}, RQItemStatus:{DONE:1}, PostRenderAction:{NONE:1}};
    const run = (state, options) => vm.runInNewContext(script(state,{revision:p.revision,...options}),
        context,{timeout:1000});
    return {app,p,frames,run,controls};
}
function sequence(h,states) {
    const pos=()=>h.p.item(1).layer(1).position;
    let ids='',params=-1;
    for(const state of states) {
        const raw=h.run(state,{ids,params});
        assert.match(raw,/status=DONE/,state+' '+raw);
        const d=Object.fromEntries(raw.trim().split('\n').slice(1).map(line=>line.split('=')));
        assert.equal(d.state,state);
        assert.equal(d.version,'8.1.1');
        assert.equal(d.sha256,sha);
        assert.equal(d.parameters,state.startsWith('OFF_')?'0':'4');
        assert.equal(d.effect,state.startsWith('OFF_')?'NONE':'ON');
        const speed=state.startsWith('OFF_')?'NA':state.startsWith('FULL_')?'100':'50';
        assert.equal(d.speed,speed);
        assert.equal(d.controls,speed==='NA'?'NA':
            'Input%20FPS%20is%20Out%20FPS:test-2:1;Time%20Remap%20Mode:test-0:1;Frame%20Interp:test-3:2;Speed%20%25:test-1:'+speed);
        assert.equal(d.scene,state==='CHANGE'?'SQUARE7':'SQUARE4');
        for(let i=0;i<24;i++) assert.deepEqual(Array.from(pos().keyValue(i+1)),
            [i===7 && state==='CHANGE'?60:24+i*4,48]);
        assert.equal(h.p.renderQueue.numItems,0);
        if(state==='FULL_A') params=4;
        ids=raw.match(/^(?:comp|target|source|square|background)_id=\d+$/gm).join('|')+'|';
    }
    return {ids,params};
}
const off=['OFF_A','OFF_B','OFF_C'];
const full=[...off,'FULL_A','FULL_B','FULL_C'];
const half=[...full,'A','B','C'];
test('24 fps and explicit readback for controls, slow motion, neighbour change and restore',()=>{
    const h=host();
    const options=sequence(h,[...half,'CHANGE','RESTORE']);
    assert.deepEqual(h.frames.map(f=>f[0]),[12,13,20,12,13,20,12,13,20,13,13]);
    assert.deepEqual(h.frames.map(f=>f[1]),[56,60,88,56,60,88,56,60,88,60,60]);
    assert.equal(h.run('CHECK',options),'OK');
    h.p.file={fsName:'/owned/control/Motion.aep',exists:true,length:123};h.p.dirty=false;
    assert.equal(h.run('FINAL',options),'OK');
});
test('unknown, duplicate or unsafe controls return inventory without guessing',()=>{
    for(const change of [
        a=>a[0].value=2,a=>a[1].name='Speed',a=>a[1].enabled=false,
        a=>a[1].numKeys=1,a=>a[2].setValue=()=>{},a=>a[1].expressionEnabled=true,
        a=>a[2].name='fps',a=>a[3].name='Speed%',a=>a[0].matchName=a[1].matchName,
        a=>a[1].value=99,a=>a[1].propertyValueType=0,a=>a[3].setValue=()=>{},
        a=>a[3].enabled=false,a=>a[3].value=4,a=>a[3].name='Other'
    ]) {
        const h=host();change(h.controls);
        const result=h.run('FULL_A',sequence(h,off));
        assert.match(result,/status=REFUSED/);
        assert.match(result,/controls_diagnostic=.*test-1/);
        assert.equal(h.frames.length,3);
        assert.equal(h.p.renderQueue.numItems,0);
    }
});
test('a failed 50% write, unrelated edits or changed controls block rendering',()=>{
    const h=host(), options=sequence(h,full);
    h.controls[1].setValue=()=>{};
    assert.match(h.run('A',options),/reason=controls-readback/);
    assert.equal(h.frames.length,6);
    const other=host(), pinned=sequence(other,half);
    assert.throws(()=>script('CHANGE',{ids:pinned.ids,params:-1}));
    assert.match(other.run('CHANGE',{...pinned,params:3}),/reason=effect/);
    assert.match(other.run('RESTORE',pinned),/reason=motion/);
    other.controls[1].value=80;
    assert.match(other.run('CHANGE',pinned),/reason=speed-readback/);
    assert.equal(other.frames.length,9);
});
