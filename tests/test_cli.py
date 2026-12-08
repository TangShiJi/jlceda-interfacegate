import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from interfacegate.contract import freeze
from interfacegate.netlist import InputError, parse_netlist
from interfacegate.report import html_report, make_report, sarif_report
from test_netlist import sample

ROOT = Path(__file__).resolve().parents[1]
GOOD = "examples/01_sensor_header/good.enet"
BAD = "examples/01_sensor_header/swapped.enet"
CONTRACT = "examples/01_sensor_header/contract.json"


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "interfacegate", *map(str, args)], cwd=ROOT,
                              capture_output=True, encoding="utf-8", timeout=15,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def test_exit_codes_are_semantic(self):
        good = self.run_cli("check", GOOD, "--contract", CONTRACT)
        bad = self.run_cli("check", BAD, "--contract", CONTRACT)
        invalid = self.run_cli("check", "nonexistent.enet", "--contract", CONTRACT)
        self.assertEqual([good.returncode, bad.returncode, invalid.returncode], [0, 1, 2])
        self.assertFalse(json.loads(invalid.stdout)["complete"])

    def test_invalid_contract_writes_invalid_report_not_empty_pass(self):
        with tempfile.TemporaryDirectory() as folder:
            contract = Path(folder)/"contract.json"; contract.write_text('{"version":1,"title":"oops","checks":[]}')
            output = Path(folder)/"out.json"
            p = self.run_cli("check", GOOD, "--contract", contract, "--json", output)
            self.assertEqual(p.returncode, 2)
            self.assertFalse(json.loads(output.read_text(encoding="utf-8"))["passed"])

    def test_input_overwrite_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"input.enet"
            original = (ROOT/GOOD).read_bytes(); path.write_bytes(original)
            p = self.run_cli("check", path, "--contract", CONTRACT, "--json", path)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(path.read_bytes(), original)

    def test_duplicate_report_targets_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)/"report"
            p = self.run_cli("check", GOOD, "--contract", CONTRACT, "--html", output, "--json", output)
            self.assertEqual(p.returncode, 2)
            self.assertFalse(output.exists())

    def test_report_files_and_stdout_are_consistent(self):
        with tempfile.TemporaryDirectory() as folder:
            j, h, s = [Path(folder)/n for n in ["a.json", "a.html", "a.sarif"]]
            p = self.run_cli("check", BAD, "--contract", CONTRACT, "--json", j, "--html", h, "--sarif", s)
            self.assertEqual(p.returncode, 1)
            report = json.loads(p.stdout)
            self.assertEqual(report, json.loads(j.read_text(encoding="utf-8")))
            self.assertIn("FAIL", h.read_text(encoding="utf-8"))
            self.assertEqual(len(json.loads(s.read_text(encoding="utf-8"))["runs"][0]["results"]), 4)

    def test_sarif_error_execution_unsuccessful(self):
        s = sarif_report(make_report("check", [], {}, error="bad netlist"))
        self.assertFalse(s["runs"][0]["invocations"][0]["executionSuccessful"])

    def test_html_escapes_untrusted_strings(self):
        report = make_report("check", [], {"source": "</pre><script>alert(1)</script>"}, title="<img src=x onerror=alert(1)>")
        html = html_report(report)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("default-src 'none'", html)

    def test_freeze_cli_and_recheck(self):
        with tempfile.TemporaryDirectory() as folder:
            contract = Path(folder)/"new.json"
            p = self.run_cli("freeze", GOOD, "--refs", "J1", "--out", contract)
            self.assertEqual(p.returncode, 0)
            self.assertEqual(self.run_cli("check", GOOD, "--contract", contract).returncode, 0)
            self.assertEqual(self.run_cli("check", BAD, "--contract", contract).returncode, 1)

    def test_empty_component_cannot_freeze_empty_contract(self):
        d = sample(); d["components"]["empty"] = {"props": {"Designator": "J9"}, "pinInfoMap": {}}
        with self.assertRaises(InputError): freeze(parse_netlist(d), ["J9"])

    def test_inspect_and_cli_version(self):
        p = self.run_cli("inspect", GOOD)
        self.assertEqual(json.loads(p.stdout)["pins"], 9)
        self.assertEqual(self.run_cli("--version").returncode, 0)


if __name__ == "__main__": unittest.main()
