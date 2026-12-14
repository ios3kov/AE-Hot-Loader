import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const unsaved = fs.readFileSync(process.argv[2], 'utf8');
const saved = fs.readFileSync(process.argv[3], 'utf8');

function scenario(program, mode = 'ok') {
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    class File { constructor(path) { this.fsName = path; } }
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
        app, CompItem, FootageItem, FolderItem, File, PropertyValueType: {OneD: 1},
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
console.log('GAIN_SNAPSHOT_CASES=20 PASS; model-only; Adobe_calls=0');
