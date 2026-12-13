"""Exercise the production bridge handler without AE, Cargo, or an SDK."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AgentRequestsTests(unittest.TestCase):
    def test_request_handler_links_without_any_native_scan_and_refuses_legacy_reload(self):
        rustc = "rustc"
        if rustup := shutil.which("rustup"):
            installed = subprocess.run([rustup, "which", "rustc"], cwd=ROOT,
                                       capture_output=True, text=True, timeout=15)
            if installed.returncode == 0:
                rustc = installed.stdout.strip()
        with tempfile.TemporaryDirectory(prefix="aehl-agent-requests-") as folder:
            binary = Path(folder) / "agent_requests"
            subprocess.run([
                rustc, "--test", "--edition=2024", "-D", "warnings",
                "tests/agent_requests.rs", "-o", str(binary),
            ], check=True, cwd=ROOT, timeout=60)
            subprocess.run([str(binary)], check=True,
                           env={**os.environ, "AEHL_TEST_BRIDGE_DIR": folder}, timeout=15)

    def test_agent_idle_and_build_do_not_link_the_legacy_scanner(self):
        for name in ("lib.rs", "bridge.rs"):
            self.assertNotRegex((ROOT / "agent/src" / name).read_text(),
                                r"\b(AEHotLoader_LoadPluginFolder|discover_ordinary_plugins)\b")
        build = (ROOT / "agent/build.rs").read_text()
        self.assertIsNone(re.search(r'"[^"\n]*InternalLoader\.cpp"', build))
