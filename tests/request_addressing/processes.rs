use super::*;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Child, Command};
use std::time::{Duration, Instant};

fn wait_for(path: &Path) {
    let start = Instant::now();
    while !path.exists() {
        assert!(
            start.elapsed() < Duration::from_secs(3),
            "barrier timed out: {path:?}"
        );
        std::thread::sleep(Duration::from_millis(1));
    }
}

fn gate(dir: &Path, role: &str) -> PathBuf {
    match role {
        "first" | "second" | "cancel" => dir.join("race.go"),
        _ => dir.join(format!("{role}.go")),
    }
}

// Each child starts a fresh coordinator, with no state inherited from the parent.
// The two claimants intentionally represent the same eligible logical identity.
fn worker(dir: &Path, role: &str) {
    let (_, a, b) = fixture();
    let epoch = 9.try_into().unwrap();
    let original = store::transact(dir, epoch, |m| m.state()).unwrap();
    let request = match original {
        State::InFlight(r) | State::Unknown(r) => r,
        _ => panic!("unexpected state {original:?}"),
    };
    fs::write(dir.join(format!("{role}.{}.ready", std::process::id())), []).unwrap();
    wait_for(&gate(dir, role));
    if role == "probe" {
        let file = fs::File::options()
            .read(true)
            .write(true)
            .open(dir.join("record"))
            .unwrap();
        assert!(matches!(file.try_lock(), Err(fs::TryLockError::WouldBlock)));
        fs::write(dir.join(role), "true").unwrap();
        return;
    }
    let result = store::transact(dir, epoch, |m| match role {
        "first" | "second" | "late" => m.claim(a, MODULE, request),
        "cancel" => {
            m.timeout(request);
            m.cancel_unclaimed(request)
        }
        "timeout" => {
            m.timeout(request);
            m.state() == State::Unknown(request)
        }
        "restart" => {
            assert_eq!(m.state(), State::Unknown(request));
            assert!(!m.cancel_unclaimed(request));
            assert!(!m.claim(a, MODULE, request));
            assert!(!m.reconcile(a, request));
            assert!(m.submit(a, MODULE).is_none());
            assert!(
                m.submit(
                    Instance {
                        session: b.session,
                        ..a
                    },
                    MODULE
                )
                .is_none()
            );
            true
        }
        _ => panic!("unexpected role"),
    })
    .unwrap();
    fs::write(dir.join(role), result.to_string()).unwrap();
}

fn start(dir: &Path, role: &str) -> Child {
    Command::new(std::env::current_exe().unwrap())
        .args([
            "--exact",
            "request_addressing::processes::coordinator_processes",
        ])
        .env("ADDRESS_TEST_ROLE", role)
        .env("ADDRESS_TEST_DIR", dir)
        .spawn()
        .unwrap()
}

fn release(dir: &Path, workers: &mut [(&str, Child)]) -> Vec<bool> {
    for (role, child) in workers.iter() {
        wait_for(&dir.join(format!("{role}.{}.ready", child.id())));
    }
    fs::write(gate(dir, workers[0].0), []).unwrap();
    workers
        .iter_mut()
        .map(|(role, child)| {
            assert!(child.wait().unwrap().success());
            fs::read_to_string(dir.join(role)).unwrap().parse().unwrap()
        })
        .collect()
}

fn setup(name: &str) -> (PathBuf, Request) {
    let dir = PathBuf::from(std::env::var_os("AEHL_TEST_BRIDGE_DIR").unwrap()).join(name);
    let (_, a, _) = fixture();
    let request = store::provision(&dir, 9.try_into().unwrap(), a, MODULE).unwrap();
    (dir, request)
}

