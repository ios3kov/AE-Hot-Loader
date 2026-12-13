#![allow(dead_code)]
extern crate self as after_effects;

pub mod sys {
    #[allow(non_camel_case_types)]
    pub type AEGP_PluginID = i32;
    #[repr(C)]
    pub struct SPBasicSuite {
        private: [u8; 0],
    }
}

#[path = "../agent/src/diagnostic.rs"]
mod diagnostic;
#[path = "../agent/src/mfr.rs"]
mod mfr;

use std::cell::RefCell;
use std::ffi::{CStr, c_char, c_void};
use std::path::Path;
use std::time::{Duration, Instant};
use sys::{AEGP_PluginID, SPBasicSuite};

const ID: &str = "1797189446742-1-424077447969";
const TOKEN: &str = "4321:1797189407146858:owned-session";
const BIRTH: u64 = 1797189407146858;
const A: &str = r#"{"status":"CANCELLED","attempt":1,"copy_status":-2,"active_after":0}"#;
const B: &str = r#"{"status":"DONE"}"#;

struct Host {
    basic: *const SPBasicSuite,
    id: AEGP_PluginID,
}
struct Agent {
    host: Host,
    token: String,
    birth: u64,
    render: mfr::State,
    valid_owner: bool,
}

impl Agent {
    fn owns_session(&self) -> bool {
        self.valid_owner
    }
}

thread_local! {
    static CALLS: RefCell<Vec<bool>> = const { RefCell::new(Vec::new()) };
    static FAIL_A: RefCell<bool> = const { RefCell::new(false) };
    static FAIL_B: RefCell<bool> = const { RefCell::new(false) };
    static LEASE: RefCell<bool> = const { RefCell::new(false) };
    static LEASE_CLOSES: RefCell<usize> = const { RefCell::new(0) };
}

#[cfg(aehl_mfr_lease)]
#[unsafe(no_mangle)]
extern "C" fn AEHotLoader_AbortMfrLease() -> bool {
    LEASE.with_borrow_mut(|held| {
        if *held {
            *held = false;
            LEASE_CLOSES.with_borrow_mut(|count| *count += 1);
        }
    });
    true
}

#[unsafe(no_mangle)]
unsafe extern "C" fn AEHotLoader_RunMfr(
    _: *const SPBasicSuite,
    id: AEGP_PluginID,
    context: *const c_void,
    owns: unsafe extern "C" fn(*const c_void) -> bool,
    request: *const c_char,
    birth: u64,
    resume: bool,
    output: *mut c_char,
    size: usize,
) -> bool {
    assert!(unsafe { owns(context) });
    assert_eq!(unsafe { CStr::from_ptr(request) }.to_str().unwrap(), ID);
    assert_eq!((id, birth), (1, BIRTH));
    CALLS.with_borrow_mut(|calls| calls.push(resume));
    if resume && FAIL_B.with_borrow(|fail| *fail) {
        return false;
    }
    let reply = if resume {
        B
    } else if FAIL_A.with_borrow(|fail| *fail) {
        r#"{"status":"REFUSED","stage":"probe"}"#
    } else {
        A
    };
    #[cfg(aehl_mfr_lease)]
    if reply == A {
        LEASE.with_borrow_mut(|held| {
            assert!(!*held);
            *held = true;
        });
    } else if reply == B {
        LEASE.with_borrow_mut(|held| {
            assert!(*held);
            *held = false;
            LEASE_CLOSES.with_borrow_mut(|count| *count += 1);
        });
    }
    assert!(reply.len() < size);
    unsafe {
        std::ptr::copy_nonoverlapping(reply.as_ptr(), output.cast(), reply.len());
        *output.add(reply.len()) = 0;
    }
    true
}

