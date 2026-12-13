use super::addressing::*;

const MODULE: [u8; 32] = [42; 32];

fn fixture() -> (Coordinator, Instance, Instance) {
    let a = Instance {
        pid: 11.try_into().unwrap(),
        birth: 100.try_into().unwrap(),
        session: 1.try_into().unwrap(),
        agent_build: 7.try_into().unwrap(),
    };
    let b = Instance {
        pid: 12.try_into().unwrap(),
        birth: 200.try_into().unwrap(),
        session: 2.try_into().unwrap(),
        ..a
    };
    (Coordinator::new(9.try_into().unwrap()), a, b)
}

#[test]
fn only_selected_instance_can_claim_once_in_either_poll_order() {
    for foreign_first in [false, true] {
        let (mut model, a, b) = fixture();
        for (target, foreign) in [(a, b), (b, a)] {
            let request = model.submit(target, MODULE).unwrap();
            let order = if foreign_first {
                [foreign, target]
            } else {
                [target, foreign]
            };
            for receiver in order {
                assert_eq!(model.claim(receiver, MODULE, request), receiver == target);
            }
            assert!(!model.claim(target, MODULE, request));
            assert!(model.finish(foreign, request, Outcome::Rejected).is_none());
            let reply = model.finish(target, request, Outcome::Applied).unwrap();
            assert!(model.accept(reply));
            assert!(!model.accept(reply));
            assert!(!model.claim(target, MODULE, request));
            assert_eq!(model.state(), State::Confirmed(reply));
        }
    }
}

#[test]
fn process_reuse_session_build_and_payload_must_match() {
    let (mut model, a, b) = fixture();
    let request = model.submit(a, MODULE).unwrap();
    let others = [
        Instance { pid: b.pid, ..a },
        Instance {
            birth: b.birth,
            ..a
        },
        Instance {
            session: b.session,
            ..a
        },
        Instance {
            agent_build: 8.try_into().unwrap(),
            ..a
        },
    ];
    for other in others {
        assert!(!model.claim(other, MODULE, request));
        assert!(!model.claim(
            other,
            MODULE,
            Request {
                target: other,
                ..request
            }
        ));
    }
    assert!(!model.claim(a, [1; 32], request));
    assert!(!model.claim(
        a,
        [1; 32],
        Request {
            module_sha256: [1; 32],
            ..request
        }
    ));
    assert!(!model.accept(Reply {
        request,
        sender: a,
        outcome: Outcome::Applied
    }));
    assert!(model.claim(a, MODULE, request));
    let reply = model.finish(a, request, Outcome::Rejected).unwrap();
    for sender in others {
        assert!(!model.accept(Reply { sender, ..reply }));
    }
    assert!(!model.accept(Reply {
        outcome: Outcome::Applied,
        ..reply
    }));
    assert!(!model.accept(Reply {
        request: Request {
            module_sha256: [1; 32],
            ..request
        },
        ..reply
    }));
    assert!(model.accept(reply));
    assert_eq!(model.state(), State::Confirmed(reply));
}

#[test]
fn timeout_before_claim_blocks_late_delivery_and_new_ids() {
    let (mut model, a, b) = fixture();
    let request = model.submit(a, MODULE).unwrap();
    assert!(model.submit(a, MODULE).is_none());
    model.timeout(request);
    assert!(!model.claim(a, MODULE, request));
    assert!(model.finish(a, request, Outcome::Rejected).is_none());
    assert!(!model.reconcile(a, request));
    for target in [
        a,
        b,
        Instance {
            session: b.session,
            ..a
        },
    ] {
        assert!(model.submit(target, MODULE).is_none());
    }
    assert_eq!(model.state(), State::Unknown(request));
}

#[test]
fn timeout_during_work_or_in_transit_requires_separate_status_check() {
    for in_transit in [false, true] {
        let (mut model, a, b) = fixture();
        let request = model.submit(a, MODULE).unwrap();
        assert!(model.claim(a, MODULE, request));
        if !in_transit {
            model.timeout(request);
            assert!(!model.reconcile(a, request));
        }
        let reply = model.finish(a, request, Outcome::Applied).unwrap();
        if in_transit {
            model.timeout(request);
        }
        assert!(!model.accept(reply));
        assert!(!model.claim(a, MODULE, request));
        assert!(!model.reconcile(b, request));
        assert!(!model.reconcile(
            a,
            Request {
                id: request.id + 1,
                ..request
            }
        ));
        assert!(model.submit(a, MODULE).is_none());
        assert!(model.submit(b, [2; 32]).is_none());
        assert_eq!(model.state(), State::Unknown(request));
        assert!(model.reconcile(a, request));
        assert_eq!(model.state(), State::Confirmed(reply));
    }
}

#[test]
fn stale_reply_request_and_timer_cannot_affect_next_operation() {
    let (mut model, a, _) = fixture();
    let old = model.submit(a, MODULE).unwrap();
    assert!(model.claim(a, MODULE, old));
    let stale = model.finish(a, old, Outcome::Rejected).unwrap();
    assert!(model.accept(stale));
    let current = model.submit(a, MODULE).unwrap();
    assert_ne!(current.id, old.id);
    model.timeout(old);
    assert!(!model.claim(a, MODULE, old));
    assert!(model.claim(a, MODULE, current));
    assert!(model.finish(a, old, Outcome::Applied).is_none());
    let fresh = model.finish(a, current, Outcome::Rejected).unwrap();
    assert!(!model.accept(stale));
    let previous_epoch = Request {
        epoch: 8.try_into().unwrap(),
        ..current
    };
    assert!(!model.accept(Reply {
        request: previous_epoch,
        ..fresh
    }));
    assert_eq!(model.state(), State::InFlight(current));
    assert!(model.accept(fresh));
}

mod processes;
