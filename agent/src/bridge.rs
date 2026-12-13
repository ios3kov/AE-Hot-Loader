//! Protocol v1 is diagnostics-only. Never dispatch a folder scan from the shared bridge.
use super::{identity, log_line};
use std::fs;
use std::io::{ErrorKind, Write};
use std::os::unix::fs::OpenOptionsExt;
use std::path::Path;

fn parse_value(text: &str, key: &str) -> Option<String> {
    text.lines().find_map(|line| {
        let (k, v) = line.split_once('=')?;
        if k == key { Some(v.to_string()) } else { None }
    })
}

fn sanitize_message(message: &str) -> String {
    message
        .replace('\r', " ")
        .replace('\n', " ")
        .replace('=', ":")
}

fn write_response(dir: &Path, request_id: &str, status: &str, message: &str) {
    let body = format!(
        "version=1\nrequest_id={}\nstatus={}\nmessage={}\nagent_build_id={}\nagent_git_commit={}\nagent_source_clean={}\nagent_target={}\nagent_version={}\nagent_loader_path_id={}\n",
        request_id,
        status,
        sanitize_message(message),
        identity::BUILD_ID,
        identity::COMMIT,
        identity::SOURCE_CLEAN,
        identity::TARGET,
        identity::VERSION,
        identity::LOADER_PATH_ID
    );

    let response = dir.join("response.txt");
    let temp = dir.join("response.tmp");

    let Ok(mut file) = fs::OpenOptions::new()
        .create_new(true)
        .write(true)
        .mode(0o600)
        .open(&temp)
    else {
        return;
    };
    // A link publishes only a complete reply and never replaces another one.
    // Keep the pending request if publication fails. If consumption fails,
    // leave our temp in place to prevent a second reply to the same request.
    let published =
        file.write_all(body.as_bytes()).is_ok() && fs::hard_link(&temp, &response).is_ok();
    if published && fs::remove_file(dir.join("request.txt")).is_err() {
        log_line("bridge reply published but request removal failed");
        return;
    }
    let _ = fs::remove_file(temp);
}

struct BridgeLock(fs::File);

impl Drop for BridgeLock {
    fn drop(&mut self) {
        // A concurrent process launch can briefly retain the open file
        // description. Release now instead of waiting for the last close.
        if self.0.unlock().is_err() {
            log_line("bridge directory unlock failed");
        }
    }
}

pub(super) fn process_request(dir: &Path) {
    let request = dir.join("request.txt");
    if !request.exists() {
        return;
    }
    // V1 has one shared slot. Serialize cooperating agents without waiting
    // in the idle callback. The collector publishes requests without replacing.
    let Ok(directory) = fs::File::open(dir) else {
        return;
    };
    if directory.try_lock().is_err() {
        return;
    }
    let _lock = BridgeLock(directory);
    if !fs::symlink_metadata(&request).is_ok_and(|meta| meta.is_file())
        || !["response.txt", "response.tmp"].iter().all(|name| {
            fs::symlink_metadata(dir.join(name)).is_err_and(|e| e.kind() == ErrorKind::NotFound)
        })
    {
        return;
    }

    let text = match fs::read_to_string(&request) {
        Ok(text) => text,
        Err(error) => {
            log_line(&format!("request read failed: {error}"));
            return;
        }
    };

    if text.len() > 4096 || !text.ends_with('\n') {
        log_line("discarding malformed/incomplete bridge request");
        let _ = fs::remove_file(&request);
        return;
    }

    let request_id = match parse_value(&text, "request_id") {
        Some(id) if !id.is_empty() && id.len() <= 128 => id,
        _ => {
            log_line("discarding bridge request without a valid request_id");
            let _ = fs::remove_file(&request);
            return;
        }
    };

    let version = parse_value(&text, "version").unwrap_or_default();
    let command = parse_value(&text, "command").unwrap_or_default();

    let (status, message) = match (version.as_str(), command.as_str()) {
        ("1", "get_build_identity") => ("success", identity::JSON),
        ("1", "reload_plugins") => ("error", "Broad plug-in scanning is disabled for safety."),
        ("1", _) => ("error", "Unknown bridge command"),
        _ => ("error", "Unsupported bridge protocol version"),
    };
    write_response(dir, &request_id, status, message);
}
