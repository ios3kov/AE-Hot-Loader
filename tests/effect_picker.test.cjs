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
function run(action, auto, entries=records, picked='/unknown/Other.plugin', preselect) {
    let now=1000, code=0, chosen, problem;
    const hidden=new Set(), buttons={};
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
                return {add:dialog.add};
            },
            close(value){code=value;},
            show(){
                try {
                    action({buttons,list,hidden,choose:i=>{list.selection=i;list.onChange();},
                        wait:delta=>{now+=delta;},close:dialog.close});
                } catch(e){problem=e;}
                return code;
            },
        };
        return dialog;
    }
    function File(name){this.exists=!hidden.has(name);this.length=30;}
    File.openDialog=()=>picked && ({fsName:picked,exists:true});
    const result=vm.runInNewContext('('+source+')('+JSON.stringify(entries)+',1000,auto,preselect)',{
        auto,preselect,Window,File,Folder:File,Date:class {getTime(){return now;}},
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
        h=>h.hidden.add(records[1].binary), h=>h.wait(180000), h=>h.buttons['Choose File...'].onClick(),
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
