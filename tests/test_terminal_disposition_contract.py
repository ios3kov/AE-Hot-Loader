"""Causal order controls only; all identities, rights and receipts are synthetic."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/ordinary_discovery"))
from terminal_disposition_contract import Refusal, review

IDENTITY = {"episode": 11, "pid": 101, "birth": 202, "task_generation": 303}


def event(op, **fields):
    return {"op": op, "identity": dict(IDENTITY), **fields}


def ledger():
    return [
        event("bind", provenance="synthetic association", authority="offline plan only"),
        event("own", id="task", role="task", right="send", name=100),
        event("own", id="endpoint", role="endpoint", right="receive", name=200),
        event("own", id="endpoint-send", role="endpoint_send", right="send", name=200),
        event("own", id="reply", role="reply", right="send_once", name=300),
        event("reply_alias", source="reply", owns_new_reference=False),
        event("worker_start", id="receiver", borrows=["endpoint", "task"]),
        event("mutate", admission_reference="not a live admission"),
        event("sample", receipt="synthetic sample"),
        event("retire", reason="sample"),
        event("worker_start", id="terminator", kind="termination", borrows=["task"]),
        event("terminate_reserve", worker="terminator", task="task", binding_current=True,
              operation_admission="not a live admission"),
        # Reap before the result/join: wait authority does not borrow task right.
        event("wait", wait_owner="original_parent", kind="terminal", returned_pid=101, raw_status=0),
        event("task_dead", association_receipt="synthetic same task", death_receipt="synthetic death"),
        event("terminate_result", worker="terminator", status=0),
        event("worker_join", id="terminator", join_receipt="synthetic join"),
        event("worker_result", id="receiver", receipt="synthetic bounded receive result"),
        event("worker_join", id="receiver", join_receipt="synthetic join"),
        event("dispose", id="reply", method="deallocate_one", status=0),
        event("dispose", id="endpoint", method="mod_refs_receive_minus_one", status=0,
              no_backup_registered=True, queue_disposition_receipt="synthetic queue disposal"),
        event("dispose", id="endpoint-send", method="deallocate_one", status=0),
        event("dispose", id="task", method="deallocate_one", status=0),
        event("close"),
    ]


class TerminalDispositionTests(unittest.TestCase):
    def test_ordered_plan_keeps_live_admission_false(self):
        result = review(ledger())
        self.assertEqual(result["result"], "CONSISTENT_OFFLINE_CLOSURE")
        self.assertFalse(result["AE_allowed"])
        self.assertEqual(result["native_closure"], "NOT_RUN")

    def test_termination_result_is_not_death_or_reap(self):
        rows = ledger()[:12] + [event("terminate_result", worker="terminator", status=0)]
        result = review(rows)
        self.assertFalse(result["reaped_assertion"])
        self.assertFalse(result["task_death_assertion"])
        with self.assertRaisesRegex(Refusal, "cleanup before"):
            review(rows + [event("dispose", id="reply", method="deallocate_one", status=0)])

    def test_pending_is_retained_without_deadline_cleanup(self):
        for reason in ("expiry", "refusal", "identity_loss"):
            rows = ledger()[:9] + [event("retire", reason=reason)]
            result = review(rows)
            self.assertEqual(result["result"], "RETAIN_PENDING_OR_UNKNOWN")
            self.assertIn("task", result["outstanding_contributions"])
            self.assertIn("receiver", result["pending_workers"])

    def test_capture_expiry_does_not_forbid_terminal_responsibilities(self):
        for reason in ("expiry", "refusal"):
            rows = ledger()
            rows[9]["reason"] = reason
            self.assertEqual(review(rows)["result"], "CONSISTENT_OFFLINE_CLOSURE")

    def test_failed_termination_does_not_invent_death(self):
        rows = ledger()[:12] + [event("terminate_result", worker="terminator", status=5)]
        self.assertFalse(review(rows)["reaped_assertion"])
        rows = ledger()
        rows[14]["status"] = 5
        # Independently asserted exact exit/death may close despite call error.
        self.assertEqual(review(rows)["termination_status_assertion"], 5)

    def test_natural_exit_never_authorizes_new_termination(self):
        rows = ledger()
        del rows[10:12]
        del rows[12:14]  # termination result and join after the above deletion
        self.assertEqual(review(rows)["result"], "CONSISTENT_OFFLINE_CLOSURE")
        with self.assertRaisesRegex(Refusal, "after retirement"):
            review(rows[:12] + [event("worker_start", id="new", kind="termination", borrows=["task"])])

    def test_late_import_accounted_before_receive_join(self):
        rows = ledger()
        rows.insert(16, event("own", id="late", name=400, role="descriptor", right="send", import_worker="receiver"))
        rows.insert(-2, event("dispose", id="late", method="deallocate_one", status=0))
        self.assertEqual(review(rows)["result"], "CONSISTENT_OFFLINE_CLOSURE")

    def test_nonterminal_waits_do_not_release_obligations(self):
        for kind in ("no_status", "interrupted", "stopped", "ECHILD"):
            rows = ledger()[:12] + [event("wait", wait_owner="original_parent", kind=kind)]
            self.assertFalse(review(rows)["reaped_assertion"])

    def test_reap_can_precede_still_pending_termination(self):
        result = review(ledger()[:14])
        self.assertTrue(result["reaped_assertion"])
        self.assertIn("terminator", result["pending_workers"])
        self.assertIn("task", result["outstanding_contributions"])

    def test_adversarial_order_and_ownership(self):
        changes = [
            (12, {"returned_pid": 999}, "terminal wait identity"),
            (12, {"raw_status": 0x137f}, "nonterminal wait"),
            (12, {"wait_owner": "other_parent"}, "wait authority"),
            (13, {"death_receipt": ""}, "same-task death"),
            (11, {"binding_current": False}, "binding/admission"),
            (5, {"owns_new_reference": True}, "duplicates ownership"),
            (19, {"method": "destroy_all"}, "wrong disposal"),
            (19, {"no_backup_registered": False}, "queue/backup"),
            (19, {"queue_disposition_receipt": ""}, "queue/backup"),
            (18, {"status": 5}, "unresolved ownership"),
            (11, {"task": "reply"}, "task reference"),
            (2, {"id": "task"}, "duplicate contribution"),
        ]
        for index, fields, message in changes:
            with self.subTest(index=index, fields=fields):
                rows = ledger()
                rows[index].update(fields)
                with self.assertRaisesRegex(Refusal, message):
                    review(rows)

    def test_missing_causal_predecessors(self):
        for index in (13, 14, 15, 16, 17, 18, 19, 20, 21):
            with self.subTest(missing=index):
                rows = ledger()
                del rows[index]
                with self.assertRaises(Refusal):
                    review(rows)

    def test_forbidden_operations_never_become_terminal_cleanup(self):
        for op in ("continue", "reply_send", "kill_pid", "restore_for_resume", "normal_quit"):
            with self.assertRaisesRegex(Refusal, "unsupported operation"):
                review(ledger()[:10] + [event(op)])

    def test_no_repeat_or_post_reap_control(self):
        for insertion, extra in ((12, ledger()[11]), (13, ledger()[11]),
                                 (15, ledger()[14]), (19, ledger()[18]),
                                 (22, ledger()[21])):
            rows = ledger()
            rows.insert(insertion, copy.deepcopy(extra))
            with self.assertRaises(Refusal):
                review(rows)

    def test_identity_loss_refuses_termination(self):
        rows = ledger()
        rows[9]["reason"] = "identity_loss"
        with self.assertRaises(Refusal):
            review(rows)

    def test_foreign_generation_even_same_pid_refused(self):
        rows = ledger()
        rows[12]["identity"]["task_generation"] += 1
        with self.assertRaisesRegex(Refusal, "foreign episode"):
            review(rows)

    def test_task_released_last(self):
        rows = ledger()
        rows[18], rows[21] = rows[21], rows[18]
        with self.assertRaisesRegex(Refusal, "remaining obligations"):
            review(rows)

    def test_echild_and_ambiguous_envelope_never_close(self):
        for extra in (event("ownership_unknown"), event("wait", wait_owner="original_parent", kind="ECHILD")):
            rows = ledger()
            rows.insert(12, extra)
            with self.assertRaises(Refusal):
                review(rows)

    def test_echild_retires_future_wait_and_target_requests(self):
        rows = ledger()[:10] + [event("wait", wait_owner="original_parent", kind="ECHILD")]
        self.assertEqual(review(rows)["result"], "RETAIN_PENDING_OR_UNKNOWN")
        for extra in (ledger()[10], ledger()[12]):
            with self.assertRaises(Refusal):
                review(rows + [extra])

    def test_late_import_after_join_and_after_close_refused(self):
        rows = ledger()
        rows.insert(18, event("own", id="late", name=400, role="reply", right="send_once", import_worker="receiver"))
        with self.assertRaisesRegex(Refusal, "late import"):
            review(rows)
        with self.assertRaisesRegex(Refusal, "after closure"):
            review(ledger() + [event("wait")])


if __name__ == "__main__":
    unittest.main()
