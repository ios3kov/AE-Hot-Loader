'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');
const {spawn, spawnSync} = require('node:child_process');
const readline = require('node:readline');

const template = fs.readFileSync(path.join(__dirname, '../ui/AE Hot Loader.jsx'), 'utf8');
const metadata = {
    component: 'panel', schema_version: 1, source_clean: true,
    git_commit: process.env.PANEL_COMMIT_EXPECTED || 'a'.repeat(40),
    build_id: process.env.PANEL_BUILD_EXPECTED || 'test-panel-1',
    target: 'aarch64-apple-darwin', version: '0.1.0',
};
const marker = 'var PANEL_IDENTITY = null; // @AEHL_PANEL_IDENTITY@';
const stamped = process.env.PANEL_SOURCE ? fs.readFileSync(process.env.PANEL_SOURCE, 'utf8') :
    template.replace(marker, 'var PANEL_IDENTITY = ' + JSON.stringify(metadata) + ';');
const selectedReceipt = [
    'LOCAL_SNAPSHOT_READY', '7666fbbb5bc649d4bf87db9f53b8a738', '4', '58913',
    '81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b',
    'e24ea0c61846527990b04927c07e3f01aecfb9105e980e50c2e6ab7be030ec52', 'NOT_RUN',
].join(':');
const selectedSource = process.env.PANEL_SELECTED_SOURCE ?
    fs.readFileSync(process.env.PANEL_SELECTED_SOURCE, 'utf8') :
    template.replace(marker, 'var PANEL_IDENTITY = ' +
        JSON.stringify({...metadata, selected_reference: selectedReceipt}) + ';');
const mfrSource = process.env.PANEL_MFR_SOURCE ?
    fs.readFileSync(process.env.PANEL_MFR_SOURCE, 'utf8') :
    template.replace(marker, 'var PANEL_IDENTITY = ' +
        JSON.stringify({...metadata, selected_reference: selectedReceipt, mfr: true}) + ';');
const admissionSource = process.env.PANEL_ADMISSION_SOURCE ?
    fs.readFileSync(process.env.PANEL_ADMISSION_SOURCE, 'utf8') :
    template.replace(marker, 'var PANEL_IDENTITY = ' +
        JSON.stringify({...metadata, selected_reference: selectedReceipt, selected_admission: true}) + ';');

function wireWake(id) {
    return id.split('-').map((part, i) => part.padStart([16, 10, 12][i], '0')).join('-') + '\n';
}

function token({session = 'd'.repeat(32), build = metadata.build_id, commit = metadata.git_commit,
    target = metadata.target, clean = 'true', version = metadata.version, pid = 1234,
    birth = 1710000000000001} = {}) {
    return [pid, birth, session, build, commit, clean, target, version, 'diagnostics-only-v1'].join(':');
}

