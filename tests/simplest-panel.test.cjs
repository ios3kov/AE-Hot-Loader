'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const bundle = '/test/Unicode Илья/private/Simplest.plugin';
const executable = bundle + '/Contents/MacOS/Simplest';
const digest = '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b';

function runPanel(interact, options = {}) {
    const source = fs.readFileSync(path.join(__dirname, '../ui/Simplest.jsx'), 'utf8');
    const folders = new Map([path.dirname(bundle), bundle, bundle + '/Contents', bundle + '/Contents/MacOS']
        .map(name => [name, {exists: true, alias: false}]));
    const file = {exists: true, alias: false, length: 491600};
    const accessed = [];
    const forbidden = [];
    let elapsed = 0;
    let shown = false;
    let assertion;

    function deny(operation) {
        forbidden.push(operation);
        throw Error('Unexpected operation: ' + operation);
    }
    function Folder(name) {
        accessed.push(name);
        if (!folders.has(name)) deny('Folder ' + name);
        this.fsName = name;
    }
    Object.assign(Folder.prototype, {
        getFiles() { return deny('enumerate plugin directory'); },
        create() { return deny('create plugin directory'); },
    });
    for (const key of ['exists', 'alias']) {
        Object.defineProperty(Folder.prototype, key, {get() { return folders.get(this.fsName)[key]; }});
    }
    function File(name) {
        accessed.push(name);
        if (name !== executable) deny('File ' + name);
        this.fsName = name;
    }
    for (const key of ['exists', 'alias', 'length']) {
        Object.defineProperty(File.prototype, key, {get() { return file[key]; }});
    }
    for (const key of ['open', 'remove', 'rename', 'copy', 'execute']) {
        File.prototype[key] = () => deny('File.' + key);
    }

    function Control(type, text) {
        this.type = type;
        this.text = text;
        this.enabled = this.visible = true;
        this.children = [];
        this.preferredSize = {};
    }
    Control.prototype.add = function (type, bounds, text) {
        const item = new Control(type, text);
        this.children.push(item);
        return item;
    };
    function visibleControls(root) {
        if (!root.visible) return [];
        return [root, ...root.children.flatMap(visibleControls)];
    }
    function Window(type, title) {
        assert.equal(type, 'dialog');
        const dialog = new Control(type, title);
        let result = 0;
        dialog.center = () => {};
        dialog.close = code => { result = code; };
        dialog.show = () => {
            shown = true;
            const controls = () => visibleControls(dialog);
            const button = label => {
                const match = controls().filter(item => item.type === 'button' && item.text === label);
                assert.equal(match.length, 1, 'visible button ' + label);
                return match[0];
            };
            try {
                interact({
                    folders, file, button, controls,
                    advance(ms) { elapsed += ms; },
                    click(label) {
                        const control = button(label);
                        assert.equal(control.enabled, true, 'enabled button ' + label);
                        control.onClick();
                    },
                });
            } catch (error) {
                assertion = error;
                throw error;
            }
            return options.showResult ?? result;
        };
        return dialog;
    }
    function Clock() {}
    Clock.now = () => 1000 + elapsed;
    Clock.prototype.getTime = Clock.prototype.valueOf = Clock.now;
    const app = new Proxy({}, {
        get(_target, key) { return deny('app.' + String(key)); },
        set(_target, key) { return deny('write app.' + String(key)); },
    });
    const result = vm.runInNewContext('(' + source.trim().replace(/;$/, '') + ')(bundle, digest, project)', {
        project: options.project, bundle: options.bundle ?? bundle, digest: options.digest ?? digest, Folder, File, Window, Date: Clock, app,
    }, {timeout: 1000});
    if (assertion) throw assertion;
    assert.deepEqual(forbidden, []);
    return {result, accessed, shown};
}

function listing(h) {
    return h.controls().filter(item => item.type === 'statictext')
        .map(item => item.text).join('\n');
}

test('Reload shows the selected bundle and full digest without connecting', () => {
    const {result, accessed, shown} = runPanel(h => {
        assert.equal(h.button('Connect').enabled, false);
        assert.doesNotMatch(listing(h), /private\/Simplest\.plugin/);
        h.click('Reload Plugins');
        assert.match(listing(h), /private\/Simplest\.plugin/);
        assert.ok(listing(h).includes(digest));
        assert.equal(h.button('Connect').enabled, true);
    });
    assert.equal(shown, true);
    assert.equal(result, 'CANCEL');
    assert.ok(accessed.includes(executable));
});

