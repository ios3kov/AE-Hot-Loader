//! One bounded, read-only admission decision for a selected validation build.
use super::{Agent, diagnostic};
use after_effects::sys::SPBasicSuite;
use std::ffi::{CStr, c_char, c_void};
use std::path::Path;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

unsafe extern "C" {
    fn AEHotLoader_CheckAdmission(
        basic: *const SPBasicSuite,
        context: *const c_void,
        owns: unsafe extern "C" fn(*const c_void) -> bool,
        count: *mut i32,
    ) -> *const c_char;
}

struct Request<'a> {
    agent: &'a Agent,
    clicked: SystemTime,
    deadline: Instant,
}

impl<'a> Request<'a> {
    const LIMIT: Duration = Duration::from_secs(30);

    fn new(agent: &'a Agent, request: &str) -> Option<Self> {
        let (timestamp, nonce) = request.split_once("-1-")?;
        if timestamp.len() != 13
            || !(1..=12).contains(&nonce.len())
            || !timestamp
                .bytes()
                .chain(nonce.bytes())
                .all(|b| b.is_ascii_digit())
        {
            return None;
        }
        let ms = timestamp.parse::<u64>().ok()?;
        if agent.birth == 0 || ms < agent.birth / 1000 {
            return None;
        }
        let clicked = UNIX_EPOCH + Duration::from_millis(ms);
        let start = Instant::now();
        let deadline = start + Self::LIMIT.checked_sub(clicked.elapsed().ok()?)?;
        Some(Self {
            agent,
            clicked,
            deadline,
        })
    }

    fn valid(&self) -> bool {
        self.agent.owns_session()
            && Instant::now() < self.deadline
            && self
                .clicked
                .elapsed()
                .is_ok_and(|elapsed| elapsed < Self::LIMIT)
    }
}

unsafe extern "C" fn owns(context: *const c_void) -> bool {
    // The native traversal checks the original panel deadline before each read.
    std::panic::catch_unwind(|| unsafe { &*context.cast::<Request<'_>>() }.valid()).unwrap_or(false)
}

pub(super) fn run(agent: &mut Agent, request: &str) -> bool {
    if std::mem::replace(&mut agent.admission_consumed, true) {
        return false;
    }
    let folder = Path::new(env!("AEHL_SELECTED_CONTROL"));
    let reference = env!("AEHL_EXPECTED_REFERENCE");
    let Some(scope) = Request::new(agent, request) else {
        return false;
    };
    if agent.evidence.as_deref() != Some(folder)
        || agent.reference.as_deref() != Some(reference)
        || !scope.valid()
        || !agent
            .token
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b":._+-".contains(&b))
        || agent.token.split(':').count() != 9
        || ![
            "admission.json",
            "admission.tmp",
            "completed.txt",
            "completed.tmp",
        ]
        .iter()
        .all(|name| {
            folder
                .join(name)
                .symlink_metadata()
                .is_err_and(|e| e.kind() == std::io::ErrorKind::NotFound)
        })
    {
        return false;
    }
    let mut installed = -1;
    // This call never stores a Rust pointer. Its returned reason is static.
    let reason = unsafe {
        AEHotLoader_CheckAdmission(
            agent.host.basic,
            std::ptr::from_ref(&scope).cast(),
            owns,
            &mut installed,
        )
    };
    if reason.is_null() || !scope.valid() {
        return false;
    }
    let Ok(reason) = unsafe { CStr::from_ptr(reason) }.to_str() else {
        return false;
    };
    let (queue, marker) = match reason {
        "OWNERSHIP_READERS_ROLLBACK_UNPROVEN" if (1..=8192).contains(&installed) => {
            ("STOPPED", "ABSENT")
        }
        "RENDERING" | "PAUSED" if installed == -1 => (reason, "UNKNOWN"),
        "ALREADY_PRESENT" if installed == -1 => ("UNKNOWN", "PRESENT"),
        "INVALID_SELECTION" | "OWNER_CONFLICT" | "SUITE_UNKNOWN" | "RELEASE_FAILED"
        | "REGISTRY_UNKNOWN" | "QUEUE_UNKNOWN" | "TIMED_OUT" | "REENTRANT"
            if installed == -1 =>
        {
            ("UNKNOWN", "UNKNOWN")
        }
        _ => return false,
    };
    let token = &agent.token;
    let text = format!(
        r#"{{"status":"REFUSED","reason":"{reason}","registration":"NOT_RUN","queue":"{queue}","marker":"{marker}","installed":{installed},"owner":"{token}","request":"{request}","selected_reference":"{reference}"}}"#
    );
    diagnostic::publish_record(folder, "admission.tmp", "admission.json", &text).is_ok()
        && scope.valid()
}