function panel(t, {source = stamped, scriptUI = true, scheduleFails = false, shared, startTime = 1000,
    afterOpen} = {}) {
    const root = shared || fs.mkdtempSync(path.join(os.tmpdir(), 'aehl-v2-'));
    if (!shared) t.after(() => fs.rmSync(root, {recursive: true}));
    const dir = path.join(root, 'AE Hot Loader', 'bridge');
    const wake = path.join(dir, 'diagnostic.wake');
    const scheduled = [];
    let now = startTime;
    let registryReads = 0;
    let projectReads = 0;
    function File(name) { this.fsName = name; }
    Object.defineProperties(File.prototype, {
        exists: {get() { return fs.existsSync(this.fsName); }},
        length: {get() { return fs.statSync(this.fsName).size; }},
    });
    File.prototype.open = function (mode) {
        this.fd = fs.openSync(this.fsName, mode);
        if (afterOpen) afterOpen(this.fsName, mode);
        return true;
    };
    File.prototype.read = function () { return fs.readFileSync(this.fd, 'utf8'); };
    File.prototype.write = function (text) { fs.writeFileSync(this.fd, text); return true; };
    File.prototype.close = function () { fs.closeSync(this.fd); return true; };
    File.prototype.remove = function () { fs.unlinkSync(this.fsName); return true; };
    File.prototype.rename = function (name) {
        const dest = path.join(path.dirname(this.fsName), name);
        fs.renameSync(this.fsName, dest);
        this.fsName = dest;
        return true;
    };
    function Folder(name) { this.fsName = name; }
    Object.defineProperty(Folder.prototype, 'exists', {get() { return fs.existsSync(this.fsName); }});
    Folder.prototype.create = function () { fs.mkdirSync(this.fsName, {recursive: true}); return true; };
    Folder.userData = {fsName: root};
    function Panel() { this.layout = {layout() {}}; }
    Panel.prototype.add = (type, unused, text) => ({text, enabled: true, preferredSize: {}});
    function Clock() {}
    Clock.prototype.getTime = () => now;
    const app = {
        scheduleTask(code, delay, repeat) {
            if (scheduleFails) throw Error('scheduler unavailable');
            assert.equal(repeat, false);
            const task = {code, delay, id: scheduled.length + 1, cancelled: false};
            scheduled.push(task);
            return task.id;
        },
        cancelTask(id) {
            const task = scheduled.find(task => task.id === id);
            if (task) task.cancelled = true;
        },
        get effects() { registryReads++; throw Error('unexpected registry access'); },
        get project() { projectReads++; throw Error('unexpected project access'); },
    };
    const host = {File, Folder, Panel, Date: Clock, app, panel: scriptUI ? new Panel() : {}};
    host.$ = {global: host};
    const context = vm.createContext(host);
    const run = code => vm.runInContext(code, context, {timeout: 1000});
    run('(function(){' + source + '\n}).call(panel)');
    return {
        state: host.AEHotLoader_state, host, wake, run, root, dir, scheduled,
        describe() { return this.state.status.text; },
        call(...args) {
            return typeof host.AEHLDiagnosticV2 === 'function' ?
                host.AEHLDiagnosticV2(...args) : 'refused';
        },
        tick(delay) {
            const task = scheduled.find(task => !task.cancelled && task.delay === delay);
            assert.ok(task, 'expected scheduled callback at ' + delay);
            task.cancelled = true;
            now += delay;
            run(task.code);
        },
        start(reload = false) {
            const bytes = () => fs.existsSync(wake) ? fs.readFileSync(wake, 'utf8') : null;
            const before = bytes();
            (reload ? this.state.button : this.state.diagnosticsButton).onClick();
            assert.equal(bytes(), before, 'wake must follow the button handler return');
            this.tick(1);
            const id = this.state.requestId;
            assert.match(id, /^\d+-\d+-\d+$/);
            assert.equal(fs.readFileSync(wake, 'utf8'), wireWake(id));
            return id;
        },
        checkNoScan() {
            assert.equal(fs.existsSync(path.join(dir, 'request.txt')), false);
            assert.equal(fs.existsSync(path.join(dir, 'response.txt')), false);
            assert.equal(registryReads, 0);
            assert.equal(projectReads, 0);
        },
    };
}

test('V2 panel completes only the deferred, addressed diagnostic exchange', t => {
    const h = panel(t);
    const id = h.start();
    const value = token();
    assert.equal(h.call('offer', '100-1-1', value), 'refused');
    assert.equal(h.state.waiting, true);
    assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
    assert.equal(h.call('answer', id, value), 'accepted|' + id + '|' + value);
    assert.equal(h.state.waiting, false);
    assert.equal(h.call('answer', id, value), 'refused');
    h.checkNoScan();
});

test('V2 Reload runs only the diagnostic exchange and shows the scan refusal', t => {
    const h = panel(t);
    const id = h.start(true);
    const value = token();
    assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
    assert.equal(h.call('answer', id, value), 'accepted|' + id + '|' + value);
    assert.match(h.describe(), /scanning is disabled/i);
    h.checkNoScan();
});

