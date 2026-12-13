//! Host-local diagnostics. The shared wake contains no command or executable text.
//! Only a panel in this host with the current request ID can answer the offer.

use std::fs::{self, File};
use std::io::Read;
use std::os::unix::fs::MetadataExt;
use std::path::Path;
use std::time::SystemTime;

pub fn create_record(path: &Path, text: &str) -> std::io::Result<()> {
    use std::io::Write;
    use std::os::unix::fs::OpenOptionsExt;
    let mut file = fs::OpenOptions::new()
        .create_new(true)
        .write(true)
        .mode(0o600)
        .open(path)?;
    writeln!(file, "{text}")?;
    file.sync_all()
}

// The launcher treats the first appearance of owner.txt as readiness.
// Publish a complete, single-link file without replacing any previous owner.
#[cfg(target_os = "macos")]
pub fn publish_owner(folder: &Path, token: &str) -> std::io::Result<()> {
    publish_record(folder, "owner.tmp", "owner.txt", token)
}

#[cfg(target_os = "macos")]
pub fn publish_record(folder: &Path, temp: &str, name: &str, text: &str) -> std::io::Result<()> {
    use std::ffi::{CString, c_char, c_uint};
    use std::os::unix::ffi::OsStrExt;
    unsafe extern "C" {
        fn renamex_np(from: *const c_char, to: *const c_char, flags: c_uint) -> i32;
    }
    const RENAME_EXCL: c_uint = 4;
    let pending = folder.join(temp);
    let from = CString::new(pending.as_os_str().as_bytes())?;
    let to = CString::new(folder.join(name).as_os_str().as_bytes())?;
    create_record(&pending, text)?;
    // Both paths remain valid, NUL-terminated strings throughout this call.
    if unsafe { renamex_np(from.as_ptr(), to.as_ptr(), RENAME_EXCL) } != 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(())
}

// A rewrite with the same payload can signal a different pending panel.
// This fingerprint only triggers a host-local query, never an authorization.
#[derive(Debug, PartialEq, Eq)]
pub struct Wake {
    id: String,
    device: u64,
    inode: u64,
    modified: SystemTime,
}

// Ignore stale signals only. A panel may wake us during preparation or
// registration, so the first idle must compare against the earlier baseline.
pub fn during_startup<T>(
    dir: &Path,
    prepare: impl FnOnce() -> Option<T>,
) -> Option<(Option<Wake>, T)> {
    let last = wake(dir);
    Some((last, prepare()?))
}

pub fn wake(dir: &Path) -> Option<Wake> {
    let path = dir.join("diagnostic.wake");
    let before = fs::symlink_metadata(&path).ok()?;
    if !before.is_file() || before.len() > 65 {
        return None;
    }
    let file = File::open(path).ok()?;
    let mut text = String::new();
    (&file).take(66).read_to_string(&mut text).ok()?;
    let after = file.metadata().ok()?;
    if before.dev() != after.dev()
        || before.ino() != after.ino()
        || before.modified().ok()? != after.modified().ok()?
        || before.len() != text.len() as u64
        || after.len() != before.len()
    {
        return None;
    }
    let id = text.strip_suffix('\n')?;
    valid_id(id).then_some(Wake {
        id: id.to_owned(),
        device: after.dev(),
        inode: after.ino(),
        modified: after.modified().ok()?,
    })
}

pub fn valid_id(id: &str) -> bool {
    id.len() <= 64
        && id.split('-').count() == 3
        && id
            .split('-')
            .all(|part| !part.is_empty() && part.bytes().all(|b| b.is_ascii_digit()))
}

pub fn exchange(id: &str, token: &str, execute: impl FnMut(&str) -> Option<String>) -> bool {
    exchange_with_receipt(id, token, None, execute)
}

fn exchange_with_receipt(
    id: &str,
    token: &str,
    receipt: Option<&str>,
    mut execute: impl FnMut(&str) -> Option<String>,
) -> bool {
    // Both literals are interpolated into an ES3 expression. Never quote or
    // execute arbitrary file content, including an untrusted script result.
    if !valid_id(id)
        || token.len() > 384
        || token.split(':').count() != 9
        || !token
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b".:_+-".contains(&b))
    {
        return false;
    }
    for (phase, expected) in [("offer", "get_build_identity"), ("answer", "accepted")] {
        let mut reply = format!("{expected}|{id}|{token}");
        let mut extra = String::new();
        if phase == "answer"
            && let Some(value) = receipt
        {
            extra = format!(",'{value}'");
            reply.push('|');
            reply.push_str(value);
        }
        let script = format!(
            "(function(){{var f=$.global.AEHLDiagnosticV2;return typeof f==='function'?f('{phase}','{id}','{token}'{extra}):'refused';}}())"
        );
        if execute(&script).as_deref() != Some(reply.as_str()) {
            return false;
        }
    }
    true
}

/// The wake is only an edge. Two panels may publish before either host
/// reaches idle, so ask this host for its own pending ID, never the last writer's.
pub fn exchange_local(
    token: &str,
    mut execute: impl FnMut(&str) -> Option<String>,
) -> Option<String> {
    let id = pending(&mut execute)?;
    exchange(&id, token, execute).then_some(id)
}

fn pending(execute: &mut impl FnMut(&str) -> Option<String>) -> Option<String> {
    execute(
        "(function(){var f=$.global.AEHLDiagnosticV2;return typeof f==='function'?f('pending','',''):'';}())",
    )
}

/// The receipt is sent only in the answer and must be echoed exactly. No
/// path, code or arbitrary text may enter the host's script expression.
pub fn exchange_local_selected(
    token: &str,
    receipt: &str,
    mut execute: impl FnMut(&str) -> Option<String>,
) -> Option<String> {
    if receipt.is_empty()
        || receipt.len() > 255
        || !receipt
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b":_".contains(&b))
    {
        return None;
    }
    let id = pending(&mut execute)?;
    (exchange_with_receipt(&id, token, Some(receipt), execute) && receipt != "UNAVAILABLE")
        .then_some(id)
}