#[test]
fn coordinator_processes() {
    if let Ok(role) = std::env::var("ADDRESS_TEST_ROLE") {
        return worker(
            &PathBuf::from(std::env::var_os("ADDRESS_TEST_DIR").unwrap()),
            &role,
        );
    }

    // Independently prove exclusion while a transaction is inside the lock.
    // Merely observing one winner could also happen with sequential scheduling.
    let (dir, r) = setup("lock-probe");
    let probe = start(&dir, "probe");
    wait_for(&dir.join(format!("probe.{}.ready", probe.id())));
    store::transact(&dir, r.epoch, |_| {
        assert_eq!(release(&dir, &mut [("probe", probe)]), [true]);
    })
    .unwrap();

    let (dir, r) = setup("claim-race");
    let mut pair = [
        ("first", start(&dir, "first")),
        ("second", start(&dir, "second")),
    ];
    assert_ne!(pair[0].1.id(), pair[1].1.id());
    let wins = release(&dir, &mut pair);
    assert_ne!(wins[0], wins[1]);
    // No process that made the claim or recorded the timeout is alive on restart.
    for role in ["timeout", "restart"] {
        assert_eq!(release(&dir, &mut [(role, start(&dir, role))]), [true]);
    }
    let reply = store::transact(&dir, r.epoch, |m| m.finish(r.target, r, Outcome::Applied))
        .unwrap()
        .unwrap();
    store::transact(&dir, r.epoch, |m| {
        assert!(!m.accept(reply));
        assert!(m.reconcile(r.target, r));
    })
    .unwrap();
    assert_eq!(
        store::transact(&dir, r.epoch, |m| m.state()).unwrap(),
        State::Confirmed(reply)
    );

    let (dir, r) = setup("cancel-race");
    let wins = release(
        &dir,
        &mut [
            ("first", start(&dir, "first")),
            ("cancel", start(&dir, "cancel")),
        ],
    );
    assert_ne!(wins[0], wins[1]);
    let expected = if wins[0] {
        State::Unknown(r)
    } else {
        State::Cancelled(r)
    };
    assert_eq!(
        store::transact(&dir, r.epoch, |m| m.state()).unwrap(),
        expected
    );

    let (dir, old) = setup("old-reader");
    let reader = start(&dir, "late");
    wait_for(&dir.join(format!("late.{}.ready", reader.id())));
    store::transact(&dir, old.epoch, |m| m.timeout(old)).unwrap();
    store::transact(&dir, old.epoch, |m| {
        assert!(m.submit(old.target, MODULE).is_none());
        assert!(!m.cancel_unclaimed(Request {
            id: old.id + 1,
            ..old
        }));
        assert!(m.cancel_unclaimed(old));
    })
    .unwrap();
    let next = store::transact(&dir, old.epoch, |m| m.submit(old.target, MODULE))
        .unwrap()
        .unwrap();
    assert_ne!(next.id, old.id);
    assert_eq!(release(&dir, &mut [("late", reader)]), [false]);
    store::transact(&dir, old.epoch, |m| {
        m.timeout(old);
        assert!(!m.cancel_unclaimed(old));
        assert!(m.claim(next.target, MODULE, next));
    })
    .unwrap();
}

#[test]
fn damaged_missing_or_wrong_epoch_record_never_resets_the_coordinator() {
    let (dir, r) = setup("damaged");
    store::transact(&dir, r.epoch, |m| {
        assert!(m.claim(r.target, MODULE, r));
        m.timeout(r);
    })
    .unwrap();
    let path = dir.join("record");
    let bytes = fs::read(&path).unwrap();
    assert!(store::transact(&dir, 8.try_into().unwrap(), |_| panic!()).is_err());
    let mut flipped = bytes.clone();
    flipped[80] ^= 1; // Running -> Unclaimed without changing the checksum.
    for damaged in [
        flipped,
        bytes[..10].to_vec(),
        [bytes.as_slice(), &[0]].concat(),
        vec![],
    ] {
        fs::write(&path, &damaged).unwrap();
        assert!(store::transact(&dir, r.epoch, |_| panic!()).is_err());
        assert_eq!(fs::read(&path).unwrap(), damaged);
    }
    fs::remove_file(&path).unwrap();
    assert!(store::transact(&dir, r.epoch, |_| panic!()).is_err());
    assert!(store::provision(&dir, r.epoch, r.target, MODULE).is_err());
    assert!(!path.exists());
}
