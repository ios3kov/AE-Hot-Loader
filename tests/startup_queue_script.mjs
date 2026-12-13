import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const program=fs.readFileSync(process.argv[2],'utf8');
let cases=0;
function scenario(mode='ok', code=program) {
    const calls=[];
    class CompItem {} class FootageItem {} class FolderItem {}
    class File {constructor(path){this.fsName=path;}}
    class Folder {constructor(){this.exists=mode!=='folder-missing';} getFiles(){return mode==='output-present'?[{}]:[];}}
    const source=Object.assign(new FootageItem(),{name:'own fixture',width:64,height:48,mainSource:{color:mode==='foreign-color'?[1,0,0]:[0,0,0]}});
    const effect={matchName:'own.match',enabled:true};
    const values={'ADBE Anchor Point':[32,24], 'ADBE Position':[32,24], 'ADBE Scale':[100,100],
        'ADBE Rotate Z':0,'ADBE Opacity':100};
    const transform={property(key){return {value:values[key]};}};
    const layer={name:'own fixture',source,enabled:true,property(key){return key==='ADBE Effect Parade'?
        {numProperties:1,property(){return effect;}}:transform;}};
    const comp=Object.assign(new CompItem(),{name:'own fixture',width:64,height:48,frameRate:24,duration:1,
        pixelAspect:1,numLayers:1,resolutionFactor:[1,1],layer(){return layer;}});
    const settings={Format:'PNG Sequence',Channels:'RGB'};
    let names=mode==='template-missing'?[]:['PNG Sequence'];
    if(mode==='localized')names=['Кадр:PNG; ='];
    if(mode==='multiple')names=['Lossless','Кадр PNG','Movie'];
    if(mode==='audio')names=['Audio','Frame'];
    if(mode==='duplicate')names=['PNG Sequence','PNG Sequence'];
    if(mode==='template-count')names=Array.from({length:65},(_,i)=>'template'+i);
    if(mode==='template-name')names=['x'.repeat(129)];
    if(mode==='template-budget')names=Array.from({length:20},(_,i)=>'界'.repeat(100)+i);
    let generation=0,applications=0;
    const omState={};
    function outputModule() {
        const captured=generation;
        function current(){if(captured!==generation)throw Error('stale module');}
        return {templates:names.slice(),applyTemplate(name){current();calls.push('template');applications++;
            if(mode==='exception')throw Error('secret');generation++;
            settings.Format=mode==='wrong-format'?'QuickTime':mode==='multiple'&&name!=='Кадр PNG'?'QuickTime':'PNG Sequence';
            if(mode==='audio'){settings.Format=name==='Audio'?'WAV':'PNG Sequence';settings.Channels=name==='Audio'?undefined:'RGB';}
            if(mode==='wrong-channels')settings.Channels='Alpha';
            if(mode==='rgba-template')settings.Channels='RGB + Alpha';
            if(mode==='template-settings')settings.Format='x'.repeat(129);
            if(mode==='final-format'&&applications>names.length)settings.Format='QuickTime';
            if(mode==='final-channels'&&applications>names.length)settings.Channels='RGB + Alpha';
            if(mode==='changed-on-template')app.project={};
        },getSettings(){current();return settings;},
        set file(v){current();omState.file=v;},get file(){current();return omState.file;},
        set postRenderAction(v){current();omState.postRenderAction=v;},get postRenderAction(){current();return omState.postRenderAction;}};
    }
    const settingsAtRender=[];
    const item={comp,render:true,status:0,numOutputModules:1,outputModule,setSettings(s){calls.push('settings');this.settings=s;},
        getSettings(){return this.settings;},remove(){calls.push('remove');queue.numItems--;
            if(mode==='rollback-on-remove')p.revision=7;
            else if(mode==='invalid-on-remove')p.revision=Infinity;
            else if(mode!=='constant-revision')p.revision++;
        }};
    const queue={numItems:0,rendering:false,item(){return item;},items:{add(){calls.push('add');queue.numItems++;
        if(code!==program && mode!=='constant-revision')p.revision++;
        if(mode==='changed-on-add')app.project={};if(mode==='extra-output')item.numOutputModules=2;return item;}},render(){calls.push('render');item.status=1;
        settingsAtRender.push({enabled:effect.enabled,start:item.timeSpanStart,duration:item.timeSpanDuration,effects:item.settings.Effects});
        if(mode==='user-stopped')item.status=2;
        if(mode==='changed-on-render')app.project={};
        if(mode==='edited-on-render')values['ADBE Scale']=[50,50];
        if(mode==='rollback-on-render')p.revision=7;
        if(mode==='invalid-on-render')p.revision=NaN;
        if(mode==='render-exception')throw Error('secret');}};
    const p={file:null,bitsPerChannel:8,workingSpace:'',linearBlending:false,linearizeWorkingSpace:false,
        revision:7,numItems:2,renderQueue:queue,item(i){return i===1?comp:source;}};
    const app={project:p};
    if(mode==='saved')p.file={}; if(mode==='depth')p.bitsPerChannel=32;
    if(mode==='working-space')p.workingSpace='sRGB'; if(mode==='linear')p.linearBlending=true;
    if(mode==='queue-present')queue.numItems=1;if(mode==='rendering')queue.rendering=true;
    if(mode==='revision')p.revision=8;if(mode==='wrong-match')effect.matchName='foreign';
    if(mode==='disabled-effect')effect.enabled=false;if(mode==='disabled-layer')layer.enabled=false;
    if(mode==='transform')values['ADBE Scale']=[50,50];if(mode==='resolution')comp.resolutionFactor=[2,2];
    if(mode==='foreign-item')p.numItems=3;if(mode==='wrong-format')settings.Format='QuickTime';
    if(mode==='wrong-channels')settings.Channels='Alpha';
    if(mode==='readback')item.getSettings=()=>({Quality:'Draft',Resolution:'Full',Effects:'All On'});
    const date=class {getTime(){return mode==='expired'?4000000000000:100000;}};
    const response=vm.runInNewContext(code,{app,CompItem,FootageItem,FolderItem,File,Folder,Date:date,
        PostRenderAction:{NONE:0},RQItemStatus:{DONE:1},GetSettingsFormat:{STRING:1}},{timeout:1000});
    assert(!response.includes('secret'));
    cases++;return {calls,response,queue,item,om:omState,settingsAtRender};
}
let result=scenario();assert(result.response.includes('status=DONE\n'));
assert.deepEqual(result.calls,['add','settings','template','template','render']);
assert(result.response.includes('revision=7\n'));
assert.equal(result.queue.numItems,1);assert.equal(result.item.timeSpanStart,1/24);
assert.equal(result.item.timeSpanDuration,1/24);assert.equal(result.om.file.fsName,'/owned/output/control[#####].png');
for(const mode of ['saved','depth','working-space','linear','queue-present','rendering','revision','wrong-match',
    'disabled-effect','disabled-layer','transform','resolution','foreign-item','expired','folder-missing','output-present']) {
    result=scenario(mode);assert(result.response.includes('status=REFUSED\n'),mode);assert.deepEqual(result.calls,[],mode);
}
for(const mode of ['changed-on-add','template-missing','exception','wrong-format','wrong-channels','readback']) {
    result=scenario(mode);assert(result.response.includes('status=REFUSED\n'),mode);assert(!result.calls.includes('render'),mode);
}
for(const mode of ['user-stopped','changed-on-render','edited-on-render','render-exception']) {
    result=scenario(mode);assert(result.response.includes('status=REFUSED\n'),mode);
    assert.equal(result.calls.filter(x=>x==='render').length,1);
}
for(const mode of ['localized','multiple']) {
    result=scenario(mode);assert(result.response.includes('status=DONE\n'),mode);
    assert(result.response.includes('inventory_complete=YES\n'),mode);
    assert(result.response.includes('selected_template='+encodeURIComponent(mode==='localized'?'Кадр:PNG; =':'Кадр PNG')+'\n'));
    assert.equal(result.calls.filter(x=>x==='render').length,1);
}
for(const mode of ['duplicate','template-count','template-name','template-budget','template-settings',
    'changed-on-template','final-format','final-channels','extra-output']) {
    result=scenario(mode);assert(result.response.includes('status=REFUSED\n'),mode);
    assert(!result.calls.includes('render'),mode);
}
result=scenario('audio');assert(result.response.includes('status=DONE\n'));
assert(result.response.includes('Audio:WAV:UNAVAILABLE;'));
assert.equal(result.calls.filter(x=>x==='render').length,1);
result=scenario('wrong-format');assert(result.response.includes('PNG%20Sequence:QuickTime:RGB;'));
assert(result.response.includes('inventory_complete=YES\n'));
console.log(`QUEUE_SCRIPT_CASES=${cases} PASS; model-only; Adobe_calls=0`);


