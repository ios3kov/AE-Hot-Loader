// An empty list asks for a candidate only. The launcher inspects that source
// before the observer supplies the verified copy for a separate confirmation.
(function effectPicker(records, deadline, diagnosticIndex, preselect, candidates, pickRender) {
    try {
        if (!(records instanceof Array) || records.length > 256 ||
            typeof deadline !== "number" || !isFinite(deadline) || deadline !== Math.floor(deadline))
            return "CANCEL";
        if (pickRender !== undefined && pickRender !== true) return "CANCEL";
        if (pickRender && (diagnosticIndex !== undefined ||
            (records.length && (records.length !== 1 || preselect !== true)))) return "CANCEL";
        var start = new Date().getTime();
        var limit = 590;
        function fresh() {
            var now = new Date().getTime();
            return now >= start && now - start < limit * 1000 && now / 1000 < deadline;
        }
        function clean(value, limit) {
            return typeof value === "string" && value.length > 0 && value.length <= limit &&
                !/[\x00-\x1f\x7f\u2028\u2029\u202a-\u202e\u2066-\u2069]/.test(value);
        }
        function chooseBundle() {
            if (!fresh()) return "CANCEL";
            var choice = File.openDialog("Choose an effect (.plugin) or its executable in Contents/MacOS");
            if (!choice || choice.alias || !fresh()) return "CANCEL";
            var path = choice.fsName;
            if (!clean(path, 1100) || /[^ -~]|%|\/\.|\/\/|\\/.test(path)) return "CANCEL";
            var parts = /^(\/.+\.plugin)(?:\/Contents\/MacOS\/[^\/]+)?$/.exec(path);
            if (!parts || parts[1].length > 1024 || (path !== parts[1] && !choice.exists)) return "CANCEL";
            var bundle = new Folder(parts[1]);
            if (!bundle.exists || bundle.alias || !fresh()) return "CANCEL";
            return parts[1];
        }
        // Only direct children supplied by the launcher. No directory enumeration
        // or execution here. The verified copy still needs a separate Connect.
        function pickListed(paths) {
            if (!(paths instanceof Array) || (!paths.length && !pickRender) || paths.length > 32 ||
                records.length || diagnosticIndex !== undefined || preselect !== undefined || !fresh())
                return "CANCEL";
            var root = "", names = [], i, selectedPath = "", finished = false;
            for (i=0; i<paths.length; i++) {
                var value = paths[i];
                if (!clean(value,1024) || /[^ -~]|%|\/\.|\/\/|\\/.test(value)) return "CANCEL";
                var part = /^(\/.+)\/([^\/]+\.plugin)$/.exec(value);
                if (!part || (i && (root !== part[1] || paths[i-1] >= value))) return "CANCEL";
                root = part[1];
                names.push(part[2]);
            }
            var dialog = new Window("dialog", "AE Hot Loader");
            dialog.orientation = "column";
            dialog.alignChildren = ["fill", "top"];
            dialog.add("statictext", undefined, "Choose an effect to verify");
            var location = dialog.add("statictext", undefined, root || "Choose a .plugin file to verify.", {multiline:true});
            location.preferredSize = [480,42];
            function validPath(path) {
                // The host can be denied read access to an installed package.
                // The launcher independently verifies the selected path and copy.
                if (pickRender) return fresh();
                var folder = new Folder(path);
                return folder.exists && !folder.alias && fresh();
            }
            function pick(index) {
                if (finished) return;
                finished = true;
                try {
                    if (typeof index === "number" && index >= 0 && index < paths.length &&
                        validPath(paths[index])) selectedPath = paths[index];
                } catch (_) { selectedPath = ""; }
                dialog.close(selectedPath ? 1 : 2);
            }
            function button(index) {
                var action = dialog.add("button", undefined, names[index]);
                action.helpTip = paths[index];
                action.onClick = function () { pick(index); };
            }
            if (names.length <= 8) {
                for (i=0; i<names.length; i++) button(i);
            } else {
                var menu = dialog.add("listbox", undefined, [], {multiselect:false});
                menu.preferredSize = [480,210];
                for (i=0; i<names.length; i++) menu.add("item", names[i]);
                var next = dialog.add("button", undefined, "Verify Selection");
                next.enabled = false;
                menu.onChange = function () { next.enabled = !!menu.selection; };
                next.onClick = function () { if (menu.selection) pick(menu.selection.index); };
            }
            if (pickRender) {
                var other = dialog.add("button", undefined, "Choose another .plugin...");
                other.onClick = function () {
                    if (finished) return;
                    var file = chooseBundle();
                    if (file === "CANCEL") return;
                    finished = true;
                    selectedPath = file;
                    dialog.close(1);
                };
            }
            if (pickRender) {
                dialog.add("statictext", undefined,
                    "Only effects with a matching installed slot can be tested. Check Terminal for skipped files and reasons.",
                    {multiline:true}).preferredSize = [480,42];
            }
            var stop = dialog.add("button", undefined, "Cancel", {name:"cancel"});
            dialog.cancelElement = dialog.defaultElement = stop;
            stop.onClick = function () { pick(-1); };
            if (dialog.show() === 1 && selectedPath && validPath(selectedPath)) return selectedPath;
            return "CANCEL";
        }
        if (candidates !== undefined) return pickListed(candidates);
        if (records.length === 0) {
            if (!fresh() || diagnosticIndex !== undefined || preselect !== undefined) return "CANCEL";
            if (pickRender) {
                var prompt = new Window("dialog", "AE Hot Loader");
                prompt.orientation = "column";
                prompt.alignChildren = ["fill", "top"];
                prompt.add("statictext", undefined, "Reload the folder to see newly added effects.");
                var reloadNow = prompt.add("button", undefined, "Reload Plugins");
                var cancelReload = prompt.add("button", undefined, "Cancel", {name:"cancel"});
                var accepted = false, answered = false;
                prompt.defaultElement = prompt.cancelElement = cancelReload;
                reloadNow.onClick = function () {
                    if (answered) return;
                    answered = true;
                    accepted = fresh();
                    prompt.close(accepted ? 1 : 2);
                };
                cancelReload.onClick = function () {
                    answered = true;
                    accepted = false;
                    prompt.close(2);
                };
                return prompt.show() === 1 && accepted && fresh() ? "RELOAD" : "CANCEL";
            }
            return chooseBundle();
        }
        // The observer supplies the chosen slot after checking both PiPL words.
        function uint(value, limit) {
            return typeof value === "number" && value >= 0 && value <= limit && Math.floor(value) === value;
        }
        function hex(value) {
            return ("00000000" + value.toString(16)).slice(-8);
        }
        function hasClass(item) {
            return item && (item.slot !== undefined || item.flags !== undefined || item.flags2 !== undefined);
        }
        function validClass(item) {
            return pickRender && uint(item.slot,8191) && uint(item.flags,4294967295) && uint(item.flags2,4294967295);
        }
        function classDetails(item) {
            var method = (item.flags2 & 1024) ? "Smart Render" : "Standard render";
            return "Slot " + item.slot + "    " + method + "    PiPL " + hex(item.flags) + " / " + hex(item.flags2);
        }
        function available(item) {
            if (hasClass(item) && !validClass(item)) return false;
            if (!fresh() || !item || !clean(item.name,128) || !clean(item.match,128) ||
                !clean(item.version,64) || !clean(item.sha256,64) || !/^[0-9a-f]{64}$/.test(item.sha256) ||
                !clean(item.bundle,1024) || !clean(item.binary,1100) || !/^\/.+\.plugin$/.test(item.bundle) ||
                /%|\/\.|\/\/|\\/.test(item.binary)) return false;
            if (item.source !== undefined &&
                (!clean(item.source,1024) || !/^\/.+\.plugin$/.test(item.source) ||
                 /%|\/\.|\/\/|\\/.test(item.source))) return false;
            var prefix = item.bundle + "/Contents/MacOS/";
            if (item.binary.indexOf(prefix) !== 0 || !/^[^\/]+$/.test(item.binary.slice(prefix.length))) return false;
            var paths = [item.bundle, item.bundle + "/Contents", item.bundle + "/Contents/MacOS"];
            for (var i=0; i<paths.length; i++) {
                var folder = new Folder(paths[i]);
                if (!folder.exists || folder.alias) return false;
            }
            var file = new File(item.binary);
            return file.exists && !file.alias && file.length > 0 && fresh();
        }
        function choose(index) {
            if (typeof index !== "number" || index !== Math.floor(index) ||
                index < 0 || index >= records.length || !available(records[index])) return "CANCEL";
            return "CONNECT|" + index + "|" + records[index].sha256;
        }
        // Explicit, separately authorized diagnostic runs only.
        if (diagnosticIndex !== undefined) return choose(diagnosticIndex);
        if (!fresh()) return "CANCEL";
        var w = new Window("dialog", "AE Hot Loader");
        w.orientation = "column";
        w.alignChildren = ["fill", "top"];
        var classified = pickRender && hasClass(records[0]);
        if (classified && validClass(records[0])) {
            w.add("statictext", undefined, "A matching slot is available. Test the effect in After Effects.");
            w.add("statictext", undefined, classDetails(records[0]));
        }
        var tools = w.add("group");
        var reload = tools.add("button", undefined, "Reload Plugins");
        var browse = tools.add("button", undefined, "Choose File...");
        if (preselect === true) tools.visible = false;
        var list = w.add("listbox", undefined, [], {multiselect:false});
        list.preferredSize = [530,preselect === true ? 46 : 124];
        var details = w.add("statictext", undefined, "", {multiline:true});
        details.preferredSize = [530,116];
        var remaining = Math.floor(Math.min(limit, deadline - start / 1000));
        w.add("statictext", undefined, "Confirm within " + remaining + " seconds.");
        if (pickRender) {
            w.add("statictext", undefined, "After Effects will render one frame without the effect and two with its default settings, then save Motion.aep.",
                {multiline:true}).preferredSize = [530,38];
        }
        var actions = w.add("group");
        actions.alignment = "right";
        var cancel = actions.add("button", undefined, "Cancel", {name:"cancel"});
        var connect = actions.add("button", undefined, pickRender ? "Connect and render" : "Connect");
        w.cancelElement = w.defaultElement = cancel;
        var rows = [], selected = -1, answer = "CANCEL", phase = "open";
        function clear(message) {
            selected = -1;
            connect.enabled = false;
            details.text = message;
        }
        function refresh() {
            if (phase !== "open") return;
            phase = "refresh";
            clear("Choose an effect.");
            rows = [];
            list.removeAll();
            try {
                for (var i=0; i<records.length; i++) {
                    var item = records[i];
                    if (!available(item)) continue;
                    rows.push(i);
                    list.add("item", item.name + "   " + item.version + "   " + item.match);
                }
                if (!rows.length) {
                    if (classified && !validClass(records[0])) clear("The slot details are invalid. Check Terminal for more information.");
                    else if (pickRender) clear("The verified plug-in copy is unavailable. Check Terminal for more information.");
                    else clear("No verified effects are available.");
                }
                if (!fresh()) clear("Selection expired. Close this window.");
                phase = "open";
            } catch (_) { clear("Could not verify the list. Close this window."); }
        }
        function select() {
            if (phase !== "open") return;
            clear("Choose an effect.");
            try {
                if (!list.selection) return;
                var index = rows[list.selection.index], item = records[index];
                if (!available(item)) return clear("Selection expired or changed.");
                details.text = (item.source || item.bundle) + "\n" + item.match + "\nSHA-256\n" + item.sha256;
                selected = index;
                connect.enabled = true;
            } catch (_) { clear("Could not verify this effect."); }
        }
        reload.onClick = refresh;
        list.onChange = select;
        browse.onClick = function () {
            if (phase !== "open") return;
            clear("Choose a verified plug-in.");
            try {
                list.selection = null;
                var file = File.openDialog("Choose a verified .plugin bundle or its executable");
                if (!file || file.alias || !fresh()) return;
                refresh();
                var found = -1;
                for (var i=0; i<rows.length; i++) {
                    var item = records[rows[i]];
                    var source = item.source || item.bundle;
                    var original = source + item.binary.slice(item.bundle.length);
                    if (file.fsName !== source && file.fsName !== original &&
                        file.fsName !== item.bundle && file.fsName !== item.binary) continue;
                    if (found !== -1) return clear("Select one of the effects in this bundle from the list.");
                    found = i;
                }
                if (found === -1) return clear("This file has no verified profile for the current bridge.");
                list.selection = found;
                select();
            } catch (_) { clear("Could not verify this file."); }
        };
        cancel.onClick = function () {
            phase = "cancelled";
            answer = "CANCEL";
            w.close(2);
        };
        connect.onClick = function () {
            if (phase !== "open" || selected < 0) return;
            phase = "checking";
            connect.enabled = false;
            try {
                if (!list.selection || rows[list.selection.index] !== selected) return w.close(2);
                answer = choose(selected);
                if (answer === "CANCEL") return w.close(2);
                phase = "confirmed";
                w.close(1);
            } catch (_) { answer = "CANCEL"; w.close(2); }
        };
        refresh();
        if (preselect === true && rows.length === 1) {
            list.selection = 0;
            select();
        }
        if (w.show() === 1 && phase === "confirmed" && choose(selected) === answer) return answer;
    } catch (_) {}
    return "CANCEL";
})
