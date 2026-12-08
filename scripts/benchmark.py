"""Reproducible synthetic performance measurement, not a hardware validation."""

import json
from pathlib import Path
import platform
import statistics
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interfacegate.diff import compare
from interfacegate.netlist import parse_netlist
from interfacegate.report import atomic_write, dumps


def main():
    data = {"version": "2.0.0", "components": {}}
    for c in range(2000):
        data["components"][f"id-{c}"] = {"props": {"Designator": f"U{c}"}, "pinInfoMap": {
            str(p): {"number": str(p), "net": f"BUS{(c*16+p)//8}"} for p in range(1, 17)}}
    renamed = json.loads(json.dumps(data).replace('BUS', 'RENAMED'))
    # Same graph with UUID/order/labels changed. No electrical changes permitted.
    timings = []
    for _ in range(7):
        start = time.perf_counter()
        a, b = parse_netlist(data), parse_netlist(renamed)
        differences = compare(a, b)
        assert not any(r["status"] == "fail" for r in differences)
        timings.append((time.perf_counter()-start)*1000)
    record = {"dataset": "synthetic; 2000 components, 32000 pins, renamed nets",
              "measurement": "two in-memory parses plus full topology diff; excludes CLI startup and file IO",
              "platform": platform.platform(), "python": sys.version,
              "runsMs": timings, "medianMs": statistics.median(timings), "maxMs": max(timings),
              "verdict": "all rename-only changes remain nonblocking"}
    atomic_write(Path(__file__).resolve().parents[1]/"reports/benchmark.json", dumps(record))
    print(dumps(record))


if __name__ == "__main__": main()
