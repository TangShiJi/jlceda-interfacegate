import copy
import random
import unittest

from interfacegate.diff import compare
from interfacegate.netlist import InputError, parse_netlist
from test_netlist import sample


def board(nets):
    d = sample()
    for p, n in zip(d["components"]["u"]["pinInfoMap"].values(), nets): p["net"] = n
    return parse_netlist(d)


class DiffTests(unittest.TestCase):
    def test_identical(self):
        n = board(["a", "a", "b"])
        self.assertEqual(compare(n, n), [])

    def test_rename_preserves_topology(self):
        results = compare(board(["$1N2", "$1N2", ""]), board(["$9N44", "$9N44", ""]))
        self.assertEqual([r["ruleId"] for r in results], ["net-renamed"])

    def test_same_names_do_not_hide_swapped_pins(self):
        results = compare(board(["a", "a", "b"]), board(["a", "b", "a"]))
        self.assertEqual(sum(r["status"] == "fail" for r in results), 3)

    def test_nc_to_named_singleton_is_change(self):
        self.assertEqual(compare(board(["", "", ""]), board(["a", "", ""]))[0]["status"], "fail")

    def test_deleted_pin_fails(self):
        d = sample(); del d["components"]["u"]["pinInfoMap"]["a"]
        self.assertEqual(compare(parse_netlist(sample()), parse_netlist(d))[0]["ruleId"], "pin-removed")

    def test_uuid_changes_ignored(self):
        d = sample(); d["components"]["different-uuid"] = d["components"].pop("u")
        self.assertEqual(compare(parse_netlist(sample()), parse_netlist(d)), [])

    def test_protection_catches_external_peer_added(self):
        d = sample(); d["components"]["u2"] = copy.deepcopy(d["components"]["u"])
        d["components"]["u2"]["props"]["Designator"] = "TP1"
        results = compare(parse_netlist(sample()), parse_netlist(d), ["J1"])
        self.assertTrue(any(r["status"] == "fail" and r["pins"][0]["ref"] == "J1" for r in results))

    def test_unknown_protection_rejected(self):
        with self.assertRaises(InputError): compare(board(["a", "b", "c"]), board(["a", "b", "c"]), ["J99"])

    def test_random_partitions_against_pairwise_oracle(self):
        # Independent O(n^2) oracle: compare whether every pair is connected.
        rng = random.Random(20261208)
        for _ in range(300):
            a = [rng.choice(["", "a", "b"]) for _ in range(3)]
            b = [rng.choice(["", "a", "b"]) for _ in range(3)]
            expected = any(bool(x) != bool(y) for x, y in zip(a, b))
            for i in range(3):
                for j in range(3):
                    expected |= (bool(a[i]) and a[i] == a[j]) != (bool(b[i]) and b[i] == b[j])
            actual = any(r["status"] == "fail" for r in compare(board(a), board(b)))
            self.assertEqual(actual, expected, (a, b))


if __name__ == "__main__": unittest.main()
