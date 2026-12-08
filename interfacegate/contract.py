"""Explicit, fail-closed interface contracts; no electrical inference."""

from dataclasses import dataclass
from typing import List

from .netlist import InputError, Pin, identifier, obj, read_json


@dataclass(frozen=True)
class Check:
    id: str
    kind: str
    pins: tuple
    nets: tuple = ()
    note: str = ""


@dataclass
class Contract:
    title: str
    checks: List[Check]
    sha256: str = ""


def parse_pin(value):
    value = obj(value, "pin selector")
    if set(value) != {"ref", "pin"}:
        raise InputError("pin selector must contain exactly ref and pin")
    return Pin(identifier(value["ref"], "pin.ref"), identifier(value["pin"], "pin.pin"))


def parse_contract(data, *, sha256=""):
    data = obj(data, "contract")
    if set(data) - {"version", "title", "checks"}:
        raise InputError("unknown contract fields")
    if type(data.get("version")) is not int or data["version"] != 1:
        raise InputError("contract.version must be integer 1")
    title = identifier(data.get("title"), "contract.title")
    entries = data.get("checks")
    if not isinstance(entries, list) or not entries:
        raise InputError("contract.checks must be a nonempty array")
    checks, ids = [], set()
    for entry in entries:
        entry = obj(entry, "check")
        if set(entry) - {"id", "kind", "pins", "nets", "note"}:
            raise InputError("unknown check fields (possible typo)")
        rid = identifier(entry.get("id"), "check.id")
        if rid in ids:
            raise InputError(f"duplicate rule id: {rid}")
        ids.add(rid)
        kind = entry.get("kind")
        if kind not in ("net", "connected", "isolated", "nc"):
            raise InputError(f"{rid}: unknown check kind {kind!r}")
        selected = entry.get("pins")
        if not isinstance(selected, list) or not selected:
            raise InputError(f"{rid}: pins must be a nonempty array")
        pins = tuple(parse_pin(p) for p in selected)
        if len(set(pins)) != len(pins):
            raise InputError(f"{rid}: duplicate pin selector")
        if kind in ("connected", "isolated") and len(pins) < 2:
            raise InputError(f"{rid}: at least two pins required")
        if kind == "net" and len(pins) != 1:
            raise InputError(f"{rid}: net rule needs exactly one pin")
        nets = entry.get("nets", [])
        if kind == "net":
            if not isinstance(nets, list) or not nets:
                raise InputError(f"{rid}: nonempty nets array required")
            nets = tuple(identifier(n, f"{rid}.nets") for n in nets)
            if len(set(nets)) != len(nets):
                raise InputError(f"{rid}: duplicate permitted net")
        elif "nets" in entry:
            raise InputError(f"{rid}: nets is only valid for net rules")
        note = entry.get("note", "")
        if not isinstance(note, str):
            raise InputError(f"{rid}: note must be a string")
        checks.append(Check(rid, kind, pins, tuple(nets), note))
    return Contract(title, checks, sha256)


def load_contract(path):
    data, digest = read_json(path)
    return parse_contract(data, sha256=digest)


def evaluate(netlist, contract):
    results = []
    for check in contract.checks:
        missing = [str(p) for p in check.pins if p not in netlist.pins]
        nets = [netlist.net(p) for p in check.pins]
        if missing:
            passed, reason = False, "Missing pins: " + ", ".join(missing)
        elif check.kind == "net":
            passed = nets[0] in check.nets
            reason = "Pin must use one of the declared named nets"
        elif check.kind == "connected":
            passed = bool(nets[0]) and len(set(nets)) == 1
            reason = "All selected pins must share one nonempty electrical net"
        elif check.kind == "isolated":
            live = [n for n in nets if n]
            passed = len(live) == len(set(live))
            reason = "Selected pins must be pairwise on different nets (open pins are separate)"
        else:
            passed = all(n == "" for n in nets)
            reason = "Selected pins must exist and be explicitly unconnected"
        results.append({"ruleId": check.id, "kind": check.kind,
                        "status": "pass" if passed else "fail",
                        "level": "note" if passed else "error",
                        "message": reason, "note": check.note,
                        "pins": [p.as_dict() for p in check.pins],
                        "expected": list(check.nets) if check.kind == "net" else check.kind,
                        "actual": nets})
    return results


def freeze(netlist, refs):
    """Capture named-net/NC assignments. The result still needs owner review."""
    if not refs or len(set(refs)) != len(refs):
        raise InputError("freeze requires unique component designators")
    missing = set(refs) - set(netlist.components)
    if missing:
        raise InputError("unknown designators: " + ", ".join(sorted(missing)))
    checks = []
    for pin, net in sorted(netlist.pins.items()):
        if pin.ref not in refs:
            continue
        rule = {"id": f"pin-{len(checks)+1}", "kind": "net" if net else "nc",
                "pins": [pin.as_dict()], "note": "Captured baseline; review against the interface specification"}
        if net:
            rule["nets"] = [net]
        checks.append(rule)
    if not checks:
        raise InputError("selected components contain no exported pins")
    return {"version": 1, "title": "Reviewed interface baseline", "checks": checks}
