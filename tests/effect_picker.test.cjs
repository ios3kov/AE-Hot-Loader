'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../ui/EffectPicker.jsx'), 'utf8');
function effect(name, byte) {
    const bundle = '/owned/' + name + '.plugin';
    return {name, bundle, binary:bundle+'/Contents/MacOS/'+name,
        match:name+'.plugin.v1', version:'1.0', sha256:byte.repeat(64)};
}
const records=[effect('First','a'),effect('Second','b')];
function run(action, auto, entries=records, picked='/unknown/Other.plugin', preselect,candidates,pickRender) {
    let now=1000, code=0, chosen, problem;
    const hidden=new Set(), buttons={}, labels=[];
    const list={
        items:[], removeAll(){this.items=[]; this.selection=null;},
        add(type,label){this.items.push({index:this.items.length,label});},
        get selection(){return chosen;}, set selection(value){chosen=this.items[value];},
    };
    function Window(){
        const dialog={
            add(type,_,name) {
                if(type==='button') return buttons[name]={enabled:true};
                if(type==='listbox') return list;
                if(type==='statictext') {
                    const label={text:name};
                    labels.push(label);
                    return label;
                }
                return {add:dialog.add};
            },
            close(value){code=value;},
            show(){
                try {
                    action({buttons,list,hidden,labels,choose:i=>{list.selection=i;list.onChange();},
                        wait:delta=>{now+=delta;},close:dialog.close});
                } catch(e){problem=e;}
                return code;
            },
        };
        return dialog;
    }
    function File(name){this.exists=!hidden.has(name);this.length=30;}
    File.openDialog=()=>picked && ({fsName:picked,exists:true});
    const result=vm.runInNewContext('('+source+')('+JSON.stringify(entries)+',1000,auto,preselect,'+JSON.stringify(candidates)+',pickRender)',{
        auto,preselect,pickRender,Window,File,Folder:File,Date:class {getTime(){return now;}},
    },{timeout:1000});
    if(problem) throw problem;
    return result;
}
test('manual selection uses the original record index after a reload',()=>{
    assert.equal(run(({buttons,list,choose,hidden})=>{
        assert.equal(buttons.Connect.enabled,false);
        hidden.add(records[0].binary);
        buttons['Reload Plugins'].onClick();
        assert.equal(list.items.length,1);
        choose(0);
        buttons.Connect.onClick();
    }),'CONNECT|1|'+records[1].sha256);
});
test('file changes, timeout, unverified browsing, cancellation and false modal success fail closed',()=>{
    for(const act of [
        h=>h.hidden.add(records[1].binary), h=>h.wait(590000), h=>h.buttons['Choose File...'].onClick(),
        h=>h.buttons.Cancel.onClick(), h=>h.buttons['Reload Plugins'].onClick(),
    ]) assert.equal(run(h=>{h.choose(1);act(h);h.buttons.Connect.onClick();}),'CANCEL');
    assert.equal(run(h=>h.close(1)),'CANCEL');
});
test('diagnostic selection requires a valid index and profile',()=>{
    assert.equal(run(null,0),'CONNECT|0|'+records[0].sha256);
    for(const index of [-1,2,'0',true,null]) assert.equal(run(null,index),'CANCEL');
    for(const change of [{sha256:'bad'},{binary:'/unverified'},{name:'bad\nname'}])
        assert.equal(run(null,0,[{...records[0],...change}]),'CANCEL');
});

test('Browse resolves the original path to the verified private record',()=>{
    const source='/test source/Third.plugin';
    const entry={...effect('Third','c'),source};
    for(const picked of [source,source+'/Contents/MacOS/Third']) {
        assert.equal(run(h=>{
            h.buttons['Choose File...'].onClick();
            h.buttons.Connect.onClick();
        },undefined,[entry],picked),'CONNECT|0|'+entry.sha256);
    }
});

test('runtime picker returns only an untrusted candidate, never a connection',()=>{
    const path='/Input Library/Test.plugin';
    for(const name of [path, path+'/Contents/MacOS/Test'])
        assert.equal(run(null,undefined,[],name),path);
    for(const name of [null,'name.plugin','/a/../b.plugin','/a%20b.plugin','/a.plugin/Contents/Info.plist',
                        '/a//b.plugin','/a.plugin\n','/Тест.plugin','/a.plugin/Contents/MacOS/../x'])
        assert.equal(run(null,undefined,[],name),'CANCEL');
    assert.equal(run(null,0,[],path),'CANCEL');
});
test('runtime confirmation requires an explicit click on the verified record',()=>{
    const source='/Input Library/Test.plugin';
    const item={...effect('Test','e'),source};
    assert.equal(run(h=>h.close(1),undefined,[item],source,true),'CANCEL');
    assert.equal(run(h=>h.buttons.Connect.onClick(),undefined,[item],source,true),'CONNECT|0|'+item.sha256);
});

