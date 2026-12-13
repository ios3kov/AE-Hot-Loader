'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');

const [binary, root] = process.argv.slice(2);
const template = fs.readFileSync(path.join(__dirname, '../experiments/binding_probe/Panel.jsx'), 'utf8');
const build = 'a'.repeat(32);
const reply = 'b'.repeat(32);
const challenge = [build, '1234', '1710000000000001', 'c'.repeat(32), 'd'.repeat(32)].join(':');
const owner = challenge.slice(0, challenge.lastIndexOf(':'));
const script = execFileSync(binary, ['script'], {encoding: 'utf8', timeout: 1000});
const slot = 'AEHLBindingReceive';

function boot(name, {conflict, conflictWriteFails, scheduleFails, eagerScheduler,
    ticket = true, scriptUI = true} = {}) {
    const control = path.join(root, name);
    if (!fs.existsSync(control)) {
        fs.mkdirSync(control);
        fs.writeFileSync(path.join(control, 'owner.txt'), owner);
        if (ticket) fs.writeFileSync(path.join(control, 'panel.ticket'), challenge);
    }
    const ready = path.join(control, 'ready.txt');
    const oldReady = fs.existsSync(ready) ? fs.readFileSync(ready, 'utf8') : null;
    const tasks = [];
    const buttons = [];
    let now = 1000;
    let executingUI = false;
    let earlyReady = 0;
    let fileAccess = 0;
    function File(name) { fileAccess++; this.fsName = name; }
    Object.defineProperty(File.prototype, 'exists', {get() { return fs.existsSync(this.fsName); }});
    Object.defineProperty(File.prototype, 'length', {get() { return fs.statSync(this.fsName).size; }});
    File.prototype.open = function (mode) {
        if (conflictWriteFails && mode === 'w' && path.basename(this.fsName) === 'conflict.txt') return false;
        this.fd = fs.openSync(this.fsName, mode);
        return true;
    };
    File.prototype.close = function () { fs.closeSync(this.fd); return true; };
    File.prototype.read = function () { return fs.readFileSync(this.fd, 'utf8'); };
    File.prototype.write = function (value) {
        if (path.basename(this.fsName).startsWith('ready.')) {
            if (executingUI) earlyReady++;
        }
        fs.writeFileSync(this.fd, value);
        return true;
    };
    File.prototype.remove = function () {
        if (!this.exists) return false;
        fs.unlinkSync(this.fsName);
        return true;
    };
    File.prototype.rename = function (name) {
        if (name === 'ready.txt' && executingUI) earlyReady++;
        const next = path.join(control, name);
        fs.renameSync(this.fsName, next);
        this.fsName = next;
        return true;
    };
    function Clock() {}
    Clock.prototype.getTime = () => now;
    Clock.now = () => now;
    function Panel() {
        this.layout = {layout() {}};
    }
    Panel.prototype.add = function (type, unused, text) {
        const element = {text, enabled: true};
        if (type === 'button') buttons.push(element);
        return element;
    };
    const sandbox = {
        File, Date: Clock, Panel, testPanel: scriptUI ? new Panel() : {},
        app: {
            scheduleTask(code, delay, repeat) {
                if (scheduleFails) throw Error('scheduler failed');
                assert.equal(repeat, false);
                assert.ok(delay > 0);
                if (eagerScheduler) {
                    run(code);
                    return 1;
                }
                tasks.push({code, delay});
                return tasks.length;
            },
            cancelTask() {},
        },
    };
    if (conflict) sandbox[slot] = conflict;
    sandbox.$ = {global: sandbox};
    const context = vm.createContext(sandbox);
    const run = (source) => vm.runInContext(source, context, {timeout: 1000});
    const source = template.replaceAll('@BUILD@', build).replaceAll('@REPLY@', reply)
        .replaceAll('@CONTROL@', control);
    const readyContents = () => fs.existsSync(ready) ? fs.readFileSync(ready, 'utf8') : null;
    executingUI = true;
    run('(function(){' + source + '\n}).call(testPanel)');
    executingUI = false;
    assert.equal(earlyReady, 0, 'panel initialization touched ready');
    assert.equal(readyContents(), oldReady);
    assert.equal(tasks.length, 0, 'opening the panel scheduled a probe before the button click');
    return {
        control,
        sandbox,
        run,
        ready,
        fileAccess: () => fileAccess,
        activeButtons: () => buttons.filter(button => button.enabled && typeof button.onClick === 'function'),
        click() {
            const active = this.activeButtons();
            assert.equal(active.length, 1, 'expected one probe button');
            const before = readyContents();
            executingUI = true;
            active[0].onClick();
            executingUI = false;
            assert.equal(earlyReady, 0, 'handler published ready before returning');
            assert.equal(readyContents(), before);
        },
        deferred: () => tasks.length > 0,
        next() {
            assert.ok(tasks.length, 'no deferred task');
            const task = tasks.shift();
            now += task.delay;
            run(task.code);
        },
    };
}

