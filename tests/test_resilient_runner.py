import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("resilient", ROOT / "scripts" / "run_resilient.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class ResilientRunnerTests(unittest.TestCase):
    def invoke(self, *args):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "run"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.main([*args, "--out", str(out)])
            summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(rc, summary["exit"])
            return summary

    def test_explicit_netlist_without_editor(self):
        result = self.invoke("--netlist", str(ROOT / "examples/01_sensor_header/good.enet"))
        self.assertEqual(result["source"], "provided_netlists")
        self.assertEqual(result["live"]["status"], "not_requested")
        self.assertTrue(result["passed"])

    def test_disconnected_bridge_can_continue_without_false_pass(self):
        real = mod.run
        def command(argv, seconds):
            if argv[-1] == "doctor":
                self.assertLessEqual(seconds, 3)
                return 0, '{"ok":true,"value":{"connected":false}}', ""
            self.assertNotIn("open", argv)
            return real(argv, seconds)
        with patch.object(mod, "run", side_effect=command):
            result = self.invoke("--eda-cli", "fake-cli", "--project-copy", "copy.eprj3",
                                 "--netlist", str(ROOT / "examples/01_sensor_header/good.enet"))
        self.assertEqual(result["live"]["reason"], "BRIDGE_DISCONNECTED")
        self.assertEqual(result["check_exit"], 0)
        self.assertEqual(result["exit"], 2)
        self.assertFalse(result["passed"])

    def test_offline_bad_revision_is_still_a_failure(self):
        p = ROOT / "examples/02_debug_revision"
        j = self.invoke("--before", str(p/"before.enet"), "--after", str(p/"rerouted.enet"),
                        "--protect", "J2")
        self.assertEqual(j["exit"], 1)

    def test_cli_timeout(self):
        with patch.object(mod, "run", side_effect=subprocess.TimeoutExpired("client", 3)):
            with self.assertRaises(mod.Unavailable) as raised:
                mod.cli_json("client", "doctor", ["doctor"], 3)
        self.assertEqual(raised.exception.reason, "TIMEOUT")

    def test_contract_without_netlist_is_never_replaced_by_examples(self):
        with patch.object(mod.shutil, "which", return_value=None):
            j = self.invoke("--project-copy", "copy.eprj3", "--contract", "contract.json")
        self.assertEqual(j["live"]["reason"], "CLIENT_NOT_FOUND")
        self.assertEqual(j["checks"][0]["status"], "not_run")
        self.assertEqual(j["exit"], 2)

    def test_malformed_editor_export_never_passes_and_owned_session_closes(self):
        calls = []
        def fake(exe, stage, args, remaining, cap=None):
            calls.append(stage)
            return {"doctor": {"connected": True}, "sessions": [],
                    "open": {"sessionId": "new", "headless": True},
                    "export": {"enet":'{"components":{}}'}, "close": {}}[stage]
        with tempfile.TemporaryDirectory() as temp, patch.object(mod, "cli_json", side_effect=fake):
            project = Path(temp) / "copy.eprj3"
            project.touch()
            with self.assertRaises(mod.Unavailable) as e:
                mod.export_pair("client", [project], Path(temp), 10, {})
            self.assertEqual(e.exception.reason, "EMPTY_NETLIST")
        self.assertEqual(calls, ["doctor", "sessions", "open", "export", "close"])

    def test_successful_mock_export_is_checked(self):
        enet = (ROOT / "examples/01_sensor_header/good.enet").read_text(encoding="utf-8")
        def fake(exe, stage, args, remaining, cap=None):
            return {"doctor": {"connected": True}, "sessions": [],
                    "open": {"sessionId": "new", "headless": True},
                    "export": {"enet": enet, "sheet": {"uuid": "fixture"}},
                    "close": {}}[stage]
        with tempfile.TemporaryDirectory() as temp, patch.object(mod, "cli_json", side_effect=fake):
            project = Path(temp) / "copy.eprj3"
            project.touch()
            j = self.invoke("--eda-cli", "fake-cli", "--project-copy", str(project),
                            "--contract", str(ROOT / "examples/01_sensor_header/contract.json"))
        self.assertEqual(j["live"]["status"], "exported")
        self.assertEqual(j["source"], "live_editor_export")
        self.assertEqual(j["checks"], [{"name": "contract", "exit": 0}])
        self.assertTrue(j["passed"])

    def test_explicit_project_identity_is_passed_to_editor(self):
        seen = []
        enet = (ROOT / "examples/01_sensor_header/good.enet").read_text(encoding="utf-8")
        def fake(exe, stage, args, remaining, cap=None):
            if stage == "export":
                seen.append(json.loads(args[args.index("--args") + 1]))
            return {"doctor": {"connected": True}, "sessions": [],
                    "open": {"sessionId": "owned", "headless": True},
                    "export": {"enet": enet, "projectId": "selected"}, "close": {}}[stage]
        with tempfile.TemporaryDirectory() as temp, patch.object(mod, "cli_json", side_effect=fake), \
                patch.object(mod.time, "sleep"):
            project = Path(temp) / "copy.eprj3"
            project.touch()
            result = {}
            mod.export_pair("client", [project], Path(temp), 10, result, ["selected"])
        self.assertEqual(seen, [{"projectPath": str(project), "projectId": "selected"}])
        self.assertEqual(result["exports"][0]["project_id"], "selected")

    def test_editor_failure_keeps_actionable_reason(self):
        with patch.object(mod, "run", return_value=(1,
                '{"ok":false,"error":{"code":"EXECUTION_ERROR","message":"Wrong project loaded"}}', "")):
            with self.assertRaises(mod.Unavailable) as e:
                mod.cli_json("client", "export", ["invoke"], 10)
        self.assertEqual(e.exception.detail, "Wrong project loaded")

    def test_existing_session_is_never_used_or_closed(self):
        calls = []
        def fake(exe, stage, args, remaining, cap=None):
            calls.append(stage)
            return {"doctor": {"connected": True}, "sessions": [{"sessionId": "existing"}],
                    "open": {"sessionId": "existing", "headless": True}}[stage]
        with tempfile.TemporaryDirectory() as temp, patch.object(mod, "cli_json", side_effect=fake):
            project = Path(temp) / "copy.eprj3"
            project.touch()
            with self.assertRaises(mod.Unavailable) as e:
                mod.export_pair("client", [project], Path(temp), 10, {})
            self.assertEqual(e.exception.reason, "SESSION_NOT_CONFIRMED_OWNED")
        self.assertEqual(calls, ["doctor", "sessions", "open"])


if __name__ == "__main__":
    unittest.main()
