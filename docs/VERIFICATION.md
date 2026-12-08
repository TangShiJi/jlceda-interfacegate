# 本轮验证记录

日期：2026-12-08。源码、案例、视频脚本和测试均在本项目赛期新建仓库内保留实际开发提交。

| 检查 | 结果 | 复现 / 证据 |
|---|---|---|
| 单元与 CLI 测试 | 40 项全部通过；随机分区对照为其中一项，含 300 轮 | `python -m unittest discover -s tests -v` |
| 应用案例 | 3 个场景、7 次独立 CLI 运行，返回码与失败项数均符合预期 | `python examples/run_all.py` |
| 官方公开网表 | lite: 3 元件/6 脚；complex: 496 元件/2323 脚；解析成功、纯更名通过、注入断线失败 | `scripts/verify_public_samples.py`，固定上游提交与 SHA-256 |
| 性能佐证 | 合成 2000 元件/32000 脚，7 轮“两次内存解析+完整差异”中位约 395 ms | Windows、Python 3.9.12；详见交付包 `reports/benchmark.json`；不包含进程启动/文件 IO，不是性能承诺 |
| 安装 | wheel 安装到新建 Python 3.9 venv 成功 | 在源码外的目录运行 `interfacegate --version` 为 `0.1.0`，模块路径位于 venv site-packages |
| CI | Linux 3.9/3.14、Windows 3.12 全部成功 | [核心提交 7256d53 的运行](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48059951397) |
| 演示 | 94 秒、1280×720、H.264 MP4，字幕结果取自实际 CLI 子进程 | `scripts/make_demo.py` 与附件 execution-transcript.json |
| 视觉核查 | 失败报告 HTML 与视频预览已渲染查看，结果行和字幕可读 | 交付包预览 PNG |
| 许可 | 原创源码 MIT；未随包分发第三方源码、官方样例数据、EDA/ffmpeg 二进制或字体 | LICENSE、RELATED_WORK.md |

首轮 CI 在 `ubuntu-latest` 下载 Python 3.9 时失败，原因是最新镜像为 Ubuntu 26.04，缺少对应构建；现固定 Ubuntu 24.04 后已通过。没有删除失败记录或重写开发历史。

未完成：本机 EDA 客户端与官方赛前练习；真实工程改版导出联调；赛事报名与表单回填。它们不在上表“通过”范围内。
