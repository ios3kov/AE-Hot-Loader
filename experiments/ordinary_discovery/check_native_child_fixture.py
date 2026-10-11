"""Real owned-child lifecycle checks with injected acquisition only.

There is no kill/terminate watchdog, task API, AE path or debugger. The original
launcher owns two channels; the recovery channel is retained before disconnect.
It is not a second controller reconstructing authority from a PID record.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import time


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


class Session:
    def __init__(self, binary: Path, directory: Path, mode: str):
        directory.mkdir()
        self.directory = directory
        self.ledger = directory / "native.jsonl"
        recovery_read, self.recovery_write = os.pipe()
        self.stderr = (directory / "stderr.txt").open("xb")
        try:
            self.process = subprocess.Popen(
                [str(binary), "--supervisor", str(self.ledger), str(recovery_read), mode],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.stderr,
                pass_fds=(recovery_read,), env={"PATH": "/usr/bin:/bin"},
            )
        except BaseException:
            os.close(self.recovery_write)
            self.stderr.close()
            raise
        finally:
            os.close(recovery_read)
        (directory / "launcher.json").write_text(json.dumps({
            "supervisor_pid": self.process.pid, "binary": str(binary), "mode": mode,
            "timeout_action": "REFUSE_AND_COOPERATIVE_FIXTURE_DRAIN_ONLY",
            "automatic_kill": False, "AE_allowed": False,
        }, indent=2) + "\n")

    def rows(self) -> list[dict]:
        if not self.ledger.exists():
            return []
        # A concurrent final line may be incomplete; never parse it prematurely.
        data = self.ledger.read_bytes()
        lines = data.split(b"\n")[:-1]
        return [json.loads(line) for line in lines]

    def await_event(self, event: str, seconds: float = 5) -> dict:
        limit = time.monotonic() + seconds
        while time.monotonic() < limit:
            matches = [row for row in self.rows() if row["event"] == event]
            if matches:
                return matches[-1]
            code = self.process.poll()  # only this launcher's supervisor child
            if code is not None:
                raise RuntimeError(f"supervisor exited {code} before {event}; {self.directory}")
            time.sleep(0.002)
        raise RuntimeError(f"inspection deadline for {event}; no kill issued; {self.directory}")

    def send(self, command: str, recovery: bool = False) -> None:
        data = command.encode("ascii")
        if recovery:
            require(os.write(self.recovery_write, data) == len(data), "short recovery write")
        else:
            require(self.process.stdin is not None and not self.process.stdin.closed, "primary closed")
            self.process.stdin.write(data)
            self.process.stdin.flush()

    def disconnect(self) -> None:
        require(self.process.stdin is not None, "primary absent")
        self.process.stdin.close()

    def complete(self) -> list[dict]:
        code = self.process.wait(timeout=5)  # timeout raises; never kills supervisor
        self.close_channels()
        require(code == 0, f"native fixture failed: {code}; {self.directory}")
        rows = self.rows()
        require([r["sequence"] for r in rows] == list(range(1, len(rows) + 1)), "ledger order lost")
        for diagnostic in (self.directory / "stderr.txt", self.directory / "native.jsonl.child-stderr"):
            require(diagnostic.exists() and diagnostic.read_bytes() == b"",
                    f"native diagnostic requires review: {diagnostic}")
        return rows

    def close_channels(self) -> None:
        self.stderr.close()
        if self.recovery_write >= 0:
            os.close(self.recovery_write)
            self.recovery_write = -1
        if self.process.stdin is not None and not self.process.stdin.closed:
            self.process.stdin.close()

    def drain_on_failure(self) -> None:
        """Only fake operations/owned child; never a real-acquisition cancellation."""
        cleanup_error = None
        try:
            if self.process.poll() is None:
                # Avoid turning an already requested exit into a protocol error.
                exit_requested = any(r["event"] == "CHILD_EXIT_REQUEST" for r in self.rows())
                self.send("QXR" if exit_requested else "QXER", recovery=True)
            limit = time.monotonic() + 5
            drain_requested = False
            while self.process.poll() is None and time.monotonic() < limit:
                if not drain_requested and any(row["event"] == "REFERENCE_ACCOUNTING_UNKNOWN" for row in self.rows()):
                    self.send("D", recovery=True)
                    drain_requested = True
                time.sleep(0.01)
        except (OSError, RuntimeError) as error:
            cleanup_error = type(error).__name__
        code = self.process.poll()
        receipt = {"status": "CLOSURE_UNKNOWN" if code is None else "SUPERVISOR_REAPED",
                   "supervisor_pid": self.process.pid, "supervisor_exit": code,
                   "automatic_kill": False, "relaunch_allowed": code is not None,
                   "cleanup_error": cleanup_error}
        (self.directory / "failure-drain.json").write_text(json.dumps(receipt, indent=2) + "\n")
        if code is None:
            (self.directory / "closure-unknown.json").write_text(json.dumps(receipt, indent=2) + "\n")
        else:
            self.close_channels()


def validate(rows: list[dict], expected_reference: int, disposed: int, unknown: bool = False) -> None:
    def event(name: str) -> dict:
        found = [r for r in rows if r["event"] == name]
        require(len(found) == 1, f"missing/duplicate {name}")
        return found[0]
    require(event("SIGNAL_POLICY")["a"] == 1, "supervisor SIGCHLD policy invalid")
    spawn = event("SPAWN_RETURN")
    require(spawn["a"] == 0 and spawn["b"] > 0, "no direct child")
    require(event("CHILD_READY")["a"] == 1, "child mask/defaults/sentinel receipt invalid")
    require(event("ACQUISITION_PENDING")["a"] == 1, "worker did not inherit blocked SIGCHLD")
    joined = event("WORKER_JOINED")
    require(joined["a"] == expected_reference and joined["b"] == disposed and joined["c"] == 0,
            "reference accounting or late no-corroboration contract failed")
    wait = event("WAIT_CALL")
    require(joined["sequence"] < wait["sequence"], "wait preceded joined accounting")
    require(wait["a"] == spawn["b"], "wait used another child")
    returned = event("WAIT_RETURN")
    require(returned["a"] == spawn["b"] and returned["b"] == 0, "wrong PID/error on final wait")
    require(os.WIFEXITED(returned["c"]) and os.WEXITSTATUS(returned["c"]) == 37,
            "wrong terminal status")
    require(event("CHILD_RETIRED")["b"] == 37, "authority not retired at terminal result")
    require(event("FIXTURE_COMPLETE")["a"] == 1 and event("FIXTURE_COMPLETE")["c"] == 0,
            "closure/error ledger incomplete")
    actions = [r["a"] for r in rows if r["event"] == "EFFECT_RECEIPT"]
    require(actions == ([0, 5] if disposed else [0]), "unexpected effects/replay")
    if unknown:
        require(event("REFERENCE_ACCOUNTING_UNKNOWN")["sequence"] < wait["sequence"], "lost refusal")
        require(event("FIXTURE_ONLY_NO_MACH_RIGHTS")["a"] == 0, "production gate was forged")
        event("FIXTURE_ONLY_DRAIN")
        require(not any(r["event"] == "FINAL_WAIT_GATE" for r in rows), "unknown outcome admitted")
    else:
        event("FINAL_WAIT_GATE")
        require(not any(r["event"] == "FIXTURE_ONLY_DRAIN" for r in rows), "unnecessary fixture bypass")


def run_checks(binary: Path, output: Path) -> list[dict]:
    results = []
    cases = ("late_success", "immediate_exit", "client_disconnect", "no_right",
             "ambiguous", "pending_shutdown", "duplicate_release", "spawn_failure")
    for case in cases:
        mode = "immediate" if case == "immediate_exit" else "spawn_failure" if case == "spawn_failure" else "normal"
        session = Session(binary, output / case, mode)
        try:
            if case == "spawn_failure":
                session.await_event("NO_CHILD_RECORD")
                rows = session.complete()
                failure = next(r for r in rows if r["event"] == "SPAWN_RETURN")
                require(failure["a"] != 0 and failure["b"] == 0, "failure PID became identity")
                require(not any(r["event"] in ("WAIT_CALL", "ACQUISITION_PENDING") for r in rows),
                        "failed spawn created child/worker authority")
            else:
                session.await_event("ACQUISITION_PENDING")
                session.await_event("CHILD_READY")
                if case == "duplicate_release":
                    session.send("XR")
                    session.await_event("WORKER_JOINED")
                    session.send("R")
                    session.await_event("REPLAY_REFUSED")
                    require(not any(r["event"] == "WAIT_CALL" for r in session.rows()), "wait before exit request")
                    session.send("E")
                else:
                    if case == "pending_shutdown":
                        session.send("Q")
                        require(session.await_event("SHUTDOWN_REFUSED_PENDING")["a"] == 1, "shutdown not refused")
                    if case != "immediate_exit":
                        session.send("E")
                    notice = session.await_event("CHILD_EXIT_TIME_PENDING")
                    require(notice["a"] == 0 and (notice["b"] == 1 or case == "immediate_exit"),
                            "exit notice outside admitted fixture schedule")
                    require(not any(r["event"] in ("WORKER_JOINED", "INJECTED_RESULT_RELEASE")
                                    for r in session.rows()), "child exit not observed while acquisition blocked")
                    session.await_event("CHILD_CHANNEL_EOF")
                    session.send("P")
                    session.await_event("WAIT_REFUSED")
                    require(not any(r["event"] == "WAIT_CALL" for r in session.rows()), "consuming wait while pending")
                    recovery = case == "client_disconnect"
                    if recovery:
                        session.disconnect()
                        session.await_event("CLIENT_EOF_RETIRED")
                    session.send("XC", recovery=recovery)
                    checkpoint = session.await_event("CHECKPOINT")
                    require(checkpoint["a"] == 0 and checkpoint["b"] == 1 and checkpoint["c"] == 0,
                            "pending deadline/accounting/reap state invalid")
                    require(session.process.poll() is None, "supervisor died on deadline/disconnect")
                    result = "N" if case == "no_right" else "A" if case == "ambiguous" else "R"
                    session.send(result, recovery=recovery)
                    session.await_event("WORKER_JOINED")
                    if case == "ambiguous":
                        session.await_event("REFERENCE_ACCOUNTING_UNKNOWN")
                        require(not any(r["event"] == "WAIT_CALL" for r in session.rows()), "unknown reference opened wait gate")
                        session.send("D", recovery=True)  # known fixture has no actual Mach refs
                session.await_event("FIXTURE_COMPLETE")
                rows = session.complete()
                reference = 0 if case == "no_right" else 3 if case == "ambiguous" else 2
                validate(rows, reference, 0 if case in ("no_right", "ambiguous") else 1, case == "ambiguous")
            results.append({"test": case, "result": "PASS", "scope": "OWNED_NATIVE_CHILD_WITH_INJECTED_ACQUISITION",
                            "ledger": str(session.ledger), "supervisor_pid": session.process.pid,
                            "supervisor_exit": 0, "AE_allowed": False})
            (output / "native-lifecycle-tests.json").write_text(json.dumps(results, indent=2) + "\n")
        except BaseException:
            session.drain_on_failure()
            raise
    return results
