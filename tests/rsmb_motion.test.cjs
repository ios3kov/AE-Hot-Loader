'use strict';

const {test} = require('node:test');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const vm = require('node:vm');

const sha = '2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2';
const matchName = 'Smart Motion Blur 3.x';
function script(state, {ids = '', version = '6.4.1', digest = sha, revision = 1, deadline = 4000000000, params, universal, picked} = {}) {
    return execFileSync(process.env.RSMB_MOTION_SCRIPT,
        [String(deadline), String(revision), state, version, digest, ids, ...(params===undefined?[]:[String(params)]), ...(picked?["picked"]:universal?["universal"]:[])], {encoding: 'utf8'});
}
function host(parameterCount=14) {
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
                fx.push({matchName: name, enabled: true, numProperties: parameterCount});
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
        GetSettingsFormat:{STRING:1}, RQItemStatus:{DONE:1}, PostRenderAction:{NONE:1}};
    const run = (state, options) => vm.runInNewContext(script(state,{revision:p.revision,...options}),
        context,{timeout:1000});
    return {app,p,frames,run};
}
test('pins the four jobs and signed binary profile', () => {
    for (const options of [{version:'6.4.2'}, {digest:'0'.repeat(64)}, {ids:'foreign'}])
        assert.throws(() => script('OFF_A', options));
    for (const state of ['B','A','CHECK','OFF_B','UNKNOWN']) assert.throws(() => script(state));
});
test('refuses expired, foreign and ambiguous inputs before mutation', () => {
    const {app,p,run} = host();
    assert.match(run('OFF_A',{deadline:1}), /status=REFUSED/);
    p.file={};
    assert.match(run('OFF_A'), /status=REFUSED/);
    p.file=null;
    app.effects.push({matchName});
    assert.match(run('OFF_A'), /reason=registry/);
    assert.equal(p.revision,1);
});
test('RSMB sees the same two moving inputs as the two controls', () => {
    const {p,frames,run}=host();
    let ids='';
    for (const state of ['OFF_A','OFF_B','A','B']) {
        const text=run(state,{ids});
        assert.match(text,/status=DONE/);
        const receipt = Object.fromEntries(text.trim().split('\n').slice(1).map(line=>line.split('=')));
        assert.equal(receipt.state,state);
        assert.equal(receipt.sha256,sha);
        assert.equal(receipt.version,'6.4.1');
        assert.equal(receipt.effect,state.startsWith('OFF')?'NONE':'ON');
        assert.equal(receipt.parameters,state.startsWith('OFF')?'0':'14');
        ids=text.match(/^(?:comp|target|source|square|background)_id=\d+$/gm).join('|')+'|';
        assert.equal(p.renderQueue.numItems,0);
    }
    assert.equal(run('CHECK',{ids}),'OK');
    assert.match(run('CHECK',{ids:'wrong'}), /reason=identity/);
    assert.match(run('FINAL',{ids}), /status=REFUSED/);
    p.file={fsName:'/owned/control/Motion.aep',exists:true,length:123};
    p.dirty=true;
    assert.match(run('FINAL',{ids}), /status=REFUSED/);
    p.dirty=false;
    assert.equal(run('FINAL',{ids}),'OK');
    p.file.fsName='/other/Motion.aep';
    assert.match(run('FINAL',{ids}), /status=REFUSED/);
    p.file=null;
    p.item(1).layer(1).position.keyValue(5)[0]++;
    assert.match(run('CHECK',{ids}), /reason=motion/);
    assert.deepEqual(frames,[
        [4,24,0,'/owned/control/queue-OFF_A/control[#####].png'],
        [12,56,0,'/owned/control/queue-OFF_B/control[#####].png'],
        [4,24,1,'/owned/control/queue-A/control[#####].png'],
        [12,56,1,'/owned/control/queue-B/control[#####].png'],
    ]);
});