test('V2 selected profile requires the exact selected-resource receipt', t => {
    for (const receipt of [selectedReceipt, undefined, selectedReceipt.replace(':4:', ':3:'),
        selectedReceipt.replace(':NOT_RUN', ':PASS'), selectedReceipt + '|extra']) {
        const h = panel(t, {source: selectedSource});
        const id = h.start();
        const value = token();
        assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
        const result = h.call('answer', id, value, receipt);
        assert.equal(result, receipt === selectedReceipt ? 'accepted|' + id + '|' + value + '|' + receipt : 'refused');
        assert.equal(h.state.waiting, false);
        assert.equal(h.call('answer', id, value, selectedReceipt), 'refused');
        h.checkNoScan();
    }
});

test('V2 ordinary profile refuses a selected-resource receipt', t => {
    const h = panel(t);
    const id = h.start();
    const value = token();
    assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
    assert.equal(h.call('answer', id, value, selectedReceipt), 'refused');
    h.checkNoScan();
});

test('V2 MFR profile allows one Diagnostics and leaves all render decisions to the launcher', t => {
    for (const timeout of [false, true]) {
        const h = panel(t, {source: mfrSource, startTime: 1797189446742});
        assert.equal(h.state.button.enabled, false);
        assert.match(h.describe(), /empty test project/i);
        h.state.button.onClick();
        assert.equal(h.scheduled.length, 0);
        const id = h.start();
        const value = token();
        assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
        if (timeout) {
            h.tick(30000);
            assert.match(h.describe(), /timed out/i);
            assert.equal(h.call('answer', id, value, selectedReceipt), 'refused');
        } else {
            assert.equal(h.call('answer', id, value, selectedReceipt),
                'accepted|' + id + '|' + value + '|' + selectedReceipt);
            assert.match(h.describe(), /terminal confirms the render/i);
        }
        assert.equal(h.state.diagnosticsButton.enabled, false);
        const before = h.scheduled.length;
        h.state.diagnosticsButton.onClick();
        assert.equal(h.scheduled.length, before);
        assert.equal(fs.readFileSync(h.wake, 'utf8'), wireWake(id));
        h.checkNoScan();
    }
});

test('V2 admission profile offers one read-only check and refuses Reload and late answers', t => {
    for (const timeout of [false, true]) {
        const h = panel(t, {source: admissionSource, startTime: 1797189446742});
        assert.equal(h.state.button.enabled, false);
        assert.match(h.describe(), /checks the render queue and installed effects once/i);
        h.state.button.onClick();
        assert.equal(h.scheduled.length, 0);
        const id = h.start();
        const value = token();
        assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
        if (timeout) {
            h.tick(30000);
            assert.equal(h.call('answer', id, value, selectedReceipt), 'refused');
            assert.match(h.describe(), /timed out/i);
        } else {
            assert.equal(h.call('answer', id, value, selectedReceipt),
                'accepted|' + id + '|' + value + '|' + selectedReceipt);
            assert.match(h.describe(), /terminal confirms the check/i);
        }
        const before = h.scheduled.length;
        assert.equal(h.state.diagnosticsButton.enabled, false);
        h.state.diagnosticsButton.onClick();
        assert.equal(h.scheduled.length, before);
        assert.equal(fs.readFileSync(h.wake, 'utf8'), wireWake(id));
        h.checkNoScan();
    }
});

test('V2 panel refuses an incorrect build or incomplete identity without scanning', t => {
    for (const wrong of [{build: 'wrong'}, {commit: 'b'.repeat(40)}, {clean: 'false'},
        {target: 'other'}, {version: '9.9.9'}, {session: ''}, {pid: 0}, {birth: 0}]) {
        const h = panel(t);
        const id = h.start();
        assert.equal(h.call('offer', id, token(wrong)), 'refused', JSON.stringify(wrong));
        assert.equal(h.call('answer', id, token()), 'refused');
        h.checkNoScan();
    }
});

