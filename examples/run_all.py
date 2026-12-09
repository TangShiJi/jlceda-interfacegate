"""Execute real CLI processes and assert expected verdicts for three scenarios."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("sensor-good", ["check", "examples/01_sensor_header/good.enet", "--contract", "examples/01_sensor_header/contract.json"], 0, 0),
    ("sensor-swapped", ["check", "examples/01_sensor_header/swapped.enet", "--contract", "examples/01_sensor_header/contract.json"], 1, 4),
    ("debug-label-only", ["diff", "examples/02_debug_revision/before.enet", "examples/02_debug_revision/renamed.enet", "--protect", "J2"], 0, 0),
    ("debug-rerouted", ["diff", "examples/02_debug_revision/before.enet", "examples/02_debug_revision/rerouted.enet", "--protect", "J2"], 1, 2),
    ("power-good", ["check", "examples/03_power_safety/good.enet", "--contract", "examples/03_power_safety/contract.json"], 0, 0),
    ("power-shorted", ["check", "examples/03_power_safety/shorted.enet", "--contract", "examples/03_power_safety/contract.json"], 1, 2),
    ("power-reserved", ["check", "examples/03_power_safety/reserved-connected.enet", "--contract", "examples/03_power_safety/contract.json"], 1, 1),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "reports" / "examples")
    out = parser.parse_args().out.resolve()
    records = []
    out.mkdir(parents=True, exist_ok=True)
    for name, args, code, failed in CASES:
        command = [sys.executable, "-m", "interfacegate", *args, "--json", str(out/(name+".json")),
                   "--html", str(out/(name+".html")), "--sarif", str(out/(name+".sarif"))]
        started = time.perf_counter()
        process = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8", timeout=20,
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        duration = (time.perf_counter() - started) * 1000
        if process.returncode != code:
            raise AssertionError((name, process.returncode, code, process.stdout, process.stderr))
        report = json.loads(process.stdout)
        assert report["complete"] and report["summary"]["failed"] == failed, (name, report)
        assert report["passed"] == (code == 0), (name, report)
        assert json.loads((out/(name+".json")).read_text(encoding="utf-8")) == report
        assert (out/(name+".html")).is_file()
        print(f"PASS {name}: exit={code}, failed_checks={failed}, elapsed_ms={duration:.1f}", flush=True)
        records.append({"name": name, "command": ["python", "-m", "interfacegate", *args],
                        "exitCode": process.returncode, "expectedFailures": failed, "elapsedMs": round(duration, 2),
                        "inputs": report["inputs"]})
    (out/"run-record.json").write_text(json.dumps({"fixtureOrigin": "original synthetic .enet data, not live editor exports",
                                                 "pythonVersion": sys.version, "cases": records}, indent=2), encoding="utf-8")
    print(f"All {len(records)} runs verified. Reports: {out}")


if __name__ == "__main__": main()
