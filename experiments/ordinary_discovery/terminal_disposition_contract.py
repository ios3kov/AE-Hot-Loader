"""Offline causal-ledger review. No launcher, Mach calls, or admission switch.

Input facts are assertions supplied by a hypothetical adapter. Accepting their
order does not authenticate native evidence, establish rights, or authorize AE.
Contribution IDs denote acquired references, not numeric port-name identities.
"""
import os


class Refusal(ValueError):
    pass


def review(events):
    """Review one serialized episode; retain incomplete/ambiguous obligations."""
    identity = None
    refs, workers = {}, {}
    mutated = retired = reaped = task_dead = closed = False
    reason = reserved = termination_result = None
    uncertain = wait_lost = False

    def require(value, message):
        if not value:
            raise Refusal(message)

    def quiescent():
        return all(w["joined"] for w in workers.values())

    def cleanup_boundary():
        require(reaped and task_dead and quiescent(), "cleanup before death/reap/joins")
        require(not uncertain, "unresolved ownership")

    for event in events:
        require(isinstance(event, dict), "event is not a record")
        require(not closed, "event after closure")
        op = event.get("op")
        if identity is None:
            require(op == "bind", "first event must bind")
            identity = event.get("identity")
            require(isinstance(identity, dict) and set(identity) == {
                "episode", "pid", "birth", "task_generation"}, "binding shape")
            require(all(type(v) is int and v > 0 for v in identity.values()), "binding value")
            require(event.get("provenance") and event.get("authority"), "missing binding/authority assertion")
            continue
        require(event.get("identity") == identity, "foreign episode or generation")
        if op == "own":
            if retired:
                # Retirement forbids new acquisition requests, not accounting
                # for messages already delivered to a retained receive worker.
                wid = event.get("import_worker")
                require(wid in workers and not workers[wid]["result"] and
                        not workers[wid]["joined"] and event.get("role") in
                        {"descriptor", "thread", "reply"}, "unattributed late import")
            rid = event.get("id")
            require(isinstance(rid, str) and rid and rid not in refs, "duplicate contribution")
            require(type(event.get("name")) is int and event["name"] > 0, "invalid name")
            role = event.get("role")
            require(role in {"task", "thread", "descriptor", "reply", "endpoint", "endpoint_send", "saved_route"}, "unknown contribution role")
            require(event.get("right") == ({"reply": "send_once", "endpoint": "receive"}.get(role, "send")), "wrong right type")
            require(not (role == "task" and any(r["role"] == "task" for r in refs.values())), "multiple task anchors")
            refs[rid] = dict(event, disposed=False, attempted=False)
        elif op == "reply_alias":
            require(event.get("source") in refs and refs[event["source"]]["role"] == "reply", "missing reply owner")
            require(event.get("owns_new_reference") is False, "prepared reply duplicates ownership")
        elif op == "worker_start":
            wid, borrowed = event.get("id"), event.get("borrows")
            require((not retired or (event.get("kind") == "termination" and not reaped
                        and not wait_lost and reason != "identity_loss" and reserved is None)) and
                    isinstance(wid, str) and wid and wid not in workers, "worker start after retirement/duplicate")
            require(isinstance(borrowed, list) and all(r in refs and not refs[r]["disposed"] for r in borrowed), "worker borrowing unknown ref")
            workers[wid] = {"joined": False, "result": False, "borrows": borrowed}
        elif op == "mutate":
            require(not mutated and not retired and event.get("admission_reference"), "mutation out of phase")
            require(any(r["role"] == "task" for r in refs.values()) and
                    any(r["role"] == "endpoint" for r in refs.values()), "missing mutation resources")
            endpoints = {k for k, r in refs.items() if r["role"] == "endpoint"}
            require(any(not w["joined"] and endpoints.intersection(w["borrows"])
                        for w in workers.values()), "missing retained receiver")
            mutated = True
        elif op == "sample":
            require(mutated and not retired and reason is None and event.get("receipt"), "sample out of phase")
            reason = "sample"
        elif op == "retire":
            require(mutated and not retired and event.get("reason") in {"sample", "refusal", "expiry", "identity_loss"}, "retirement out of phase")
            require(event["reason"] != "sample" or reason == "sample", "missing sample")
            retired = True
            reason = event["reason"]
        elif op == "terminate_reserve":
            rid, wid = event.get("task"), event.get("worker")
            require(retired and not reaped and not wait_lost and reserved is None, "termination reservation repeated/after reap or wait loss")
            require(reason != "identity_loss" and event.get("binding_current") is True and event.get("operation_admission"), "termination binding/admission missing")
            require(rid in refs and refs[rid]["role"] == "task" and not refs[rid]["disposed"], "termination task reference")
            require(wid in workers and not workers[wid]["joined"] and rid in workers[wid]["borrows"], "termination worker borrow")
            reserved = wid
        elif op == "terminate_result":
            require(reserved is not None and event.get("worker") == reserved and termination_result is None, "unreserved/duplicate termination result")
            require(type(event.get("status")) is int, "termination status")
            termination_result = event["status"]
            workers[reserved]["result"] = True
        elif op == "worker_result":
            wid = event.get("id")
            require(wid in workers and wid != reserved and not workers[wid]["result"] and event.get("receipt"), "worker result mismatch")
            workers[wid]["result"] = True
        elif op == "worker_join":
            wid = event.get("id")
            require(wid in workers and workers[wid]["result"] and not workers[wid]["joined"] and event.get("join_receipt"), "join without result/duplicate")
            workers[wid]["joined"] = True
        elif op == "wait":
            require(mutated and not reaped and not wait_lost and event.get("wait_owner") == "original_parent", "wait authority/phase")
            kind = event.get("kind")
            if kind == "terminal":
                status = event.get("raw_status")
                require(event.get("returned_pid") == identity["pid"] and type(status) is int and 0 <= status <= 0xffff, "terminal wait identity/status")
                require(os.WIFEXITED(status) or os.WIFSIGNALED(status), "nonterminal wait status")
                reaped = retired = True
                if reason is None:
                    reason = "natural_exit"
            elif kind in {"no_status", "interrupted", "stopped"}:
                # These are observations, never authorization to dispose rights.
                pass
            elif kind == "ECHILD":
                uncertain = retired = wait_lost = True
            else:
                raise Refusal("unknown wait result")
        elif op == "task_dead":
            require(reaped and not task_dead and event.get("association_receipt") and event.get("death_receipt"), "missing same-task death evidence")
            task_dead = True
        elif op == "ownership_unknown":
            uncertain = retired = True
        elif op == "dispose":
            cleanup_boundary()
            rid = event.get("id")
            require(rid in refs and not refs[rid]["attempted"], "disposal duplicate/unknown contribution")
            ref = refs[rid]
            expected = "mod_refs_receive_minus_one" if ref["role"] == "endpoint" else "deallocate_one"
            require(event.get("method") == expected, "destructive or wrong disposal method")
            if ref["role"] == "endpoint":
                require(event.get("no_backup_registered") is True and event.get("queue_disposition_receipt"), "endpoint queue/backup unknown")
            if ref["role"] == "task":
                require(all(r["disposed"] for k, r in refs.items() if k != rid), "task reference released before remaining obligations")
            require(type(event.get("status")) is int, "disposal status missing")
            ref["attempted"] = True
            if event["status"] == 0:
                ref["disposed"] = True
            else:
                uncertain = True
        elif op == "close":
            cleanup_boundary()
            require(mutated and retired and all(r["disposed"] for r in refs.values()), "outstanding local contributions")
            closed = True
        else:
            # Includes reply_send, continue, restore-for-resume and PID kill.
            raise Refusal("unsupported operation: " + str(op))
    require(identity is not None, "empty ledger")
    return {"result": "CONSISTENT_OFFLINE_CLOSURE" if closed else "RETAIN_PENDING_OR_UNKNOWN",
            "AE_allowed": False, "native_closure": "NOT_RUN", "reaped_assertion": reaped,
            "task_death_assertion": task_dead, "termination_status_assertion": termination_result,
            "pending_workers": [w for w, s in workers.items() if not s["joined"]],
            "outstanding_contributions": [r for r, s in refs.items() if not s["disposed"]]}