const references=process.argv.slice(3,6);
if (references.length) {
    assert.equal(references.length,3);
    for (const [i, reference] of references.entries()) {
        const code=fs.readFileSync(reference,'utf8');
        const state=['A','B','OFF'][i];
        const actual=scenario('ok',code);
        assert.match(actual.response,/status=DONE\n/);
        assert.match(actual.response,new RegExp('(?:^|\\n)state='+state+'\\n'));
        assert.match(actual.response,new RegExp('(?:^|\\n)effect='+(state==='OFF'?'OFF':'ON')+'\\n'));
        assert.equal(actual.calls.filter(x=>x==='add').length,1,state);
        assert.equal(actual.calls.filter(x=>x==='render').length,1,state);
        assert.equal(actual.calls.filter(x=>x==='remove').length,1,state);
        assert.equal(actual.queue.numItems,0,state);
        assert.deepEqual(actual.settingsAtRender,[{
            enabled:state!=='OFF',start:(state==='A'?1:2)/24,duration:1/24,
            effects:state==='OFF'?'All Off':'All On',
        }]);
        assert.match(actual.om.file.fsName,new RegExp('/queue-'+state+'/'));
        const unchanged=scenario('constant-revision',code);
        assert.match(unchanged.response,/status=DONE\n/);
        assert.match(unchanged.response,/(?:^|\n)revision=7\n/);
        assert.deepEqual(unchanged.calls,actual.calls,state);
        assert.equal(unchanged.queue.numItems,0,state);
        for (const mode of ['queue-present','rendering','rgba-template','changed-on-add','foreign-color']) {
            const rejected=scenario(mode,code);
            assert.match(rejected.response,/status=REFUSED\n/,mode);
            assert.ok(!rejected.calls.includes('render'),mode);
            assert.ok(!rejected.calls.includes('remove'),mode);
        }
        const interrupted=scenario('user-stopped',code);
        assert.match(interrupted.response,/status=REFUSED\n/);
        assert.equal(interrupted.calls.filter(x=>x==='render').length,1);
        assert.ok(!interrupted.calls.includes('remove'));
    }
    const code=fs.readFileSync(references[0],'utf8');
    for (const [mode, stage, beforeRender, afterRender, afterRemove, removed] of [
        ['rollback-on-remove','after-remove','8','8','7',true],
        ['rollback-on-render','after-render','8','7','NOT_READ',false],
        ['invalid-on-render','after-render','8','INVALID','NOT_READ',false],
        ['invalid-on-remove','after-remove','8','8','INVALID',true],
    ]) {
        const refused=scenario(mode,code);
        assert.match(refused.response,new RegExp('status=REFUSED\\nstage='+stage+'\\nreason=revision\\n'),mode);
        for (const [key, value] of Object.entries({
            revision_before:'7',revision_pre_render:beforeRender,
            revision_post_render:afterRender,revision_post_remove:afterRemove,
        })) {
            assert.match(refused.response,new RegExp('(?:^|\\n)'+key+'='+value+'\\n'),mode);
        }
        assert.equal(refused.calls.filter(x=>x==='render').length,1,mode);
        assert.equal(refused.calls.includes('remove'),removed,mode);
    }
    console.log('REFERENCE_QUEUE_SCRIPT_CASES=28 PASS; model-only; Adobe_calls=0');
}

