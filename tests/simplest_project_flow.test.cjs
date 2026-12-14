'use strict';

const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {test} = require('node:test');
const vm = require('node:vm');

const binary = process.env.SIMPLEST_PROJECT_SCRIPT;
assert.ok(binary, 'Set SIMPLEST_PROJECT_SCRIPT to the compiled script source helper');

test('owned project progresses through fresh jobs and saved-copy reopening', () => {
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    const files = new Map();
    class File {
        constructor(name) { this.fsName = name; }
        get exists() { return files.has(this.fsName); }
        get length() { return this.exists ? 1 : 0; }
    }
    class Folder {
        constructor() { this.exists = true; this.alias = false; }
        getFiles() { return []; }
    }
    const writes = [], frames = [];
    let decide = 'Apply';
    let added = 0;
    let sequence = 10;
    let now = 2000000000000;
    const app = {};
    function control(label) {
        return {
            label, children: [],
            add(_type, _bounds, text) {
                const child = control(text);
                this.children.push(child);
                return child;
            },
            notify(event) { this[event](); },
        };
    }
    function Window() {
        const dialog = control();
        let result = 0;
        dialog.close = value => { result = value; dialog.onClose(); };
        dialog.show = () => {
            if (dialog.onShow) dialog.onShow();
            else if (decide === 'Close') dialog.close(2);
            else if (decide === 'False success') dialog.close(1);
            else {
                const label = decide === 'Late success' ? 'Apply' : decide;
                const action = dialog.children[2].children.find(button => button.label === label);
                action.onClick();
                action.onClick();
                if (decide === 'Late success') now += 180000;
            }
            return result;
        };
        return dialog;
    }
    function makeProject() {
        const entries = [];
        const queue = {
            rendering: false, current: null,
            get numItems() { return this.current ? 1 : 0; },
            item() { return this.current; },
        };
        const p = {
            file: null, revision: 7, bitsPerChannel: 8, workingSpace: '',
            linearBlending: false, linearizeWorkingSpace: false, dirty: false,
            renderQueue: queue,
            get numItems() { return entries.length; },
            item(i) { return entries[i - 1]; },
            save(file) {
                writes.push(file.fsName);
                files.set(file.fsName, p);
                p.file = file;
                p.revision++;
                p.dirty = false;
            },
        };
        p.items = {
            addComp(name, width, height, pixelAspect, duration, frameRate) {
                const layers = [];
                const comp = Object.assign(new CompItem(), {
                    id: sequence++, name, width, height, pixelAspect, duration, frameRate, resolutionFactor: [1, 1],
                    layer(i) { return layers[i - 1]; },
                });
                Object.defineProperty(comp, 'numLayers', {get: () => layers.length});
                comp.layers = {
                    addSolid(color, name, width, height, pixelAspect, outPoint) {
                        const source = Object.assign(new FootageItem(), {
                            name, width, height, pixelAspect, hasVideo: true, mainSource: {color},
                        });
                        const transforms = {
                            'ADBE Position': [32, 24], 'ADBE Anchor Point': [32, 24],
                            'ADBE Scale': [100, 100], 'ADBE Rotate Z': 0, 'ADBE Opacity': 100,
                        };
                        const effects = {
                            current: null,
                            get numProperties() { return this.current ? 1 : 0; },
                            property() { return this.current; },
                            canAddProperty() { return !this.current; },
                            addProperty(matchName) {
                                added++;
                                p.revision++;
                                const parameter = {
                                    name: 'Opacity', propertyValueType: 1, numKeys: 0, value: 0,
                                    setValue(value) { this.value = value; p.revision++; },
                                };
                                return this.current = {matchName, enabled: true, property() { return parameter; }};
                            },
                        };
                        const layer = {
                            id: sequence++, source, name, outPoint, inPoint: 0,
                            blendingMode: 1, enabled: true, effectsActive: true,
                            property(key) {
                                return {
                                    'ADBE Effect Parade': effects,
                                    'ADBE Mask Parade': {numProperties: 0},
                                    'ADBE Transform Group': {
                                        property(name) {
                                            return {
                                                value: transforms[name], numKeys: 0,
                                                setValue(value) { transforms[name] = value; p.revision++; },
                                            };
                                        },
                                    },
                                }[key];
                            },
                        };
                        entries.push(source);
                        layers.unshift(layer);
                        p.revision++;
                        return layer;
                    },
                };
                entries.push(comp);
                p.revision++;
                return comp;
            },
        };
        queue.items = {
            add(comp) {
                const module = {
                    templates: ['_HIDDEN X-Factor 8'], applyTemplate() {},
                    getSettings() { return {Format: 'PNG Sequence', Channels: 'RGB + Alpha'}; },
                };
                p.revision++;
                return queue.current = {
                    comp, render: true, numOutputModules: 1,
                    outputModule() { return module; },
                    setSettings(settings) { this.settings = settings; },
                    getSettings() { return this.settings; },
                    remove() { p.revision++; queue.current = null; },
                };
            },
        };
        queue.render = () => {
            const item = queue.current;
            const effect = item.comp.layer(1).property('ADBE Effect Parade').current;
            frames.push([Math.round(item.timeSpanStart * 24), effect?.enabled ?? null,
                effect?.property().value ?? null, item.comp.layer(2).id]);
            item.status = 1;
        };
        return p;
    }
    app.project = makeProject();
    const globals = {
        app, File, Folder, CompItem, FootageItem, FolderItem, Window,
        Date: class { getTime() { return now; } }, $: {sleep(ms) { now += ms; }},
        BlendingMode: {NORMAL: 1}, PropertyValueType: {OneD: 1}, PostRenderAction: {NONE: 0},
        GetSettingsFormat: {STRING: 1}, RQItemStatus: {DONE: 1},
    };
    function run(stage) {
        const script = execFileSync(binary, [stage, '4000000000', String(app.project.revision)], {encoding: 'utf8'});
        return vm.runInNewContext(script, globals, {timeout: 1000});
    }
    function rendered(stage) {
        const result = run(stage);
        assert.match(result, /status=DONE\n/);
        assert.match(result, new RegExp('state=' + stage + '\\n'));
        const expected = {
            BEFORE: ['NONE', 'NA'], AFTER: ['NONE', 'NA'], A: ['ON', '20'],
            OFF: ['OFF', '20'], B: ['ON', '60'], RESTART: ['ON', '60'],
        }[stage];
        assert.ok(result.includes('\neffect=' + expected[0] + '\nopacity=' + expected[1] + '\n'));
        assert.equal(app.project.renderQueue.numItems, 0);
    }
    assert.match(run('BEFORE'), /status=REFUSED/);
    assert.equal(run('CREATE'), 'AEHL-PROJECT-INPUT-1\nrevision=' + app.project.revision +
        '\ncomp_id=10\ntarget_id=12\nbackground_id=11\n');
    assert.equal(run('INPUT'), 'OK');
    app.project.dirty = true;
    assert.match(run('INPUT'), /status=REFUSED/);
    app.project.dirty = false;
    app.project = makeProject();
    assert.match(run('BEFORE'), /status=REFUSED/);
    app.project = files.get('/owned/control/Input.aep');
    rendered('BEFORE');
    assert.equal(run('NEGATIVES'), 'CANCEL|CLOSE|TIMEOUT');
    assert.equal(run('CHECK'), 'OK');
    rendered('AFTER');
    for (const answer of ['Close', 'Cancel', 'False success', 'Late success']) {
        decide = answer;
        assert.match(run('A'), /status=REFUSED\n/);
        assert.equal(added, 0);
        assert.equal(frames.length, 2);
    }
    decide = 'Apply';
    for (const stage of ['A', 'OFF', 'B']) rendered(stage);
    assert.equal(run('FINAL'), 'OK');
    assert.equal(added, 1);
    assert.deepEqual(writes, ['/owned/control/Input.aep', '/owned/control/Project.aep']);
    app.project = makeProject();
    assert.match(run('RESTART'), /status=REFUSED/);
    app.project = files.get('/owned/control/Project.aep');
    rendered('RESTART');
    assert.equal(run('FINAL'), 'OK');
    assert.equal(added, 1);
    assert.equal(new Set(frames.map(frame => frame[3])).size, 1);
    assert.deepEqual(frames.map(frame => frame.slice(0, 3)), [
        [1, null, null], [2, null, null], [3, true, 20],
        [4, false, 20], [5, true, 60], [6, true, 60],
    ]);
});
