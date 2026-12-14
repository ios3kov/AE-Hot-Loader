// Embedded only in the diagnostic bridge. Native code owns the pinned
// file checks on both sides of this modal selection. No project or IPC writes.
(function selectSimplest(bundlePath, binarySHA, project) {
    try {
        if (binarySHA !== "20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b" ||
            typeof bundlePath !== "string" || !/^\/.*\/private\/Simplest\.plugin$/.test(bundlePath) ||
            /[\x00-\x1f%]|\/\.\.?\/|\/\//.test(bundlePath)) return "CANCEL";

        var seconds = project === true ? 180 : 60;
        var dialog = new Window("dialog", "AE Hot Loader");
        dialog.orientation = "column";
        dialog.alignChildren = ["fill", "top"];
        var reload = dialog.add("button", undefined, "Reload Plugins");
        var result = dialog.add("statictext", undefined,
            "Check the private folder for Simplest.", {multiline: true});
        result.preferredSize = [520, 70];
        dialog.add("statictext", undefined, "Confirm within " + seconds + " seconds. Cancel closes this window.");
        var actions = dialog.add("group");
        actions.alignment = "right";
        var cancel = actions.add("button", undefined, "Cancel", {name: "cancel"});
        var connect = actions.add("button", undefined, "Connect");
        connect.enabled = false;
        dialog.cancelElement = cancel;
        dialog.defaultElement = reload;

        var phase = "ready";
        var start = new Date().getTime();

        function available() {
            var elapsed = new Date().getTime() - start;
            if (!(elapsed >= 0 && elapsed < seconds * 1000)) return false;
            var paths = [bundlePath.substring(0, bundlePath.lastIndexOf("/")),
                         bundlePath, bundlePath + "/Contents", bundlePath + "/Contents/MacOS"];
            for (var i = 0; i < paths.length; i++) {
                var folder = new Folder(paths[i]);
                if (!folder.exists || folder.alias) return false;
            }
            var binary = new File(bundlePath + "/Contents/MacOS/Simplest");
            if (!binary.exists || binary.alias) return false;
            return binary.length === 491600;
        }

        function refuse() {
            phase = "blocked";
            reload.enabled = connect.enabled = false;
            result.text = "Selection expired or Simplest changed. Cancel and restart the check.";
        }

        reload.onClick = function () {
            if (phase !== "ready") return;
            try {
                phase = "checking";
                reload.enabled = false;
                if (!available()) return refuse();
                result.text = "private/Simplest.plugin\nSHA-256\n" + binarySHA;
                phase = "selected";
                connect.enabled = true;
            } catch (error) { refuse(); }
        };
        connect.onClick = function () {
            if (phase !== "selected") return;
            try {
                phase = "checking";
                connect.enabled = false;
                if (!available()) return refuse();
                phase = "confirmed";
                dialog.close(1);
            } catch (error) { refuse(); }
        };
        cancel.onClick = function () {
            phase = "cancelled";
            dialog.close(2);
        };
        if (project === true) {
            reload.onClick();
            dialog.defaultElement = cancel;
        }
        if (dialog.show() === 1 && phase === "confirmed" &&
            (project !== true || available())) return "CONNECT";
    } catch (error) {
        // Host or ScriptUI failure cannot authorize a connection.
    }
    return "CANCEL";
})
