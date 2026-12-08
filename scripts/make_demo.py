"""Render a captioned video from actual CLI executions, not simulated UI.

Optional developer dependencies: Pillow and imageio-ffmpeg. Run with Python
3.10+ for current imageio-ffmpeg, or a compatible older dependency release.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap
import time

from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from interfacegate.report import atomic_write, dumps


def execute(args, expected):
    command = [sys.executable, "-m", "interfacegate", *args]
    start = time.perf_counter()
    process = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8", timeout=20,
                             env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if process.returncode != expected:
        raise RuntimeError((command, process.returncode, process.stdout, process.stderr))
    report = json.loads(process.stdout)
    return {"command": ["python", "-m", "interfacegate", *args], "exitCode": process.returncode,
            "elapsedMs": round((time.perf_counter()-start)*1000, 2), "report": report}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", required=True, help="path to a font with Chinese glyphs")
    args = parser.parse_args()
    output = ROOT/"reports/demo"
    output.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(args.font, 24)
    small = ImageFont.truetype(args.font, 19)
    title = ImageFont.truetype(args.font, 36)
    pages, records = [], []

    def add(heading, lines, seconds, accent="#53e3b0"):
        frame = Image.new("RGB", (1280, 720), "#101e2b")
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle((40, 35, 1240, 100), radius=14, fill="#1c3448")
        draw.text((65, 51), "JLC InterfaceGate  |  工具生态赛道", font=font, fill="#f1f7fc")
        draw.text((55, 128), heading, font=title, fill=accent)
        y = 205
        for line in lines:
            # Explicit wrapping keeps command lines inside a 1280px frame.
            parts = textwrap.wrap(line, width=79, break_long_words=True, replace_whitespace=False) or [""]
            for part in parts:
                draw.text((58, y), part, font=font if len(part) < 68 else small, fill="#e1ebf2")
                y += 36
        draw.line((55, 635, 1225, 635), fill="#365167", width=2)
        draw.text((55, 655), "实际 CLI 执行结果可视化 · 合成网表案例 · 非 EDA 界面录屏", font=small, fill="#b0c3d1")
        draw.text((55, 684), "#嘉立创EDA AI生态热身赛", font=small, fill="#53e3b0")
        pages.append((frame, seconds))

    add("让接口改版有明确的通过 / 失败标准", [
        "目标用户：维护板卡、固件、线束和烧录治具的开发者。",
        "痛点：接线仍符合通用电气规则，不代表旧接口约定仍然成立。",
        "输入：嘉立创 EDA 专业版 .enet 2.0.0 + 审阅后的 JSON 契约。",
        "输出：命令行退出码 + HTML / JSON / SARIF 报告。",
        "工具只读，不调用模型，不修改原理图。"], 10)

    cases = [
        ("场景 1：传感器接口正常", ["check", "examples/01_sensor_header/good.enet", "--contract", "examples/01_sensor_header/contract.json"], 0,
         "供电、SCL/SDA 路由、隔离与保留脚约定均符合。"),
        ("条件改变：SCL / SDA 对调", ["check", "examples/01_sensor_header/swapped.enet", "--contract", "examples/01_sensor_header/contract.json"], 1,
         "J1.3/J1.4 接错；命名和 MCU 路由共 4 项失败。"),
        ("场景 2：网络自动编号改变", ["diff", "examples/02_debug_revision/before.enet", "examples/02_debug_revision/renamed.enet", "--protect", "J2"], 0,
         "网络成员不变，编号改变仅给提示，不误判为改线。"),
        ("条件改变：调试信号改接 MCU 脚", ["diff", "examples/02_debug_revision/before.enet", "examples/02_debug_revision/rerouted.enet", "--protect", "J2"], 1,
         "保护的调试接口有 2 个脚位拓扑改变，阻止回归。"),
        ("场景 3：电源 / 地意外合并", ["check", "examples/03_power_safety/shorted.enet", "--contract", "examples/03_power_safety/contract.json"], 1,
         "隔离和供电命名两项失败；不把此结果当作电气安全认证。"),
        ("异常处理：输入不存在", ["check", "examples/no-such-input.enet", "--contract", "examples/01_sensor_header/contract.json"], 2,
         "读取失败会退出 2，complete=false，不是空检查后通过。"),
    ]
    for heading, command, expected, explanation in cases:
        rec = execute(command, expected)
        records.append(rec)
        report = rec["report"]
        lines = ["$ python -m interfacegate " + " ".join(command), "", explanation,
                 f"实际退出码：{rec['exitCode']}    complete={str(report['complete']).lower()}    passed={str(report['passed']).lower()}",
                 "实际统计：" + json.dumps(report["summary"], ensure_ascii=False)]
        for result in [r for r in report["results"] if r["status"] != "pass"][:3]:
            pins = ",".join(p["ref"] + "." + p["pin"] for p in result["pins"])
            lines.append(f"[{result['status']}] {result['ruleId']}  {pins}")
        add(heading, lines, 12, "#ffb68c" if expected else "#53e3b0")

    add("复现方法与现有边界", [
        "git clone https://github.com/TangShiJi/jlceda-interfacegate.git",
        "python examples/run_all.py",
        "python -m unittest discover -s tests -v",
        "本视频数据为人工构造，不冒充真实工程导出或硬件测试。",
        "待完成：EDA 客户端联调、官方 CLI 练习、公开发布视频。",
        "不覆盖：模拟性能、实际 PCB 连通、装配、DRC 或硬件安全。"], 12)
    atomic_write(output/"execution-transcript.json", dumps({"kind": "actual command results rendered as captioned slides",
                                                           "fixtureOrigin": "synthetic", "runs": records}))
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [ffmpeg, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "2", "-i", "pipe:0",
               "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               str(output/"JLC-InterfaceGate-demo.mp4")]
    with (output/"encode.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=log, stderr=log)
        try:
            for frame, seconds in pages:
                for _ in range(seconds * 2):
                    process.stdin.write(frame.tobytes())
            process.stdin.close()
            if process.wait(timeout=60):
                raise RuntimeError("ffmpeg failed; inspect encode.log")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    pages[2][0].save(output/"preview.png")
    print(f"Generated {sum(s for _, s in pages)} second video: {output}")


if __name__ == "__main__": main()
