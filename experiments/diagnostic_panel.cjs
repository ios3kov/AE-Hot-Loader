'use strict';
// Offline ExtendScript filesystem for the stamped JSX. The fixture, not AE,
// supplies the session and calls timeout from its mock app.cancelTask.
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

module.exports = function diagnosticPanel(binary, root, session) {
    if (!['A', 'B'].includes(session)) throw Error('Unknown fixture session');
    const dir = path.join(root, session);
    fs.mkdirSync(dir, {recursive: true});
    let pending;

    function run(operation, id, input) {
        const result = spawnSync(binary, [root, session, operation, id], {
            input, encoding: 'utf8', timeout: 5000
        });
        if (result.error) throw result.error;
        if (result.status !== 0) throw Error(result.stderr.trim() || 'Diagnostic bridge failed');
    }

    class Folder {
        constructor(name) {
            if (name !== root + '/AE Hot Loader/bridge') throw Error('Unexpected bridge path');
            this.fsName = dir;
            this.exists = true;
        }
    }
    Folder.userData = {fsName: root};

    class File {
        constructor(name) {
            if (path.dirname(name) !== dir) throw Error('Unexpected diagnostic path');
            this.fsName = name;
            this.temp = /^request\.([0-9-]+)\.tmp$/.exec(path.basename(name));
        }
        get exists() { return fs.existsSync(this.fsName); }
        get length() { return fs.statSync(this.fsName).size; }
        open(mode) {
            return mode === 'w' ? !!this.temp :
                mode === 'r' && this.fsName === path.join(dir, 'response.txt');
        }
        close() { return true; }
        write(text) {
            fs.writeFileSync(this.fsName, text, {flag: 'wx'});
            return true;
        }
        rename(name) {
            if (!this.temp || name !== 'request.txt') return false;
            try {
                run('publish', this.temp[1]);
                pending = this.temp[1];
                return true;
            } catch (error) {
                fs.rmSync(this.fsName, {force: true});
                throw error;
            }
        }
        read() {
            this.text = fs.readFileSync(this.fsName, 'utf8');
            return this.text;
        }
        remove() {
            if (this.temp) fs.unlinkSync(this.fsName);
            else {
                // JSX has already checked the request ID, status and build.
                if (!pending || !this.text) return false;
                run('accept', pending, this.text);
                pending = undefined;
            }
            return true;
        }
    }
    function timeout() {
        if (pending) run('timeout', pending);
    }
    return {File, Folder, timeout};
};