fn main() {
    let mode = std::env::args().nth(1).unwrap();
    let control = Path::new(env!("AEHL_MFR_CONTROL"));
    let mut agent = Agent {
        host: Host {
            basic: std::ptr::null(),
            id: 1,
        },
        token: TOKEN.to_owned(),
        birth: BIRTH,
        render: mfr::State::Pending(ID.to_owned(), Instant::now()),
        valid_owner: true,
    };
    let a_permit = format!("{ID}|{TOKEN}\n");
    let b_permit = format!("{ID}|B|{TOKEN}|{A}\n");
    let path_a = control.join("mfr.go");
    let path_b = control.join("mfr-b.go");
    if mode == "early-b" {
        std::fs::write(&path_b, &b_permit).unwrap();
    }
    if mode == "publication-conflict" {
        std::fs::write(control.join("mfr-a.json"), "foreign\n").unwrap();
    }
    if mode == "pending-conflict" {
        std::fs::write(control.join("mfr-a.tmp"), "foreign\n").unwrap();
    }
    if mode == "failure-a" {
        FAIL_A.with_borrow_mut(|value| *value = true);
    }
    if mode == "failure-b" {
        FAIL_B.with_borrow_mut(|value| *value = true);
    }
    if mode == "linked-a" {
        std::fs::write(control.join("foreign"), &a_permit).unwrap();
        std::fs::hard_link(control.join("foreign"), &path_a).unwrap();
    } else if mode == "stale-a" {
        std::fs::write(&path_a, a_permit.replace(ID, "1797189446742-1-1")).unwrap();
    } else {
        std::fs::write(&path_a, &a_permit).unwrap();
    }
    assert!(mfr::poll(&mut agent));
    if mode == "valid"
        || mode == "stale-b"
        || mode == "expired-b"
        || mode == "changed-receipt"
        || mode == "owner-loss"
        || mode == "changed-permit-a"
        || mode == "linked-b"
        || mode == "failure-b"
        || mode == "conflict-b"
        || mode == "pending-b"
    {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr-a.json")).unwrap(),
            format!("{A}\n")
        );
        assert!(matches!(agent.render, mfr::State::Resume(..)));
        // A repeat without B still cannot execute native work again.
        assert!(mfr::poll(&mut agent));
        CALLS.with_borrow(|calls| assert_eq!(*calls, [false]));
        if mode == "expired-b" {
            if let mfr::State::Resume(_, start, _) = &mut agent.render {
                *start = Instant::now() - Duration::from_secs(180);
            }
        }
        if mode == "owner-loss" {
            agent.valid_owner = false;
        }
        if mode == "changed-receipt" {
            std::fs::write(control.join("mfr-a.json"), format!(" {A}\n")).unwrap();
        }
        if mode == "changed-permit-a" {
            std::fs::write(&path_a, "foreign\n").unwrap();
        }
        if mode == "conflict-b" {
            std::fs::write(control.join("mfr.json"), "foreign\n").unwrap();
        }
        if mode == "pending-b" {
            std::fs::write(control.join("mfr.tmp"), "foreign\n").unwrap();
        }
        let submitted = if mode == "stale-b" {
            b_permit.replace(ID, "1797189446742-1-1")
        } else {
            b_permit.clone()
        };
        if mode == "linked-b" {
            std::fs::write(control.join("foreign"), submitted).unwrap();
            std::os::unix::fs::symlink(control.join("foreign"), &path_b).unwrap();
        } else {
            std::fs::write(&path_b, submitted).unwrap();
        }
        assert!(mfr::poll(&mut agent));
    }
    // Replacing a refused or used permit with a valid one cannot replay work.
    agent.valid_owner = true;
    std::fs::write(&path_a, a_permit).unwrap();
    std::fs::write(&path_b, b_permit).unwrap();
    assert!(mfr::poll(&mut agent));
    assert!(mfr::poll(&mut agent));
    assert!(matches!(agent.render, mfr::State::Consumed));
    CALLS.with_borrow(|calls| {
        if mode == "valid" || mode == "failure-b" {
            assert_eq!(*calls, [false, true]);
        } else if matches!(
            mode.as_str(),
            "stale-a" | "early-b" | "linked-a" | "publication-conflict" | "pending-conflict"
        ) {
            assert!(calls.is_empty());
        } else {
            assert_eq!(*calls, [false]);
        }
    });
    if mode == "valid" {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr.json")).unwrap(),
            format!("{B}\n")
        );
    }
    if mode == "failure-b" {
        assert!(
            std::fs::read_to_string(control.join("mfr.json"))
                .unwrap()
                .contains("REFUSED")
        );
    }
    if mode == "publication-conflict" {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr-a.json")).unwrap(),
            "foreign\n"
        );
    }
    if mode == "pending-conflict" {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr-a.tmp")).unwrap(),
            "foreign\n"
        );
    }
    if mode == "conflict-b" {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr.json")).unwrap(),
            "foreign\n"
        );
    }
    if mode == "pending-b" {
        assert_eq!(
            std::fs::read_to_string(control.join("mfr.tmp")).unwrap(),
            "foreign\n"
        );
    }
    #[cfg(aehl_mfr_lease)]
    {
        assert!(!LEASE.with_borrow(|held| *held));
        let first_completed = !matches!(
            mode.as_str(),
            "stale-a" | "early-b" | "linked-a" | "publication-conflict" | "pending-conflict" | "failure-a"
        );
        assert_eq!(LEASE_CLOSES.with_borrow(|count| *count), usize::from(first_completed));
    }
}
