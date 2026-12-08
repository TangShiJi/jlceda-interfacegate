"""Command line entry points. Exit 0: pass; 1: violated rules; 2: invalid input/IO."""

import argparse
from pathlib import Path
import sys

from . import __version__
from .contract import evaluate, freeze, load_contract
from .diff import compare
from .netlist import InputError, load_netlist
from .report import atomic_write, dumps, html_report, make_report, sarif_report


def parser():
    p = argparse.ArgumentParser(description="JLCEDA Pro interface contracts and topology regression gates")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", help="summarize a strict .enet 2.0.0 netlist")
    inspect.add_argument("netlist")
    capture = sub.add_parser("freeze", help="capture selected pin assignments for owner review")
    capture.add_argument("netlist")
    capture.add_argument("--refs", nargs="+", required=True)
    capture.add_argument("--out", required=True)
    check = sub.add_parser("check", help="validate an interface contract")
    check.add_argument("netlist")
    check.add_argument("--contract", required=True)
    diff = sub.add_parser("diff", help="gate electrical changes against a baseline")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.add_argument("--protect", nargs="+", help="only fail changes touching these designators")
    for command in (check, diff):
        command.add_argument("--json", dest="json_path")
        command.add_argument("--html", dest="html_path")
        command.add_argument("--sarif", dest="sarif_path")
    return p


def _validate_paths(args):
    inputs = [getattr(args, k, None) for k in ("netlist", "contract", "before", "after")]
    outputs = [getattr(args, k, None) for k in ("out", "json_path", "html_path", "sarif_path")]
    inputs = {Path(p).resolve() for p in inputs if p}
    outputs = [Path(p).resolve() for p in outputs if p]
    if len(outputs) != len(set(outputs)) or inputs.intersection(outputs):
        raise InputError("report targets must be distinct and must not overwrite any input")


def _write_reports(args, report):
    for key, renderer in (("json_path", dumps), ("html_path", html_report),
                          ("sarif_path", lambda r: dumps(sarif_report(r)))):
        target = getattr(args, key, None)
        if target:
            atomic_write(target, renderer(report))


def run(args):
    _validate_paths(args)
    if args.command == "inspect":
        print(dumps(load_netlist(args.netlist).summary()), end="")
        return 0
    if args.command == "freeze":
        data = freeze(load_netlist(args.netlist), args.refs)
        atomic_write(args.out, dumps(data))
        print("Captured pin assignments. Review the contract against the interface specification before approval.")
        return 0
    inputs = {}
    try:
        if args.command == "check":
            netlist, contract = load_netlist(args.netlist), load_contract(args.contract)
            inputs = {"netlist": netlist.summary(), "contract": {"source": Path(args.contract).name, "sha256": contract.sha256}}
            report = make_report("check", evaluate(netlist, contract), inputs, title=contract.title)
        else:
            before, after = load_netlist(args.before), load_netlist(args.after)
            inputs = {"before": before.summary(), "after": after.summary(), "protect": args.protect}
            report = make_report("diff", compare(before, after, args.protect), inputs, title="Electrical topology regression")
    except (InputError, OSError) as exc:
        report = make_report(args.command, [], inputs, error=str(exc))
    _write_reports(args, report)
    print(dumps(report), end="")
    return 2 if not report["complete"] else (0 if report["passed"] else 1)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        return run(args)
    except (InputError, OSError) as exc:
        print(f"interfacegate: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
