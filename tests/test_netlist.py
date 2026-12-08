import tempfile
import unittest
from pathlib import Path

from interfacegate.netlist import InputError, Pin, parse_netlist, read_json


def sample():
    return {"version": "2.0.0", "components": {"u": {
        "props": {"Designator": "J1"}, "pinInfoMap": {
            "a": {"number": "1", "net": "VCC"},
            "b": {"number": "2", "net": ""},
            "c": {"number": "3", "net": ""}}}}}


class NetlistTests(unittest.TestCase):
    def test_empty_nets_are_not_connected(self):
        n = parse_netlist(sample())
        self.assertNotEqual(n.peers(Pin("J1", "2")), n.peers(Pin("J1", "3")))
        self.assertEqual(n.summary()["openPins"], 2)

    def test_pin_number_is_not_opaque_map_key(self):
        self.assertEqual(parse_netlist(sample()).net(Pin("J1", "1")), "VCC")

    def test_unknown_versions_rejected(self):
        d = sample(); d["version"] = "3.0.0"
        with self.assertRaises(InputError): parse_netlist(d)

    def test_duplicate_designator_rejected(self):
        d = sample(); d["components"]["u2"] = d["components"]["u"]
        with self.assertRaises(InputError): parse_netlist(d)

    def test_duplicate_physical_pin_rejected(self):
        d = sample(); d["components"]["u"]["pinInfoMap"]["b"]["number"] = "1"
        with self.assertRaises(InputError): parse_netlist(d)

    def test_missing_net_not_silently_treated_as_nc(self):
        d = sample(); del d["components"]["u"]["pinInfoMap"]["a"]["net"]
        with self.assertRaises(InputError): parse_netlist(d)

    def test_empty_netlist_rejected(self):
        with self.assertRaises(InputError): parse_netlist({"version": "2.0.0", "components": {}})

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as p:
            f = Path(p)/"test.json"; f.write_text('{"x":1,"x":2}')
            with self.assertRaises(InputError): read_json(f)

    def test_nonfinite_json_rejected(self):
        with tempfile.TemporaryDirectory() as p:
            f = Path(p)/"test.json"; f.write_text('{"x":NaN}')
            with self.assertRaises(InputError): read_json(f)


if __name__ == "__main__": unittest.main()
