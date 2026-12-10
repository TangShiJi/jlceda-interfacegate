"""Recheck actual editor exports, including each fault and its fresh repair."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FAILURES = {"normal": 0, "sensor-swapped": 4, "repaired-sensor": 0,
            "debug-rerouted": 2, "repaired-debug": 0, "power-shorted": 5,
            "repaired-power": 0, "reserved-connected": 1,
            "repaired-reserved": 0, "final-repaired": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "reports/editor-board")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    records = json.loads((HERE / "export-records.json").read_text(encoding="utf-8"))
    for stage in records["stages"]:
        digest = hashlib.sha256((HERE / stage["file"]).read_bytes()).hexdigest()
        if digest != stage["sha256"]:
            raise RuntimeError("Export hash mismatch: " + stage["file"])
        snapshot = HERE / ("project-" + Path(stage["file"]).stem)
        if snapshot.is_dir():
            for name, expected in stage["sourceFiles"].items():
                if hashlib.sha256((snapshot / name).read_bytes()).hexdigest() != expected:
                    raise RuntimeError("Project snapshot hash mismatch: " + name)
    runs = []

    def run(name, argv, expected_exit, failed, notes=0):
        report = out / (name + ".json")
        cmd = [sys.executable, "-m", "interfacegate", *argv,
               "--json", str(report), "--html", str(out / (name + ".html"))]
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=20)
        if p.returncode != expected_exit:
            raise RuntimeError(f"{name}: exit {p.returncode}, expected {expected_exit}")
        result = json.loads(report.read_text(encoding="utf-8"))
        summary = result["summary"]
        if summary["failed"] != failed or summary["notes"] != notes:
            raise RuntimeError(f"{name}: unexpected findings: {summary}")
        runs.append({"case": name, "command": ["python", *cmd[1:]], "exit": p.returncode,
                     "expected_exit": expected_exit, "summary": summary})
        print(f"{name}: exit={p.returncode}, failed={failed}, notes={notes}")

    for name, failed in FAILURES.items():
        run(name, ["check", str(HERE / (name + ".enet")), "--contract", str(HERE / "contract.json")],
            1 if failed else 0, failed)
    for after, failed, notes in [("rename-only", 0, 8), ("sensor-swapped", 2, 4),
                                  ("final-repaired", 0, 0)]:
        run("diff-" + after, ["diff", str(HERE / "normal.enet"), str(HERE / (after + ".enet")),
                              "--protect", "J1", "J2", "J3"], 1 if failed else 0, failed, notes)
    (out / "summary.json").write_text(json.dumps({"runs": runs}, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")


if __name__ == "__main__":
    main()
