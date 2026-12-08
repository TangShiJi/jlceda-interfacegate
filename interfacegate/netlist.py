"""Strict reader for the documented JLCEDA Pro .enet 2.0.0 exchange format.

No schematic geometry is reconstructed. Empty nets are separate open pins,
never a shared electrical node. Net names are case sensitive.
"""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, FrozenSet, Optional, Tuple

MAX_BYTES = 32 * 1024 * 1024


class InputError(ValueError):
    """An input cannot be interpreted without guessing."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def read_json(path):
    if Path(path).stat().st_size > MAX_BYTES:
        raise InputError(f"input exceeds {MAX_BYTES} bytes: {path}")
    raw = Path(path).read_bytes()
    if len(raw) > MAX_BYTES:
        raise InputError(f"input exceeds {MAX_BYTES} bytes: {path}")
    try:
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_object,
                           parse_constant=lambda v: _bad_constant(v))
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise InputError(f"invalid UTF-8 JSON in {path}: {exc}") from exc
    return value, hashlib.sha256(raw).hexdigest()


def _bad_constant(value):
    raise InputError(f"non-JSON numeric constant: {value}")


def obj(value, where):
    if not isinstance(value, dict):
        raise InputError(f"{where}: expected object")
    return value


def identifier(value, where, allow_empty=False):
    if not isinstance(value, str) or (not value and not allow_empty):
        raise InputError(f"{where}: expected {'possibly empty ' if allow_empty else ''}string")
    if value != value.strip() or any(ord(c) < 32 for c in value):
        raise InputError(f"{where}: surrounding whitespace/control characters are ambiguous")
    return value


@dataclass(frozen=True, order=True)
class Pin:
    ref: str
    number: str

    def as_dict(self):
        return {"ref": self.ref, "pin": self.number}

    def __str__(self):
        return f"{self.ref}.{self.number}"


@dataclass
class Netlist:
    pins: Dict[Pin, str]
    components: Dict[str, Dict[str, Any]]
    groups: Dict[str, FrozenSet[Pin]]
    sha256: str = ""
    source: str = ""

    def net(self, pin: Pin) -> Optional[str]:
        return self.pins.get(pin)

    def peers(self, pin: Pin) -> FrozenSet[Pin]:
        net = self.pins.get(pin)
        return self.groups[net] if net else frozenset([pin])

    def summary(self):
        return {"components": len(self.components), "pins": len(self.pins),
                "nets": len(self.groups), "openPins": sum(not n for n in self.pins.values()),
                "sha256": self.sha256, "source": self.source}


def parse_netlist(data, *, sha256="", source=""):
    data = obj(data, "netlist")
    if data.get("version") != "2.0.0":
        raise InputError("netlist.version: only documented .enet 2.0.0 is supported")
    components = obj(data.get("components"), "netlist.components")
    if not components:
        raise InputError("netlist.components: empty netlist cannot prove interface correctness")
    pins, refs, groups = {}, {}, {}
    for uid, component in components.items():
        component = obj(component, f"components[{uid}]")
        props = obj(component.get("props"), f"{uid}.props")
        ref = identifier(props.get("Designator"), f"{uid}.props.Designator")
        if ref in refs:
            raise InputError(f"duplicate designator {ref!r}; split-unit netlists require explicit normalization")
        refs[ref] = props.copy()
        pin_map = obj(component.get("pinInfoMap"), f"{uid}.pinInfoMap")
        for key, info in pin_map.items():
            info = obj(info, f"{ref}.pinInfoMap[{key}]")
            number = identifier(info.get("number"), f"{ref}.{key}.number")
            # Keys may be opaque identifiers. The physical number is authoritative.
            pin = Pin(ref, number)
            if pin in pins:
                raise InputError(f"duplicate physical pin: {pin}")
            net = identifier(info.get("net"), f"{pin}.net", allow_empty=True)
            pins[pin] = net
            if net:
                groups.setdefault(net, set()).add(pin)
    if not pins:
        raise InputError("netlist has no pins")
    return Netlist(pins, refs, {n: frozenset(p) for n, p in groups.items()}, sha256, source)


def load_netlist(path):
    data, digest = read_json(path)
    return parse_netlist(data, sha256=digest, source=Path(path).name)