test('Connect after Reload rechecks the same executable and authorizes one request', () => {
    const {result, accessed} = runPanel(h => {
        h.click('Reload Plugins');
        h.click('Connect');
    });
    assert.equal(result, 'CONNECT');
    assert.equal(accessed.filter(name => name === executable).length, 2);
});

test('Cancel after Reload leaves the selected bundle disconnected', () => {
    const {result} = runPanel(h => {
        h.click('Reload Plugins');
        h.click('Cancel');
    });
    assert.equal(result, 'CANCEL');
});

for (const [name, modify] of [
    ['missing bundle', h => { h.folders.get(bundle).exists = false; }],
    ['alias private folder', h => { h.folders.get(path.dirname(bundle)).alias = true; }],
    ['alias bundle', h => { h.folders.get(bundle).alias = true; }],
    ['alias Contents', h => { h.folders.get(bundle + '/Contents').alias = true; }],
    ['alias MacOS', h => { h.folders.get(bundle + '/Contents/MacOS').alias = true; }],
    ['missing executable', h => { h.file.exists = false; }],
    ['alias executable', h => { h.file.alias = true; }],
    ['empty executable', h => { h.file.length = 0; }],
    ['truncated executable', h => { h.file.length = 491599; }],
    ['oversize executable', h => { h.file.length = 491601; }],
]) {
    test('Reload refuses ' + name, () => {
        const {result} = runPanel(h => {
            modify(h);
            h.click('Reload Plugins');
            assert.equal(h.button('Connect').enabled, false);
            assert.ok(!listing(h).includes(digest));
        });
        assert.equal(result, 'CANCEL');
    });
}

for (const [name, modify] of [
    ['removed executable', h => { h.file.exists = false; }],
    ['substituted alias', h => { h.file.alias = true; }],
    ['changed executable length', h => { h.file.length += 1; }],
    ['expired dialog', h => { h.advance(60001); }],
]) {
    test('Connect refuses ' + name + ' after a successful Reload', () => {
        const {result} = runPanel(h => {
            h.click('Reload Plugins');
            modify(h);
            h.click('Connect');
        });
        assert.equal(result, 'CANCEL');
    });
}

test('A successful dialog return cannot substitute for Connect', () => {
    const {result} = runPanel(h => {
        h.click('Reload Plugins');
    }, {showResult: 1});
    assert.equal(result, 'CANCEL');
});

test('Repeated callbacks cannot bypass the one-shot selection', () => {
    const {result, accessed} = runPanel(h => {
        h.click('Reload Plugins');
        assert.equal(h.button('Reload Plugins').enabled, false);
        h.button('Reload Plugins').onClick();
        h.click('Connect');
        assert.equal(h.button('Connect').enabled, false);
        h.button('Connect').onClick();
    });
    assert.equal(result, 'CONNECT');
    assert.equal(accessed.filter(name => name === executable).length, 2);
});

for (const [name, options] of [
    ['another bundle', {bundle: '/test/Unicode Илья/private/Unrelated.plugin'}],
    ['another valid-looking digest', {digest: 'a'.repeat(64)}],
]) {
    test('Panel refuses ' + name + ' without probing the filesystem', () => {
        const {result, accessed} = runPanel(h => {
            if (h.button('Reload Plugins').enabled) h.click('Reload Plugins');
            assert.equal(h.button('Connect').enabled, false);
        }, options);
        assert.equal(result, 'CANCEL');
        assert.deepEqual(accessed, []);
    });
}

test('Project preloads the verified listing and requires Connect within 180 seconds', () => {
    function choose(elapsed, connect) {
        return runPanel(h => {
            assert.ok(listing(h).includes(digest));
            h.advance(elapsed);
            if (connect) h.click('Connect');
        }, {project: true}).result;
    }
    assert.equal(choose(1, false), 'CANCEL');
    assert.equal(choose(179999, true), 'CONNECT');
    assert.equal(choose(180000, true), 'CANCEL');
});
