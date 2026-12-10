"""Verify exported design evidence; this does not run a hardware simulation."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from interfacegate.netlist import load_netlist, Pin
from interfacegate.contract import load_contract, evaluate

HERE = Path(__file__).resolve().parent


def main():
    record = json.loads((HERE / "export-record.json").read_text(encoding="utf-8"))
    for name, expected in record["sha256"].items():
        actual = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("Evidence hash mismatch: " + name)
    netlist = load_netlist(HERE / "board.enet")
    results = evaluate(netlist, load_contract(HERE / "contract.json"))
    if not results or any(r["status"] != "pass" for r in results):
        raise RuntimeError("Practice interface contract failed")
    pcb = json.loads((HERE / "pcb-connectivity.json").read_text(encoding="utf-8"))
    pins = {}
    for component in pcb["parts"]:
        for pad in component["pins"]:
            pin, net = Pin(component["ref"], pad["pin"]), pad["net"]
            if pin in pins and pins[pin] != net:
                raise RuntimeError("Conflicting PCB pads: " + str(pin))
            pins[pin] = net
    for pin, expected in netlist.pins.items():
        if pins.get(pin) != expected:
            raise RuntimeError("Schematic/PCB mismatch: " + str(pin))
    if not pcb["pass"] or pcb["drc"] or pcb["ratlines"]["total"]:
        raise RuntimeError("Recorded PCB DRC or connectivity check failed")
    with zipfile.ZipFile(HERE / "gerber.zip") as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Damaged manufacturing archive")
    print(f"PASS: {len(results)} contract checks; {len(netlist.pins)} schematic pins match PCB;")
    print("recorded editor DRC passes, zero ratlines; all recorded file hashes match.")
    print("Scope: saved digital design evidence, not a physical or analog qualification.")


if __name__ == "__main__":
    main()
