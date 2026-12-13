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
const script = execFileSync(binary, ['script'], {encoding: 'utf8', timeout: 1000});
const slot = 'AEHLBindingReceive';

function boot(name, {conflict, scheduleFails} = {}) {
    const control = path.join(root, name);
    fs.mkdirSync(control);
    const ready = path.join(control, 'ready.txt');
    const tasks = [];
    let now = 1000;
    let returned = false;
    function File(name) { this.fsName = name; }
    Object.defineProperty(File.prototype, 'exists', {get() { return fs.existsSync(this.fsName); }});
    File.prototype.open = function (mode) { this.fd = fs.openSync(this.fsName, mode); return true; };
    File.prototype.close = function () { fs.closeSync(this.fd); return true; };
    File.prototype.write = function (value) {
        assert.ok(returned, 'ready was written before the panel returned');
        fs.writeFileSync(this.fd, value);
        return true;
    };
    File.prototype.remove = function () {
        if (!this.exists) return false;
        fs.unlinkSync(this.fsName);
        return true;
    };
    File.prototype.rename = function (name) {
        assert.ok(returned, 'ready was published before the panel returned');
        fs.renameSync(this.fsName, path.join(control, name));
        return true;
    };
    function Clock() {}
    Clock.prototype.getTime = () => now;
    Clock.now = () => now;
    const sandbox = {
        File, Date: Clock,
        app: {
            scheduleTask(code, delay, repeat) {
                if (scheduleFails) throw Error('scheduler failed');
                assert.equal(repeat, false);
                assert.ok(delay > 0);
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
    run(template.replaceAll('@BUILD@', build).replaceAll('@REPLY@', reply).replaceAll('@CONTROL@', control));
    returned = true;
    assert.equal(fs.existsSync(ready), false);
    return {
        sandbox,
        run,
        ready,
        next() {
            assert.ok(tasks.length, 'no deferred task');
            const task = tasks.shift();
            now += task.delay;
            run(task.code);
        },
    };
}

const panel = boot('valid');
panel.next();
assert.equal(fs.readFileSync(panel.ready, 'utf8'), build + '\n');
assert.equal(panel.run(script), 'seen:' + challenge + ':' + reply);
assert.notEqual(panel.run(script), 'seen:' + challenge + ':' + reply);
panel.next();
assert.equal(Object.hasOwn(panel.sandbox, slot), false);

const invalid = boot('invalid');
invalid.next();
assert.equal(invalid.sandbox[slot]('malformed'), 'refused');
assert.notEqual(invalid.run(script), 'seen:' + challenge + ':' + reply);

const foreign = () => 'foreign';
const ambiguous = boot('ambiguous', {conflict: foreign});
assert.equal(ambiguous.sandbox[slot], foreign);
assert.equal(fs.existsSync(ambiguous.ready), false);

const failed = boot('scheduler-failed', {scheduleFails: true});
assert.equal(Object.hasOwn(failed.sandbox, slot), false);
assert.equal(fs.existsSync(failed.ready), false);

console.log('PASS: deferred binding probe, exact script, single use and refusal');
