'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {test} = require('node:test');

const src = fs.readFileSync(path.join(__dirname, '../ui/GenericProject.jsx'), 'utf8');
const id = '3'.repeat(32), projectPath = '/test/Fixture.aep';
const row = {name:'Test', match:'SDK Test', source:'/approved/a.plugin', version:'1.0', sha256:'a'.repeat(64)};
const versions = [row, {...row, version:'2.0', source:'/approved/b.plugin', sha256:'b'.repeat(64)}];
function setup() {
    const buttons = {}, global = {}, list = {items:[], selection:null,
        add(_, label){this.items.push({index:this.items.length, label});},
        removeAll(){this.items=[]; this.selection=null; this.onChange();}};
    let now=1000, window, type;
    function Window(kind) {
        type=kind;
        window={show(){}, close(){this.onClose();},
            add(kind, _, label) {
                if (kind === 'button') return buttons[label]={};
                if (kind === 'listbox') return list;
                return {add:this.add};
            }};
        return window;
    }
    class AVLayer {constructor() {Object.assign(this,{id:19, enabled:true, locked:false, hasVideo:true});}}
    class CompItem {constructor(){this.id=7;this.selectedLayers=[new AVLayer()];}}
    const project={revision:42,file:{fsName:projectPath},activeItem:new CompItem()};
    const context=vm.createContext({Window, AVLayer, CompItem, $:{global}, app:{project}, Date:class{getTime(){return now;}}});
    function open(session=id, end=500) {
        const result=vm.runInContext('('+src+')('+JSON.stringify(session)+','+end+',"'+projectPath+'",42)',context,{timeout:1000});
        if (result==='OPEN') assert.equal(type,'palette');
        return result;
    }
    assert.equal(open(),'OPEN');
    const send=global.AEHLGenericProject;
    function ack(op,n,data) {return send(id,op,n,data);}
    function poll() {return ack('POLL');}
    function click(name) {buttons[name].onClick();}
    function choose(index) {list.selection=list.items[index]; list.onChange();}
    function catalog(n=1, records=versions) {
        return ack('CATALOG',n,vm.runInContext('('+JSON.stringify(records)+')',context));
    }
    function reload() {
        click('Reload Plugins');
        assert.equal(poll(),'RELOAD|1|0|42');
        assert.equal(catalog(),'OK');
    }
    function bind() {
        reload();choose(1);click('Connect');
        assert.equal(poll(),'CONNECT|2|1|42|1|'+versions[1].sha256);
        assert.equal(ack('CONNECTED',2,versions[1].sha256),'OK');
    }
    return {open,global,project,list,buttons,window,send,ack,poll,click,choose,catalog,reload,bind,time(t){now=t;}};
}
const apply='Apply to Selected Layer';
test('one-shot manual intent with host acknowledgement, no project writes',()=>{
    const h=setup(), snapshot=JSON.stringify(h.project);
    assert.equal(h.poll(),'WAIT');
    h.click('Connect');h.click(apply);
    assert.equal(h.poll(),'WAIT');
    h.bind();
    assert.equal(h.buttons.Connect.enabled,false);
    assert.equal(h.buttons['Reload Plugins'].enabled,false);
    assert.equal(h.buttons[apply].enabled,true);
    h.click('Connect');h.click('Reload Plugins');
    assert.equal(h.poll(),'WAIT');
    h.click(apply);h.click(apply);
    assert.equal(h.poll(),'APPLY|3|1|42|1|'+versions[1].sha256+'|7|19');
    assert.equal(h.poll(),'WAIT');
    assert.equal(JSON.stringify(h.project),snapshot);
    h.project.revision++;
    assert.equal(h.ack('APPLIED',3),'APPLIED');
    assert.equal(h.global.AEHLGenericProject,undefined);
    assert.equal(h.poll(),'REFUSED');
});
test('refresh invalidates the version and rejects stale or foreign replies',()=>{
    const h=setup();
    assert.equal(h.open('4'.repeat(32)),'REFUSED');
    h.reload(); h.choose(1);
    assert.match(h.list.items[1].label,/2\.0/);
    h.click('Reload Plugins');
    assert.equal(h.send('4'.repeat(32),'POLL'),'REFUSED');
    assert.equal(h.poll(),'RELOAD|2|1|42');
    assert.equal(h.catalog(1),'REFUSED');
    assert.equal(h.catalog(2,[row]),'OK');
    h.click('Connect');assert.equal(h.poll(),'WAIT');
    h.choose(0);h.click('Connect');
    assert.equal(h.poll(),'CONNECT|3|2|42|0|'+row.sha256);
    assert.equal(h.ack('CONNECTED',3,versions[1].sha256),'UNKNOWN');
    assert.equal(h.poll(),'REFUSED');
});
test('empty folder is refreshable, malformed or ambiguous data is refused',()=>{
    const h=setup();
    h.click('Reload Plugins');h.poll();
    assert.equal(h.catalog(1,[]),'OK');
    assert.equal(h.buttons.Connect.enabled,false);
    for(const data of [[row,row],Array(33).fill(row),[{...row,source:'/a/../b.plugin'}],
        [{...row,sha256:'wrong'}],[{...row,name:'a\nb'}],null]) {
        const s=setup();
        s.click('Reload Plugins');s.poll();
        assert.equal(s.catalog(1,data),'CANCEL');
        assert.equal(s.poll(),'REFUSED');
    }
});
test('only a single selected unlocked enabled video layer is actionable',()=>{
    const h=setup();h.bind();
    const comp=h.project.activeItem, layer=comp.selectedLayers[0];
    for(const selection of [[],[layer,layer],[{}]]) {
        comp.selectedLayers=selection;h.click(apply);assert.equal(h.poll(),'WAIT');
    }
    comp.selectedLayers=[layer];
    for(const key of ['locked','nullLayer','adjustmentLayer','hasVideo','enabled']) {
        const before=layer[key];layer[key]=!before;h.click(apply);assert.equal(h.poll(),'WAIT');layer[key]=before;
    }
    h.click(apply);layer.id++;
    assert.equal(h.poll(),'CANCEL');
});
test('project switch, revision drift, time reversal, expiry and closure discard pending work',()=>{
    for (const change of [h=>h.project.revision++,h=>h.project.file.fsName='/other.aep',h=>h.time(500000),
        h=>h.time(500),h=>h.project.activeItem.id++,h=>h.project.activeItem=null]) {
        const h=setup();h.bind();h.click(apply);change(h);
        assert.equal(h.poll(),'CANCEL');
        assert.equal(h.global.AEHLGenericProject,undefined);
    }
    for(const cancel of [h=>h.window.close(),h=>h.click('Cancel')]) {
        const h=setup();h.bind();h.click(apply);cancel(h);assert.equal(h.poll(),'REFUSED');
    }
});
test('cancellation after dispatch never retries an uncertain host action',()=>{
    const h=setup();h.bind();h.click(apply);h.poll();
    assert.equal(h.ack('CANCEL'),'UNKNOWN');
    assert.equal(h.poll(),'REFUSED');
    assert.equal(h.ack('APPLIED',3),'REFUSED');
    assert.equal(h.open('0'.repeat(32)),'REFUSED');
    assert.equal(h.open(id,700),'REFUSED');
});
