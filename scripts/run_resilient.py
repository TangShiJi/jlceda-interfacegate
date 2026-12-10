"""Run InterfaceGate without making the desktop editor a single point of failure."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
MAX_CAPTURE = 32 * 1024 * 1024


class Unavailable(Exception):
    def __init__(self, stage, reason, detail=None):
        self.stage, self.reason, self.detail = stage, reason, detail


def run(argv, seconds):
    # Direct files avoid waiting on inherited stdout/stderr pipes if a desktop
    # command times out while a separately spawned editor is still running.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        p = subprocess.run(argv, cwd=ROOT, stdout=out, stderr=err, timeout=seconds,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        out.seek(0)
        err.seek(0)
        data = out.read(MAX_CAPTURE + 1)
        if len(data) > MAX_CAPTURE:
            raise ValueError("command stdout exceeded capture limit")
        return p.returncode, data.decode("utf-8-sig"), err.read(8192).decode("utf-8", "replace")


def cli_json(exe, stage, args, remaining, cap=None):
    try:
        if remaining <= 0:
            raise Unavailable(stage, "LIVE_DEADLINE")
        rc, stdout, _ = run([exe, *args], min(remaining, cap) if cap else remaining)
        try:
            obj = json.loads(stdout)
        except ValueError:
            if rc:
                raise Unavailable(stage, f"CLI_EXIT_{rc}") from None
            raise
        if not isinstance(obj, dict):
            raise ValueError("expected object")
        if rc or obj.get("ok") is not True:
            sub = obj.get("error")
            code = sub.get("code") if isinstance(sub, dict) else None
            raise Unavailable(stage, str(code or f"CLI_EXIT_{rc}")[:120],
                              str(sub.get("message", ""))[:500] if isinstance(sub, dict) else None)
        return obj.get("value")
    except subprocess.TimeoutExpired:
        raise Unavailable(stage, "TIMEOUT") from None
    except OSError:
        raise Unavailable(stage, "CLIENT_NOT_RUNNABLE") from None
    except (ValueError, UnicodeError):
        raise Unavailable(stage, "INVALID_CLI_RESPONSE") from None


def export_pair(exe, projects, out, max_seconds, result, project_ids=None):
    deadline = time.monotonic() + max_seconds

    def call(stage, args, cap=None):
        return cli_json(exe, stage, args, deadline-time.monotonic(), cap)

    result["attempted"] = True
    doctor = call("doctor", ["doctor"], 3)
    if not isinstance(doctor, dict) or doctor.get("connected") is not True:
        raise Unavailable("doctor", "BRIDGE_DISCONNECTED")
    result["bridge_version"] = doctor.get("bridgeVersion")
    paths = []
    for n, project in enumerate(projects, 1):
        if not project.is_file():
            raise Unavailable("project", "PROJECT_NOT_FOUND")
        current = call("sessions", ["session", "list"], 3)
        if not isinstance(current, list) or any(not isinstance(x, dict) for x in current):
            raise Unavailable("sessions", "INVALID_SESSION_LIST")
        existing = {x.get("sessionId") for x in current}
        # Open a private render, then select the indexed project through the API.
        # Passing --path races the initial canvas load in client 4.1.128.
        opened = call("open", ["open", "--headless", "true"], 12)
        sid = opened.get("sessionId") if isinstance(opened, dict) else None
        if not isinstance(sid, str) or not sid or sid in existing or opened.get("headless") is not True:
            raise Unavailable("open", "SESSION_NOT_CONFIRMED_OWNED")
        try:
            # The bridge acknowledges a hidden render before its project-opening
            # service is ready (4.1.128). Keep this grace inside the live deadline.
            if deadline-time.monotonic() <= 3:
                raise Unavailable("open", "LIVE_DEADLINE")
            time.sleep(3)
            ms = int(max(0, deadline-time.monotonic()) * 1000)
            v = call("export", ["invoke", "--session", sid, "--code-file",
                     str(Path(__file__).with_name("export_jlceda_netlist.js")),
                     "--args", json.dumps({"projectPath": str(project),
                                            "projectId": (project_ids or [None]*len(projects))[n-1]}),
                     "--timeout", str(max(1, ms))])
            if not isinstance(v, dict) or not isinstance(v.get("enet"), str):
                raise Unavailable("export", "NETLIST_NOT_RETURNED")
            raw = v["enet"].encode("utf-8")
            try:
                obj = json.loads(raw)
            except ValueError:
                raise Unavailable("export", "INVALID_NETLIST_JSON") from None
            if not isinstance(obj, dict) or not isinstance(obj.get("components"), dict) or not obj["components"]:
                raise Unavailable("export", "EMPTY_NETLIST")
            path = out / f"editor-{n}.enet"
            path.write_bytes(raw)
            paths.append(path)
            result.setdefault("exports", []).append({"file": path.name, "project_id": v.get("projectId"), "sheet": v.get("sheet"),
                                                      "sha256": hashlib.sha256(raw).hexdigest()})
        finally:
            try:
                cli_json(exe, "close", ["session", "close", "--session", sid, "--destroy"], 2)
            except Unavailable as e:
                result.setdefault("warnings", []).append({"stage": e.stage, "reason": e.reason})
    return paths


def write_steps(paths, args, out, report):
    checks = []
    if args.contract:
        checks.append(("contract", ["check", str(paths[-1]), "--contract", str(args.contract.resolve())], True))
    if len(paths) == 2:
        cmd = ["diff", *map(str, paths)]
        if args.protect:
            cmd += ["--protect", *args.protect]
        checks.append(("diff", cmd, True))
    if not checks:
        checks.append(("inspect", ["inspect", str(paths[0])], False))
    codes = []
    for name, cmd, detailed in checks:
        if detailed:
            cmd += ["--json", str(out / f"{name}.json"), "--html", str(out / f"{name}.html")]
        try:
            rc, stdout, stderr = run([sys.executable, "-m", "interfacegate", *cmd], 10)
        except (OSError, ValueError, subprocess.TimeoutExpired) as e:
            rc, stdout, stderr = 2, "", type(e).__name__
        (out / f"{name}.log").write_bytes((stdout + stderr).encode("utf-8"))
        codes.append(rc)
        report["checks"].append({"name": name, "exit": rc})
    return 2 if any(x not in (0, 1) for x in codes) else 1 if 1 in codes else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project-copy", type=Path, help="disposable local .eprj3 project copy")
    p.add_argument("--revised-project-copy", type=Path)
    p.add_argument("--project-id", help="explicit indexed project UUID if its display name is ambiguous")
    p.add_argument("--revised-project-id", help="indexed UUID of the revised project")
    p.add_argument("--eda-cli", help="path to official lceda-pro or easyeda-pro executable")
    p.add_argument("--netlist", type=Path, help="existing single netlist, also usable as fallback")
    p.add_argument("--before", type=Path)
    p.add_argument("--after", type=Path)
    p.add_argument("--contract", type=Path)
    p.add_argument("--protect", nargs="+")
    p.add_argument("--live-timeout", type=int, default=25, choices=range(4, 61), metavar="4..60")
    p.add_argument("--out", required=True, type=Path, help="new report directory (must not exist)")
    a = p.parse_args(argv)
    if bool(a.before) != bool(a.after) or a.netlist and a.before:
        p.error("use --netlist or both --before and --after")
    if a.revised_project_copy and not a.project_copy:
        p.error("--revised-project-copy requires --project-copy")
    if a.project_id and not a.project_copy or a.revised_project_id and not a.revised_project_copy:
        p.error("project IDs require the corresponding project copy")
    if a.protect and not (a.before or a.revised_project_copy):
        p.error("--protect requires paired inputs")
    if a.protect and a.revised_project_copy and a.netlist:
        p.error("use paired fallback netlists when protecting specific references")
    out = a.out.resolve()
    try:
        out.mkdir(parents=True, exist_ok=False)
    except OSError as e:
        p.error(f"cannot create new report directory: {e}")
    report = {"live": {"status": "not_requested", "attempted": False}, "checks": []}
    paths = []
    if a.project_copy:
        exe = a.eda_cli or shutil.which("lceda-pro") or shutil.which("easyeda-pro")
        try:
            if not exe:
                raise Unavailable("client", "CLIENT_NOT_FOUND")
            if a.eda_cli:
                exe = str(Path(exe).resolve())
            wanted = [a.project_copy] + ([a.revised_project_copy] if a.revised_project_copy else [])
            paths = export_pair(exe, [x.resolve() for x in wanted], out, a.live_timeout, report["live"],
                                [a.project_id, a.revised_project_id])
            report["live"]["status"] = "exported"
        except Unavailable as e:
            report["live"].update(status="unverified", stage=e.stage, reason=e.reason)
            if e.detail:
                report["live"]["detail"] = e.detail
    if paths:
        report["source"] = "live_editor_export"
    elif a.netlist or a.before:
        paths = [x.resolve() for x in ([a.netlist] if a.netlist else [a.before, a.after])]
        report["source"] = "provided_netlists"
    else:
        report["source"] = "synthetic_examples"
    if paths:
        test_rc = write_steps(paths, a, out, report)
    elif a.contract or a.protect:
        # Examples cannot satisfy a requested design-specific check.
        report["checks"].append({"name": "requested_check", "status": "not_run", "reason": "NO_NETLIST"})
        test_rc = 2
    else:
        try:
            rc, stdout, stderr = run([sys.executable, str(ROOT / "examples" / "run_all.py"), "--out", str(out / "examples")], 30)
        except (OSError, ValueError, subprocess.TimeoutExpired) as e:
            rc, stdout, stderr = 2, "", type(e).__name__
        (out / "examples.log").write_text(stdout + stderr, encoding="utf-8")
        report["checks"].append({"name": "synthetic_examples", "exit": rc})
        test_rc = 0 if rc == 0 else 2
    # A fallback that passes must never mark the requested live test as passed.
    final = 2 if report["live"]["status"] == "unverified" or test_rc == 2 else test_rc
    report.update(check_exit=test_rc, exit=final, passed=final == 0)
    data = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    (out / "summary.json").write_text(data, encoding="utf-8")
    print(data, end="")
    return final


if __name__ == "__main__":
    sys.exit(main())
