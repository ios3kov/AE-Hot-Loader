'use strict';

// Offline model of an AEGP_ExecuteScript round trip. The harness supplies a
// complete set of trusted host adapters, not a list of processes to scan.
// The SDK does not guarantee that a panel and an executed script share $.global.
// No diagnostic is sent here. The host must still check the returned identity.
const {randomBytes} = require('node:crypto');
const slot = 'AEHotLoader_bindDiagnosticV1';
const nonce = () => randomBytes(16).toString('hex');

function identity(agent) {
    const {pid, birth, session, build} = agent;
    if (!Number.isSafeInteger(pid) || pid < 1 || pid > 0x7fffffff ||
        !Number.isSafeInteger(birth) || birth < 1 ||
        typeof session !== 'string' || !/^[0-9a-f]{32}$/.test(session) ||
        session === '0'.repeat(32) || build !== 'test-panel-1' ||
        typeof agent.executeScript !== 'function') {
        throw Error('Invalid diagnostic agent identity');
    }
    return Object.freeze({pid, birth, session, build});
}

function probe(panelGlobal, agent, target) {
    const challenge = JSON.stringify(target) + ':' + nonce();
    // The reply is known to the panel callback only, never embedded in the script.
    const reply = 'bound:' + nonce();
    const absent = 'absent:' + challenge;
    let calls = 0;
    function receive(value) {
        if (++calls !== 1 || value !== challenge) throw Error('Invalid or repeated challenge');
        return reply;
    }
    if (slot in panelGlobal) throw Error('Binding already active');
    panelGlobal[slot] = receive;
    try {
        // Only this expression runs in the simulated ExtendScript host.
        const script = '(function () { var f = $.global.' + slot + ';' +
            'return typeof f === "undefined" ? ' + JSON.stringify(absent) +
            ' : f(' + JSON.stringify(challenge) + '); }())';
        const result = agent.executeScript(script);
        if (panelGlobal[slot] !== receive) throw Error('Panel callback changed');
        if (calls === 0 && result === absent) return false;
        if (calls === 1 && result === reply) return true;
        throw Error('Unverified script result');
    } finally {
        if (panelGlobal[slot] === receive) delete panelGlobal[slot];
    }
}

module.exports = function bind(panelGlobal, agents) {
    if (!Array.isArray(agents) || !agents.length) throw Error('Missing host adapters');
    const snapshot = Array.from(agents, agent => ({agent, target: identity(agent)}));
    const pids = new Set();
    const sessions = new Set();
    const matches = [];
    for (const {agent, target} of snapshot) {
        if (pids.has(target.pid) || sessions.has(target.session)) {
            throw Error('Ambiguous diagnostic agent identity');
        }
        pids.add(target.pid);
        sessions.add(target.session);
        if (probe(panelGlobal, agent, target)) matches.push(target);
    }
    if (matches.length !== 1 || snapshot.length !== agents.length ||
        snapshot.some(({agent, target}, i) => agents[i] !== agent ||
            JSON.stringify(identity(agent)) !== JSON.stringify(target))) {
        throw Error('No unique stable diagnostic agent');
    }
    return matches[0];
};
