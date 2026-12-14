import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const [snapshot, ...programs] = process.argv.slice(2).map(path => fs.readFileSync(path, 'utf8'));
const savedPath = '/owned/Simplest.aep';
const match = 'AEHL.O.0123456789abcdef01234567';
const rgba = '_HIDDEN X-Factor 8';

function evaluate(program, initial, mutation) {
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    class File { constructor(path) { this.fsName = path; } }
    class Folder { constructor() { this.exists = true; } getFiles() { return []; } }

    let point = [initial.x, 24];
    const position = {
        numKeys: 0, expressionEnabled: false, dimensionsSeparated: false,
        get value() { return point.slice(); },
        setValue(value) { point = Array.from(value); project.revision++; },
    };
    const opacity = {
        name: 'Opacity', propertyValueType: 1, numKeys: 0, expressionEnabled: false, value: initial.opacity,
        setValue(value) { this.value = value; project.revision++; },
    };
    const effect = {matchName: match, enabled: true, property() { return opacity; }};
    const effects = {numProperties: 1, property() { return effect; }};
    const transform = {property(key) { return values[key]; }};
    const values = {
        'ADBE Anchor Point': {value: [32, 24]}, 'ADBE Position': position, 'ADBE Scale': {value: [100, 100]},
        'ADBE Rotate Z': {value: 0}, 'ADBE Opacity': {value: 100},
    };
    const footage = Object.assign(new FootageItem(), {
        id: 456, name: 'own fixture', width: 64, height: 48, mainSource: {color: [0, 0, 0]},
    });
    const layer = {
        id: 789, name: 'own fixture', enabled: true, source: footage,
        property(name) { return name === 'ADBE Effect Parade' ? effects : transform; },
    };
    const comp = Object.assign(new CompItem(), {
        id: 123, name: 'own fixture', width: 64, height: 48, frameRate: 24,
        duration: 1, pixelAspect: 1, numLayers: 1, resolutionFactor: [1, 1], layer() { return layer; },
    });
    const seen = [];
    const module = {
        templates: ['png', rgba + ' Premul', rgba],
        applyTemplate(name) { this.template = name; },
        getSettings() { return {Format: 'PNG Sequence', Channels: this.template === 'png' ? 'RGB' : 'RGB + Alpha'}; },
    };
    const item = {
        comp, render: true, numOutputModules: 1, outputModule() { return module; },
        setSettings(settings) { this.settings = settings; }, getSettings() { return this.settings; },
        remove() { queue.numItems--; project.revision++; },
    };
    const queue = {
        numItems: 0, rendering: false, item() { return item; },
        items: {add() { queue.numItems++; project.revision++; return item; }},
        render() {
            seen.push([item.timeSpanStart, item.timeSpanDuration, opacity.value, point[0], effect.enabled,
                item.settings.Effects, module.template]);
            item.status = 1;
        },
    };
    const project = {
        file: initial.saved ? new File(savedPath) : null, revision: 36, bitsPerChannel: 8, workingSpace: '',
        linearBlending: false, linearizeWorkingSpace: false, rootFolder: {}, numItems: 2,
        renderQueue: queue, item(index) { return index === 1 ? comp : footage; },
    };
    const changes = {
        'foreign-project': () => { project.file = new File('/foreign/Simplest.aep'); },
        'opacity-rename': () => { opacity.name = 'Gain'; },
        'opacity-changed': () => { opacity.value = 20; },
        'position-changed': () => { point[0] = 47; },
        'animated-position': () => { position.numKeys = 1; },
        'separated-position': () => { position.dimensionsSeparated = true; },
        'wrong-solid': () => { footage.mainSource.color = [1, 0, 0]; },
        'premul-only': () => { module.templates.pop(); },
        'render-error': () => { queue.render = () => { throw {number: 516, line: 112}; }; },
        'render-error-nonnumeric': () => { queue.render = () => { throw {number: 'private', line: -2147483649}; }; },
    };
    if (mutation) changes[mutation]();
    const response = vm.runInNewContext(program, {
        app: {project}, CompItem, FootageItem, FolderItem, File, Folder, PropertyValueType: {OneD: 1},
        PostRenderAction: {NONE: 0}, GetSettingsFormat: {STRING: 1}, RQItemStatus: {DONE: 1},
    }, {timeout: 1000});
    return {response, seen};
}

const states = ['A', 'B', 'REOPEN', 'OFF'];
const initial = [
    {opacity: 0, x: 32}, {opacity: 20, x: 32}, {opacity: 60, x: 48, saved: true}, {opacity: 60, x: 48, saved: true},
];
for (const [i, state] of states.entries()) {
    const program = programs[i].replace('step===4?3:step>=2?2:1', '(step===4?3:step>=2)?2:1');
    const {response, seen} = evaluate(program, initial[i]);
    const frame = [1, 2, 3, 2][i];
    const enabled = state !== 'OFF';
    assert.match(response, /status=DONE\n/);
    assert.ok(response.includes(`state=${state}\n`));
    assert.ok(response.includes(`time=${frame}/24\n`));
    assert.ok(response.includes(`scene=${i ? 'SHIFT16' : 'FULL'}\n`));
    assert.deepEqual(seen, [[frame / 24, 1 / 24, i ? 60 : 20, i ? 48 : 32, enabled,
        enabled ? 'All On' : 'All Off', rgba]], state);
}

assert.equal(evaluate(snapshot, initial[2]).response, 'AEHL-CAL-OWNED-1\n36\n123/456/789\n');
for (const mutation of ['foreign-project', 'opacity-rename', 'opacity-changed', 'position-changed',
    'animated-position', 'separated-position', 'wrong-solid']) {
    const {response, seen} = evaluate(programs[2], initial[2], mutation);
    assert.match(response, /status=REFUSED\n/, mutation);
    assert.deepEqual(seen, [], mutation);
    assert.match(evaluate(snapshot, initial[2], mutation).response, /^REFUSED:/, mutation);
}
const wrongTemplate = evaluate(programs[2], initial[2], 'premul-only');
assert.match(wrongTemplate.response, /reason=png-template-unavailable\n/);
assert.deepEqual(wrongTemplate.seen, []);
const renderError = evaluate(programs[0], initial[0], 'render-error');
assert.match(renderError.response, /status=REFUSED\nstage=render\nreason=script-exception\n/);
assert.match(renderError.response, /script_error=516\nscript_line=112\n/);
const nonnumeric = evaluate(programs[0], initial[0], 'render-error-nonnumeric');
assert.match(nonnumeric.response, /script_error=UNAVAILABLE\nscript_line=UNAVAILABLE\n/);
assert.doesNotMatch(nonnumeric.response, /private/);
