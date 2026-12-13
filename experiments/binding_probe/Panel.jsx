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
    function receive(value) {
        if (used) return "refused";
        used = true;
        if (receive.conflict || !armed || !published || !fresh() || g.AEHLBindingReceive !== receive ||
            typeof value !== "string" || value.split(":")[0] !== build ||
            !/^[0-9a-f]{32}:[1-9][0-9]{0,9}:[1-9][0-9]{0,15}:[0-9a-f]{32}:[0-9a-f]{32}$/.test(value))
            return "refused";
        return "seen:" + value + ":" + reply;
    }
    function arm() {
        if (receive.conflict || entered || used || armed || !fresh() || g.AEHLBindingReceive !== receive ||
            g.AEHLBindingArm !== arm || g.AEHLBindingClear !== clear) { clear(); return; }
        armed = true;
        var temp = new File(root + "ready.tmp");
        try {
            if (temp.exists || (new File(root + "ready.txt")).exists) { clear(); return; }
            temp.encoding = "UTF-8";
            temp.lineFeed = "Unix";
            if (!temp.open("w")) { clear(); return; }
            var wrote, closed;
            try { wrote = temp.write(build + "\n"); } finally { closed = temp.close(); }
            if (!wrote || !closed || !temp.rename("ready.txt")) { clear(); return; }
            published = true;
        } catch (error) { clear(); }
    }
    if ("AEHLBindingReceive" in g || "AEHLBindingArm" in g || "AEHLBindingClear" in g) {
        // A second copy of this panel invalidates the pending measurement.
        if (typeof g.AEHLBindingReceive === "function" && g.AEHLBindingReceive.probe === build)
            g.AEHLBindingReceive.conflict = true;
        return;
    }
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
