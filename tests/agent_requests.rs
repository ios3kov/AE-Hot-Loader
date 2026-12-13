#[path = "../agent/src/bridge.rs"]
mod bridge;

mod identity {
    pub const BUILD_ID: &str = "offline-agent";
    pub const COMMIT: &str = "offline-commit";
    pub const SOURCE_CLEAN: &str = "true";
    pub const TARGET: &str = "offline-target";
    pub const VERSION: &str = "0.1.0";
    pub const LOADER_PATH_ID: &str = "diagnostics-only-v1";
    pub const JSON: &str = r#"{"build_id":"offline-agent"}"#;
}

fn log_line(_: &str) {}

use std::fs;
use std::path::PathBuf;

fn request(id: &str, version: &str, command: &str) -> String {
    let dir = PathBuf::from(std::env::var_os("AEHL_TEST_BRIDGE_DIR").unwrap()).join(id);
    fs::create_dir(&dir).unwrap();
    let path = dir.join("request.txt");
    fs::write(
        &path,
        format!("version={version}\nrequest_id={id}\n{command}"),
    )
    .unwrap();

    bridge::process_request(&dir);

    assert!(!path.exists(), "request should be consumed");
    let response = fs::read_to_string(dir.join("response.txt")).unwrap();
    assert!(response.starts_with(&format!("version=1\nrequest_id={id}\n")));
    assert!(response.contains("agent_build_id=offline-agent\n"));
    assert!(response.contains("agent_loader_path_id=diagnostics-only-v1\n"));
    response
}

#[test]
fn legacy_reload_is_refused() {
    let response = request("legacy-reload", "1", "command=reload_plugins\n");
    assert!(response.contains("status=error\n"), "{response}");
    assert!(
        response.contains("message=Broad plug-in scanning is disabled for safety.\n"),
        "{response}"
    );
}

#[test]
fn build_identity_still_succeeds() {
    let response = request("diagnostics", "1", "command=get_build_identity\n");
    assert!(response.contains("status=success\n"), "{response}");
    assert!(
        response.contains(&format!("message={}\n", identity::JSON)),
        "{response}"
    );
}

#[test]
fn no_command_defaults_to_scanning() {
    for (id, command) in [("missing", ""), ("unknown", "command=probe\n")] {
        let response = request(id, "1", command);
        assert!(
            response.contains("status=error\nmessage=Unknown bridge command\n"),
            "{response}"
        );
    }
    let response = request("wrong-version", "2", "command=reload_plugins\n");
    assert!(
        response.contains("status=error\nmessage=Unsupported bridge protocol version\n"),
        "{response}"
    );
}

#[path = "../experiments/request_addressing.rs"]
mod addressing;
mod request_addressing;
