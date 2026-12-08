"""Create original synthetic fixtures, never represented as editor exports.

The inputs follow the public .enet specification. Run from the repository root.
"""

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def netlist(mapping):
    return {"version": "2.0.0", "components": {
        f"fixture-{ref}": {"props": {"Designator": ref, "DeviceName": "Synthetic test fixture"},
                           "pinInfoMap": {str(p): {"name": f"PIN{p}", "number": str(p), "net": net}
                                          for p, net in pins.items()}}
        for ref, pins in mapping.items()}}


def selector(ref, pin):
    return {"ref": ref, "pin": str(pin)}


def rule(rid, kind, *pins, **kwargs):
    return {"id": rid, "kind": kind, "pins": [selector(*p) for p in pins], **kwargs}


def write(folder, name, data):
    path = ROOT / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    sensor = netlist({"J1": {1: "3V3", 2: "GND", 3: "I2C_SCL", 4: "I2C_SDA", 5: ""},
                      "U1": {1: "3V3", 2: "GND", 7: "I2C_SCL", 8: "I2C_SDA"}})
    bad = copy.deepcopy(sensor)
    bad["components"]["fixture-J1"]["pinInfoMap"]["3"]["net"] = "I2C_SDA"
    bad["components"]["fixture-J1"]["pinInfoMap"]["4"]["net"] = "I2C_SCL"
    checks = [rule("power-pin", "net", ("J1", 1), nets=["3V3"]),
              rule("ground-pin", "net", ("J1", 2), nets=["GND"]),
              rule("scl-pin", "net", ("J1", 3), nets=["I2C_SCL"]),
              rule("sda-pin", "net", ("J1", 4), nets=["I2C_SDA"]),
              rule("scl-route", "connected", ("J1", 3), ("U1", 7)),
              rule("sda-route", "connected", ("J1", 4), ("U1", 8)),
              rule("power-isolation", "isolated", ("J1", 1), ("J1", 2)),
              rule("reserved-pin", "nc", ("J1", 5))]
    write("01_sensor_header", "good.enet", sensor)
    write("01_sensor_header", "swapped.enet", bad)
    write("01_sensor_header", "contract.json", {"version": 1, "title": "I2C sensor header interface", "checks": checks})

    debug = netlist({"J2": {1: "3V3", 2: "$1N2", 3: "GND", 4: "$1N3", 5: "RESET"},
                     "U2": {10: "$1N2", 11: "$1N3", 12: "RESET", 1: "3V3", 2: "GND"}})
    renamed = copy.deepcopy(debug)
    for c in renamed["components"].values():
        for p in c["pinInfoMap"].values():
            p["net"] = {"$1N2": "$9N42", "$1N3": "$9N43"}.get(p["net"], p["net"])
    rerouted = copy.deepcopy(renamed)
    m = rerouted["components"]["fixture-U2"]["pinInfoMap"]
    m["10"]["net"], m["11"]["net"] = m["11"]["net"], m["10"]["net"]
    write("02_debug_revision", "before.enet", debug)
    write("02_debug_revision", "renamed.enet", renamed)
    write("02_debug_revision", "rerouted.enet", rerouted)

    power = netlist({"J3": {1: "12V_IN", 2: "GND", 3: "ENABLE", 4: ""},
                     "U3": {1: "12V_IN", 2: "GND", 3: "ENABLE"}})
    short = copy.deepcopy(power)
    for c in short["components"].values():
        for p in c["pinInfoMap"].values():
            if p["net"] == "12V_IN": p["net"] = "GND"
    reserved = copy.deepcopy(power)
    reserved["components"]["fixture-J3"]["pinInfoMap"]["4"]["net"] = "12V_IN"
    checks = [rule("rail-separation", "isolated", ("J3", 1), ("J3", 2)),
              rule("supply-name", "net", ("J3", 1), nets=["12V_IN"]),
              rule("enable-route", "connected", ("J3", 3), ("U3", 3)),
              rule("reserved-stays-open", "nc", ("J3", 4))]
    write("03_power_safety", "good.enet", power)
    write("03_power_safety", "shorted.enet", short)
    write("03_power_safety", "reserved-connected.enet", reserved)
    write("03_power_safety", "contract.json", {"version": 1, "title": "Power header logical invariants (not electrical certification)", "checks": checks})


if __name__ == "__main__": main()
