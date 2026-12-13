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

use std::fs::{self, File};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, Instant};

fn case(name: &str) -> PathBuf {
    let path = PathBuf::from(std::env::var_os("AEHL_TEST_BRIDGE_DIR").unwrap()).join(name);
    fs::create_dir(&path).unwrap();
    path
}

fn diagnostic(dir: &Path, id: &str) {
    fs::write(
        dir.join("request.txt"),
        format!("version=1\nrequest_id={id}\ncommand=get_build_identity\n"),
    )
    .unwrap();
}

#[test]
fn v1_preserves_unconsumed_response_and_pending_request() {
    let dir = case("v1-unconsumed");
    let response = dir.join("response.txt");
    diagnostic(&dir, "first");
    bridge::process_request(&dir);
    let first = fs::read(&response).unwrap();
    diagnostic(&dir, "second");
    bridge::process_request(&dir);
    assert_eq!(fs::read(&response).unwrap(), first);
    assert!(dir.join("request.txt").exists());
    fs::remove_file(&response).unwrap();
    bridge::process_request(&dir);
    assert!(fs::read_to_string(response).unwrap().contains("request_id=second\n"));
    assert!(!dir.join("request.txt").exists());
}

#[test]
fn v1_does_not_replace_an_unowned_temporary_response() {
    let dir = case("v1-existing-temp");
    let temp = dir.join("response.tmp");
    fs::write(&temp, b"interrupted response").unwrap();
    diagnostic(&dir, "waiting");
    bridge::process_request(&dir);
    assert_eq!(fs::read(temp).unwrap(), b"interrupted response");
    assert!(dir.join("request.txt").exists());
    assert!(!dir.join("response.txt").exists());
}

#[test]
fn v1_child_process() {
    let Some(dir) = std::env::var_os("AEHL_TEST_V1_CHILD_DIR").map(PathBuf::from) else {
        return;
    };
    let ready = std::env::var("AEHL_TEST_V1_CHILD_READY").unwrap();
    fs::write(dir.join(ready), b"ready").unwrap();
    let until = Instant::now() + Duration::from_secs(5);
    while !dir.join("go").exists() {
        assert!(Instant::now() < until, "test parent did not release child");
        std::thread::sleep(Duration::from_millis(1));
    }
    bridge::process_request(&dir);
}

#[test]
fn v1_nonblocking_when_locked_and_serialized_across_processes() {
    let dir = case("v1-child-race");
    diagnostic(&dir, "shared");
    let lock = File::open(&dir).unwrap();
    lock.try_lock().unwrap();
    let worker = |ready: &str| {
        Command::new(std::env::current_exe().unwrap())
            .args(["--exact", "v1_child_process"])
            .env("AEHL_TEST_V1_CHILD_DIR", &dir)
            .env("AEHL_TEST_V1_CHILD_READY", ready)
            .spawn()
            .unwrap()
    };
    fs::write(dir.join("go"), b"start").unwrap();
    assert!(worker("locked").wait().unwrap().success());
    assert!(dir.join("request.txt").exists());
    assert!(!dir.join("response.txt").exists());
    drop(lock);

    fs::remove_file(dir.join("go")).unwrap();
    let mut first = worker("first-ready");
    let mut second = worker("second-ready");
    let until = Instant::now() + Duration::from_secs(5);
    while !dir.join("first-ready").exists() || !dir.join("second-ready").exists() {
        assert!(Instant::now() < until, "both agents must be ready before release");
        std::thread::sleep(Duration::from_millis(1));
    }
    fs::write(dir.join("go"), b"start").unwrap();
    assert!(first.wait().unwrap().success());
    assert!(second.wait().unwrap().success());
    let response = fs::read_to_string(dir.join("response.txt")).unwrap();
    assert!(response.starts_with("version=1\nrequest_id=shared\nstatus=success\n"));
    assert_eq!(response.matches("request_id=").count(), 1);
    assert!(!dir.join("request.txt").exists());
    assert!(!dir.join("response.tmp").exists());
}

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
