'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const bind = require('../experiments/diagnostic_binding.cjs');

const own = {pid: 1001, birth: 1710000000000001, session: 'a'.repeat(32), build: 'test-panel-1'};
const other = {pid: 1002, birth: 1710000000000002, session: 'b'.repeat(32), build: 'test-panel-1'};

function context() {
    const global = {unrelated: 'preserve'};
    return {global, vm: vm.createContext({$: {global}})};
}

function agent(host, identity) {
    return {
        ...identity,
        executeScript(script) {
            return vm.runInContext(script, host.vm, {timeout: 1000});
        },
    };
}

function assertClear(host) {
    assert.deepEqual(Reflect.ownKeys(host.global), ['unrelated']);
    assert.equal(host.global.unrelated, 'preserve');
}

test('a panel binds only to its own script context in either discovery order', () => {
    for (const foreignFirst of [false, true]) {
        const panel = context();
        const foreign = context();
        const localAgent = agent(panel, own);
        const foreignAgent = agent(foreign, other);
        const agents = foreignFirst ? [foreignAgent, localAgent] : [localAgent, foreignAgent];
        assert.deepEqual(bind(panel.global, agents), own);
        assertClear(panel);
        assertClear(foreign);
    }
});

test('absence, multiple local agents and a scripting error all prevent binding', () => {
    const panel = context();
    const foreign = context();
    assert.throws(() => bind(panel.global, []));
    assert.throws(() => bind(panel.global, [agent(foreign, other)]));
    assert.throws(() => bind(panel.global, [agent(panel, own), agent(panel, other)]));
    assert.throws(() => bind(panel.global, [
        agent(panel, own), agent(foreign, {...other, session: own.session}),
    ]));
    assert.throws(() => bind(panel.global, [agent(panel, own), agent(foreign, {
        ...other, pid: own.pid, birth: own.birth,
    })]));
    assert.throws(() => bind(panel.global, [agent(panel, own), {
        ...other,
        executeScript() { throw Error('scripting unavailable'); },
    }]));
    assertClear(panel);
    assertClear(foreign);
});

test('a correct script context cannot compensate for invalid process or session data', () => {
    const panel = context();
    for (const override of [
        {pid: 0}, {pid: '1001'}, {birth: Number.MAX_SAFE_INTEGER + 1}, {birth: 0},
        {session: ''}, {session: 'A'.repeat(32)}, {build: 'foreign-build'},
    ]) {
        assert.throws(() => bind(panel.global, [agent(panel, {...own, ...override})]));
        assertClear(panel);
    }
});

test('a previously valid result cannot bind a fresh challenge', () => {
    const panel = context();
    let previous;
    const original = agent(panel, own);
    assert.deepEqual(bind(panel.global, [{
        ...original,
        executeScript(script) {
            previous = original.executeScript(script);
            return previous;
        },
    }]), own);
    assert.ok(previous);
    assertClear(panel);
    let fresh;
    assert.throws(() => bind(panel.global, [{
        ...original,
        executeScript(script) {
            fresh = original.executeScript(script);
            return previous;
        },
    }]));
    assert.ok(fresh);
    assert.notEqual(fresh, previous);
    assertClear(panel);
    assert.deepEqual(bind(panel.global, [original]), own);
    assertClear(panel);
});

test('executing the probe twice through one adapter must not grant a binding', () => {
    const panel = context();
    const original = agent(panel, own);
    assert.throws(() => bind(panel.global, [{
        ...original,
        executeScript(script) {
            const first = original.executeScript(script);
            original.executeScript(script);
            return first;
        },
    }]));
    assertClear(panel);
});
