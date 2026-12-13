'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {spawnSync} = require('node:child_process');

const [binary, root] = process.argv.slice(2);
const driver = require('../experiments/diagnostic_panel.cjs');
const panelSource = fs.readFileSync(path.join(__dirname, 'fixtures/legacy-panel-v1.jsx'), 'utf8');
const identity = {
    build_id: 'test-panel-1', git_commit: 'a'.repeat(40), source_clean: true,
    target: 'aarch64-apple-darwin', version: '0.1.0',
};
const marker = 'var PANEL_IDENTITY = null; // @AEHL_PANEL_IDENTITY@';
assert.ok(panelSource.includes(marker));
const source = panelSource.replace(marker, 'var PANEL_IDENTITY = ' + JSON.stringify(identity) + ';');

function agent(directory, session, action, ...args) {
    const result = spawnSync(binary, [directory, session, action, ...args], {
        encoding: 'utf8', timeout: 3000,
    });
    assert.ifError(result.error);
    assert.equal(result.status, 0, result.stderr);
    return result.stdout.trim();
}

function bootPanel(directory, session, startTime = 1000) {
    const {File, Folder, timeout} = driver(binary, directory, session);
    const global = {};
    let registryReads = 0;
    const app = {
        scheduleTask() { return 1; },
        cancelTask() { timeout(); },
        get effects() { registryReads++; return []; },
        get project() { assert.fail('Diagnostic panel touched the project'); },
    };
    let now = startTime;
    function Clock() {}
    Clock.prototype.getTime = () => now;
    function Window() {
        this.center = this.show = () => {};
        this.add = (type, unused, text) => ({text, enabled: true, preferredSize: {}});
    }
    vm.runInNewContext(source, {
        File, Folder, Window, Panel: function () {}, app, $: {global}, Date: Clock,
    }, {filename: 'AE Hot Loader.jsx', timeout: 1000});
    const state = global.AEHotLoader_state;
    return {
        state,
        registryReads: () => registryReads,
        diagnostics: () => state.diagnosticsButton.onClick(),
        reload: () => state.button.onClick(),
        poll: () => global.AEHotLoader_pollResponse(state.requestId),
        expire: () => { now += 30001; },
    };
}


const request = path.join(root, 'A', 'request.txt');
const response = path.join(root, 'A', 'response.txt');
const panel = bootPanel(root, 'A');
bootPanel(root, 'B');
panel.reload();
assert.equal(panel.state.waiting, true);
const sent = fs.readFileSync(request, 'utf8');
assert.match(sent, /^command=get_build_identity$/m);
assert.ok(sent.includes('request_id=' + panel.state.requestId + '\n'));
const foreignRequest = path.join(root, 'B', 'request.txt');
fs.writeFileSync(foreignRequest, sent);
assert.equal(agent(root, 'B', 'serve'), 'ignored');
assert.equal(fs.readFileSync(request, 'utf8'), sent);
assert.equal(fs.readFileSync(foreignRequest, 'utf8'), sent);
assert.equal(fs.existsSync(response), false);
assert.equal(fs.existsSync(path.join(root, 'B', 'response.txt')), false);

fs.writeFileSync(request, sent.replace('command=get_build_identity', 'command=reload_plugins'));
assert.equal(agent(root, 'A', 'serve'), 'ignored');
assert.match(fs.readFileSync(request, 'utf8'), /^command=reload_plugins$/m);
assert.equal(fs.existsSync(response), false);
fs.writeFileSync(request, sent);
assert.equal(agent(root, 'A', 'serve'), 'answered');
assert.equal(fs.existsSync(request), false);
const oldResponse = fs.readFileSync(response, 'utf8');
assert.ok(oldResponse.includes('request_id=' + panel.state.requestId + '\n'));
panel.poll();
assert.equal(panel.state.waiting, false);
assert.match(panel.state.status.text, /scanning is disabled/);
assert.equal(panel.registryReads(), 0);
assert.equal(fs.existsSync(request), false);
assert.equal(fs.existsSync(response), false);

panel.diagnostics();
assert.equal(panel.state.waiting, true);
assert.equal(agent(root, 'A', 'serve'), 'answered');
const freshResponse = fs.readFileSync(response, 'utf8');
assert.notEqual(freshResponse, oldResponse);
fs.writeFileSync(response, oldResponse);
panel.poll();
assert.equal(panel.state.waiting, true);
assert.equal(fs.readFileSync(response, 'utf8'), oldResponse);
fs.writeFileSync(response, freshResponse);
panel.poll();
assert.equal(panel.state.waiting, false);
assert.match(panel.state.status.text, /Build match verified/);
assert.equal(fs.existsSync(response), false);

panel.diagnostics();
assert.equal(panel.state.waiting, true);
const timedOutId = panel.state.requestId;
assert.equal(agent(root, 'A', 'serve'), 'answered');
const lateResponse = fs.readFileSync(response, 'utf8');
fs.unlinkSync(response);
panel.expire();
panel.poll();
assert.equal(panel.state.waiting, false);
assert.match(panel.state.status.text, /timed out/);
assert.equal(fs.existsSync(request), false);
assert.equal(fs.existsSync(response), false);

const reopened = bootPanel(root, 'A', 32000);
reopened.diagnostics();
assert.notEqual(reopened.state.requestId, timedOutId);
assert.equal(reopened.state.waiting, false);
assert.match(reopened.state.status.text, /busy/i);
assert.equal(fs.existsSync(request), false);
fs.writeFileSync(response, lateResponse);
reopened.poll();
assert.equal(fs.readFileSync(response, 'utf8'), lateResponse);
assert.equal(reopened.registryReads(), 0);
// A timed-out request must stay unclaimable even if it had no claimant yet.
const delayed = path.join(root, 'unclaimed-timeout');
const delayedPanel = bootPanel(delayed, 'A');
delayedPanel.diagnostics();
assert.equal(delayedPanel.state.waiting, true);
const delayedId = delayedPanel.state.requestId;
const delayedRequest = path.join(delayed, 'A', 'request.txt');
const delayedResponse = path.join(delayed, 'A', 'response.txt');
const delayedBytes = fs.readFileSync(delayedRequest, 'utf8');
fs.unlinkSync(delayedRequest);
delayedPanel.expire();
delayedPanel.poll();
assert.equal(delayedPanel.state.waiting, false);
assert.match(delayedPanel.state.status.text, /timed out/);

const freshPanel = bootPanel(delayed, 'A', 32000);
freshPanel.diagnostics();
assert.notEqual(freshPanel.state.requestId, delayedId);
assert.equal(freshPanel.state.waiting, false);
assert.match(freshPanel.state.status.text, /busy/i);
assert.equal(fs.existsSync(delayedRequest), false);
fs.writeFileSync(delayedRequest, delayedBytes);
assert.equal(agent(delayed, 'A', 'serve'), 'ignored');
assert.equal(fs.readFileSync(delayedRequest, 'utf8'), delayedBytes);
assert.equal(fs.existsSync(delayedResponse), false);

console.log('PASS: addressed diagnostic bridge, stale response and restart guard');
