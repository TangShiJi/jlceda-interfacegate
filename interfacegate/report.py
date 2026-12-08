"""Portable reports; HTML is self-contained and treats all inputs as text."""

from html import escape
import json
from pathlib import Path
import os
import tempfile

from . import __version__


def make_report(operation, results, inputs, *, title="InterfaceGate", error=None):
    failed = sum(r["status"] == "fail" for r in results)
    return {"schemaVersion": 1, "tool": "JLC InterfaceGate", "toolVersion": __version__,
            "operation": operation, "title": title, "complete": error is None,
            "passed": error is None and failed == 0,
            "summary": {"passed": sum(r["status"] == "pass" for r in results),
                        "failed": failed, "notes": sum(r["status"] == "info" for r in results)},
            "inputs": inputs, "results": results, "error": error}


def dumps(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def atomic_write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".interfacegate-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def html_report(report):
    esc = lambda value: escape(str(value), quote=True)
    verdict = "PASS" if report["passed"] else ("INVALID INPUT" if not report["complete"] else "FAIL")
    rows = []
    for row in report["results"]:
        pins = ", ".join(f"{p['ref']}.{p['pin']}" for p in row["pins"])
        cells = [row["status"], row["ruleId"], pins, row["message"],
                 json.dumps(row["expected"], ensure_ascii=False),
                 json.dumps(row["actual"], ensure_ascii=False), row.get("note", "")]
        rows.append('<tr class="' + row["status"] + '">' +
                    "".join("<td>" + esc(c) + "</td>" for c in cells) + "</tr>")
    evidence = esc(dumps(report["inputs"]))
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{esc(report['title'])} - InterfaceGate</title><style>
body{{font:16px/1.6 system-ui,sans-serif;color:#182938;background:#f3f6f8;margin:0}}
main{{max-width:1300px;margin:32px auto;padding:24px;background:white;border-radius:16px}}
h1{{font-size:28px}} .verdict{{font-size:24px;font-weight:800}} table{{border-collapse:collapse;width:100%;font-size:14px}}
td,th{{border:1px solid #d4dde5;padding:10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
.fail{{background:#fff0ed}} .pass{{background:#effaf4}} .info{{background:#edf5ff}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f6f8;padding:16px}} .scroll{{overflow:auto}}
</style></head><body><main><p>JLC InterfaceGate · {esc(report['toolVersion'])}</p>
<h1>{esc(report['title'])}</h1><p class="verdict">{verdict}</p>
<p>规则通过 {report['summary']['passed']} · 失败 {report['summary']['failed']} · 差异提示 {report['summary']['notes']}</p>
<p>{esc(report.get('error') or '')}</p><div class="scroll"><table><thead><tr>
<th>结果</th><th>规则</th><th>引脚</th><th>行为标准</th><th>预期</th><th>实际</th><th>约束说明</th>
</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<h2>输入证据</h2><pre>{evidence}</pre>
<p>报告仅描述所提供网表的逻辑连接。不是电气安全、PCB 实际连通性或硬件性能证明。SHA-256 用于复核输入一致性，不是来源认证。</p>
</main></body></html>'''


def sarif_report(report):
    rules = {}
    for row in report["results"]:
        rules.setdefault(row["ruleId"], {"id": row["ruleId"], "shortDescription": {"text": row["message"]}})
    results = []
    for row in report["results"]:
        if row["status"] == "pass":
            continue
        results.append({"ruleId": row["ruleId"], "level": row["level"],
                        "message": {"text": row["message"]},
                        "properties": {"pins": row["pins"], "expected": row["expected"], "actual": row["actual"]}})
    invocation = {"executionSuccessful": report["complete"]}
    if report["error"]:
        invocation["toolExecutionNotifications"] = [{"level": "error", "message": {"text": report["error"]}}]
    return {"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "runs": [{"tool": {"driver": {"name": "JLC InterfaceGate", "version": __version__, "rules": list(rules.values())}},
                      "invocations": [invocation], "results": results}]}
