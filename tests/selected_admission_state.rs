#![allow(dead_code)]
extern crate self as after_effects;

pub mod sys {
    #[repr(C)]
    pub struct SPBasicSuite {
        unused: [u8; 0],
    }
}
#[path = "../agent/src/admission.rs"]
mod admission;
#[path = "../agent/src/diagnostic.rs"]
mod diagnostic;

use std::cell::Cell;
use std::ffi::{c_char, c_void};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use sys::SPBasicSuite;

struct Host {
    basic: *const SPBasicSuite,
}
struct Agent {
    host: Host,
    token: String,
    reference: Option<String>,
    evidence: Option<PathBuf>,
    birth: u64,
    admission_consumed: bool,
    owner: Cell<bool>,
}
impl Agent {
    fn owns_session(&self) -> bool {
        self.owner.get() && !OWNER_LOST.get()
    }
}

const REFERENCE: &str = env!("AEHL_EXPECTED_REFERENCE");
const SUCCESS: &[u8] = b"OWNERSHIP_READERS_ROLLBACK_UNPROVEN\0";
const CONFLICT: &[u8] = b"RENDERING\0";
const UNKNOWN: &[u8] = b"UNTRUSTED\0";

thread_local! {
    static MODE: Cell<u8> = const { Cell::new(0) };
    static CALLS: Cell<usize> = const { Cell::new(0) };
    static OWNER_LOST: Cell<bool> = const { Cell::new(false) };
    static CALLBACK_AFTER_REVOCATION: Cell<Option<bool>> = const { Cell::new(None) };
}

#[unsafe(no_mangle)]
unsafe extern "C" fn AEHotLoader_CheckAdmission(
    _: *const SPBasicSuite,
    ctx: *const c_void,
    owns: unsafe extern "C" fn(*const c_void) -> bool,
    count: *mut i32,
) -> *const c_char {
    assert!(unsafe { owns(ctx) });
    CALLS.set(CALLS.get() + 1);
    unsafe { *count = -1 };
    let payload = match MODE.get() {
        1 => CONFLICT,
        2 => UNKNOWN,
        3 => {
            OWNER_LOST.set(true);
            CALLBACK_AFTER_REVOCATION.set(Some(unsafe { owns(ctx) }));
            unsafe { *count = 2 };
            SUCCESS
        }
        4 => {
            unsafe { *count = 2 };
            CONFLICT // A refusal cannot claim inventory completion.
        }
        5 => {
            std::thread::sleep(Duration::from_millis(1200));
            CALLBACK_AFTER_REVOCATION.set(Some(unsafe { owns(ctx) }));
            unsafe { *count = 2 };
            SUCCESS
        }
        _ => {
            unsafe { *count = 2 };
            SUCCESS
        }
    };
    payload.as_ptr().cast()
}

fn main() {
    let mode = std::env::args().nth(1).unwrap();
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_millis() as u64;
    let birth =
        (now - if mode == "expired-during" {
            40_000
        } else {
            1_000
        }) * 1000;
    let request = format!("{now}-1-1048576");
    let control = Path::new(env!("AEHL_SELECTED_CONTROL"));
    let mut agent = Agent {
        host: Host {
            basic: std::ptr::dangling(),
        },
        token: format!(
            "123:{birth}:{}:{}:{}:true:aarch64-apple-darwin:0.1.0:diagnostics-only-v1",
            "a".repeat(32),
            "b".repeat(32),
            "c".repeat(40)
        ),
        reference: Some(REFERENCE.to_owned()),
        evidence: Some(control.to_owned()),
        birth,
        admission_consumed: false,
        owner: Cell::new(true),
    };
    let final_path = control.join("admission.json");
    let temporary = control.join("admission.tmp");
    let mut supplied = request.clone();
    match mode.as_str() {
        "stale" => supplied = format!("{}-1-1048576", now - 40_000),
        "before-birth" => supplied = format!("{}-1-1048576", now - 2_000),
        "repeated-panel" => supplied = format!("{now}-2-1048576"),
        "injected-id" => supplied = format!("{now}-1-1048576\n"),
        "foreign-owner" => agent.owner.set(false),
        "foreign-evidence" => agent.evidence = Some(control.join("foreign")),
        "foreign-reference" => agent.reference = Some("unexpected".to_owned()),
        "old-receipt" => std::fs::write(&final_path, "foreign").unwrap(),
        "partial-receipt" => std::fs::write(&temporary, "foreign").unwrap(),
        "old-completion" => std::fs::write(control.join("completed.txt"), "foreign").unwrap(),
        "rendering" => MODE.set(1),
        "unknown-sdk" => MODE.set(2),
        "lost-during" => MODE.set(3),
        "bad-count" => MODE.set(4),
        "expired-during" => {
            supplied = format!("{}-1-1048576", now - 29_000);
            MODE.set(5);
        }
        _ => {}
    }
    let accepted = admission::run(&mut agent, &supplied);
    if matches!(mode.as_str(), "lost-during" | "expired-during") {
        assert_eq!(CALLBACK_AFTER_REVOCATION.get(), Some(false));
    }
    let writes = mode == "valid" || mode == "rendering";
    assert_eq!(accepted, writes);
    assert_eq!(
        CALLS.get(),
        usize::from(matches!(
            mode.as_str(),
            "valid" | "rendering" | "unknown-sdk" | "lost-during" | "bad-count" | "expired-during"
        ))
    );
    if writes {
        let text = std::fs::read_to_string(&final_path).unwrap();
        assert!(text.contains(r#""status":"REFUSED""#));
        assert!(text.contains(r#""registration":"NOT_RUN""#));
        assert!(text.contains(&format!(r#""request":"{request}""#)));
        assert!(text.contains(&format!(r#""owner":"{}""#, agent.token)));
        if mode == "valid" {
            assert!(text.contains(r#""reason":"OWNERSHIP_READERS_ROLLBACK_UNPROVEN""#));
            assert!(text.contains(r#""queue":"STOPPED""#));
            assert!(text.contains(r#""marker":"ABSENT""#));
            assert!(text.contains(r#""installed":2"#));
        } else {
            assert!(text.contains(r#""reason":"RENDERING""#));
            assert!(text.contains(r#""queue":"RENDERING""#));
            assert!(text.contains(r#""marker":"UNKNOWN""#));
            assert!(text.contains(r#""installed":-1"#));
        }
        // The receipt is enough to make normal repeats inert. Remove it to
        // prove that the consumed native attempt also has an in-memory gate.
        std::fs::remove_file(&final_path).unwrap();
    } else if mode == "old-receipt" {
        assert_eq!(std::fs::read_to_string(&final_path).unwrap(), "foreign");
    } else if mode == "partial-receipt" {
        assert_eq!(std::fs::read_to_string(&temporary).unwrap(), "foreign");
    } else {
        assert!(!final_path.exists());
    }
    if CALLS.get() == 1 {
        agent.owner.set(true);
        OWNER_LOST.set(false);
        MODE.set(0);
        assert!(!admission::run(&mut agent, &request));
        assert_eq!(CALLS.get(), 1);
        assert!(!final_path.exists());
    }
}
