'use strict';

const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {test} = require('node:test');
const vm = require('node:vm');

const binary = process.env.SIMPLEST_PROJECT_SCRIPT;
assert.ok(binary, 'Set SIMPLEST_PROJECT_SCRIPT to the compiled script source helper');
const stages = ['CREATE', 'INPUT', 'BEFORE', 'AFTER', 'A', 'OFF', 'B', 'RESTART'];

function run(stage, deadline, overrides) {
    const source = execFileSync(binary, [stage, String(deadline)], {encoding: 'utf8'});
    const mutations = [];
    function mutation(name) {
        return function () {
            mutations.push(name);
            throw new Error(name);
        };
    }
    class File {
        constructor(name) { this.fsName = name; this.exists = false; }
        open() { return mutation('File.open')(); }
        remove() { return mutation('File.remove')(); }
    }
    class Folder {
        constructor(name) { this.fsName = name; this.exists = true; }
        getFiles() { return []; }
        create() { return mutation('Folder.create')(); }
    }
    class CompItem {}
    class FootageItem {}
    class FolderItem {}
    const renderQueue = {
        numItems: 0, rendering: false,
        items: {add: mutation('queue.add')},
        render: mutation('queue.render'),
    };
    const items = {addComp: mutation('project.addComp')};
    const project = {
        file: new File('/foreign/project.aep'), numItems: 0, revision: 7,
        bitsPerChannel: 8, workingSpace: '', linearBlending: false, linearizeWorkingSpace: false,
        renderQueue, items, save: mutation('project.save'), close: mutation('project.close'),
        ...overrides,
    };
    const app = {project, open: mutation('app.open'), newProject: mutation('app.newProject')};
    const response = vm.runInNewContext(source, {
        app, File, Folder, CompItem, FootageItem, FolderItem, Window: mutation('Window'),
    }, {timeout: 1000});
    return {response, mutations};
}

for (const stage of stages) {
    test(stage + ' refuses an expired request before mutation', () => {
        const result = run(stage, 1, {});
        assert.match(result.response, /status=REFUSED\n/);
        assert.match(result.response, /deadline/);
        assert.deepEqual(result.mutations, []);
    });
    test(stage + ' refuses a foreign project before mutation', () => {
        const result = run(stage, 4000000000, {});
        assert.match(result.response, /status=REFUSED\n/);
        assert.deepEqual(result.mutations, []);
    });
}
