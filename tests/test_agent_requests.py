"""Exercise the production bridge handler without AE, Cargo, or an SDK."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from addressed_agent_fds import AddressedAgentFDTests
from binding_probe_preflight import BindingProbePreflightTests
from binding_probe_run_once import BindingProbeRunOnceTests
from binding_probe_verifier import BindingProbeVerifierTests
from selected_module_identity import SelectedModuleIdentityTests

ROOT = Path(__file__).resolve().parents[1]


def rust_compiler():
    if rustup := shutil.which("rustup"):
        installed = subprocess.run([rustup, "which", "rustc"], cwd=ROOT,
                                   capture_output=True, text=True, timeout=15)
        if installed.returncode == 0:
            return installed.stdout.strip()
    return "rustc"


class AgentRequestsTests(unittest.TestCase):
    def test_panel_v2_uses_the_production_rust_exchange(self):
        with tempfile.TemporaryDirectory(prefix="aehl-v2-exchange-") as folder:
            binary = Path(folder) / "agent_diagnostic_exchange"
            subprocess.run([
                rust_compiler(), "--edition=2024", "-D", "warnings",
                "tests/agent_diagnostic_exchange.rs", "-o", str(binary),
            ], check=True, cwd=ROOT, timeout=60)
            subprocess.run(["node", "--test", "tests/panel_v2.test.cjs"], check=True, cwd=ROOT,
                           env={**os.environ, "AEHL_V2_RUST_DRIVER": str(binary)}, timeout=30)

    def test_deferred_binding_probe_and_native_protocol(self):
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            self.fail("C++ compiler unavailable")
        with tempfile.TemporaryDirectory(prefix="aehl-binding-probe-") as folder:
            binary = Path(folder) / "binding_probe"
            subprocess.run([
                compiler, "-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                "tests/binding_probe.cpp", "-o", str(binary),
            ], check=True, cwd=ROOT, timeout=60)
            subprocess.run([str(binary)], check=True, cwd=ROOT, timeout=15)
            subprocess.run(["node", "tests/binding_probe.cjs", str(binary), folder],
                           check=True, cwd=ROOT, timeout=15)

    def test_diagnostic_process_and_session_binding_model(self):
        subprocess.run(["node", "--test", "tests/diagnostic_binding.test.cjs"],
                       check=True, cwd=ROOT, timeout=15)

    def test_request_handler_links_without_any_native_scan_and_refuses_legacy_reload(self):
        with tempfile.TemporaryDirectory(prefix="aehl-agent-requests-") as folder:
            binary = Path(folder) / "agent_requests"
            subprocess.run([
                rust_compiler(), "--test", "--edition=2024", "-D", "warnings",
                "tests/agent_requests.rs", "-o", str(binary),
            ], check=True, cwd=ROOT, timeout=60)
            subprocess.run([str(binary)], check=True,
                           env={**os.environ, "AEHL_TEST_BRIDGE_DIR": folder}, timeout=15)

    def test_addressed_diagnostic_exchange_over_real_files(self):
        with tempfile.TemporaryDirectory(prefix="aehl-diagnostic-bridge-") as folder:
            binary = Path(folder) / "diagnostic_bridge"
            bridge = Path(folder) / "bridge"
            bridge.mkdir()
            subprocess.run([
                rust_compiler(), "--edition=2024", "-D", "warnings",
                "experiments/diagnostic_bridge.rs", "-o", str(binary),
            ], check=True, cwd=ROOT, timeout=60)
            subprocess.run(["node", "tests/diagnostic_bridge.cjs", str(binary), str(bridge)],
                           check=True, cwd=ROOT, timeout=15)

    def test_agent_idle_and_build_do_not_link_the_legacy_scanner(self):
        for name in ("lib.rs", "bridge.rs"):
            self.assertNotRegex((ROOT / "agent/src" / name).read_text(),
                                r"\b(AEHotLoader_LoadPluginFolder|discover_ordinary_plugins)\b")
        build = (ROOT / "agent/build.rs").read_text()
        self.assertIsNone(re.search(r'"[^"\n]*InternalLoader\.cpp"', build))
