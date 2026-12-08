"""Verify format compatibility using pinned official public examples.

The examples are fetched or supplied locally, never redistributed in this
repository. This is not a live-editor test or a hardware validation.
"""

import argparse
import copy
import hashlib
from pathlib import Path
import sys
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interfacegate.diff import compare
from interfacegate.netlist import MAX_BYTES, InputError, load_netlist, parse_netlist, read_json
from interfacegate.report import atomic_write, dumps

REVISION = "4e3997215e3241ba75d7287fbd4743231e32f7a6"
SAMPLES = {
    "easyeda-pro-netlist-example-lite.enet": "5e2573ebf2c626d93ac00dbc6f598a95507414ec5b1e22d295648e5772733f3a",
    "easyeda-pro-netlist-example-complex.enet": "9b358c4b5899638fcd34b4c4ab4dd0f8cf0088d0c90fcb465c5ed86d70175a18",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples-dir", required=True)
    parser.add_argument("--download", action="store_true", help="fetch pinned official files over HTTPS")
    args = parser.parse_args()
    folder = Path(args.samples_dir)
    folder.mkdir(parents=True, exist_ok=True)
    records = []
    for name, expected_digest in SAMPLES.items():
        path = folder/name
        url = f"https://raw.githubusercontent.com/easyeda/easyeda-netlist-format/{REVISION}/example/{name}"
        if args.download:
            with urllib.request.urlopen(url, timeout=45) as response:
                raw = response.read(MAX_BYTES+1)
            if len(raw) > MAX_BYTES or hashlib.sha256(raw).hexdigest() != expected_digest:
                raise InputError(f"download exceeds limit or hash mismatch: {name}")
            path.write_bytes(raw)
        original = load_netlist(path)
        if original.sha256 != expected_digest:
            raise InputError(f"not the pinned official sample: {name}")
        data, _ = read_json(path)
        renamed = copy.deepcopy(data)
        for component in renamed["components"].values():
            for pin in component["pinInfoMap"].values():
                if pin["net"]:
                    pin["net"] = "REGRESSION_RENAME_" + pin["net"]
        assert not any(r["status"] == "fail" for r in compare(original, parse_netlist(renamed)))
        changed = copy.deepcopy(data)
        injected = False
        for component in changed["components"].values():
            for pin in component["pinInfoMap"].values():
                if pin["net"] and len(original.groups[pin["net"]]) > 1:
                    # Detach one endpoint into a guaranteed fresh net.
                    fresh = "INTERFACEGATE_INJECTED_FAULT"
                    while fresh in original.groups:
                        fresh += "_"
                    pin["net"] = fresh
                    injected = True
                    break
            if injected: break
        assert injected
        assert any(r["status"] == "fail" for r in compare(original, parse_netlist(changed)))
        records.append({"url": url, **original.summary(),
                        "renameOnlyAccepted": True, "detachedEndpointRejected": True})
    record = {"kind": "public official format examples; not a live client run",
              "upstreamRevision": REVISION, "samplesRedistributed": False, "samples": records}
    atomic_write(Path(__file__).resolve().parents[1]/"reports/public-samples.json", dumps(record))
    print(dumps(record))


if __name__ == "__main__": main()
