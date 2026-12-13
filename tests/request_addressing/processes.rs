use super::*;
use std::path::{Path, PathBuf};
use std::process::{Child, Command};
use std::time::{Duration, Instant};
use std::{fs, io};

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

fn persistence_worker(dir: &Path, role: &str) {
    let (_, target, foreign) = fixture();
    let epoch = 9.try_into().unwrap();
    if role == "resume-blocked" {
        let error = store::transact(dir, epoch, |model| -> () {
            let _ = model.submit(foreign, [7; 32]);
            panic!("recovery must refuse before processing a replacement request")
        })
        .unwrap_err();
        assert_eq!(error.kind(), io::ErrorKind::InvalidData);
        return;
    }

    let request = match store::transact(dir, epoch, |model| model.state()).unwrap() {
        State::Unknown(request) => request,
        state => panic!("expected a timed-out request, got {state:?}"),
    };
    if role == "resume-finished" {
        store::transact(dir, epoch, |model| {
            let reply = Reply {
                request,
                sender: target,
                outcome: Outcome::Rejected,
            };
            assert!(model.submit(foreign, [7; 32]).is_none());
            assert!(!model.claim(target, MODULE, request));
            assert!(!model.cancel_unclaimed(request));
            assert!(!model.accept(reply));
            assert!(!model.reconcile(foreign, request));
            assert!(!model.reconcile(
                target,
                Request {
                    id: request.id + 1,
                    ..request
                }
            ));
            assert!(model.reconcile(target, request));
            assert_eq!(model.state(), State::Confirmed(reply));
            let next = model.submit(foreign, [7; 32]).unwrap();
            assert!(next.id > request.id);
            assert!(!model.claim(target, MODULE, request));
            assert!(!model.accept(reply));
        })
        .unwrap();
        return;
    }

    let stop_at = match role {
        "stop-partial-write" => store::Stage::PartialWrite,
        "stop-after-sync" => store::Stage::AfterSync,
        _ => panic!("unexpected persistence role {role}"),
    };
    store::transact_with_hook(
        dir,
        epoch,
        |model| model.finish(target, request, Outcome::Rejected).unwrap(),
        |stage| {
            if stage == stop_at {
                let ready = dir.join(format!("writer-{}.paused", std::process::id()));
                fs::write(ready, []).unwrap();
                wait_for(&dir.join("writer-continue"));
            }
            Ok(())
        },
    )
    .unwrap();
    fs::write(dir.join("writer-returned"), []).unwrap();
}

fn start_persistence_worker(dir: &Path, role: &str) -> Child {
    Command::new(std::env::current_exe().unwrap())
        .args([
            "--exact",
            "request_addressing::processes::writer_exit_preserves_recovery_boundary",
        ])
        .env("ADDRESS_TEST_ROLE", role)
        .env("ADDRESS_TEST_DIR", dir)
        .spawn()
        .unwrap()
}

#[test]
fn write_and_sync_failures_refuse_permission_and_block_reopen() {
    for (name, failing_stage) in [
        ("before-write", store::Stage::BeforeWrite),
        ("partial-write", store::Stage::PartialWrite),
        ("before-sync", store::Stage::BeforeSync),
    ] {
        let (dir, request) = setup(name);
        let mut injected = false;
        let error = store::transact_with_hook(
            &dir,
            request.epoch,
            |model| {
                assert!(model.claim(request.target, MODULE, request));
                true
            },
            |stage| {
                assert!(!injected, "continued after the simulated I/O failure");
                if stage == failing_stage {
                    injected = true;
                    return Err(io::Error::other(name));
                }
                Ok(())
            },
        )
        .unwrap_err();
        assert!(injected);
        assert_eq!(error.to_string(), name);
        if failing_stage == store::Stage::BeforeSync {
            let (control_dir, control_request) = setup("valid-claim-control");
            assert_eq!(control_request, request);
            let claimed = store::transact(&control_dir, request.epoch, |model| {
                model.claim(request.target, MODULE, request)
            })
            .unwrap();
            assert!(claimed);
            assert_eq!(
                fs::read(dir.join("record")).unwrap(),
                fs::read(control_dir.join("record")).unwrap(),
                "the failed sync must leave complete record bytes for this check"
            );
        }
        assert!(
            start_persistence_worker(&dir, "resume-blocked")
                .wait()
                .unwrap()
                .success()
        );
    }
}

#[test]
fn writer_exit_preserves_recovery_boundary() {
    if let Ok(role) = std::env::var("ADDRESS_TEST_ROLE") {
        return persistence_worker(
            &PathBuf::from(std::env::var_os("ADDRESS_TEST_DIR").unwrap()),
            &role,
        );
    }

    for (writer_role, recovery_role) in [
        ("stop-partial-write", "resume-blocked"),
        ("stop-after-sync", "resume-finished"),
    ] {
        let (dir, request) = setup(writer_role);
        store::transact(&dir, request.epoch, |model| {
            assert!(model.claim(request.target, MODULE, request));
            model.timeout(request);
        })
        .unwrap();
        let mut writer = start_persistence_worker(&dir, writer_role);
        wait_for(&dir.join(format!("writer-{}.paused", writer.id())));
        assert!(writer.try_wait().unwrap().is_none());
        writer.kill().unwrap();
        assert!(!writer.wait().unwrap().success());
        assert!(!dir.join("writer-returned").exists());
        assert!(
            start_persistence_worker(&dir, recovery_role)
                .wait()
                .unwrap()
                .success()
        );
    }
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