test('folder selection needs a click and rechecks the chosen bundle',()=>{
    const paths=['/Plug ins/A.plugin','/Plug ins/B.plugin'];
    const runList=action=>run(action,undefined,[],null,undefined,paths);
    const pick=h=>h.buttons['B.plugin'].onClick();
    assert.equal(runList(h=>{h.wait(200000);pick(h);}),paths[1]);
    for(const act of [h=>h.close(1),h=>h.buttons.Cancel.onClick(),h=>{h.wait(590000);pick(h);},
                      h=>{h.hidden.add(paths[1]);pick(h);},h=>{pick(h);h.hidden.add(paths[1]);}])
        assert.equal(runList(act),'CANCEL');
    assert.equal(run(pick,0,[],null,undefined,paths),'CANCEL');
    assert.equal(run(pick,undefined,records,null,undefined,paths),'CANCEL');
});
test('large folder offers a list, invalid catalogs never fall back to browsing',()=>{
    const paths=Array.from({length:33},(_,i)=>'/Input/'+(i+10)+'.plugin');
    assert.equal(run(h=>{
        const next=h.buttons['Verify Selection'];
        assert.equal(next.enabled,false);
        h.choose(31);
        next.onClick();
    },undefined,[],null,undefined,paths.slice(0,32)),paths[31]);
    for(const invalid of [[],null,paths,[paths[0],paths[0]],[paths[1],paths[0]],
            [paths[0],'/Other/File.plugin'],['/a/../b.plugin'],['/a/%b.plugin'],['/a/б.plugin']])
        assert.equal(run(()=>assert.fail('unexpected dialog'),undefined,[],paths[0],undefined,invalid),'CANCEL');
});
test('pick render verifies a new path after ready and separately confirms rendering',()=>{
    const outside='/new/Another.plugin';
    for(const paths of [[],['/old/Other.plugin']]) {
        const result=run(({buttons})=>buttons['Choose another .plugin...'].onClick(),
            undefined,[],outside,undefined,paths,true);
        assert.equal(result,outside);
    }
    const choice=run(({buttons})=>buttons['Other.plugin'].onClick(),undefined,[],null,
        undefined,['/old/Other.plugin'],true);
    assert.equal(choice,'/old/Other.plugin');
    const result=run(({buttons})=>buttons['Connect and render'].onClick(),
        undefined,[records[1]],null,true,undefined,true);
    assert.equal(result,'CONNECT|0|'+records[1].sha256);
    assert.equal(run(()=>{},0,[records[0]],null,true,undefined,true),'CANCEL');
    assert.equal(run(()=>{},undefined,[records[0]],null,true,undefined,true),'CANCEL');
});
test('staging after ready requires a separate explicit reload',()=>{
    const stage=action=>run(action,undefined,[],null,undefined,undefined,true);
    const reload=h=>h.buttons['Reload Plugins'].onClick();
    assert.equal(stage(reload),'RELOAD');
    for(const action of [h=>h.close(1),h=>h.buttons.Cancel.onClick(),
            h=>{h.buttons.Cancel.onClick();reload(h);},
            h=>{h.wait(590000);reload(h);},h=>{reload(h);h.wait(590000);}]){
        assert.equal(stage(action),'CANCEL');
    }
});

test('class metadata is secondary to confirmation and describes the selected slot',()=>{
    const item={...effect('Previously Unknown','c'),slot:8191,flags:0xffffffff,flags2:0x400};
    const result=run(({labels,buttons})=>{
        assert.match(labels[0].text,/matching slot.*Test the effect/);
        assert.equal(labels[1].text,'Slot 8191    Smart Render    PiPL ffffffff / 00000400');
        assert.ok(labels.some(x=>x.text.includes('one frame without the effect')));
        buttons['Connect and render'].onClick();
    },undefined,[item],null,true,undefined,true);
    assert.equal(result,'CONNECT|0|'+item.sha256);
    for(const fields of [{slot:-1},{slot:8192},{slot:1.5},{flags:undefined},{flags2:-1},
                         {flags2:'1024'},{flags:4294967296},{flags2:4294967296}]) {
        const refused=run(({labels,buttons})=>{
            assert.ok(labels.some(x=>x.text.includes('slot details are invalid')));
            assert.equal(buttons['Connect and render'].enabled,false);
            buttons['Connect and render'].onClick();
        },undefined,[{...item,...fields}],null,true,undefined,true);
        assert.equal(refused,'CANCEL');
    }
});

test('the catalog window points to the per-file refusal report',()=>{
    assert.equal(run(({labels,buttons})=>{
        assert.ok(labels.some(x=>x.text.includes('Terminal')&&x.text.includes('skipped files')));
        buttons.Cancel.onClick();
    },undefined,[],null,undefined,[],true),'CANCEL');
});
