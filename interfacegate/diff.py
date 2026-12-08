"""Compare electrical partitions, not file UUIDs or unstable net labels."""

import hashlib
import json

from .netlist import InputError


def _signatures(netlist):
    result = {}
    for net, pins in netlist.groups.items():
        encoded = json.dumps([(p.ref, p.number) for p in sorted(pins)], ensure_ascii=False,
                             separators=(",", ":")).encode("utf-8")
        digest = hashlib.sha256(encoded).hexdigest()
        for pin in pins:
            result[pin] = (True, digest)
    for pin, net in netlist.pins.items():
        if not net:
            result[pin] = (False, None)
    return result


def _describe(netlist, pin):
    if pin not in netlist.pins:
        return {"exists": False}
    return {"exists": True, "net": netlist.net(pin), "members": len(netlist.peers(pin))}


def compare(before, after, protect=None):
    """Topology changes fail; pure net renames are notes.

    With protect, only changes touching selected component pins fail. Other
    topology changes remain visible as notes. Added peers on a protected net
    are deliberately breaking changes, requiring a baseline review.
    """
    selected = set(protect or [])
    if protect is not None:
        if not selected:
            raise InputError("protect must name at least one component")
        unknown = selected - (set(before.components) | set(after.components))
        if unknown:
            raise InputError("unknown protected designators: " + ", ".join(sorted(unknown)))
    old_sig, new_sig = _signatures(before), _signatures(after)
    results, renamed = [], set()
    for pin in sorted(set(old_sig) | set(new_sig)):
        protected = protect is None or pin.ref in selected
        changed = old_sig.get(pin) != new_sig.get(pin)
        if changed:
            if pin not in old_sig:
                kind = "pin-added"
            elif pin not in new_sig:
                kind = "pin-removed"
            else:
                kind = "topology-changed"
            results.append({"ruleId": kind, "kind": "diff", "status": "fail" if protected else "info",
                            "level": "error" if protected else "note",
                            "message": "Electrical membership changed" if kind == "topology-changed" else kind,
                            "pins": [pin.as_dict()], "expected": _describe(before, pin),
                            "actual": _describe(after, pin)})
        elif before.net(pin) != after.net(pin):
            pair = (before.net(pin), after.net(pin))
            if pair in renamed:
                continue
            renamed.add(pair)
            results.append({"ruleId": "net-renamed", "kind": "diff", "status": "info", "level": "note",
                            "message": "Net label changed; complete endpoint membership is identical",
                            "pins": [pin.as_dict()], "expected": pair[0], "actual": pair[1]})
    return results
