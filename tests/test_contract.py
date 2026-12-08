import unittest

from interfacegate.contract import evaluate, freeze, parse_contract
from interfacegate.netlist import InputError, parse_netlist
from test_netlist import sample


def rule(kind, pins=("1",), **extra):
    return {"version": 1, "title": "test", "checks": [{
        "id": "test", "kind": kind,
        "pins": [{"ref": "J1", "pin": p} for p in pins], **extra}]}


class ContractTests(unittest.TestCase):
    def result(self, data, netlist=None):
        return evaluate(parse_netlist(netlist or sample()), parse_contract(data))[0]["status"]

    def test_exact_net_passes(self):
        self.assertEqual(self.result(rule("net", nets=["VCC"])), "pass")

    def test_wrong_net_fails(self):
        self.assertEqual(self.result(rule("net", nets=["GND"])), "fail")

    def test_case_sensitive_nets(self):
        self.assertEqual(self.result(rule("net", nets=["vcc"])), "fail")

    def test_open_pins_not_connected(self):
        self.assertEqual(self.result(rule("connected", ("2", "3"))), "fail")

    def test_different_open_pins_are_isolated(self):
        self.assertEqual(self.result(rule("isolated", ("2", "3"))), "pass")

    def test_connected_pins(self):
        d = sample(); d["components"]["u"]["pinInfoMap"]["b"]["net"] = "VCC"
        self.assertEqual(self.result(rule("connected", ("1", "2")), d), "pass")
        self.assertEqual(self.result(rule("isolated", ("1", "2")), d), "fail")

    def test_missing_pin_fails_nc_and_isolation(self):
        self.assertEqual(self.result(rule("nc", ("999",))), "fail")
        self.assertEqual(self.result(rule("isolated", ("1", "999"))), "fail")

    def test_nc_accepts_only_explicit_open_pins(self):
        self.assertEqual(self.result(rule("nc", ("2",))), "pass")
        self.assertEqual(self.result(rule("nc", ("1",))), "fail")

    def test_rejects_empty_checks(self):
        with self.assertRaises(InputError): parse_contract({"version": 1, "title": "x", "checks": []})

    def test_rejects_unknown_kind_and_typos(self):
        for d in [rule("Connected"), rule("net", nets=["VCC"], net="GND"), rule("nc", nets=[])]:
            with self.assertRaises(InputError): parse_contract(d)

    def test_rejects_duplicate_rules_and_pins(self):
        d = rule("nc"); d["checks"] *= 2
        with self.assertRaises(InputError): parse_contract(d)
        with self.assertRaises(InputError): parse_contract(rule("connected", ("1", "1")))

    def test_freeze_roundtrip(self):
        n = parse_netlist(sample())
        c = parse_contract(freeze(n, ["J1"]))
        self.assertTrue(all(r["status"] == "pass" for r in evaluate(n, c)))
        with self.assertRaises(InputError): freeze(n, ["J9"])


if __name__ == "__main__": unittest.main()
