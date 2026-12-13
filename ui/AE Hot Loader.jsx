(function AEHotLoaderPanel(panel) {
    // Stamped by tools/build_panel.py. No shared v1 request fallback.
    var PANEL_IDENTITY = null; // @AEHL_PANEL_IDENTITY@
    var g = $.global;
    var disabled = "Broad plug-in scanning is disabled for safety.";
    if (typeof Panel === "undefined" || !(panel instanceof Panel)) return;

    panel.orientation = "column";
    panel.alignChildren = ["fill", "top"];
    var state = {
        button: panel.add("button", undefined, "Reload Plugins"),
        diagnosticsButton: panel.add("button", undefined, "Diagnostics"),
        identityText: panel.add("statictext", undefined,
            "Panel: " + (PANEL_IDENTITY ? PANEL_IDENTITY.build_id : "unbuilt") + "\nAgent: not checked",
            {multiline: true}),
        status: panel.add("statictext", undefined, disabled, {multiline: true}),
        requestId: "", waiting: false
    };
    state.identityText.preferredSize.height = 56;
    state.status.preferredSize.height = 52;
    var mfr = PANEL_IDENTITY && PANEL_IDENTITY.mfr === true;
    var admission = PANEL_IDENTITY && PANEL_IDENTITY.selected_admission === true;
    if (mfr || admission) {
        state.button.enabled = false;
        state.status.text = mfr ? "Empty test project only. Diagnostics starts a 23-frame render. Wait for Terminal." :
            "Diagnostics checks the render queue and installed effects once. Wait for Terminal.";
    }
    panel.onResizing = panel.onResize = function () { this.layout.resize(); };
    panel.layout.layout(true);
    if (g.AEHotLoader_state && g.AEHotLoader_state.waiting) {
        state.status.text = "Another panel is waiting. Diagnostics blocked.";
        state.button.enabled = state.diagnosticsButton.enabled = false;
        return;
    }
    g.AEHotLoader_state = state;
    var sequence = 0, started, armed, entering, offered, reload, timer;

    function current(id) {
        return g.AEHotLoader_state === state && state.waiting && id === state.requestId;
    }
    function finish(message) {
        state.waiting = false;
        if (g.AEHLDiagnosticV2 === receive) delete g.AEHLDiagnosticV2;
        if (g.AEHLDiagnosticTaskV2 === task) delete g.AEHLDiagnosticTaskV2;
        if (timer !== null) {
            try { app.cancelTask(timer); } catch (ignore) {}
            timer = null;
        }
        state.status.text = message;
        state.button.enabled = state.diagnosticsButton.enabled = !mfr && !admission;
    }
    function fresh() {
        var elapsed = (new Date()).getTime() - started;
        return elapsed >= 0 && elapsed < 30000;
    }
    function refuse(reason) {
        finish(reason + " Scan not started.");
        return "refused";
    }
    function receive(phase, id, token, receipt) {
        if (phase === "pending") {
            return current(state.requestId) && armed && fresh() && !offered &&
                g.AEHLDiagnosticV2 === receive ? state.requestId : "";
        }
        if (!current(id)) return "refused";
        if (!armed || !fresh() || g.AEHLDiagnosticV2 !== receive) return refuse("Expired diagnostic.");
        if (typeof token !== "string" || token.length > 384) return refuse("Invalid Agent identity.");
        var fields = token.split(":");
        if (fields.length !== 9 || !/^[1-9][0-9]{0,9}$/.test(fields[0]) ||
            Number(fields[0]) > 2147483647 || !/^[1-9][0-9]{0,15}$/.test(fields[1]) ||
            !/^[0-9a-f]{32}$/.test(fields[2]) || /^0+$/.test(fields[2]))
            return refuse("Invalid Agent identity.");
        if (fields[3] !== PANEL_IDENTITY.build_id || fields[4] !== PANEL_IDENTITY.git_commit ||
            fields[5] !== "true" || fields[6] !== PANEL_IDENTITY.target ||
            fields[7] !== PANEL_IDENTITY.version || fields[8] !== "diagnostics-only-v1")
            return refuse("Agent identity mismatch.");
        if (g.AEHLDiagnosticSessionV2 && g.AEHLDiagnosticSessionV2 !== token)
            return refuse("Agent session mismatch.");
        if (phase === "offer" && !offered && receipt === undefined) {
            offered = token;
            g.AEHLDiagnosticSessionV2 = token;
            return "get_build_identity|" + id + "|" + token;
        }
        if (phase !== "answer" || offered !== token) return refuse("Conflicting diagnostic.");
        if (receipt !== PANEL_IDENTITY.selected_reference) return refuse("Reference snapshot mismatch.");
        state.identityText.text = "Panel: " + PANEL_IDENTITY.build_id +
            "\nAgent: " + fields[3] + " (PID " + fields[0] + ")";
        var message = "Build match verified. No plugins scanned.";
        if (receipt !== undefined) message = "Reference 7666 verified. No effect registered.";
        if (mfr) message = "Reference verified. Keep AE open until Terminal confirms the render.";
        if (admission) message = "Reference verified. Keep AE open until Terminal confirms the check.";
        finish(reload ? disabled : message);
        return "accepted|" + id + "|" + token + (receipt === undefined ? "" : "|" + receipt);
    }
    function wakeText(id) {
        // Hosts can both truncate the wake before either writes. Align each
        // field to prevent leftover bytes without changing the local request ID.
        var parts = id.split("-"), widths = [16, 10, 12];
        if (parts.length !== 3) throw Error("Invalid diagnostic ID.");
        for (var i = 0; i < parts.length; i++) {
            if (parts[i].length > widths[i] || !/^[0-9]+$/.test(parts[i]))
                throw Error("Invalid diagnostic ID.");
            while (parts[i].length < widths[i]) parts[i] = "0" + parts[i];
        }
        return parts.join("-") + "\n";
    }
    function task(id, action) {
        if (!current(id)) return;
        if (action === "timeout" || !fresh()) return refuse("Agent diagnostics timed out.");
        if (entering || armed || action !== "wake" || g.AEHLDiagnosticV2 !== receive)
            return refuse("Diagnostic scheduling failed.");
        try {
            var folder = new Folder(Folder.userData.fsName + "/AE Hot Loader/bridge");
            if (!folder.exists && !folder.create()) throw Error("Cannot create bridge folder");
            var text = wakeText(id);
            var signal = new File(folder.fsName + "/diagnostic.wake");
            signal.encoding = "UTF-8";
            signal.lineFeed = "Unix";
            if (!signal.open("w")) throw Error("Cannot open diagnostic signal");
            var wrote, closed;
            try { wrote = signal.write(text); } finally { closed = signal.close(); }
            if (!wrote || !closed) throw Error("Cannot publish diagnostic signal");
            armed = true;
        } catch (e) { refuse(String(e)); }
    }
    function schedule(id, action, delay) {
        return app.scheduleTask("(function(f){if(typeof f==='function')f('" + id + "','" +
            action + "');})($.global.AEHLDiagnosticTaskV2)", delay, false);
    }
    function begin(fromReload) {
        if ((mfr || admission) && (fromReload || sequence !== 0)) return;
        if (state.waiting || g.AEHotLoader_state !== state) return;
        if (!PANEL_IDENTITY || PANEL_IDENTITY.source_clean !== true)
            return refuse("Unbuilt panel.");
        if ("AEHLDiagnosticV2" in g || "AEHLDiagnosticTaskV2" in g)
            return refuse("Conflicting panel.");
        started = (new Date()).getTime();
        state.requestId = started + "-" + (++sequence) + "-" + Math.floor(Math.random() * 1000000000000);
        state.waiting = entering = true;
        armed = false;
        offered = null;
        reload = fromReload;
        timer = null;
        state.button.enabled = state.diagnosticsButton.enabled = false;
        state.status.text = (fromReload ? disabled + "\n" : "") + "Checking resident Agent build…";
        g.AEHLDiagnosticV2 = receive;
        g.AEHLDiagnosticTaskV2 = task;
        try {
            schedule(state.requestId, "wake", 1);
            if (state.waiting) timer = schedule(state.requestId, "timeout", 30000);
        } catch (error) { refuse(String(error)); }
        entering = false;
    }
    state.button.onClick = function () { begin(true); };
    state.diagnosticsButton.onClick = function () { begin(false); };
})(this);
