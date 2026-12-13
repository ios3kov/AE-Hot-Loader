//! Host-local diagnostics. The shared wake contains no command or executable text.
//! Only a panel in this host with the current request ID can answer the offer.

use std::fs::{self, File};
use std::io::Read;
use std::os::unix::fs::MetadataExt;
use std::path::Path;
use std::time::SystemTime;

// A rewrite with the same payload can signal a different pending panel.
// This fingerprint only triggers a host-local query, never an authorization.
#[derive(Debug, PartialEq, Eq)]
pub struct Wake {
    id: String,
    device: u64,
    inode: u64,
    modified: SystemTime,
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
