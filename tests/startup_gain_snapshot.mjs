import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const unsaved = fs.readFileSync(process.argv[2], 'utf8');
const saved = fs.readFileSync(process.argv[3], 'utf8');

function scenario(program, mode = 'ok', job) {
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    class File { constructor(path) { this.fsName = path; } }
    class Folder { constructor() { this.exists = true; } getFiles() { return []; } }
    const gain = {propertyValueType: 1, numKeys: 0, expressionEnabled: false, value: 60};
    const effect = {matchName: 'own.gain', enabled: true, property() { return gain; }};
    const effects = {numProperties: 1, property() { return effect; }};
    const footage = Object.assign(new FootageItem(), {
        id: 456, name: 'own fixture', width: 64, height: 48, mainSource: {color: [0, 0, 0]},
    });
    const layer = {id: 789, name: 'own fixture', source: footage, enabled: true, property() { return effects; }};
    const comp = Object.assign(new CompItem(), {
        id: 123, name: 'own fixture', width: 64, height: 48, frameRate: 24,
        duration: 1, pixelAspect: 1, numLayers: 1, resolutionFactor: [1, 1], layer() { return layer; },
    });
    const items = [comp, footage];
    const project = {
        file: program === saved ? new File('/private/owned/Gain.aep') : null,
        revision: 36, numItems: items.length, bitsPerChannel: 8, workingSpace: '',
        linearBlending: false, linearizeWorkingSpace: false, rootFolder: {},
        renderQueue: {numItems: 0, rendering: false},
        item(index) { return items[index - 1]; },
    };
    const app = {project};
    if (job) {
        if (job.saved) project.file = new File('/private/owned/Gain.aep');
        else gain.setValue = value => { gain.value = value; };
        const values = {'ADBE Anchor Point': [32, 24], 'ADBE Position': [32, 24],
            'ADBE Scale': [100, 100], 'ADBE Rotate Z': 0, 'ADBE Opacity': 100};
        const transform = {property(key) { return {value: values[key]}; }};
        layer.property = key => key === 'ADBE Effect Parade' ? effects : transform;
        const module = {templates: ['png'], applyTemplate() {},
            getSettings() { return {Format: 'PNG Sequence', Channels: 'RGB'}; }};
        const item = {comp, render: true, numOutputModules: 1, outputModule() { return module; },
            setSettings(settings) { this.settings = settings; }, getSettings() { return this.settings; },
            remove() { project.renderQueue.numItems--; }};
        Object.assign(project.renderQueue, {
            item() { return item; }, items: {add() { project.renderQueue.numItems++; return item; }},
            render() {
                job.calls.push([item.timeSpanStart, item.timeSpanDuration, gain.value, effect.enabled, item.settings.Effects]);
                item.status = 1;
            },
        });
    }
    const mutations = {
        'wrong-file': () => { project.file = new File('/private/other/Gain.aep'); },
        'missing-file': () => { project.file = null; },
        'extra-item': () => { items.push({}); project.numItems++; },
        'queue': () => { project.renderQueue.numItems = 1; },
        'rendering': () => { project.renderQueue.rendering = true; },
        'depth': () => { project.bitsPerChannel = 16; },
        'gain': () => { gain.value = 20; },
        'animated': () => { gain.numKeys = 1; },
        'expression': () => { gain.expressionEnabled = true; },
        'foreign-effect': () => { effect.matchName = 'foreign.gain'; },
        'disabled-effect': () => { effect.enabled = false; },
        'wrong-source': () => { layer.source = {}; },
        'missing-comp-id': () => { delete comp.id; },
        'fractional-footage-id': () => { footage.id = 456.25; },
        'zero-layer-id': () => { layer.id = 0; },
        'nan-layer-id': () => { layer.id = NaN; },
        'changed-project': () => { Object.defineProperty(project, 'revision', { get() {
            app.project = {}; return 36;
        }}); },
        'changed-id': () => { layer.id = 999; },
    };
    if (mode !== 'ok') mutations[mode]();
    return vm.runInNewContext(program, {
        app, CompItem, FootageItem, FolderItem, File, Folder, PropertyValueType: {OneD: 1},
        PostRenderAction: {NONE: 0}, GetSettingsFormat: {STRING: 1}, RQItemStatus: {DONE: 1},
    }, {timeout: 1000});
}

assert.equal(scenario(unsaved), 'AEHL-CAL-OWNED-1\n36\n123/456/789\n');
assert.equal(scenario(saved), 'AEHL-CAL-OWNED-1\n36\n123/456/789\n');
assert.equal(scenario(saved, 'changed-id'), 'AEHL-CAL-OWNED-1\n36\n123/456/999\n');
for (const mode of [
    'wrong-file', 'missing-file', 'extra-item', 'queue', 'rendering', 'depth', 'gain', 'animated',
    'expression', 'foreign-effect', 'disabled-effect', 'wrong-source', 'missing-comp-id',
    'fractional-footage-id', 'zero-layer-id', 'nan-layer-id', 'changed-project',
]) {
    assert.match(scenario(saved, mode), /^REFUSED:/, mode);
}
for (const [i, state] of ['A', 'B', 'REOPEN', 'OFF'].entries()) {
    const program = fs.readFileSync(process.argv[4 + i], 'utf8');
    // Model ExtendScript's left grouping of the original unparenthesized selector.
    const legacy = program.replace('step===4?3:step>=2?2:1', '(step===4?3:step>=2)?2:1');
    const job = {saved: i >= 2, calls: []};
    const response = scenario(legacy, 'ok', job);
    const frame = [1, 2, 3, 2][i], enabled = state !== 'OFF';
    assert.match(response, /status=DONE\n/);
    assert.ok(response.includes('state=' + state + '\n'));
    assert.deepEqual(job.calls, [[frame / 24, 1 / 24, i ? 60 : 20, enabled, enabled ? 'All On' : 'All Off']], state);
    assert.ok(response.includes('time=' + frame + '/24\n'));
}
console.log('GAIN_SNAPSHOT_CASES=20 GAIN_QUEUE_CASES=4 PASS; model-only; Adobe_calls=0');