test('V2 panel rejects a changed session and duplicate offer for one request', t => {
    const value = token();
    for (const mode of ['changed session', 'duplicate']) {
        const h = panel(t);
        const id = h.start();
        assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
        if (mode === 'changed session') {
            assert.equal(h.call('answer', id, token({session: 'e'.repeat(32)})), 'refused');
        } else {
            assert.equal(h.call('offer', id, value), 'refused');
        }
        assert.equal(h.state.waiting, false);
        assert.equal(h.call('answer', id, value), 'refused');
        h.checkNoScan();
    }
});

test('V2 binds subsequent requests to the same agent session for this panel lifetime', t => {
    const h = panel(t);
    const first = h.start();
    const value = token();
    assert.equal(h.call('offer', first, value), 'get_build_identity|' + first + '|' + value);
    assert.equal(h.call('answer', first, value), 'accepted|' + first + '|' + value);
    const next = h.start();
    assert.notEqual(next, first);
    assert.equal(h.call('offer', next, token({session: 'e'.repeat(32)})), 'refused');
    assert.equal(h.call('answer', next, value), 'refused');
    h.checkNoScan();
});

test('V2 panel rejects an answer after timeout and a scheduler error', t => {
    const h = panel(t);
    const id = h.start();
    const value = token();
    assert.equal(h.call('offer', id, value), 'get_build_identity|' + id + '|' + value);
    h.tick(30000);
    assert.equal(h.state.waiting, false);
    assert.equal(h.call('answer', id, value), 'refused');
    const failed = panel(t, {scheduleFails: true});
    failed.state.diagnosticsButton.onClick();
    assert.equal(fs.existsSync(failed.wake), false);
    assert.equal(failed.state.waiting, false);
    h.checkNoScan();
    failed.checkNoScan();
});

test('V2 refuses raw unstamped and non-ScriptUI execution', t => {
    const raw = panel(t, {source: template});
    if (typeof raw.state?.diagnosticsButton?.onClick === 'function') raw.state.diagnosticsButton.onClick();
    assert.equal(raw.scheduled.length, 0);
    assert.equal(fs.existsSync(raw.wake), false);
    const ordinary = panel(t, {scriptUI: false});
    assert.equal(ordinary.state, undefined);
    assert.equal(fs.existsSync(ordinary.wake), false);
    assert.equal(ordinary.call('offer', '100-1-1', token()), 'refused');
});

test('V2 concurrent writes keep a complete wake for both clock lengths and write orders', async t => {
    for (const times of [[1000, 1700000000000], [1700000000000, 1000]]) {
        let b, otherId;
        const a = panel(t, {
            startTime: times[0],
            afterOpen(_name, mode) {
                if (mode === 'w') otherId = b.start();
            },
        });
        b = panel(t, {shared: a.root, startTime: times[1]});
        a.state.diagnosticsButton.onClick();
        a.tick(1);
        const id = a.state.requestId;
        assert.notEqual(id, otherId);
        assert.equal(fs.readFileSync(a.wake, 'utf8'), wireWake(id));
        assert.equal(wireWake(id).length, wireWake(otherId).length);
        assert.equal(a.call('pending', '', ''), id);
        assert.equal(b.call('pending', '', ''), otherId);
        if (process.env.AEHL_V2_RUST_DRIVER) {
            for (const host of [a, b]) {
                const result = await exchange(process.env.AEHL_V2_RUST_DRIVER, id, token(), host.run,
                    ['local-wake', a.dir]);
                assert.deepEqual(result, {code: 0, scripts: 3});
                assert.equal(host.state.waiting, false);
                assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, id, token(), host.run,
                    ['local-wake', a.dir]), {code: 1, scripts: 1});
            }
        }
        a.checkNoScan();
        b.checkNoScan();
    }
});

async function exchange(binary, id, value, evaluate, mode = []) {
    const child = spawn(binary, [id, value, ...mode], {stdio: ['pipe', 'pipe', 'inherit']});
    const timer = setTimeout(() => child.kill(), 5000);
    const ended = new Promise((resolve, reject) => {
        child.once('error', reject);
        child.once('close', (code, signal) => resolve({code, signal}));
    });
    try {
        let scripts = 0;
        for await (const line of readline.createInterface({input: child.stdout, crlfDelay: Infinity})) {
            assert.match(line, /^(?:[0-9a-f]{2})+$/);
            const result = evaluate(Buffer.from(line, 'hex').toString('utf8'));
            child.stdin.write(String(result) + '\n');
            scripts++;
        }
        const status = await ended;
        assert.equal(status.signal, null);
        return {code: status.code, scripts};
    } finally {
        clearTimeout(timer);
        child.stdin.end();
        if (child.exitCode === null && child.signalCode === null) child.kill();
    }
}

