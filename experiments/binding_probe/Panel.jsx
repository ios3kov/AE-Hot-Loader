// Run once in an isolated test panel. Never touches the project or the registry.
(function (g) {
    var build = "@BUILD@", reply = "@REPLY@", root = "@CONTROL@/";
    var entered = true, armed = false, used = false, published = false;
    var start = (new Date()).getTime();
    function fresh() {
        var elapsed = (new Date()).getTime() - start;
        return elapsed >= 0 && elapsed < 30000;
    }
    function clear() {
        used = true;
        if (g.AEHLBindingReceive === receive) delete g.AEHLBindingReceive;
        if (g.AEHLBindingArm === arm) delete g.AEHLBindingArm;
        if (g.AEHLBindingClear === clear) delete g.AEHLBindingClear;
    }
    function exists(name) { return (new File(root + name)).exists; }
    function exclusive() {
        return exists("panel.claim") && !exists("panel.ticket") &&
            !exists("conflict.txt") && !exists("panel.revoked");
    }
    function conflict() {
        clear();
        // The marker's existence alone invalidates even a completed measurement.
        try {
            var marker = new File(root + "conflict.txt");
            if (marker.exists) return;
            if (marker.open("w")) { marker.close(); if (marker.exists) return; }
        } catch (error) {}
        // If creation fails, revoke the only ticket without allocating a file.
        var names = ["panel.ticket", "panel.claim"];
        for (var i = 0; i < names.length; i++) {
            try {
                var item = new File(root + names[i]);
                if (item.exists && item.rename("panel.revoked")) return;
            } catch (error2) {}
        }
        throw new Error("Binding conflict could not be recorded. Discard this run.");
    }
    function receive(value) {
        if (used) return "refused";
        used = true;
        if (receive.conflict || !armed || !published || !fresh() || g.AEHLBindingReceive !== receive ||
            typeof value !== "string" || value.split(":")[0] !== build ||
            !/^[0-9a-f]{32}:[1-9][0-9]{0,9}:[1-9][0-9]{0,15}:[0-9a-f]{32}:[0-9a-f]{32}$/.test(value))
            return "refused";
        if (!exclusive()) return "refused";
        var claim = new File(root + "panel.claim");
        claim.encoding = "UTF-8";
        if (!claim.open("r")) return "refused";
        var ticket, closed;
        try { ticket = claim.read(161); } finally { closed = claim.close(); }
        if (!closed || ticket !== value || !exclusive()) return "refused";
        return "seen:" + value + ":" + reply;
    }
    function arm() {
        if (receive.conflict || entered || used || armed || !fresh() || g.AEHLBindingReceive !== receive ||
            g.AEHLBindingArm !== arm || g.AEHLBindingClear !== clear) { clear(); return; }
        armed = true;
        var temp = new File(root + "ready.tmp");
        try {
            if (!exclusive() || temp.exists || exists("ready.txt")) { conflict(); return; }
            temp.encoding = "UTF-8";
            temp.lineFeed = "Unix";
            if (!temp.open("w")) { clear(); return; }
            var wrote, closed;
            try { wrote = temp.write(build + "\n"); } finally { closed = temp.close(); }
            if (!wrote || !closed || !temp.rename("ready.txt")) { clear(); return; }
            published = exclusive();
        } catch (error) { clear(); throw error; }
    }
    if ("AEHLBindingReceive" in g || "AEHLBindingArm" in g || "AEHLBindingClear" in g) {
        // A second copy of this panel invalidates the pending measurement.
        if (typeof g.AEHLBindingReceive === "function" && g.AEHLBindingReceive.probe === build)
            g.AEHLBindingReceive.conflict = true;
        conflict();
        return;
    }
    // Every context must move the same single-use native ticket before it
    // registers a callback. Only the deferred task may publish readiness.
    var moved = false;
    try {
        var ticket = new File(root + "panel.ticket");
        moved = ticket.exists && !exists("panel.claim") && !exists("ready.txt") &&
            !exists("ready.tmp") && !exists("conflict.txt") && !exists("panel.revoked") &&
            ticket.rename("panel.claim") && exclusive();
    } catch (error) {}
    if (!moved) { conflict(); return; }
    receive.probe = arm.probe = clear.probe = build;
    g.AEHLBindingReceive = receive;
    g.AEHLBindingArm = arm;
    g.AEHLBindingClear = clear;
    function deferred(name) {
        return "(function(f){if(typeof f==='function' && f.probe==='" + build +
            "') f();})($.global." + name + ")";
    }
    try {
        app.scheduleTask(deferred("AEHLBindingArm"), 1, false);
        app.scheduleTask(deferred("AEHLBindingClear"), 30000, false);
    } catch (error) { clear(); }
    entered = false;
})($.global);
