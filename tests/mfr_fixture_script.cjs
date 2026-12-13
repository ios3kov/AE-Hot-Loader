'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const source = fs.readFileSync(0, 'utf8');
const blank = {
    file: null, dirty: false, numItems: 0, bitsPerChannel: 8,
    workingSpace: 'None', linearBlending: false, linearizeWorkingSpace: false, revision: 7,
    renderQueue: Object.freeze({numItems: 0, rendering: false}),
};

function execute(fields = {}, appFields = {}) {
    const project = Object.freeze({...blank, ...fields});
    const app = Object.freeze({version: '25.6x101', buildNumber: 101, project, ...appFields});
    return vm.runInNewContext(source, {app}, {timeout: 500});
}

assert.equal(execute(), 'BLANK|7');
assert.equal(execute({workingSpace: ''}), 'BLANK|7');
assert.equal(execute({workingSpace: 'Adobe RGB'}), 'COLOR|7');
assert.equal(execute({linearBlending: true}), 'COLOR|7');
assert.equal(execute({linearizeWorkingSpace: true}), 'COLOR|7');
assert.equal(execute({}, {project: null}), 'PROJECT');
assert.equal(execute({}, {version: '26.0x101'}), 'VERSION');
assert.equal(execute({}, {buildNumber: 102}), 'VERSION');
for (const update of [
    {file: {name: 'saved.aep'}}, {dirty: true}, {numItems: 1},
    {renderQueue: {numItems: 1, rendering: false}}, {renderQueue: {numItems: 0, rendering: true}},
    {revision: 0}, {revision: 7.5}, {revision: 2 ** 53}, {revision: '7'},
]) assert.equal(execute(update), 'PROJECT');
for (const update of [
    {bitsPerChannel: 16}, {bitsPerChannel: 32},
    {workingSpace: null}, {linearBlending: null}, {linearizeWorkingSpace: null},
]) assert.equal(execute(update), 'DEPTH');
