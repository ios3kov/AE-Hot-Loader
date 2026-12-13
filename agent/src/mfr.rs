//! A single render can follow a completed, launcher-confirmed local V2 exchange.
use super::{Agent, diagnostic};
use after_effects::sys::{AEGP_PluginID, SPBasicSuite};
use std::ffi::{CStr, CString, c_char, c_void};
use std::io::Read;
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::path::Path;
use std::time::Instant;

pub(super) enum State {
    Idle,
    Pending(String, Instant),
    Resume(String, Instant, String),
    Consumed,
}

unsafe extern "C" {
    #[cfg(aehl_mfr_lease)]
    fn AEHotLoader_AbortMfrLease() -> bool;

    fn AEHotLoader_RunMfr(
        basic: *const SPBasicSuite,
        id: AEGP_PluginID,
        context: *const c_void,
        owns: unsafe extern "C" fn(*const c_void) -> bool,
        request: *const c_char,
        birth: u64,
        resume: bool,
        output: *mut c_char,
        size: usize,
    ) -> bool;
}

// Called synchronously on the main thread. The native driver never stores
// this function or its context, and never exposes either to the effect.
unsafe extern "C" fn owns(context: *const c_void) -> bool {
    std::panic::catch_unwind(|| unsafe { &*context.cast::<Agent>() }.owns_session())
        .unwrap_or(false)
}

fn run(agent: &Agent, request: &str, resume: bool) -> Option<String> {
    let request = CString::new(request).ok()?;
    let mut output = vec![0u8; 16384];
    let ok = unsafe {
        AEHotLoader_RunMfr(
            agent.host.basic,
            agent.host.id,
            std::ptr::from_ref(agent).cast(),
            owns,
            request.as_ptr(),
            agent.birth,
            resume,
            output.as_mut_ptr().cast(),
            output.len(),
        )
    };
    if !ok || !agent.owns_session() {
        return None;
    }
    Some(
        CStr::from_bytes_until_nul(&output)
            .ok()?
            .to_str()
            .ok()?
            .to_owned(),
    )
}

fn matches_record(path: &Path, expected: &str) -> bool {
    let Ok(before) = path.symlink_metadata() else {
        return false;
    };
    if !before.is_file() || before.nlink() != 1 || before.len() != expected.len() as u64 {
        return false;
    }
    // Darwin O_NOFOLLOW | O_NONBLOCK. A replaced permit cannot block idle.
    let Ok(file) = std::fs::OpenOptions::new()
        .read(true)
        .custom_flags(0x100 | 4)
        .open(path)
    else {
        return false;
    };
    let same = |current: std::fs::Metadata| {
        before.dev() == current.dev()
            && before.ino() == current.ino()
            && before.ctime() == current.ctime()
            && before.ctime_nsec() == current.ctime_nsec()
    };
    let mut text = String::new();
    file.metadata().is_ok_and(same)
        && (&file).take(32768).read_to_string(&mut text).is_ok()
        && text == expected
        && path.symlink_metadata().is_ok_and(same)
}

fn absent(path: &Path) -> bool {
    matches!(path.symlink_metadata(), Err(e) if e.kind() == std::io::ErrorKind::NotFound)
}

pub(super) fn poll(agent: &mut Agent) -> bool {
    let handled = advance(agent);
    // Includes expiration, loss of ownership, failed publication and rejected
    // permits. If a worker is still alive, native code defers until next idle.
    #[cfg(aehl_mfr_lease)]
    if matches!(agent.render, State::Consumed) {
        let _ = unsafe { AEHotLoader_AbortMfrLease() };
    }
    handled
}

fn advance(agent: &mut Agent) -> bool {
    let (request, start, receipt) = match &agent.render {
        State::Idle => return false,
        State::Consumed => return true,
        State::Pending(id, start) => (id, start, None),
        State::Resume(id, start, cancelled) => (id, start, Some(cancelled)),
    };
    let recovery = option_env!("AEHL_MFR_RECOVERY") == Some("1");
    let folder = Path::new(env!("AEHL_MFR_CONTROL"));
    let first = folder.join("mfr.go");
    let second = folder.join("mfr-b.go");
    let resume = receipt.is_some();
    if start.elapsed().as_secs() >= 60 || !agent.owns_session() {
        agent.render = State::Consumed;
        return true;
    }
    let go = if resume { &second } else { &first };
    if absent(go) {
        return true;
    }
    let request = request.clone();
    let receipt = receipt.cloned();
    agent.render = State::Consumed;
    // A previous or partial outcome precludes another call into the host.
    if !absent(&folder.join("mfr.json"))
        || !absent(&folder.join("mfr.tmp"))
        || (recovery
            && (!absent(&folder.join("mfr-a.tmp"))
                || (!resume && !absent(&folder.join("mfr-a.json")))))
    {
        return true;
    }
    let permit = matches_record(&first, &format!("{request}|{}\n", agent.token))
        && match receipt {
            Some(text) => {
                recovery
                    && matches_record(&folder.join("mfr-a.json"), &format!("{text}\n"))
                    && matches_record(&second, &format!("{request}|B|{}|{text}\n", agent.token))
            }
            None => !recovery || absent(&second),
        }
        && agent.owns_session();
    let answer = permit
        .then(|| run(agent, &request, resume))
        .flatten()
        .unwrap_or_else(|| r#"{"status":"REFUSED","stage":"authorization"}"#.to_owned());
    if recovery && !resume {
        if diagnostic::publish_record(folder, "mfr-a.tmp", "mfr-a.json", &answer).is_ok()
            && answer.starts_with(r#"{"status":"CANCELLED","attempt":1,"#)
            && agent.owns_session()
        {
            agent.render = State::Resume(request, Instant::now(), answer);
        }
    } else {
        let _ = diagnostic::publish_record(folder, "mfr.tmp", "mfr.json", &answer);
    }
    true
}