test('temporal probe pins the initial property count and restores the neighbouring keys',()=>{
    const {p,run,frames}=host();
    let ids='';
    const positions=()=>[12,13,14].map(i=>p.item(1).layer(1).position.keyValue(i)[0]);
    for (const state of ['OFF_A','OFF_B','A','B','CHANGE','RESTORE']) {
        const params=['OFF_A','OFF_B','A'].includes(state)?-1:14;
        if (state==='CHANGE') {
            assert.throws(()=>script(state,{ids,params:-1}));
            assert.match(run(state,{ids,params:15}),/reason=effect/);
        }
        const output=run(state,{ids,params});
        assert.match(output,/status=DONE/);
        assert.match(output,state==='CHANGE'?/scene=SQUARE8/:/scene=SQUARE4/);
        assert.match(output,state.startsWith('OFF')?/parameters=0/:/parameters=14/);
        assert.deepEqual(positions(),state==='CHANGE'?[64,72,80]:[68,72,76]);
        ids=output.match(/^(?:comp|target|source|square|background)_id=\d+$/gm).join('|')+'|';
    }
    assert.equal(run('CHECK',{ids,params:14}),'OK');
    assert.match(run('RESTORE',{ids,params:14}),/reason=motion/);
    assert.deepEqual(frames.slice(-3).map(f=>f.slice(0,3)),Array(3).fill([12,56,1]));
});
test('only the universal probe exposes bounded render exception diagnostics',()=>{
    const error={name:'Error',number:-11,line:243,message:'Cannot render /private/secret.aep ( 37 :: 2 )',
                 fileName:'/private/user.jsx',stack:'secret'};
    const refused='AEHL-CAL-QUEUE-1\nstatus=REFUSED\nstage=render\nreason=';
    function render(failure,universal=true) {
        const h=host();
        let calls=0;
        h.p.renderQueue.render=()=>{calls++; throw failure;};
        const result=h.run('OFF_A',{params:-1,universal});
        assert.equal(calls,1);
        return result;
    }
    assert.equal(render(error,false),refused+'script-exception\n');
    assert.equal(render(error),refused+'queue-render-exception\nerror_number=-11\nerror_line=243\n'+
        'error_name=Error\nerror_reason=RENDER\nerror_ae_code=37::2\n');
    for(const bad of [null, 'secret', {name:'secret',line:2**32,number:2**32,message:'secret (123456::7)'},
            {line:'12',number:'secret',get message(){throw new Error('secret');}}]) {
        assert.equal(render(bad),refused+'queue-render-exception\nerror_number=NA\nerror_line=NA\n'+
            'error_name=NA\nerror_reason=UNKNOWN\nerror_ae_code=NA\n');
    }
    for(const [message,reason] of [['render canceled','CANCELLED'],['Out of memory','MEMORY'],
            ['Output module error','OUTPUT'],['render settings','SETTINGS']]) {
        const raw=render({...error,message:message+' /secret'});
        assert.ok(raw.includes('error_reason='+reason+'\n'));
        assert.ok(!raw.includes('secret'));
    }
    const native=host(),slot=host();
    assert.equal(native.run('OFF_A',{params:-1}),slot.run('OFF_A',{params:-1,universal:true}));
});

test('picked effect renders the same instant before and after one application',()=>{
    const {p,frames,run}=host();
    let ids='';
    for(const state of ['OFF','ON','REPEAT']) {
        const raw=run(state,{ids,picked:true,params:state==='REPEAT'?14:-1});
        assert.match(raw,/status=DONE/);
        assert.ok(raw.includes('state='+state+'\n'));
        assert.match(raw,/time=12\/24/);
        assert.match(raw,/inventory_scope=PINNED_PNG/);
        ids=raw.match(/^(?:comp|target|source|square|background)_id=\d+$/gm).join('|')+'|';
        assert.equal(p.renderQueue.numItems,0);
    }
    assert.deepEqual(frames,['OFF','ON','REPEAT'].map((state,i)=>
        [12,56,+Boolean(i),'/owned/control/queue-'+state+'/control[#####].png']));
    assert.match(run('REPEAT',{ids,picked:true,params:13}),/status=REFUSED/);
    assert.equal(frames.length,3);
});


test('default scene accepts zero to 1024 JSX properties without touching any control',()=>{
    for(const parameters of [0,1,1024,1025]) {
        const {run,frames}=host(parameters);
        const options={picked:true,params:-1,ids:''};
        const off=run('OFF',options);
        options.ids=off.match(/^(?:comp|target|source|square|background)_id=\d+$/gm).join('|')+'|';
        const on=run('ON',options);
        if(parameters>1024) {
            assert.match(on,/reason=effect/);
            assert.equal(frames.length,1);
            continue;
        }
        assert.match(on,/status=DONE/);
        assert.ok(on.includes('parameters='+parameters+'\n'));
        options.params=parameters;
        assert.match(run('REPEAT',options),/status=DONE/);
        assert.equal(run('CHECK',options),'OK');
        assert.equal(frames.length,3);
    }
});
