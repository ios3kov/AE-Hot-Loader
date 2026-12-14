// Embedded test-project UI only. The host owns discovery, binding and Apply.
// Requests are untrusted intent. The host must recheck the complete target,
// slot and catalog before acting. No project mutations or file writes here.
(function genericProject(session, deadline, projectPath, revision) {
    function positive(n) {
        return typeof n === "number" && n > 0 && n < 9007199254740992 && n === Math.floor(n);
    }
    function text(s, limit) {
        return typeof s === "string" && s.length && s.length <= limit &&
            !/[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]/.test(s);
    }
    function path(s) {
        return text(s, 1024) && s.charAt(0) === "/" && !/[^ -~]|%|\/\.|\/\/|\\/.test(s);
    }
    try {
        var g = $.global, start = new Date().getTime(), last = start;
        if (typeof session !== "string" || !/^[0-9a-f]{32}$/.test(session) || /^0+$/.test(session) ||
            !positive(deadline) || !(deadline * 1000 > start && deadline * 1000 <= start + 600000) ||
            !path(projectPath) || !/\.aep$/i.test(projectPath) || !positive(revision) ||
            g.AEHLGenericProject !== undefined) return "REFUSED";

        function fresh(afterApply) {
            var now = new Date().getTime();
            if (!(now >= last && now < deadline * 1000)) return false;
            last = now;
            var p = app.project;
            return p && p.file && !p.file.alias && p.file.fsName === projectPath && (afterApply === true || p.revision === revision);
        }
        if (!fresh()) return "REFUSED";

        var w = new Window("palette", "AE Hot Loader");
        w.orientation = "column";
        w.alignChildren = ["fill", "top"];
        var reload = w.add("button", undefined, "Reload Plugins");
        var list = w.add("listbox", undefined, [], {multiselect:false});
        list.preferredSize = [540,150];
        var info = w.add("statictext", undefined, "", {multiline:true});
        info.preferredSize = [540,108];
        var status = w.add("statictext", undefined, "Reload the approved folder.");
        var actions = w.add("group");
        var cancel = actions.add("button", undefined, "Cancel");
        var connect = actions.add("button", undefined, "Connect");
        var apply = actions.add("button", undefined, "Apply to Selected Layer");
        w.cancelElement = cancel;
        var phase = "browse", rows = [], chosen = -1, generation = 0;
        var seq = 0, command = "", packet = "", target = "", terminal = "";

        function controls() {
            reload.enabled = list.enabled = phase === "browse";
            connect.enabled = phase === "browse" && chosen >= 0;
            apply.enabled = phase === "bound";
        }
        function stop(reason) {
            if (terminal) return terminal;
            terminal = reason;
            phase = "closed";
            packet = "";
            if (g.AEHLGenericProject === dispatch) delete g.AEHLGenericProject;
            try { controls(); status.text = reason; } catch (_) {}
            return terminal;
        }
        function abort() {
            if (phase === "sent" && command !== "RELOAD") return stop("UNKNOWN");
            return stop("CANCEL");
        }
        function valid() {
            if (g.AEHLGenericProject !== dispatch || !fresh()) { abort(); return false; }
            return true;
        }
        function layerKey() {
            var comp = app.project.activeItem;
            if (!(comp instanceof CompItem) || !positive(comp.id)) return "";
            var layers = comp.selectedLayers;
            if (!layers || layers.length !== 1) return "";
            var layer = layers[0];
            if (!(layer instanceof AVLayer) || !positive(layer.id) || layer.locked ||
                !layer.enabled || !layer.hasVideo || layer.nullLayer || layer.adjustmentLayer) return "";
            return comp.id + "|" + layer.id;
        }
        function enqueue(action, suffix) {
            command = action;
            seq++;
            packet = action + "|" + seq + "|" + generation + "|" + revision + suffix;
            phase = "pending";
            controls();
            status.text = "Waiting for the host.";
        }
        reload.onClick = function () {
            try {
                if (phase !== "browse" || !valid()) return;
                chosen = -1;
                rows = [];
                info.text = "";
                enqueue("RELOAD", "");
                list.removeAll();
            } catch (_) { abort(); }
        };
        list.onChange = function () {
            try {
                if (phase !== "browse" || !valid()) return;
                chosen = -1;
                info.text = "";
                if (list.selection) {
                    var item = rows[list.selection.index];
                    if (!item) return abort();
                    chosen = list.selection.index;
                    info.text = item.name + "   " + item.version + "\n" + item.match + "\n" +
                        item.source + "\nSHA-256\n" + item.sha256;
                    info.helpTip = info.text;
                }
                controls();
            } catch (_) { abort(); }
        };
        function selected() {
            return chosen >= 0 && list.selection && list.selection.index === chosen && rows[chosen];
        }
        connect.onClick = function () {
            try {
                if (phase !== "browse" || !valid() || !selected()) return;
                enqueue("CONNECT", "|" + chosen + "|" + rows[chosen].sha256);
            } catch (_) { abort(); }
        };
        apply.onClick = function () {
            try {
                if (phase !== "bound" || !valid()) return;
                target = layerKey();
                if (!target) {
                    status.text = "Select exactly one enabled, unlocked video layer.";
                    return;
                }
                enqueue("APPLY", "|" + chosen + "|" + rows[chosen].sha256 + "|" + target);
            } catch (_) { abort(); }
        };
        w.onClose = function () { abort(); return true; };
        cancel.onClick = function () { abort(); w.close(); };

        function catalog(items) {
            if (!(items instanceof Array) || items.length > 32) return false;
            for (var i = 0; i < items.length; ++i) {
                var r = items[i];
                if (!r || !text(r.name,128) || !text(r.version,64) || !text(r.match,127) ||
                    !path(r.source) || !/\.plugin$/.test(r.source) ||
                    typeof r.sha256 !== "string" || !/^[0-9a-f]{64}$/.test(r.sha256)) return false;
                for (var j = 0; j < i; ++j) if (rows[j].source === r.source) return false;
                rows.push({name:r.name, match:r.match, version:r.version, source:r.source, sha256:r.sha256});
                list.add("item", r.name + "   " + r.version + "   " + r.source);
            }
            generation = seq;
            status.text = rows.length ? "Choose a version to connect." : "No compatible effects found.";
            phase = "browse";
            controls();
            return true;
        }
        function dispatch(id, op, number, payload) {
            if (id !== session || g.AEHLGenericProject !== dispatch) return "REFUSED";
            try {
                if (op === "CANCEL") return abort();
                if (op === "POLL") {
                    if (!valid()) return terminal;
                    if (phase !== "pending") return "WAIT";
                    if (command === "APPLY" && target !== layerKey()) return abort();
                    phase = "sent";
                    return packet;
                }
                if (phase !== "sent" || number !== seq) return "REFUSED";
                if (op === "FAILED") return stop("FAILED");
                if (op === "APPLIED" && command === "APPLY") {
                    // Apply can change revision. Only the host verifies the result.
                    return fresh(true) ? stop("APPLIED") : abort();
                }
                if (!valid()) return terminal;
                if (op === "CATALOG" && command === "RELOAD" && catalog(payload)) return "OK";
                if (op === "CONNECTED" && command === "CONNECT" && payload === rows[chosen].sha256) {
                    phase = "bound";
                    status.text = "Connected. Select a layer, then click Apply.";
                    controls();
                    return "OK";
                }
                return abort();
            } catch (_) { return abort(); }
        }
        controls();
        g.AEHLGenericProject = dispatch;
        w.show();
        if (terminal) return terminal;
        return "OPEN";
    } catch (_) {
        if (g && dispatch && g.AEHLGenericProject === dispatch) delete g.AEHLGenericProject;
        return "REFUSED";
    }
})
