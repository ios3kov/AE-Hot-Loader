//! A single render can follow a completed, launcher-confirmed local V2 exchange.
use super::{Agent, diagnostic};
use after_effects::sys::{AEGP_PluginID, SPBasicSuite};
use std::ffi::{CStr, CString, c_char, c_void};
use std::io::Read;
use std::path::Path;
use std::time::Instant;

pub(super) enum State {
    Idle,
    Pending(String, Instant),
    Consumed,
}

unsafe extern "C" {
    fn AEHotLoader_RunMfr(
        basic: *const SPBasicSuite,
        id: AEGP_PluginID,
        context: *const c_void,
        execute: unsafe extern "C" fn(*const c_void, *const c_char, *mut c_char, usize) -> bool,
        request: *const c_char,
        birth: u64,
        output: *mut c_char,
        size: usize,
    ) -> bool;
}

// Called synchronously on the main thread. The native driver never stores
// this function or its context, and never exposes either to the effect.
unsafe extern "C" fn execute(
    context: *const c_void,
    program: *const c_char,
    output: *mut c_char,
    capacity: usize,
) -> bool {
    std::panic::catch_unwind(|| {
        let agent = unsafe { &*context.cast::<Agent>() };
        let Ok(program) = unsafe { CStr::from_ptr(program) }.to_str() else {
            return false;
        };
        if !agent.owns_session() {
            return false;
        }
        let Some(text) = agent.host.execute(program) else {
            return false;
        };
        if text.len() >= capacity || text.contains('\0') {
            return false;
        }
        unsafe {
            std::ptr::copy_nonoverlapping(text.as_ptr(), output.cast(), text.len());
            *output.add(text.len()) = 0;
        }
        true
    })
    .unwrap_or(false)
}

fn run(agent: &Agent, request: &str) -> Option<String> {
    let request = CString::new(request).ok()?;
    let mut output = vec![0u8; 16384];
    let ok = unsafe {
        AEHotLoader_RunMfr(
            agent.host.basic,
            agent.host.id,
            std::ptr::from_ref(agent).cast(),
            execute,
            request.as_ptr(),
            agent.birth,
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

pub(super) fn poll(agent: &mut Agent) -> bool {
    let (request, start) = match &agent.render {
        State::Idle => return false,
        State::Consumed => return true,
        State::Pending(id, start) => (id, start),
    };
    let folder = Path::new(env!("AEHL_MFR_CONTROL"));
    let go = folder.join("mfr.go");
    if start.elapsed().as_secs() >= 60 || !agent.owns_session() {
        agent.render = State::Consumed;
        return true;
    }
    if !go.exists() {
        return true;
    }
    let expected = format!("{request}|{}\n", agent.token);
    let request = request.clone();
    agent.render = State::Consumed;
    let mut text = String::new();
    let permit = go
        .symlink_metadata()
        .is_ok_and(|m| m.is_file() && m.len() == expected.len() as u64)
        && std::fs::File::open(go)
            .and_then(|f| f.take(512).read_to_string(&mut text))
            .is_ok()
        && text == expected
        && agent.owns_session();
    let answer = permit
        .then(|| run(agent, &request))
        .flatten()
        .unwrap_or_else(|| r#"{"status":"REFUSED","stage":"authorization"}"#.to_owned());
    let _ = diagnostic::publish_record(folder, "mfr.tmp", "mfr.json", &answer);
    true
}
