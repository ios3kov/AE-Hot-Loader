// Run once in an isolated test panel. Never touches the project or the registry.
(function (panel, g) {
    // A standalone script or palette is not evidence about a dockable panel.
    if (typeof Panel === "undefined" || !(panel instanceof Panel)) return;
    panel.orientation = "column";
    panel.alignChildren = ["fill", "top"];
    var button = panel.add("button", undefined, "Проверить связь");
    var status = panel.add("statictext", undefined, "Проверка доступна один раз.");
    button.enabled = false;
    status.characters = 48;
    panel.layout.layout(true);
    var build = "@BUILD@", reply = "@REPLY@", root = "@CONTROL@/";
    var entered = true, armed = false, used = false, published = false;
    var start = null;
    var opened = (new Date()).getTime();
    function fresh() {
        var elapsed = (new Date()).getTime() - start;
        return elapsed >= 0 && elapsed < 30000;
    }
    function clear() {
        if (!used) status.text = "Проверка завершилась без ответа.";
        used = true;
        button.enabled = false;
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
        status.text = "Конфликт запуска. Проверка остановлена.";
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
        status.text = "Панель отклонила запрос.";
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
        status.text = "Панель ответила. Сверьте результат проверки.";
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
            if (published) status.text = "Ожидание вызова агента…";
            else clear();
        } catch (error) { clear(); throw error; }
    }
    function occupied() {
        return "AEHLBindingReceive" in g || "AEHLBindingArm" in g || "AEHLBindingClear" in g;
    }
    if (occupied()) {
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
    function deferred(name) {
        return "(function(f){if(typeof f==='function' && f.probe==='" + build +
            "') f();})($.global." + name + ")";
    }
    button.onClick = function () {
        if (start !== null || used) return;
        button.enabled = false;
        start = (new Date()).getTime();
        if (occupied()) { conflict(); return; }
        try {
            if (start < opened || start - opened >= 120000 || !exclusive()) { clear(); return; }
            // An unopened or unclicked panel leaves no callback in the host.
            g.AEHLBindingReceive = receive;
            g.AEHLBindingArm = arm;
            g.AEHLBindingClear = clear;
            status.text = "Подготовка проверки…";
            app.scheduleTask(deferred("AEHLBindingArm"), 1, false);
            app.scheduleTask(deferred("AEHLBindingClear"), 30000, false);
        } catch (error) { clear(); }
        // The scheduled arm must not run on the button handler's stack.
        entered = false;
    };
    button.enabled = true;
})(this, $.global);