if (process.argv[6]) {
    const code=fs.readFileSync(process.argv[6],'utf8');
    const actual=scenario('ok',code);
    assert.match(actual.response,/^AEHL-MFR-DONE\|\d+$/);
    assert.deepEqual(actual.calls,['add','settings','template','template','render','remove']);
    assert.deepEqual(actual.settingsAtRender,[{enabled:true,start:1/24,duration:23/24,effects:'All On'}]);
    assert.equal(actual.queue.numItems,0);
    assert.equal(actual.om.file.fsName,'/owned/mfr/control[#####].png');
    for(const [mode, reason] of Object.entries({
        'user-stopped':'after-render-not-done', 'changed-on-render':'after-render-project',
        'edited-on-render':'after-render-transform', 'render-exception':'render-script-exception',
    })) {
        const refused=scenario(mode,code);
        assert.equal(refused.response,'AEHL-MFR-REFUSED|'+reason,mode);
        assert(!refused.calls.includes('remove'),mode);
    }
    for(const [mode, reason] of Object.entries({
        expired:'scope-deadline', 'output-present':'scope-output-not-empty',
        'foreign-item':'scope-items', 'wrong-match':'scope-effect',
    })) {
        const refused=scenario(mode,code);
        assert.equal(refused.response,'AEHL-MFR-REFUSED|'+reason,mode);
        assert.deepEqual(refused.calls,[],mode);
    }
    console.log('MFR_QUEUE_SCRIPT_CASES=9 PASS; model-only; Adobe_calls=0');
}