if (process.env.AEHL_V2_RUST_DRIVER) {
    test('V2 selected profile uses the production Rust exchange and rejects a forged receipt', async t => {
        const good = panel(t, {source: selectedSource});
        const goodId = good.start();
        assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, goodId, token(), good.run,
            ['local-selected', selectedReceipt]), {code: 0, scripts: 3});
        good.checkNoScan();

        const bad = panel(t, {source: selectedSource});
        const badId = bad.start();
        const evaluate = script => {
            const value = bad.run(script);
            return String(value).startsWith('accepted|') ? String(value).replace(selectedReceipt, 'forged') : value;
        };
        assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, badId, token(), evaluate,
            ['local-selected', selectedReceipt]), {code: 1, scripts: 3});
        bad.checkNoScan();

        const unavailable = panel(t, {source: selectedSource});
        const unavailableId = unavailable.start();
        assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, unavailableId, token(), unavailable.run,
            ['local-selected', "invalid');"]), {code: 1, scripts: 0});
        assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, unavailableId, token(), unavailable.run,
            ['local-selected', 'UNAVAILABLE']), {code: 1, scripts: 3});
        assert.match(unavailable.describe(), /snapshot mismatch/i);
        unavailable.checkNoScan();
    });
    test('V2 native wake distinguishes renewed signals and rejects malformed payloads', t => {
        const h = panel(t);
        h.start();
        const checked = spawnSync(process.env.AEHL_V2_RUST_DRIVER, ['wake-fixture', h.dir],
            {encoding: 'utf8', timeout: 5000});
        assert.equal(checked.status, 0, checked.stderr);
        h.checkNoScan();
    });

    test('V2 native startup preserves an early signal without replaying an old signal', t => {
        const h = panel(t);
        h.start();
        const checked = spawnSync(process.env.AEHL_V2_RUST_DRIVER, ['startup-wake-fixture', h.dir],
            {encoding: 'utf8', timeout: 5000});
        assert.equal(checked.status, 0, checked.stderr);
        h.checkNoScan();
    });

    test('V2 real Rust exchange consumes the result of each exact JSX call', async t => {
        for (const good of [true, false]) {
            const h = panel(t);
            const id = h.start();
            const value = good ? token() : token({build: 'unmatched-build'});
            const result = await exchange(process.env.AEHL_V2_RUST_DRIVER, id, value, h.run);
            assert.deepEqual(result, good ? {code: 0, scripts: 2} : {code: 1, scripts: 1});
            assert.equal(h.state.waiting, false);
            h.checkNoScan();
        }
    });

    test('V2 completes both host-local diagnostics when either panel writes the last shared wake', async t => {
        for (const foreignFirst of [false, true]) {
            const a = panel(t);
            const b = panel(t, {shared: a.root, startTime: 2000});
            const order = foreignFirst ? [b, a] : [a, b];
            const ids = order.map(h => h.start());
            assert.notEqual(ids[0], ids[1]);
            assert.equal(fs.readFileSync(a.wake, 'utf8'), wireWake(ids[1]));
            assert.ok(a.state.waiting && b.state.waiting);
            for (const [index, host] of [a, b].entries()) {
                const value = token({pid: 1234 + index, session: (index ? 'e' : 'd').repeat(32)});
                assert.deepEqual(await exchange(process.env.AEHL_V2_RUST_DRIVER, ids[1], value, host.run, ['local']),
                    {code: 0, scripts: 3});
                assert.equal(host.state.waiting, false);
                assert.match(host.describe(), /Build match verified/);
                host.checkNoScan();
            }
        }
    });
}