const panel = boot('valid');
assert.equal(fs.existsSync(path.join(panel.control, 'panel.ticket')), false);
assert.equal(fs.readFileSync(path.join(panel.control, 'panel.claim'), 'utf8'), challenge);
assert.equal(panel.deferred(), false);
panel.click();
panel.next();
assert.equal(fs.readFileSync(panel.ready, 'utf8'), build + '\n');
assert.equal(panel.run(script), 'seen:' + challenge + ':' + reply);
assert.notEqual(panel.run(script), 'seen:' + challenge + ':' + reply);
panel.next();
assert.equal(Object.hasOwn(panel.sandbox, slot), false);

const invalid = boot('invalid');
invalid.click();
invalid.next();
assert.equal(invalid.sandbox[slot]('malformed'), 'refused');
assert.notEqual(invalid.run(script), 'seen:' + challenge + ':' + reply);

const foreign = () => 'foreign';
const ambiguous = boot('ambiguous', {conflict: foreign});
assert.equal(ambiguous.sandbox[slot], foreign);
assert.equal(fs.existsSync(ambiguous.ready), false);
assert.equal(fs.existsSync(path.join(ambiguous.control, 'conflict.txt')), true);

const failed = boot('scheduler-failed', {scheduleFails: true});
failed.click();
assert.equal(Object.hasOwn(failed.sandbox, slot), false);
assert.equal(fs.existsSync(failed.ready), false);

const missing = boot('missing-ticket', {ticket: false});
assert.equal(fs.existsSync(missing.ready), false);
assert.equal(fs.existsSync(path.join(missing.control, 'conflict.txt')), true);
assert.equal(missing.run(script), 'refused');

const ordinary = boot('ordinary-jsx', {scriptUI: false});
assert.equal(ordinary.fileAccess(), 0);
assert.equal(ordinary.activeButtons().length, 0);
assert.equal(ordinary.deferred(), false);
assert.equal(fs.readFileSync(path.join(ordinary.control, 'panel.ticket'), 'utf8'), challenge);
assert.equal(fs.existsSync(path.join(ordinary.control, 'panel.claim')), false);
assert.equal(ordinary.run(script), 'refused');

const unclicked = boot('no-click');
assert.equal(unclicked.activeButtons().length, 1);
assert.equal(unclicked.run(script), 'refused');

const eager = boot('eager-scheduler', {eagerScheduler: true});
eager.click();
assert.equal(fs.existsSync(eager.ready), false);
assert.equal(eager.run(script), 'refused');

for (const early of [true, false]) {
    const name = early ? 'duplicate-before-ready' : 'duplicate-after-ready';
    const first = boot(name);
    first.click();
    if (!early) {
        first.next();
        assert.equal(fs.readFileSync(first.ready, 'utf8'), build + '\n');
    }
    const second = boot(name);
    assert.notEqual(first.sandbox, second.sandbox);
    assert.equal(second.activeButtons().length, 0);
    if (early && first.deferred()) first.next();
    assert.equal(fs.existsSync(path.join(first.control, 'conflict.txt')), true);
    assert.equal(fs.readFileSync(path.join(first.control, 'panel.claim'), 'utf8'), challenge);
    if (early) assert.equal(fs.existsSync(first.ready), false);
    assert.equal(second.run(script), 'refused');
    assert.equal(first.run(script), 'refused');
}

const revocable = boot('conflict-write-failed');
revocable.click();
revocable.next();
const duplicate = boot('conflict-write-failed', {conflictWriteFails: true});
assert.equal(duplicate.activeButtons().length, 0);
assert.equal(fs.existsSync(path.join(revocable.control, 'conflict.txt')), false);
assert.equal(fs.existsSync(path.join(revocable.control, 'panel.claim')), false);
assert.equal(fs.readFileSync(path.join(revocable.control, 'panel.revoked'), 'utf8'), challenge);
assert.equal(revocable.run(script), 'refused');
assert.equal(duplicate.run(script), 'refused');

console.log('PASS: deferred binding probe, exact script, single use and refusal');
